"""Generate adoption analysis for an explicitly selected local SQLite copy.
Creates a new SQLite copy; original is opened read-only. No model download.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys

TABLE = 'offline_adoption_analysis'
SCHEMA = '''CREATE TABLE IF NOT EXISTS offline_adoption_analysis (
 animal_id INTEGER PRIMARY KEY REFERENCES animals(id),
 status TEXT NOT NULL CHECK(status IN ('analyzed','unavailable')),
 reason TEXT, score REAL CHECK(score BETWEEN 0 AND 4),
 raw_margin REAL, base_value REAL, model_output REAL,
 input_sha256 TEXT NOT NULL, identity_sha256 TEXT NOT NULL,
 feature_json TEXT, feature_sha256 TEXT, contributions_json TEXT,
 model_version TEXT NOT NULL, model_sha256 TEXT NOT NULL,
 analyzed_at TEXT NOT NULL, explanation_scale TEXT,
 CHECK((status='analyzed' AND score IS NOT NULL AND raw_margin IS NOT NULL AND base_value IS NOT NULL AND model_output IS NOT NULL AND feature_json IS NOT NULL AND feature_sha256 IS NOT NULL AND contributions_json IS NOT NULL AND explanation_scale='raw_margin') OR (status='unavailable' AND score IS NULL AND reason IS NOT NULL)))'''

def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)

def readonly(path):
    return sqlite3.connect(Path(path).resolve(strict=True).as_uri()+'?mode=ro', uri=True, timeout=15)

def check(db):
    if [tuple(row) for row in db.execute('PRAGMA integrity_check')] != [('ok',)]:
        raise ValueError('SQLite integrity check failed')
    if db.execute('PRAGMA foreign_key_check').fetchone():
        raise ValueError('SQLite foreign key check failed')

def backup(source, destination):
    source=Path(source).resolve(strict=True); destination=Path(destination).resolve()
    if source==destination or destination.exists():
        raise FileExistsError('Destination must be new and different from source')
    destination.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation; SQLite online backup includes committed WAL contents.
    with destination.open('xb'): pass
    try:
        with closing(readonly(source)) as src, closing(sqlite3.connect(destination)) as dst:
            src.backup(dst); check(dst)
    except BaseException:
        destination.unlink(missing_ok=True); raise
    return destination

def explain(predictor, profiles, features, categories):
    """Explain the same sparse inputs used by the original predictor."""
    import numpy as np
    import xgboost as xgb
    if not profiles:
        return []
    encoder = predictor.encoder
    groups = {'Age': [0]}
    for key in categories:
        # Rare categories can share one encoded column within the same feature.
        groups[key] = sorted({int(value) for value in encoder['columns'][key].values()})
    columns = [index for group in groups.values() for index in group]
    if sorted(columns) != list(range(encoder['width'])):
        raise ValueError('Encoder columns are not a disjoint complete partition')
    dm = xgb.DMatrix(predictor.encode_profiles(profiles))
    raw=np.asarray(predictor.model.predict(dm,output_margin=True))
    model_output=np.asarray(predictor.model.predict(dm))
    contrib=np.asarray(predictor.model.predict(dm,pred_contribs=True))
    score=np.clip(model_output,0,4)
    original=np.asarray(predictor.predict(profiles))
    if raw.shape!=(len(profiles),) or model_output.shape!=raw.shape or contrib.shape!=(len(profiles),encoder['width']+1) or original.shape!=raw.shape:
        raise ValueError('Unsupported model output shape')
    if not all(np.isfinite(a).all() for a in (raw,model_output,contrib,original)):
        raise ValueError('Nonfinite model values')
    if not np.allclose(score,original,rtol=0,atol=1e-6): raise ValueError('Prediction parity failed')
    if not np.allclose(contrib.sum(axis=1,dtype=np.float64),raw,rtol=1e-5,atol=1e-5): raise ValueError('SHAP additivity failed')
    results=[]
    for i,f in enumerate(profiles):
        terms=[{'feature':k,'value':f[k],'shap':float(contrib[i,groups[k]].sum(dtype=np.float64))} for k in features]
        base=float(contrib[i,-1]); margin=float(raw[i])
        if not math.isclose(base+sum(t['shap'] for t in terms),margin,rel_tol=1e-5,abs_tol=1e-5): raise ValueError('Grouped SHAP additivity failed')
        results.append((float(score[i]),margin,base,float(model_output[i]),dump(f),hashlib.sha256(dump(f).encode()).hexdigest(),dump(terms)))
    return results

def run(args):
    root=Path(args.repo).resolve(strict=True)
    sys.path.insert(0,str(root/'backend'))
    from adoption_speed import AdoptionSpeedPredictor, FEATURES, CAT
    from adoption_showcase import ARCHIVE, MODEL_SHA, FIELDS, profile, verified_review, load_reviews
    from adoption_priority_policy import CARE_RULES
    from offline_adoption import digest, values
    from bifor_showcase_seed import BREED, BREED_CODE, SCHEMA as SYNTHETIC_SCHEMA, validate_showcase
    predictor=AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA)
    dest=backup(args.source,args.output)
    try:
        with closing(sqlite3.connect(dest)) as db, db:
            db.execute('PRAGMA foreign_keys=ON'); db.execute('BEGIN IMMEDIATE')
            db.row_factory=sqlite3.Row
            tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            synthetic='bifor_showcase_source' in tables
            if synthetic: validate_showcase(db)
            elif not args.review or not args.review_sha:
                raise ValueError('Non-synthetic database needs existing verified review manifest; no guessed mapping')
            reviews={} if synthetic else load_reviews(args.review,args.review_sha)
            sources={r['animal_id']:r for r in db.execute('SELECT animal_id,breed_code,synthetic_rule FROM bifor_showcase_source')} if synthetic else {}
            rows=db.execute('SELECT '+','.join(FIELDS)+' FROM animals WHERE is_active=1 ORDER BY id').fetchall()
            identities = {row['id']: (digest(values(db, row)), digest(dict(row))) for row in rows}
            good=[]; bad=[]
            for row in rows:
                try:
                    if synthetic:
                        s=sources.get(row['id'])
                        if s is None or row['species']!='dog' or row['breed']!=BREED or s['breed_code']!=BREED_CODE or s['synthetic_rule']!=SYNTHETIC_SCHEMA: raise ValueError('No verified synthetic breed mapping')
                        review={'breed_code':BREED_CODE,'adoption_eligible':True}
                    else: review=verified_review(row,reviews)
                    if not review or review['adoption_eligible'] is not True: raise ValueError('No verified eligible profile')
                    facts=dict(row); facts['health']=row['health_status']
                    if any(facts[k] not in (yes,no) for k,yes,no,q in CARE_RULES): raise ValueError('Unknown care condition')
                    good.append((row['id'],profile(row,review,predictor.encoder)))
                except (ValueError,KeyError,TypeError) as exc: bad.append((row['id'],str(exc)))
            explained=[]
            for offset in range(0,len(good),128): explained.extend(explain(predictor,[p for _,p in good[offset:offset+128]],FEATURES,CAT))
            db.execute(SCHEMA)
            now=datetime.now(timezone.utc).isoformat(); version=str(predictor.manifest['model_version'])
            # Only derived table in the new copy; one record per active animal.
            db.execute('DELETE FROM '+TABLE)
            db.executemany('INSERT INTO '+TABLE+' (animal_id,status,score,raw_margin,base_value,model_output,feature_json,feature_sha256,contributions_json,model_version,model_sha256,analyzed_at,input_sha256,identity_sha256,explanation_scale) VALUES (?,\'analyzed\',?,?,?,?,?,?,?,?,?,?,?,?,\'raw_margin\')',[(aid,*record,version,MODEL_SHA,now,*identities[aid]) for (aid,_),record in zip(good,explained)])
            db.executemany('INSERT INTO '+TABLE+' (animal_id,status,reason,model_version,model_sha256,analyzed_at,input_sha256,identity_sha256) VALUES (?,\'unavailable\',?,?,?,?,?,?)',[(aid,reason,version,MODEL_SHA,now,*identities[aid]) for aid,reason in bad])
            if len(explained)!=len(good) or db.execute('SELECT COUNT(*) FROM '+TABLE).fetchone()[0]!=len(rows): raise ValueError('Coverage mismatch')
            db.row_factory=None; check(db)
        print(dump({'active':len(rows),'analyzed':len(good),'unavailable':len(bad),'model_sha256':MODEL_SHA,'output':str(dest)}))
    except BaseException:
        # This is only the newly created copy, not the input or any previous backup.
        dest.unlink(missing_ok=True); raise

def merge(source, target):
    """Import only derived rows into a local database with matching identities."""
    backend = Path(__file__).resolve().parents[1] / 'backend'
    sys.path.insert(0, str(backend))
    from adoption_showcase import FIELDS, MODEL_SHA
    from offline_adoption import digest, values

    source, target = Path(source).resolve(strict=True), Path(target).resolve(strict=True)
    if source == target or source.samefile(target):
        raise ValueError('Analysis and target must be separate files')
    with closing(readonly(source)) as src, closing(sqlite3.connect(target)) as db, db:
        src.row_factory = db.row_factory = sqlite3.Row
        src.execute('BEGIN')
        validate_analysis(src)
        rows = src.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall()
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('BEGIN IMMEDIATE')
        db.execute(SCHEMA)
        for row in rows:
            animal = db.execute(f"SELECT {','.join(FIELDS)} FROM animals WHERE id=? AND is_active=1",
                                (row['animal_id'],)).fetchone()
            if (animal is None or row['model_sha256'] != MODEL_SHA
                    or digest(dict(animal)) != row['identity_sha256']
                    or digest(values(db, animal)) != row['input_sha256']):
                raise ValueError(f"Analysis identity mismatch for animal {row['animal_id']}")
        columns = tuple(rows[0].keys()) if rows else ()
        expected = tuple(row[1] for row in db.execute(f'PRAGMA table_info({TABLE})'))
        if rows and columns != expected:
            raise ValueError('Analysis schema mismatch')
        if rows:
            placeholders = ','.join('?' for _ in columns)
            updates = ','.join(f'{key}=excluded.{key}' for key in columns if key != 'animal_id')
            db.executemany(f'INSERT INTO {TABLE} VALUES ({placeholders}) '
                           f'ON CONFLICT(animal_id) DO UPDATE SET {updates} '
                           f'WHERE excluded.analyzed_at > {TABLE}.analyzed_at', rows)
        db.row_factory = None
        check(db)
    print(dump({'verified_rows': len(rows)}))


def verify(database):
    with closing(readonly(database)) as db:
        validate_analysis(db)


def validate_analysis(db):
    check(db)
    counts = db.execute(f'SELECT status, COUNT(*) FROM {TABLE} GROUP BY status').fetchall()
    for score, margin, base, output, features, fingerprint, terms in db.execute(
        f"SELECT score,raw_margin,base_value,model_output,feature_json,feature_sha256,contributions_json "
        f"FROM {TABLE} WHERE status='analyzed'"
    ):
        features = json.loads(features)
        contributions = json.loads(terms)
        if (not all(math.isfinite(v) for v in (score, margin, base, output))
                or score != min(4, max(0, output))
                or hashlib.sha256(dump(features).encode()).hexdigest() != fingerprint
                or len(contributions) != len(features)
                or {term['feature']: term['value'] for term in contributions} != features
                or not math.isclose(base + sum(term['shap'] for term in contributions), margin,
                                    rel_tol=1e-5, abs_tol=1e-5)):
            raise ValueError('Invalid saved SHAP row')
    print(dump({'integrity_check': 'ok', 'foreign_key_check': 'ok', 'counts': [tuple(row) for row in counts]}))


def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
    b=sub.add_parser('backup'); b.add_argument('source'); b.add_argument('output')
    r=sub.add_parser('analyze'); r.add_argument('--repo',required=True); r.add_argument('--source',required=True); r.add_argument('--output',required=True); r.add_argument('--review'); r.add_argument('--review-sha')
    v=sub.add_parser('verify'); v.add_argument('database')
    m=sub.add_parser('merge'); m.add_argument('analysis'); m.add_argument('target')
    a=p.parse_args()
    if a.command=='backup': print(backup(a.source,a.output))
    elif a.command=='analyze': run(a)
    elif a.command=='merge': merge(a.analysis,a.target)
    else: verify(a.database)


if __name__=='__main__':
    main()
