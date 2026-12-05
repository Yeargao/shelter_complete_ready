"""Read-only original active-roster coverage and conservative Austin source join.

Composite match is only a provenance candidate, never an authoritative ID
mapping or permission to change current clinical data. No rows overwritten.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import sqlite3
from inspect_shelter_snapshot import digest

BASELINE='26bc039b2a6d7b1635091cbe5a8472046e45142d2766a29a8c7951029fe3ba20'
ALL_BASELINE='78c7894c269e3e0e8277f36ccd9facda60095b1c2e1a52bc327f623209cae48b'
def id_digest(ids):
    return hashlib.sha256(json.dumps(sorted(ids),separators=(',',':')).encode()).hexdigest()

def source_key(row):
    kind=(row.get('type') or '').lower()
    species='dog' if 'dog' in kind else 'cat' if 'cat' in kind else 'other'
    sexraw=(row.get('sex') or '').lower()
    sex='female' if 'female' in sexraw else 'male' if 'male' in sexraw else 'unknown'
    return (row.get('name_at_intake') or row.get('animal_id'),species,row.get('primary_breed') or '',sex,(row.get('source_date') or '')[:10])

def row_key(row):
    return tuple(row[k] for k in ('name','species','breed','sex','intake_date'))

def candidate_age(source):
    try:
        birth=date.fromisoformat(source['date_of_birth'][:10])
        intake=date.fromisoformat(source['source_date'][:10])
        value=(intake.year-birth.year)*12+intake.month-birth.month-(intake.day<birth.day)
        return value if 0<=value<=300 else None
    except (ValueError,TypeError,KeyError):return None

def reconcile(rows,source,expected_active=BASELINE,expected_all=ALL_BASELINE):
    rows=list(rows);source=list(source)
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate DB ID')
    if len({r['animal_id'] for r in source})!=len(source) or any(not r['animal_id'] for r in source):raise ValueError('Duplicate/missing source ID')
    active=[r for r in rows if r['is_active']==1]
    if len(active)!=80 or id_digest([r['id'] for r in active])!=expected_active or id_digest([r['id'] for r in rows])!=expected_all:
        raise ValueError('Tracked baseline ID mismatch')
    sources=defaultdict(list)
    for s in source:sources[source_key(s)].append(s)
    keys=Counter(row_key(r) for r in rows);status=Counter();active_status=Counter();coverage=[];age_candidates=0
    for r in rows:
        matches=sources[row_key(r)]
        state='UNIQUE_CANDIDATE' if len(matches)==1 and keys[row_key(r)]==1 else 'AMBIGUOUS' if matches else 'NO_MATCH'
        status[state]+=1
        if r['is_active']!=1:continue
        active_status[state]+=1
        if state=='UNIQUE_CANDIDATE' and candidate_age(matches[0]) is not None:age_candidates+=1
        adoption='BLOCKED' if r['species'] in ('dog','cat') else 'N/A'
        bifor='BLOCKED' if r['species']=='dog' else 'N/A' if r['species'] in ('cat','other') else 'BLOCKED'
        coverage.extend([{'animal_id':r['id'],'species':r['species'],'model':'adoption-speed','status':adoption,
                          'reason':'missing verified current model inputs/eligibility' if adoption=='BLOCKED' else 'outside dog/cat domain'},
                         {'animal_id':r['id'],'species':r['species'],'model':'BIFOR','status':bifor,
                          'reason':'no verified same-individual photos/index' if bifor=='BLOCKED' else 'dog-only model'}])
    return {'source_rows':len(source),'all_animals':len(rows),'active_animals':len(active),
            'all_join_counts':dict(status),'active_join_counts':dict(active_status),'active_valid_age_candidates':age_candidates,
            'active_species':dict(Counter(r['species'] for r in active)),
            'coverage_counts':{m:dict(Counter(r['status'] for r in coverage if r['model']==m)) for m in ('adoption-speed','BIFOR')},
            'identity_verified':False,'all_model_acceptance':False,'mutated':False},coverage

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    db=a.db.resolve(strict=True);before=digest(db)
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        c.row_factory=sqlite3.Row;c.execute('PRAGMA query_only=ON')
        rows=[dict(r) for r in c.execute('SELECT * FROM animals ORDER BY id')]
    with a.source.open(encoding='utf-8-sig',newline='') as f:source=list(csv.DictReader(f))
    report,coverage=reconcile(rows,source);report.update(db_sha256=before,source_sha256=digest(a.source))
    if digest(db)!=before:raise RuntimeError('Database changed')
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'import_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    with (a.out/'data_coverage.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['animal_id','species','model','status','reason']);w.writeheader();w.writerows(coverage)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
