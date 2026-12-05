"""Read-only audit of original 80 IDs and the current adoption/BIFOR data contracts.

Inventory only: BIFOR readiness requires real independently verified photos and
inference, not merely photo_url. No changes to the input database are performed.
Run from an authorized local repo checkout on a consistent demo snapshot.
"""
import argparse
import csv
import json
from pathlib import Path
import sqlite3
import sys


def audit(db, expected_ids, adoption=None):
    if (not isinstance(expected_ids, list) or len(expected_ids) != 80
            or any(type(i) is not int or i <= 0 for i in expected_ids)
            or len(set(expected_ids)) != 80):
        raise ValueError('Expected 80 distinct original positive integer IDs')
    db.row_factory = sqlite3.Row
    animals = {r['id']:r for r in db.execute('SELECT * FROM animals ORDER BY id')}
    expected = set(expected_ids)
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    profiles = {}
    if 'adoption_speed_profiles' in tables:
        profiles = {r['animal_id']:r for r in db.execute('SELECT * FROM adoption_speed_profiles')}
    marker = None
    if 'adoption_speed_import' in tables:
        markers = db.execute('SELECT manifest_sha256 FROM adoption_speed_import').fetchall()
        if len(markers) == 1: marker=markers[0][0]
    rows=[]
    for i in sorted(expected):
        a=animals.get(i)
        if a is None:
            rows.extend({'animal_id':i,'model':m,'status':'BLOCKED','reason':'missing original animal'} for m in ('adoption-speed','BIFOR'))
            continue
        status,reason='BLOCKED','no verified model bundle or matching import marker'
        if adoption is not None and marker == adoption.demo_digest:
            p=profiles.get(i)
            try:
                if p is None: raise ValueError('missing profile')
                from adoption_speed import validate_profile, project
                f=validate_profile(json.loads(p['features_json']))
                projection=json.loads(p['projection_json'])
                original=adoption.demo.get(p['source_id'])
                if not original or original['features']!=f or original['projection']!=projection:
                    raise ValueError('profile provenance mismatch')
                if projection!=project(f,projection['breed']) or any(a[k]!=v for k,v in projection.items()):
                    raise ValueError('profile state changed')
                score=adoption.predict([f])
                if len(score)!=1 or not 0<=score[0]<=4: raise ValueError('invalid prediction')
                status,reason='READY','verified bundle, matching profile and native inference; not eligibility approval'
            except (ValueError,KeyError,IndexError,TypeError):
                status,reason='BLOCKED','missing, invalid, changed or unverified profile'
        rows.append(dict(animal_id=i,model='adoption-speed',status=status,reason=reason))
        species=a['species']
        if species=='dog': status,reason='BLOCKED','need verified gallery/query provenance and official-weight inference'
        elif species=='cat': status,reason='N/A','dog-only model'
        else: status,reason='BLOCKED','species not established'
        rows.append(dict(animal_id=i,model='BIFOR',status=status,reason=reason))
    summary={'expected_count':80,'observed_count':len(animals),'missing_ids':sorted(expected-animals.keys()),
             'unexpected_ids':sorted(animals.keys()-expected),'foreign_key_violations':len(db.execute('PRAGMA foreign_key_check').fetchall()),
             'scope':'two models only; other runtime tools/models require separate applicability inventory',
             'status_counts':{s:sum(r['status']==s for r in rows) for s in ('READY','N/A','BLOCKED')},
             'all_model_acceptance':False}
    return rows,summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',required=True,type=Path);p.add_argument('--expected-ids',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--bundle',type=Path);p.add_argument('--manifest-sha');p.add_argument('--archive',type=Path);p.add_argument('--archive-sha')
    args=p.parse_args()
    if bool(args.bundle)!=bool(args.manifest_sha) or bool(args.archive)!=bool(args.archive_sha) or (args.archive and not args.bundle):p.error('Bundle/archive paths and trusted hashes must be paired')
    adoption=None
    if args.bundle:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
        from adoption_speed import AdoptionSpeedModel
        adoption=AdoptionSpeedModel(args.bundle,args.manifest_sha,args.archive,args.archive_sha)
    with sqlite3.connect(args.db.resolve(strict=True).as_uri()+'?mode=ro',uri=True) as db:
        db.execute('BEGIN'); rows,report=audit(db,json.loads(args.expected_ids.read_text()),adoption)
    args.out.mkdir(parents=True,exist_ok=False)
    with (args.out/'data_coverage.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['animal_id','model','status','reason']);w.writeheader();w.writerows(rows)
    (args.out/'coverage_summary.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2));return 2 # partial audit is never full acceptance

if __name__=='__main__':raise SystemExit(main())
