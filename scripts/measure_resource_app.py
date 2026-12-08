"""Actual isolated app load: compare in-process and supervised schedule preview.
All writes target a newly provisioned CI-only synthetic DB. No provider keys.
Report latency honestly, including time spent queued; never relax CAS or RBAC.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime
import json
import os
from pathlib import Path
import sqlite3
import statistics
import subprocess
import sys
import time
from zoneinfo import ZoneInfo
import httpx

API='http://127.0.0.1:8001'
DB=Path(os.environ['SHELTER_DB_PATH'])
MODE=sys.argv[1]
CONTAINER='resource-app-'+MODE
DAY=datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()
assert MODE in ('inprocess','supervised','overlap')
assert DB.name==f'adoption-only-demo-resource-{MODE}.sqlite3'

def call(method,path,headers=None,body=None,expected=200):
    start=time.monotonic()
    with httpx.Client(base_url=API,timeout=240,trust_env=False) as c:
        res=c.request(method,path,headers=headers,json=body)
    elapsed=round((time.monotonic()-start)*1000,2)
    assert res.status_code==expected,(path,res.status_code,res.text[:250])
    return res.json(),elapsed

def login(pw):
    result,_=call('POST','/api/auth/login',body={'password':pw})
    return {'Authorization':'Bearer '+result['token']}

def sample():
    raw=subprocess.check_output(['docker','exec',CONTAINER,'sh','-c',
        'cat /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory.peak /sys/fs/cgroup/memory.events'],text=True).splitlines()
    return {'current_bytes':int(raw[0]),'kernel_peak_bytes':int(raw[1]),
            'events':{k:int(v) for k,v in (s.split() for s in raw[2:])}}

def fixture():
    with closing(sqlite3.connect(DB,timeout=15)) as db,db:
        staff_rows=db.execute('SELECT id,skills FROM staff WHERE profile_id=1 ORDER BY id').fetchall()
        observers=[i for i,skills in staff_rows if 'health:observation' in json.loads(skills)]
        assert observers and len(staff_rows)>=2
        sid=observers[0]
        other=next(i for i,_ in staff_rows if i!=sid)
        # This is an isolated, freshly provisioned fixture, never a real account.
        db.execute('INSERT OR REPLACE INTO weekly_staff_accounts VALUES (2,?)',(sid,))
        db.execute('INSERT OR REPLACE INTO weekly_staff_accounts VALUES (3,?)',(other,))
        aid=db.execute('SELECT id FROM animals WHERE is_active=1 ORDER BY id LIMIT 1').fetchone()[0]
        assert db.execute('SELECT COUNT(*) FROM animals WHERE is_active=1').fetchone()[0]==80
        db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                    earliest,due,day,staff_id,start,state,locked)
                    VALUES ('resource-load-care',?,'健康狀態待確認','health:observation',
                    1,1,?,?,?,?,36,'pending',1)""",(aid,DAY,DAY,DAY,sid))
    return aid

def main():
    manager=login('01');staff=login('02');other=login('03');second=login('01')
    aid=fixture()
    summary='/api/stats/summary'
    page='/api/animals/page?page_size=12'
    care='/api/schedule/tasks/resource-load-care/report'
    call('POST','/api/schedule/initial-preview',staff,expected=403)
    call('POST',care,other,{'result':'healthy'},expected=403)
    base=sample()
    idle={}
    for path in (summary,page):
        idle[path]=[call('GET',path,staff)[1] for _ in range(5)]
    # A single genuine preview; all three queued requests have independent clients.
    with ThreadPoolExecutor(max_workers=4) as pool:
        preview=pool.submit(call,'POST','/api/schedule/initial-preview',manager)
        time.sleep(.3)
        if MODE in ('supervised','overlap'):
            deadline=time.monotonic()+30
            while time.monotonic()<deadline and not preview.done():
                processes=subprocess.check_output(['docker','top',CONTAINER,'-eo','pid,args'],text=True)
                if 'low_memory_worker.py schedule' in processes:break
                time.sleep(.1)
            else:raise AssertionError('Native schedule child not observed')
        assert not preview.done(),'Fixture did not exercise an active preview'
        read=pool.submit(call,'GET',summary,staff)
        catalog=pool.submit(call,'GET',page,staff)
        report=pool.submit(call,'POST',care,staff,{'result':'healthy','expected_day':DAY})
        data,summary_ms=read.result()
        rows,page_ms=catalog.result()
        if MODE=='overlap':assert not preview.done(),'Read lane did not complete during active solve'
        plan,solve_ms=preview.result()
        receipt,report_ms=report.result()
    assert data['in_care_count']==80
    assert rows['total']==80 and len(rows['items'])==12
    assert receipt['ok']
    with closing(sqlite3.connect(DB)) as db:
        assert db.execute("SELECT COUNT(*) FROM weekly_reports WHERE task_id='resource-load-care'").fetchone()[0]==1
        assert db.execute("SELECT state FROM weekly_tasks WHERE task_id='resource-load-care'").fetchone()[0]=='done'
    assert plan['initial_status']=='ready',plan
    pid=plan['plan']['plan_id']
    # Care write happened after preview in serial mode; it must invalidate auto apply.
    call('POST','/api/schedule/initial-apply/'+pid,manager,expected=409)
    call('POST','/api/schedule/apply/'+pid,manager,expected=409)
    # Ordinary manual preview/apply retains authority at the new revision.
    path='/api/schedule/preview?week='+DAY+'&rolling=true&strategy=global&priority_policy=coverage_first'
    new,manual_ms=call('POST',path,second)
    assert new['solver_status'] in ('OPTIMAL','FEASIBLE') and new['plan_id'],new['solver_status']
    quality=new['rescheduling']['quality']
    call('POST','/api/schedule/apply/'+new['plan_id'],second)
    with closing(sqlite3.connect(DB)) as db:
        assert db.execute("SELECT COUNT(*) FROM weekly_reports WHERE task_id='resource-load-care'").fetchone()[0]==1
        assert db.execute("SELECT state FROM weekly_tasks WHERE task_id='resource-load-care'").fetchone()[0]=='done'
    after=sample()
    assert after['events']['oom']==0 and after['events']['oom_kill']==0
    print(json.dumps({'mode':MODE,'scope':'actual isolated 80-animal app; one active preview; descriptive latency not p99; care writes serialized',
        'idle_ms':{k:statistics.median(v) for k,v in idle.items()},
        'active_preview_ms':solve_ms,'queued_summary_ms':summary_ms,'queued_catalog_ms':page_ms,
        'queued_care_report_ms':report_ms,'manual_preview_ms':manual_ms,'quality':quality,
        'base_memory':base,'post_memory':after,'rbac_cas_report_preserved':True},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
