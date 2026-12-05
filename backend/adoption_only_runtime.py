"""XGBoost-only, disposable 80-dog academic showcase.
No re-identification weights, inference, or vector index. Preserve historical
BIFOR research files and all original shelter data. Only an audited seed copy
can initialize this explicitly selected database.
"""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile

from low_memory_runtime import file_hash

ROOT=Path(__file__).resolve().parent
SEED=ROOT/'adoption_assets'/'adoption_only_seed.sqlite3'
DIGEST=ROOT/'adoption_assets'/'adoption_only_seed.sha256'
EXPECTED_SOURCES={'Sibetan':59,'YT-BB-Dog':21}
SOURCE_HASHES={'Sibetan':'df974f837086ebfb25c439f8464c5102e3fb610f4e81b0f1a85a571852a7c2f9',
               'YT-BB-Dog':'36b368d9d945137ece5e4d5f4d8208362f7a18bb8fa77bf28c5ea2857034b526'}
BASE_TABLES={'animals','vaccination_records','deworming_events','bifor_showcase_marker',
             'bifor_showcase_source','bifor_showcase_photos','sqlite_sequence'}
MAX_SEED_BYTES=32*1024*1024

def enabled():
    return os.getenv('ADOPTION_ONLY_MODE')=='1'

def is_path(path):
    p=Path(path)
    return p.name.startswith('adoption-only-demo-') and p.suffix=='.sqlite3'

def validate_db(path, *, seed=False):
    from bifor_showcase_seed import validate_showcase, SCHEMA
    p=Path(path).resolve()
    if not p.is_file() or (seed and not 0<p.stat().st_size<=MAX_SEED_BYTES):
        raise ValueError('Missing or invalid adoption-only database')
    with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        validate_showcase(db)
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if 'bifor_showcase_vectors' in tables or 'bifor_checks' in tables:
            raise ValueError('Re-identification index/checks not allowed in adoption-only mode')
        if db.execute('PRAGMA quick_check').fetchone()[0]!='ok' or db.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Invalid showcase integrity')
        if seed:
            if tables!=BASE_TABLES or db.execute('SELECT COUNT(*) FROM animals').fetchone()[0]!=80:
                raise ValueError('Not a clean source-only seed')
            marker=db.execute('SELECT source_audits_json FROM bifor_showcase_marker').fetchone()
            audits=json.loads(marker[0])
            if {a['dataset']:a['archive_sha256'] for a in audits}!=SOURCE_HASHES:
                raise ValueError('Source archive audit mismatch')
            seen={};photos=0
            for row in db.execute('SELECT animal_id,source_id,source_json,synthetic_rule FROM bifor_showcase_source ORDER BY animal_id'):
                source=json.loads(row['source_json'])
                dataset=source['dataset']
                if (dataset not in EXPECTED_SOURCES or source['source_id']!=row['source_id']
                        or source['license']!='CC BY 4.0' or row['synthetic_rule']!=SCHEMA
                        or len(source['photos'])!=3):raise ValueError('Invalid source provenance')
                seen[dataset]=seen.get(dataset,0)+1
                expected={p['member']:p['sha256'] for p in source['photos']}
                actual={}
                for photo in db.execute('SELECT member,sha256,content,staff_provenance_json FROM bifor_showcase_photos WHERE animal_id=?',(row['animal_id'],)):
                    if photo['staff_provenance_json'] is not None or hashlib.sha256(photo['content']).hexdigest()!=photo['sha256']:
                        raise ValueError('Source photo hash or provenance mismatch')
                    actual[photo['member']]=photo['sha256'];photos+=1
                if actual!=expected:raise ValueError('Source photos do not match manifest')
            if seen!=EXPECTED_SOURCES or photos!=240 or db.execute('SELECT COUNT(*) FROM bifor_showcase_photos').fetchone()[0]!=240:
                raise ValueError('Unexpected showcase roster')
    return p

def provision(destination, seed=SEED, digest=DIGEST):
    dest=Path(destination).resolve()
    if not is_path(dest) or dest==Path(seed).resolve():
        raise ValueError('Explicit independent adoption-only DB required')
    if dest.exists():
        validate_db(dest)
        return dest
    seed=validate_db(seed,seed=True)
    expected=Path(digest).read_text().strip()
    if len(expected)!=64 or file_hash(seed)!=expected:raise ValueError('Seed SHA256 mismatch')
    dest.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.adoption-seed-',dir=dest.parent)
    os.close(fd)
    try:
        shutil.copyfile(seed,tmp)
        if file_hash(tmp)!=expected:raise ValueError('Seed copy digest mismatch')
        try:os.link(tmp,dest)
        except FileExistsError:validate_db(dest)
    finally:Path(tmp).unlink(missing_ok=True)
    return dest

def publish(source):
    """CI-only materialization of already audited, CC BY source data; never overwrite."""
    source=validate_db(source,seed=True)
    if SEED.exists() or DIGEST.exists():raise FileExistsError('Refuse to overwrite seed')
    shutil.copyfile(source,SEED)
    DIGEST.write_text(file_hash(SEED)+'\n')
    print('Adoption-only seed SHA256:',file_hash(SEED))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--publish-source',required=True)
    publish(p.parse_args().publish_source)
