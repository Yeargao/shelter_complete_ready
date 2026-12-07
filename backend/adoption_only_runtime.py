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

V7_AUSTIN_CSV = ROOT/'austin_intakes_2026-10-23_162.csv'
V7_AUSTIN_BLOB = '913a68df25a45a05ba0b4adf57626599267ed59e'


def v7_alias_names(source=V7_AUSTIN_CSV):
    import csv
    import io
    raw=Path(source).read_bytes()
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=V7_AUSTIN_BLOB:
        raise ValueError('Austin source CSV differs from the audited Git blob')
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
    if len(rows)!=162 or len({r['animal_id'] for r in rows})!=162 or any(not r['animal_id'] for r in rows):
        raise ValueError('Austin source identity coverage differs from the audited roster')
    # Prefer dog/puppy names; remaining names are also aliases, never real identities.
    rows.sort(key=lambda r: (r['type'].casefold() not in ('dog','puppy'), r['source_date'],r['id']))
    selected=[];seen=set()
    for r in rows:
        name=r['name_at_intake'].strip()
        if not name or len(name)>80 or name.casefold() in seen:continue
        selected.append((name,r['animal_id'],r['type']));seen.add(name.casefold())
    if len(selected)<80:raise ValueError('Insufficient distinct audited Austin names')
    return selected[:80]


def enrich_fresh_demo(path, *, v8=False):
    """Only the unpublished, verified fresh temporary seed copy from provision callers.

    Clinical rows removed here are synthetic seed facts only; never invoke on live
    or existing data. No task rows inserted. The existing task generator owns them.
    """
    path=Path(path)
    if (path.is_symlink() or not path.is_file() or path.resolve()==SEED.resolve()
            or path.resolve()==Path(os.getenv('SHELTER_DB_PATH','/nonexistent')).resolve()):
        raise ValueError('Refuse protected seed or live database')
    aliases=v7_alias_names()
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('BEGIN IMMEDIATE')
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables-BASE_TABLES-{'clip_photo_embeddings','clip_intake_checks'}:
            raise ValueError('Not a fresh source-only/indexed seed copy')
        if 'clip_intake_checks' in tables and db.execute('SELECT COUNT(*) FROM clip_intake_checks').fetchone()[0]:
            raise ValueError('Existing reviews must not be changed')
        marker=db.execute('SELECT schema FROM bifor_showcase_marker').fetchall()
        if len(marker)!=1 or marker[0][0]!='bifor-synthetic-showcase-v1':
            raise ValueError('Not the synthetic showcase')
        roster=db.execute("SELECT a.* FROM animals a JOIN bifor_showcase_source s ON s.animal_id=a.id WHERE s.synthetic_rule='bifor-synthetic-showcase-v1' ORDER BY a.id").fetchall()
        if (len(roster)!=80 or db.execute('SELECT COUNT(*) FROM animals').fetchone()[0]!=80
                or any(r['species']!='dog' or r['is_active']!=1 or r['exit_date'] is not None or r['name']!=f'展示犬{i:03d}' for i,r in enumerate(roster,1))):
            raise ValueError('Unexpected or modified seed roster')
        if db.execute('SELECT COUNT(*) FROM bifor_showcase_photos').fetchone()[0]!=240 or db.execute('SELECT 1 FROM bifor_showcase_photos WHERE staff_provenance_json IS NOT NULL').fetchone():
            raise ValueError('Existing non-source photo evidence')
        # Reject all unknown/non-synthetic medical records, including NULL source.
        for table in ('vaccination_records','deworming_events'):
            if db.execute(f"SELECT 1 FROM {table} WHERE source IS NULL OR source!='synthetic_demo'").fetchone():
                raise ValueError('Non-synthetic clinical record; refuse enrichment')
        db.execute("""CREATE TABLE v7_demo_aliases(
            animal_id INTEGER PRIMARY KEY REFERENCES animals(id), original_name TEXT NOT NULL,
            display_name TEXT NOT NULL, alias_source_id TEXT NOT NULL UNIQUE,
            alias_source_type TEXT NOT NULL, source_git_blob TEXT NOT NULL)""")
        db.executemany('INSERT INTO v7_demo_aliases VALUES (?,?,?,?,?,?)',
            [(r['id'],r['name'],name,sid,kind,V7_AUSTIN_BLOB) for r,(name,sid,kind) in zip(roster,aliases)])
        db.executemany('UPDATE animals SET name=? WHERE id=?',[(name,r['id']) for r,(name,_,_) in zip(roster,aliases)])
        if v8:
            # Populate only this verified, unpublished fresh copy. Use the
            # same validated exchange logic as the existing import command.
            from tools.animal_descriptions import read_descriptions, apply_descriptions
            descriptions_path = ROOT/'adoption_assets'/'shelter_v8_animal_descriptions.json'
            if file_hash(descriptions_path) != '7a3b5fcb83cf035495076a5dec45b681a0f444cd00d38f92cc98ae596f16a420':
                raise ValueError('V8 description asset SHA256 mismatch')
            descriptions = read_descriptions(descriptions_path)
            if len(descriptions) != 80 or set(descriptions) != {r['id'] for r in roster}:
                raise ValueError('V8 descriptions must cover the complete seed roster')
            if 'description' not in {r['name'] for r in db.execute('PRAGMA table_info(animals)')}:
                db.execute("ALTER TABLE animals ADD COLUMN description TEXT NOT NULL DEFAULT ''")
            apply_descriptions(db, descriptions)
            # One initial health workflow per dog. Follow-up is a synthetic
            # administrative state, recorded separately from clinical reports.
            healthy = [r['id'] for r in roster if r['health_status']=='healthy']
            db.execute("""CREATE TABLE demo_health_followups (
                animal_id INTEGER PRIMARY KEY REFERENCES v7_demo_aliases(animal_id))""")
            db.executemany('INSERT INTO demo_health_followups VALUES (?)',
                           [(aid,) for aid in healthy[48:]])
            db.executemany("UPDATE animals SET health_status='injured' WHERE id=?",
                           [(aid,) for aid in healthy[:24]])
            db.executemany("UPDATE animals SET health_status='needs_review' WHERE id=?",
                           [(aid,) for aid in healthy[24:48]])
            db.executemany("UPDATE animals SET sterilized='no' WHERE id=?",
                           [(r['id'],) for r in roster if r['sterilized']=='yes'][:27])
            groups = {'injured':healthy[:24], 'needs_review':healthy[24:48],
                      'follow_up':healthy[48:]}
        else:
            # Disjoint groups, deterministic IDs. Keep most animals eligible for adoption.
            remaining=list(roster);groups={}
            for field, predicate in (
                ('health_status',lambda r:r['health_status']=='healthy'),
                ('vaccinated',lambda r:r['vaccinated']=='yes' and bool(db.execute('SELECT 1 FROM vaccination_records WHERE animal_id=?',(r['id'],)).fetchone())),
                ('dewormed',lambda r:r['dewormed']=='yes' and bool(db.execute('SELECT 1 FROM deworming_events WHERE animal_id=? AND intake_date=?',(r['id'],r['intake_date'])).fetchone())),
                ('sterilized',lambda r:r['sterilized']=='yes')):
                chosen=[r['id'] for r in remaining if predicate(r)][:8]
                if len(chosen)!=8:raise ValueError(f'Insufficient eligible synthetic rows for {field}')
                groups[field]=chosen;remaining=[r for r in remaining if r['id'] not in chosen]
            for field, ids in groups.items():
                value='needs_review' if field=='health_status' else 'unknown' if field=='vaccinated' else 'no'
                db.executemany(f'UPDATE animals SET {field}=? WHERE id=?',[(value,aid) for aid in ids])
                if field in ('vaccinated','dewormed'):
                    table='vaccination_records' if field=='vaccinated' else 'deworming_events'
                    db.executemany(f"DELETE FROM {table} WHERE animal_id=? AND source='synthetic_demo'",[(aid,) for aid in ids])
        if db.execute('PRAGMA foreign_key_check').fetchall():raise ValueError('Fresh demo foreign key violation')
    return {'aliases':len(aliases),'changed_groups':{field:len(ids) for field,ids in groups.items()},'synthetic_only':True}


def provision(destination, seed=SEED, digest=DIGEST, *, enrich_demo=False, v8=False):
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
        if enrich_demo or v8:enrich_fresh_demo(tmp,v8=v8)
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
