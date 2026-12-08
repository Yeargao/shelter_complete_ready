"""Offline creation of an independent, synthetic-care BIFOR showcase.
No training, no modification of an existing DB, no simulated medical facts
outside the explicitly marked showcase. Original image bytes are stored once.
"""
import argparse
import hashlib
import json
import os
import random
import sqlite3
import tempfile
from contextlib import closing, ExitStack
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZipFile

from bifor_dataset import build_manifest, archive_digest, digest, SEED, TARGET
from adoption_showcase import ARCHIVE, MODEL_SHA, FIELDS, profile, fingerprint, ShowcaseAdoptionService
from adoption_speed import AdoptionSpeedPredictor

SCHEMA = 'bifor-synthetic-showcase-v1'
BREED = '米克斯（合成）'
BREED_CODE = 307
BREED_SOURCE = 'PetFinder.my BreedLabels.csv: BreedID=307, Type=1, BreedName=Mixed Breed'
SCOPE = 'bifor_synthetic_showcase'
LIMITS = ['犬隻照片與來源身分取自研究資料集；年齡、品種、照護與入所紀錄均為合成展示。',
          '僅模擬領養資格，不是獸醫核准或真實待領養名冊。',
          '領養難度為既有模型 0–4 序位分數，非天數或成功率。']

def json_text(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def synthetic_fields(source_id, seed, reference):
    rng = random.Random(int(hashlib.sha256(f'{seed}:{source_id}'.encode()).hexdigest(), 16))
    age = rng.randint(6, 120)
    stay = rng.randint(1, min(180, age * 28 - 1))
    health = 'injured' if rng.randrange(10) == 0 else 'healthy'
    return dict(species='dog', breed=BREED, age_months=age,
                sex=rng.choice(('male','female')), health_status=health,
                vaccinated=rng.choice(('yes','yes','no')),
                dewormed=rng.choice(('yes','yes','no')),
                sterilized=rng.choice(('yes','no')),
                intake_date=(reference-timedelta(days=stay)).isoformat(),
                food_grams_per_day=rng.randrange(180,421,10),
                routine_care_hours_per_day=0.75 if health=='injured' else 0.5)

def create_showcase(sibetan, yt, destination, reference, seed=SEED):
    dest = Path(destination).resolve()
    if (not dest.name.startswith('bifor-demo-showcase-') or dest.suffix!='.sqlite3'
            or dest==Path(os.getenv('SHELTER_DB_PATH','/nonexistent')).resolve()):
        raise ValueError('Unsafe showcase destination')
    if dest.exists():raise FileExistsError('Refuse to overwrite any database')
    manifest=build_manifest(sibetan,yt,seed=seed)
    if not manifest['complete'] or len(manifest['records'])!=TARGET:raise ValueError('Incomplete roster')
    predictor=AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA)
    dest.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=dest.parent);os.close(fd)
    try:
        with ExitStack() as stack:
            db=stack.enter_context(closing(sqlite3.connect(tmp)))
            db.row_factory=sqlite3.Row
            db.execute('PRAGMA foreign_keys=ON')
            db.executescript("""
CREATE TABLE animals (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,species TEXT NOT NULL,breed TEXT,age_months INTEGER,sex TEXT,health_status TEXT,vaccinated TEXT,sterilized TEXT,dewormed TEXT,intake_date TEXT,photo_url TEXT,is_active INTEGER NOT NULL DEFAULT 1,exit_date TEXT,exit_reason TEXT,food_grams_per_day REAL,routine_care_hours_per_day REAL);
CREATE TABLE vaccination_records (id INTEGER PRIMARY KEY,animal_id INTEGER NOT NULL REFERENCES animals(id),vaccine_type TEXT NOT NULL DEFAULT 'general',administered_date TEXT NOT NULL,next_due_date TEXT NOT NULL,source TEXT NOT NULL DEFAULT 'staff_report',UNIQUE(animal_id,vaccine_type,administered_date));
CREATE TABLE deworming_events (animal_id INTEGER NOT NULL REFERENCES animals(id),intake_date TEXT NOT NULL,completed_date TEXT NOT NULL,source TEXT NOT NULL DEFAULT 'staff_report',PRIMARY KEY(animal_id,intake_date));
CREATE TABLE bifor_showcase_marker (schema TEXT PRIMARY KEY,seed INTEGER NOT NULL,reference_date TEXT NOT NULL,manifest_sha256 TEXT NOT NULL,model_sha256 TEXT NOT NULL,source_audits_json TEXT NOT NULL);
CREATE TABLE bifor_showcase_source (animal_id INTEGER PRIMARY KEY REFERENCES animals(id),source_id TEXT UNIQUE NOT NULL,source_json TEXT NOT NULL,breed_code INTEGER NOT NULL,synthetic_rule TEXT NOT NULL);
CREATE TABLE bifor_showcase_photos (id INTEGER PRIMARY KEY,animal_id INTEGER NOT NULL REFERENCES animals(id),sha256 TEXT UNIQUE NOT NULL,member TEXT NOT NULL,content BLOB NOT NULL,staff_provenance_json TEXT);
CREATE INDEX bifor_showcase_photos_animal ON bifor_showcase_photos(animal_id);
""")
            archives={}
            for dataset,spec in [('Sibetan',sibetan),('YT-BB-Dog',yt)]:
                if spec is not None:archives[dataset]=stack.enter_context(ZipFile(spec[0]))
            db.execute('BEGIN IMMEDIATE')
            db.execute('INSERT INTO bifor_showcase_marker VALUES(?,?,?,?,?,?)',
                       (SCHEMA,seed,reference.isoformat(),digest(json_text(manifest).encode()),MODEL_SHA,json_text(manifest['source_audits'])))
            features=[]
            for i,r in enumerate(manifest['records'],1):
                fields=synthetic_fields(r['source_id'],seed,reference)
                keys=list(fields)
                cur=db.execute('INSERT INTO animals(name,'+','.join(keys)+') VALUES('+','.join('?' for _ in range(len(keys)+1))+')',
                               (f'展示犬{i:03d}',*(fields[k] for k in keys)))
                animal_id=cur.lastrowid
                db.execute('INSERT INTO bifor_showcase_source VALUES(?,?,?,?,?)',(animal_id,r['source_id'],json_text(r),BREED_CODE,SCHEMA))
                for p in r['photos']:
                    raw=archives[r['dataset']].read(p['member'])
                    if digest(raw)!=p['sha256']:raise ValueError('Photo changed after source audit')
                    db.execute('INSERT INTO bifor_showcase_photos(animal_id,sha256,member,content) VALUES(?,?,?,?)',
                               (animal_id,p['sha256'],p['member'],raw))
                intake=fields['intake_date']
                if fields['vaccinated']=='yes':
                    db.execute('INSERT INTO vaccination_records(animal_id,administered_date,next_due_date,source) VALUES(?,?,?,?)',
                               (animal_id,intake,(date.fromisoformat(intake)+timedelta(days=365)).isoformat(),'synthetic_demo'))
                if fields['dewormed']=='yes':
                    db.execute('INSERT INTO deworming_events VALUES(?,?,?,?)',(animal_id,intake,intake,'synthetic_demo'))
                features.append(profile(db.execute('SELECT * FROM animals WHERE id=?',(animal_id,)).fetchone(),{'breed_code':BREED_CODE},predictor.encoder))
            if len(predictor.predict(features))!=TARGET:raise ValueError('Model coverage failed')
            for a in manifest['source_audits']:
                spec=sibetan if a['dataset']=='Sibetan' else yt
                if archive_digest(spec[0])!=a['archive_sha256']:raise ValueError('Archive changed after audit')
            if db.execute('PRAGMA foreign_key_check').fetchall():raise ValueError('Foreign key violation')
            db.commit()
        os.link(tmp,dest)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return {'animals':TARGET,'photos':sum(len(r['photos']) for r in manifest['records']),
            'adoption_inference_count':TARGET,'synthetic_care':True,'bifor_index_ready':False,
            'cross_dataset_identity_verified':False,'source_audits':manifest['source_audits']}

def validate_showcase(db):
    marker=db.execute('SELECT schema,model_sha256 FROM bifor_showcase_marker').fetchall()
    if len(marker)!=1 or tuple(marker[0])!=(SCHEMA,MODEL_SHA):raise ValueError('Invalid showcase marker')
    if db.execute('SELECT COUNT(*) FROM bifor_showcase_source').fetchone()[0]!=TARGET:raise ValueError('Incomplete source roster')

class SyntheticShowcaseAdoptionService:
    """Reuse current-row feature validation and ranking; simulation only."""
    def __init__(self,predictor):
        self.predictor=predictor

    def public_questionnaire(self):
        result=ShowcaseAdoptionService(self.predictor,{}).public_questionnaire()
        result.update(data_scope=SCOPE,limitations=LIMITS)
        for item in result['items']:
            if item['id']=='accept_injured':
                item['text']='是否能接受模擬需傷病照護的展示犬？'
                item['options'][1]['label']='是（僅限展示模擬）'
        return result

    def recommendations(self,db,answers):
        if not db.in_transaction:db.execute('BEGIN')
        validate_showcase(db)
        reviews={}
        for row in db.execute('SELECT '+','.join('a.'+f for f in FIELDS)+',s.breed_code,s.synthetic_rule FROM animals a JOIN bifor_showcase_source s ON s.animal_id=a.id WHERE a.is_active=1'):
            if row['breed']!=BREED or row['breed_code']!=BREED_CODE or row['synthetic_rule']!=SCHEMA or row['species']!='dog':
                continue
            if row['health_status'] not in ('healthy','injured'):continue
            reviews[row['id']]={'profile_sha256':fingerprint(row),'breed_code':BREED_CODE,'adoption_eligible':True}
        result=ShowcaseAdoptionService(self.predictor,reviews).recommendations(db,answers)
        result.update(data_scope=SCOPE,limitations=LIMITS)
        return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sibetan',required=True,type=Path);p.add_argument('--sibetan-root',default='Sibetan')
    p.add_argument('--yt',required=True,type=Path);p.add_argument('--yt-root',default='YT-BB-Dog')
    p.add_argument('--db',required=True,type=Path);p.add_argument('--reference',required=True,type=date.fromisoformat)
    p.add_argument('--seed',type=int,default=SEED)
    a=p.parse_args()
    print(json_text(create_showcase((a.sibetan,a.sibetan_root),(a.yt,a.yt_root),a.db,a.reference,a.seed)))

if __name__=='__main__':main()
