"""Versioned SQLite-backed BIFOR gallery for the independent synthetic showcase.

Initial build is an explicit offline command. Confirmed intake writes photos and
vectors inside the existing intake transaction; previews never mutate the gallery.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from PIL import Image
from bifor_gallery import Gallery, MAX_ROWS
from bifor_inference import BiforInference, VerifiedCrop, decode_crop, DIMENSION, PREPROCESS
from bifor_intake import payload_digest, CheckConflict
from bifor_retrieval import DogEmbedding, normalize
from bifor_showcase_seed import validate_showcase

def is_showcase_path(path):
    p=Path(path)
    return p.name.startswith('bifor-demo-showcase-') and p.suffix=='.sqlite3'

def initialize_index(db):
    validate_showcase(db)
    cols={r[1] for r in db.execute('PRAGMA table_info(bifor_showcase_photos)')}
    if 'staff_provenance_json' not in cols:
        db.execute('ALTER TABLE bifor_showcase_photos ADD COLUMN staff_provenance_json TEXT')
    db.execute('''CREATE TABLE IF NOT EXISTS bifor_showcase_vectors (
        photo_id INTEGER PRIMARY KEY REFERENCES bifor_showcase_photos(id),
        photo_sha256 TEXT NOT NULL, model_version TEXT NOT NULL,
        preprocess_version TEXT NOT NULL, vector_json TEXT NOT NULL)''')

def put_vector(db,photo_id,sha,spec,vector):
    if spec.dimension!=DIMENSION or spec.preprocess_version!=PREPROCESS:
        raise ValueError('Unexpected embedding spec')
    raw=json.dumps(normalize(vector,spec),separators=(',',':'),allow_nan=False)
    db.execute('''INSERT INTO bifor_showcase_vectors VALUES(?,?,?,?,?)
        ON CONFLICT(photo_id) DO UPDATE SET photo_sha256=excluded.photo_sha256,
        model_version=excluded.model_version,preprocess_version=excluded.preprocess_version,
        vector_json=excluded.vector_json''',(photo_id,sha,spec.model_version,spec.preprocess_version,raw))

def build_index(path,model):
    path=Path(path).resolve()
    if not is_showcase_path(path) or not path.is_file() or path==Path(os.getenv('SHELTER_DB_PATH','/nonexistent')).resolve():
        raise ValueError('Offline existing showcase DB required; stop live app and unset SHELTER_DB_PATH')
    with closing(sqlite3.connect(path.as_uri()+'?mode=rw',uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        with db:
            db.execute('BEGIN IMMEDIATE')
            initialize_index(db)
            count=db.execute('SELECT COUNT(*) FROM bifor_showcase_photos').fetchone()[0]
            if not 0<count<=MAX_ROWS:raise ValueError('Photo count outside gallery limit')
            cursor=db.execute('SELECT id,sha256,content FROM bifor_showcase_photos ORDER BY id')
            while batch:=cursor.fetchmany(16):
                if any(hashlib.sha256(r['content']).hexdigest()!=r['sha256'] for r in batch):raise ValueError('Photo digest mismatch')
                vectors=model.embed([VerifiedCrop(r['content'],1) for r in batch])
                if len(vectors)!=len(batch):raise ValueError('Incomplete model batch')
                for r,v in zip(batch,vectors):put_vector(db,r['id'],r['sha256'],model.spec,v)
            gallery=load_index(db,model.spec)
            if db.execute('PRAGMA foreign_key_check').fetchall():raise ValueError('Foreign key violation')
    return {'photos':len(gallery.embeddings),'dogs':len({v.animal_id for v in gallery.embeddings}),'model_version':gallery.spec.model_version,'gallery_sha256':gallery.digest}

def load_index(db,spec):
    validate_showcase(db)
    if spec.dimension!=DIMENSION or spec.preprocess_version!=PREPROCESS:raise ValueError('Unexpected embedding spec')
    rows=db.execute('''SELECT p.id,p.animal_id,p.sha256,p.content,p.member,p.staff_provenance_json,
        v.photo_sha256,v.model_version,v.preprocess_version,v.vector_json
        FROM bifor_showcase_photos p LEFT JOIN bifor_showcase_vectors v ON v.photo_id=p.id ORDER BY p.id LIMIT ?''',(MAX_ROWS+1,))
    vectors=[]; hashes={}; records=[]
    for r in rows:
        if len(vectors)>=MAX_ROWS:raise ValueError('Gallery too large')
        if (r['sha256']!=r['photo_sha256'] or hashlib.sha256(r['content']).hexdigest()!=r['sha256']
                or r['model_version']!=spec.model_version or r['preprocess_version']!=spec.preprocess_version):
            raise ValueError('Photo/vector digest or version mismatch')
        v=normalize(json.loads(r['vector_json']),spec)
        vectors.append(DogEmbedding(r['animal_id'],r['id'],spec,v))
        hashes[r['id']]=r['sha256']
        records.append((r['id'],r['animal_id'],r['sha256'],r['member'],r['staff_provenance_json'],r['vector_json']))
    if not vectors:raise ValueError('Gallery missing')
    dogs={r[0] for r in db.execute("SELECT id FROM animals WHERE species='dog'")}
    if {v.animal_id for v in vectors}!=dogs:raise ValueError('Gallery missing dog or incorrect species')
    return Gallery(payload_digest({'model':spec.model_version,'preprocess':spec.preprocess_version,'rows':records}),spec,tuple(vectors),hashes)

def append_confirmed_photos(db,animal_id,crops,vectors,spec,permission,user_id):
    if not db.in_transaction:raise RuntimeError('Intake transaction required')
    if user_id!=1 or not permission.strip() or len(crops)!=len(vectors):raise ValueError('Verified crop evidence required')
    provenance=json.dumps({'source_and_permission':permission,'verified_by':user_id},ensure_ascii=False,sort_keys=True)
    for crop,vector in zip(crops,vectors):
        decode_crop(crop)
        sha=hashlib.sha256(crop.content).hexdigest()
        old=db.execute('SELECT id,animal_id FROM bifor_showcase_photos WHERE sha256=?',(sha,)).fetchone()
        if old:
            if old['animal_id']!=animal_id:raise CheckConflict('Exact photo is already linked to another dog')
            continue
        if db.execute('SELECT COUNT(*) FROM bifor_showcase_photos').fetchone()[0]>=MAX_ROWS:raise ValueError('Gallery capacity reached')
        photo_id=db.execute('INSERT INTO bifor_showcase_photos(animal_id,sha256,member,content,staff_provenance_json) VALUES(?,?,?,?,?)',
                            (animal_id,sha,'staff-submission:'+sha,crop.content,provenance)).lastrowid
        put_vector(db,photo_id,sha,spec,vector)

def preview(db,photo_id,animal_id,expected_sha):
    r=db.execute('''SELECT p.content,p.sha256,p.staff_provenance_json,s.source_json
        FROM bifor_showcase_photos p LEFT JOIN bifor_showcase_source s ON s.animal_id=p.animal_id
        WHERE p.id=? AND p.animal_id=?''',(photo_id,animal_id)).fetchone()
    if not r or r['sha256']!=expected_sha or hashlib.sha256(r['content']).hexdigest()!=expected_sha:raise ValueError('Candidate photo changed')
    image=decode_crop(VerifiedCrop(r['content'],1))
    image.thumbnail((320,320),Image.Resampling.LANCZOS)
    buf=io.BytesIO();image.save(buf,'JPEG',quality=80)
    if r['staff_provenance_json']:
        source=json.loads(r['staff_provenance_json'])['source_and_permission']
        license='管理者已確認使用權'
    else:
        doc=json.loads(r['source_json'])
        source=doc['dataset']+' · '+doc['source_url']
        license=doc['license']+' · '+doc['citation']
    return {'photo_preview':'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode('ascii'),
            'photo_source':source,'photo_license':license}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True);p.add_argument('--checkpoint',type=Path,required=True)
    p.add_argument('--sha256',required=True)
    a=p.parse_args()
    print(json.dumps(build_index(a.db,BiforInference(a.checkpoint,a.sha256)),indent=2))

if __name__=='__main__':main()
