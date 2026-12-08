"""Disposable 512 MiB/0.1 CPU solver measurement; not production sizing.
Identical deterministic synthetic payload in all modes. A pilot worker estimates
a reserve for this fixture alone; never writes environment/deployment settings.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date, timedelta

ROOT=Path('/app/backend')
sys.path.insert(0,str(ROOT))
import low_memory_runtime as rt
from resource_solver_transport import encode_inputs,execute,decode_result

CG=Path('/sys/fs/cgroup')
def read_int(name):
    return int((CG/name).read_text().strip())
def rss():
    return int(next(l.split()[1] for l in Path('/proc/self/status').read_text().splitlines() if l.startswith('VmRSS:')))*1024
def events():
    return {k:int(v) for k,v in (l.split() for l in (CG/'memory.events').read_text().splitlines())}
def fixture(task_count=84,worker_count=4):
    today=date(2026,12,8)
    days=[(today+timedelta(days=i)).isoformat() for i in range(7)]
    tasks=[dict(task_id=str(i),animal_id=i//3+1,quarters=1+i%3,state='pending',locked=0,staff_id=None,day=None,start=None,is_active=1,earliest=days[i%7],skill='care',due=days[min(i%7+1,6)],priority=i%4,reason=None,animal_name='fixture',label='care') for i in range(task_count)]
    workers=dict.fromkeys(range(1,worker_count+1))
    shifts={(sid,day):{'attending':True,'skills':['care']} for sid in workers for day in days}
    return encode_inputs(tasks,workers,shifts,days,'coverage_first',None,{},today=today,windows=lambda _: [(32,46),(52,68)],daily_limit=lambda _:30)
def verify(p,raw):
    changes,status=decode_result(raw,{})
    assert status in ('FEASIBLE','OPTIMAL'),status
    tasks={x['task_id']:x for x in p['tasks']}
    used={}
    placed=0
    seen=set()
    assigned_quarters=late=0
    assigned_by_priority=[0]*5
    for x in changes:
        assert x['task_id'] not in seen
        seen.add(x['task_id'])
        task=tasks[x['task_id']]
        assert tuple(x['before'])==(None,None,None)
        sid,day,start=x['after']
        if sid is None:continue
        assert sid in p['workers'] and day in p['days'] and day>=task['earliest']
        slots=set(range(start,start+task['quarters']))
        assert slots<=set(range(32,46)) or slots<=set(range(52,68))
        bucket=used.setdefault((sid,day),set())
        assert not bucket&slots
        bucket.update(slots)
        assert len(bucket)<=30
        placed+=1
        assigned_quarters+=task['quarters']
        assigned_by_priority[task['priority']]+=1
        late+=int(bool(task['due'] and day>task['due']))
    assert placed>0
    return status,placed,{'assigned_quarters':assigned_quarters,
                          'assigned_by_priority':assigned_by_priority,'late_assigned':late}
def pilot(p):
    with tempfile.TemporaryDirectory(prefix='resource-calibration-') as td:
        path=Path(td)
        (path/'request.json').write_text(json.dumps(p,allow_nan=False))
        env={k:os.environ[k] for k in ('PATH','SYSTEMROOT','LANG','LC_ALL','TMPDIR') if k in os.environ}
        env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',SHELTER_SOLVER_THREADS=os.getenv('SHELTER_SOLVER_THREADS','4'))
        start=time.monotonic()
        proc=subprocess.Popen([sys.executable,str(ROOT/'low_memory_worker.py'),'schedule',td],env=env,cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            while proc.poll() is None:
                if rt.memory_sample().used>=rt.memory_sample().limit-rt.STOP_MARGIN:raise RuntimeError('Pilot exceeds existing memory stop margin')
                if time.monotonic()-start>rt.WORKER_SECONDS:raise TimeoutError('Pilot exceeds existing worker timeout')
                time.sleep(.05)
            assert proc.returncode==0,proc.returncode
            return json.loads((path/'result.json').read_text())['values'][0]
        finally:
            if proc.poll() is None:proc.kill()
            proc.wait()
def main():
    mode=sys.argv[1]
    assert mode in ('pilot','inprocess','supervised')
    assert read_int('memory.max')==512*rt.MIB and read_int('memory.swap.max')==0
    quota,period=(CG/'cpu.max').read_text().split()
    assert int(quota)*10==int(period)
    assert os.environ.get('LLM_ENABLED')=='0'
    task_count=int(os.getenv('RESOURCE_FIXTURE_TASKS','84'))
    worker_count=int(os.getenv('RESOURCE_FIXTURE_WORKERS','4'))
    trials=int(os.getenv('RESOURCE_FIXTURE_TRIALS','3'))
    assert task_count in (42,84,168) and worker_count in (2,4,8) and 1<=trials<=3
    p=fixture(task_count,worker_count)
    digest=hashlib.sha256(json.dumps(p,sort_keys=True).encode()).hexdigest()
    result=[]
    for trial in range(1 if mode=='pilot' else trials):
        baseline=rt.memory_sample().used
        start_rss=rss()
        peak=[baseline]
        peak_rss=[start_rss]
        stop=threading.Event()
        def sample():
            while not stop.is_set():
                peak[0]=max(peak[0],rt.memory_sample().used)
                peak_rss[0]=max(peak_rss[0],rss())
                stop.wait(.05)
        thread=threading.Thread(target=sample,daemon=True)
        thread.start()
        start=time.monotonic()
        try:
            if mode=='pilot':raw=pilot(p)
            elif mode=='inprocess':
                from resource_solver_core import solve
                raw=execute(p,solve)
            else:raw=rt.run_worker('schedule',p)[0]
            status,placed,quality=verify(p,raw)
        finally:
            stop.set()
            thread.join()
        elapsed=time.monotonic()-start
        time.sleep(1)
        m=rt.memory_sample()
        event=events()
        assert event.get('oom',0)==0 and event.get('oom_kill',0)==0
        result.append(dict(trial=trial+1,status=status,placed=placed,quality=quality,seconds=round(elapsed,3),baseline_mib=round(baseline/rt.MIB,2),peak_working_mib=round(peak[0]/rt.MIB,2),post_working_mib=round(m.used/rt.MIB,2),parent_start_rss_mib=round(start_rss/rt.MIB,2),parent_peak_rss_mib=round(peak_rss[0]/rt.MIB,2),parent_post_rss_mib=round(rss()/rt.MIB,2),kernel_peak_mib=round(read_int('memory.peak')/rt.MIB,2),memory_events=event))
        print(json.dumps(dict(mode=mode,tasks=task_count,workers=worker_count,threads=int(os.getenv('SHELTER_SOLVER_THREADS','4')),payload_sha256=digest,**result[-1])),flush=True)
    if mode=='pilot':
        # Existing stop margin as a calibration guard; not a production default.
        reserve=math.ceil((peak[0]-baseline+rt.STOP_MARGIN)/rt.MIB)
        assert reserve>0 and baseline+reserve*rt.MIB+rt.RESERVE<=512*rt.MIB
        print('FIXTURE_RESERVE_MIB='+str(reserve),flush=True)
if __name__=='__main__':main()
