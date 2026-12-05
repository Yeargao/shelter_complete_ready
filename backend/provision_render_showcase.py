"""Build-only provisioner for the noncommercial isolated research showcase.

Downloads only pinned official archives, does not publish checkpoint bytes,
does not touch the live or original shelter database. Output is an immutable
seed, FP32 segments, and a verified build receipt. No PyTorch at runtime.
"""
import argparse
from contextlib import closing
from datetime import date
import json
from pathlib import Path,PurePosixPath
from shutil import copyfileobj
import sqlite3
import subprocess
import tempfile
from zipfile import ZipFile

from low_memory_runtime import file_hash,manifest
from bifor_inference import BiforInference,DIMENSION,PREPROCESS
from bifor_retrieval import EmbeddingSpec
from bifor_showcase_seed import create_showcase,validate_showcase
from bifor_showcase_index import build_index,load_index
from export_bifor_onnx import export

ROOT=Path(__file__).resolve().parent.parent
OUTPUT=ROOT/'.shelter-showcase-assets'
BASE='https://www.lirmm.fr/YT-BB-Dog_Sibetan/files/'
SIBETAN_SHA='df974f837086ebfb25c439f8464c5102e3fb610f4e81b0f1a85a571852a7c2f9'
YT_OUTER_SHA='3744a00078210329aae3d8709fa82a8620766144178457396fe6b6fa94dd3fe4'
YT_INNER_SHA='36b368d9d945137ece5e4d5f4d8208362f7a18bb8fa77bf28c5ea2857034b526'
CHECKPOINT_SHA='cceb7c464ab6fe7346a8627fabf3452fce1d3815a7d95f17fcb279036452b08c'
SCHEMA='shelter-render-showcase-assets-v1'
SEED_NAME='bifor-demo-showcase-seed.sqlite3'
ATTRIBUTION='Original source identity labels and crop photos: Sibetan-v1 and YT-BB-Dog-v1 (CC BY 4.0), https://www.lirmm.fr/YT-BB-Dog_Sibetan/. Eugênio Dias Ribeiro Neto et al., Ecological Informatics 2025, https://doi.org/10.1016/j.ecoinf.2025.103547. Esteban Real, Jonathon Shlens, Stefano Mazzocchi, Xin Pan, Vincent Vanhoucke, YouTube-BoundingBoxes, CVPR 2017, https://research.google.com/youtube-bb/. All care and administrative facts are synthetic; not actual adoption eligibility. Research only. No claim of independent biological identities across datasets.'

def download(name,destination,limit,sha=None):
    subprocess.run(['curl','--fail','--location','--proto','=https','--proto-redir','=https',
                    '--connect-timeout','15','--max-time','420','--max-filesize',str(limit),
                    BASE+name,'-o',str(destination)],check=True)
    if not 0<destination.stat().st_size<=limit or (sha and file_hash(destination)!=sha):
        raise ValueError('Official archive size or hash changed: '+name)

def extract_member(archive,name,destination,limit):
    with ZipFile(archive) as z:
        entries=[e for e in z.infolist() if not e.is_dir() and PurePosixPath(e.filename).name.lower()==name.lower() and '__MACOSX' not in PurePosixPath(e.filename).parts]
        if len(entries)!=1 or not 0<entries[0].file_size<=limit:raise ValueError('Missing or ambiguous official member '+name)
        with z.open(entries[0]) as src,destination.open('xb') as dst:
            copyfileobj(src,dst,1024*1024)
    if destination.stat().st_size!=entries[0].file_size:raise ValueError('Incomplete archive member')

def yt_root(archive):
    targets={}
    with ZipFile(archive) as z:
        for name in z.namelist():
            p=PurePosixPath(name)
            if p.suffix.lower() in ('.jpg','.jpeg','.png','.webp') and '__MACOSX' not in p.parts:
                targets.setdefault(str(p.parent.parent),set()).add(p.parent.name)
    roots=[str(PurePosixPath(p).parent) for p,t in targets.items() if PurePosixPath(p).name=='train' and len(t)==2000 and len(targets.get(str(PurePosixPath(p).parent/'test'),set()))==723]
    if len(roots)!=1:raise ValueError('Official YT layout changed')
    if targets[str(PurePosixPath(roots[0])/'train')] & targets[str(PurePosixPath(roots[0])/'test')]:
        raise ValueError('Cross-split source label overlap')
    return roots[0]

def verify_assets(root):
    root=Path(root).resolve()
    receipt_path=root/'receipt.json'
    if receipt_path.stat().st_size>64*1024:raise ValueError('Receipt too large')
    receipt=json.loads(receipt_path.read_text())
    if receipt.get('schema')!=SCHEMA or receipt.get('checkpoint_sha256')!=CHECKPOINT_SHA:raise ValueError('Invalid build receipt')
    seed=root/SEED_NAME
    if seed.stat().st_size>64*1024*1024 or file_hash(seed)!=receipt['seed_sha256']:raise ValueError('Seed digest mismatch')
    doc=manifest(root/'segments',receipt['manifest_sha256'],CHECKPOINT_SHA)
    if len(doc['segments'])!=9 or doc.get('precision')!='float32':raise ValueError('Unexpected segment contract')
    for s in doc['segments']:
        p=root/'segments'/s['name']
        if p.stat().st_size!=s['bytes'] or file_hash(p)!=s['sha256']:raise ValueError('Segment digest mismatch')
    spec=EmbeddingSpec('bifor-f2:'+CHECKPOINT_SHA,PREPROCESS,DIMENSION)
    with closing(sqlite3.connect(seed.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        validate_showcase(db)
        audit=json.loads(db.execute('SELECT source_audits_json FROM bifor_showcase_marker').fetchone()[0])
        if [(a['dataset'],a['archive_sha256'],a['source_identities']) for a in audit]!=[('Sibetan',SIBETAN_SHA,59),('YT-BB-Dog',YT_INNER_SHA,2723)]:
            raise ValueError('Seed source audit mismatch')
        g=load_index(db,spec)
        if len(g.embeddings)!=240 or len({v.animal_id for v in g.embeddings})!=80 or g.digest!=receipt['gallery_sha256']:
            raise ValueError('Seed gallery mismatch')
        if db.execute('SELECT COUNT(*) FROM animals').fetchone()[0]!=80 or db.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or db.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Invalid seed database')
    return receipt

def provision(destination):
    import os
    destination=Path(destination).resolve()
    if destination.exists():raise FileExistsError('Refusing to overwrite existing assets')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='shelter-official-build-') as raw, tempfile.TemporaryDirectory(prefix='.shelter-build-',dir=destination.parent) as output:
        work=Path(raw);out=Path(output)/'verified';out.mkdir()
        sib=work/'Sibetan.zip';outer=work/'YT-BB-dog.zip';yt=work/'YT-BB-Dog.zip'
        download('Sibetan.zip',sib,100_000_000,SIBETAN_SHA)
        download('YT-BB-dog.zip',outer,2_000_000_000,YT_OUTER_SHA)
        extract_member(outer,'YT-BB-Dog.zip',yt,2_000_000_000)
        if file_hash(yt)!=YT_INNER_SHA:raise ValueError('YT inner archive digest changed')
        weights=work/'Weights.zip';nested=work/'f(2).zip';checkpoint=work/'bifor.pth'
        download('Weights.zip',weights,1_500_000_000)
        extract_member(weights,'f(2).zip',nested,400_000_000)
        extract_member(nested,'bifor.pth',checkpoint,400_000_000)
        if file_hash(checkpoint)!=CHECKPOINT_SHA:raise ValueError('Official checkpoint digest changed')
        seed=out/SEED_NAME
        r=create_showcase((sib,'Sibetan'),(yt,yt_root(yt)),seed,date(2026,12,5))
        if r['animals']!=80 or r['photos']!=240 or r['adoption_inference_count']!=80:raise ValueError('Incomplete model seed')
        # Run original FP32 indexing first. Export in a separate process to avoid
        # retaining two model instances or allocators in the same build process.
        subprocess.run([os.sys.executable,str(ROOT/'backend/bifor_showcase_index.py'),'--db',str(seed),'--checkpoint',str(checkpoint),'--sha256',CHECKPOINT_SHA],check=True)
        subprocess.run([os.sys.executable,str(ROOT/'backend/export_bifor_onnx.py'),'--checkpoint',str(checkpoint),'--sha256',CHECKPOINT_SHA,'--output',str(out/'segments')],check=True)
        spec=EmbeddingSpec('bifor-f2:'+CHECKPOINT_SHA,PREPROCESS,DIMENSION)
        with closing(sqlite3.connect(seed.as_uri()+'?mode=ro',uri=True)) as db:
            db.row_factory=sqlite3.Row
            gallery=load_index(db,spec)
        receipt={'schema':SCHEMA,'checkpoint_sha256':CHECKPOINT_SHA,'seed_sha256':file_hash(seed),
                 'manifest_sha256':file_hash(out/'segments/manifest.json'),'gallery_sha256':gallery.digest,
                 'scope':'isolated noncommercial synthetic academic demo','dogs':80,'photos':240}
        (out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2))
        (out/'attribution.txt').write_text(ATTRIBUTION+'\n')
        verify_assets(out)
        # Atomic publish; destination must be fresh; no data replacement.
        if destination.exists():raise FileExistsError('Assets destination appeared during build')
        out.rename(destination)
        print(json.dumps(receipt,sort_keys=True),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=OUTPUT)
    p.add_argument('--verify-only',action='store_true')
    a=p.parse_args()
    if a.verify_only:print(json.dumps(verify_assets(a.output),sort_keys=True))
    else:provision(a.output)
