"""Required native parity smoke on a disposable runner, no app or business DB.
This checks actual CP-SAT in parent and actual worker child; cgroup admission
and deployment-equivalent pressure require separate measured acceptance.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import date
ROOT=Path(__file__).resolve().parents[1]/'backend'
sys.path.insert(0,str(ROOT))
from resource_solver_core import solve
from resource_solver_transport import encode_inputs,execute,decode_result

DAY='2026-12-08'
def task(tid,**changes):
    return dict(task_id=tid,quarters=1,state='pending',locked=0,staff_id=None,day=None,start=None,is_active=1,
                earliest=DAY,skill='care',due=DAY,priority=1,reason=None,animal_name=tid,label='care',**{}) | changes

def payload(tasks,**kwargs):
    return encode_inputs(tasks,{1:{}},{(1,DAY):{'attending':True,'skills':['care']}},[DAY],'coverage_first',None,{},
                         today=date.fromisoformat(DAY),windows=lambda _: [(36,37)],daily_limit=lambda _:1,**kwargs)

def child(p):
    with tempfile.TemporaryDirectory(prefix='solver-native-fixture-') as td:
        path=Path(td);(path/'request.json').write_text(json.dumps(p,allow_nan=False))
        env={k:os.environ[k] for k in ('PATH','SYSTEMROOT','LANG','LC_ALL','TMPDIR') if k in os.environ}
        env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',SHELTER_SOLVER_PHASE_SECONDS='1',SHELTER_SOLVER_TOTAL_SECONDS='5')
        proc=subprocess.run([sys.executable,str(ROOT/'low_memory_worker.py'),'schedule',td],env=env,cwd=ROOT,timeout=30,capture_output=True)
        assert proc.returncode==0,(proc.returncode,(path/'result.json').read_text() if (path/'result.json').exists() else 'no result')
        result=json.loads((path/'result.json').read_text());assert result['batches']==[1]
        return result['values'][0]

def verify():
    os.environ['SHELTER_SOLVER_PHASE_SECONDS']='1';os.environ['SHELTER_SOLVER_TOTAL_SECONDS']='5'
    # Unique legal placement, including global and local mode. Native timing
    # and optimality proof may differ, but feasible placements must agree.
    for p in (payload([task('a')]),payload([task('a'),task('b',priority=3)],local_stability=True,frozen_pending=('b',))):
        for raw in (execute(p,solve),child(p)):
            changes,status=decode_result(raw,{})
            assert status in ('FEASIBLE','OPTIMAL') and len(changes)==1,raw
            assert changes[0]['task_id']=='a' and changes[0]['after']==(1,DAY,36),raw
    p=payload([task('a')],leave_start_floor=(DAY,36))
    for raw in (execute(p,solve),child(p)):
        result,status=decode_result(raw,{},leave=True)
        assert result=={'a':(1,DAY,36)} and status in ('FEASIBLE','OPTIMAL'),raw
    p=payload([task('a',locked=1)])
    for raw in (execute(p,solve),child(p)):assert raw.get('http_error')==409,raw
    print('Native CP-SAT parent/child: global, frozen local, leave fallback, invalid fixed task; no business DB')

if __name__=='__main__':verify()
