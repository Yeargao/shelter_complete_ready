"""Inspect tracked SQLite and model-only assets read-only; no original rows exported.

This inventory distinguishes the operational showcase roster from a private
historical adoption-speed evaluation bundle. It never certifies eligibility,
infers a missing breed mapping or modifies the database.
"""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

FIELDS=('species','breed','age_months','sex','health_status','vaccinated','dewormed','sterilized','photo_url')
MODEL_SHA='d0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49'
MEMBERS={'model.ubj','encoder.json','model-manifest.json'}

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
    return h.hexdigest()

def inventory(path):
    path=Path(path).resolve(strict=True)
    before=digest(path)
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        columns={r[1] for r in db.execute('PRAGMA table_info(animals)')}
        if not {'id','species'}<=columns:raise ValueError('Invalid animal schema')
        total=db.execute('SELECT COUNT(*) FROM animals').fetchone()[0]
        active_clause=' WHERE is_active=1' if 'is_active' in columns else ''
        ids=[r[0] for r in db.execute('SELECT id FROM animals ORDER BY id')]
        active_ids=[r[0] for r in db.execute('SELECT id FROM animals'+active_clause+' ORDER BY id')]
        id_hash=lambda values:hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest()
        def counts(where):
            return {str(r[0]):r[1] for r in db.execute('SELECT species,COUNT(*) FROM animals'+where+' GROUP BY species ORDER BY species')}
        missing={}
        for f in FIELDS:
            missing[f]=(db.execute("SELECT COUNT(*) FROM animals WHERE "+f+" IS NULL OR trim(CAST("+f+" AS TEXT))='' OR lower(trim(CAST("+f+" AS TEXT)))='unknown'").fetchone()[0] if f in columns else total)
        profile_tables={t:db.execute('SELECT COUNT(*) FROM '+t).fetchone()[0] for t in ('adoption_speed_profiles','adoption_speed_import','adoption_dog_features','animal_stay_history') if t in tables}
        report={'sha256':before,'total_animals':total,'active_animals':len(active_ids) if active_clause else None,
                'total_species':counts(''),'active_species':counts(active_clause) if active_clause else None,
                'all_ids_sha256':id_hash(ids),'active_ids_sha256':id_hash(active_ids) if active_clause else None,
                'animal_columns':sorted(columns),'missing_or_unknown':missing,'profile_and_history_counts':profile_tables,
                'foreign_key_violations':len(db.execute('PRAGMA foreign_key_check').fetchall()),
                'quick_check_ok':all(r[0]=='ok' for r in db.execute('PRAGMA quick_check')),
                'private_adoption_bundle_proven':False}
    if digest(path)!=before:raise RuntimeError('Source database changed during inspection')
    return report

def model_inventory(path,expected_sha=MODEL_SHA):
    path=Path(path)
    if digest(path)!=expected_sha:raise ValueError('Model archive SHA mismatch')
    with ZipFile(path) as z:
        items=z.infolist()
        if len(items)!=3 or {i.filename for i in items}!=MEMBERS or any(i.file_size>8*1024*1024 for i in items):raise ValueError('Unexpected model archive layout')
        m=json.loads(z.read('model-manifest.json'))
        if set(m['sha256'])!=MEMBERS-{'model-manifest.json'}:raise ValueError('Invalid member manifest')
        for name,sha in m['sha256'].items():
            if hashlib.sha256(z.read(name)).hexdigest()!=sha:raise ValueError('Model member digest mismatch')
        enc=json.loads(z.read('encoder.json'))
        return {'archive_sha256':expected_sha,'members':sorted(MEMBERS),'model_version':m['model_version'],
                'features':m['features'],'xgboost_version':m['xgboost_version'],
                'encoded_category_counts':{k:len(v) for k,v in enc['columns'].items()},
                'historical_demo_present':False,'golden_present':False,'breed_lookup_present':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,action='append',required=True)
    p.add_argument('--model',type=Path,required=True)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    result={'snapshots':{str(path):inventory(path) for path in args.db},'model':model_inventory(args.model)}
    raw=json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)
    print(raw)
    if args.output:
        with args.output.open('x',encoding='utf-8') as f:f.write(raw+'\n')

if __name__=='__main__':main()
