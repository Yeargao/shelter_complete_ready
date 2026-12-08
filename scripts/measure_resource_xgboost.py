"""Same pinned shelter archive/seed, isolated full/CPU/lean XGBoost measurements.
Linux ru_maxrss is process peak RSS (KiB), not a container working set.
No source DB writes, model training, or external service calls.
"""
import argparse
from contextlib import closing
import itertools
import json
import resource
import sqlite3
import statistics
import sys
import time
from importlib.metadata import distributions
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))

def measure(mode, destination):
    installed={d.metadata['Name'].lower().replace('_','-'):d.version for d in distributions()}
    expected='xgboost' if mode=='full' else 'xgboost-cpu'
    forbidden='xgboost-cpu' if mode=='full' else 'xgboost'
    assert installed.get(expected)=='3.1.3' and forbidden not in installed
    if mode!='full':
        assert not any(n.startswith('nvidia-nccl') for n in installed)
    if mode=='lean':
        assert 'pandas' not in installed and 'scikit-learn' not in installed
    else:
        assert 'pandas' in installed and 'scikit-learn' in installed
    start=time.perf_counter()
    from adoption_speed import AdoptionSpeedPredictor, installed_xgboost_version
    from adoption_showcase import ARCHIVE, MODEL_SHA, FIELDS, profile
    from adoption_only_runtime import SEED
    from adoption_priority_policy import QUESTIONS
    from bifor_showcase_seed import SyntheticShowcaseAdoptionService
    assert installed_xgboost_version()=='3.1.3'
    pre_import=time.perf_counter()
    import xgboost
    import_ms=(time.perf_counter()-pre_import)*1000
    load=time.perf_counter()
    predictor=AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA)
    predictor.model.set_param({'nthread':1})
    load_ms=(time.perf_counter()-load)*1000
    with closing(sqlite3.connect(SEED.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        rows=db.execute('SELECT '+','.join('a.'+f for f in FIELDS)+',s.breed_code FROM animals a JOIN bifor_showcase_source s ON a.id=s.animal_id ORDER BY a.id').fetchall()
        assert len(rows)==80
        profiles=[profile(row,{'breed_code':row['breed_code']},predictor.encoder) for row in rows]
        elapsed=[]
        for _ in range(5):
            t=time.perf_counter()
            scores=predictor.predict(profiles)
            elapsed.append((time.perf_counter()-t)*1000)
        service=SyntheticShowcaseAdoptionService(predictor)
        rankings=[]
        for combo in itertools.product((1,2),repeat=len(QUESTIONS)):
            result=service.recommendations(db,dict(zip(QUESTIONS,combo)))
            rankings.append({'ids':[r['animal_id'] for r in result['recommendations']],
                'counts':[result['candidate_count'],result['excluded_count'],result['needs_review_count']]})
    assert len(scores)==80 and len(rankings)==16
    if mode=='lean':
        assert not any(n=='pandas' or n.startswith('pandas.') or n=='sklearn' or n.startswith('sklearn.') for n in sys.modules)
    output={'mode':mode,'archive_sha':MODEL_SHA,'model_version':predictor.manifest['model_version'],
            'ids':[r['id'] for r in rows], 'profiles':profiles,'scores':scores,'rankings':rankings,
            'numpy':installed['numpy'],'scipy':installed['scipy'],
            'import_ms':import_ms,'load_ms':load_ms,'prediction_ms_median':statistics.median(elapsed),
            'prediction_ms_samples':elapsed,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'elapsed_ms':(time.perf_counter()-start)*1000,
            'pandas_loaded':'pandas' in sys.modules,'sklearn_loaded':'sklearn' in sys.modules}
    destination.write_text(json.dumps(output,allow_nan=False))
    print(json.dumps({k:v for k,v in output.items() if k not in ('ids','profiles','scores','rankings')},allow_nan=False))

def compare(paths):
    a,b,c=[json.loads(p.read_text()) for p in paths]
    assert [d['mode'] for d in (a,b,c)]==['full','cpu','lean']
    for candidate in (b,c):
        for k in ('archive_sha','model_version','ids','profiles','rankings','numpy','scipy'):
            assert a[k]==candidate[k],k
        err=max(abs(x-y) for x,y in zip(a['scores'],candidate['scores']))
        assert len(a['scores'])==len(candidate['scores'])==80 and err<=1e-7,err
        print(json.dumps({'comparison':candidate['mode'],'profiles':80,'questionnaire_rankings':16,
            'max_abs_prediction_error':err,'identical_order':True}))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['full','cpu','lean','compare'])
    p.add_argument('paths',type=Path,nargs='+')
    args=p.parse_args()
    if args.mode=='compare':
        assert len(args.paths)==3
        compare(args.paths)
    else:
        assert len(args.paths)==1
        measure(args.mode,args.paths[0])
