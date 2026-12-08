"""Real paired foreground latency and repeated model/solver workload.

Only disposable 80-animal fixture DBs, no provider calls, no production credentials.
Fixed offered load: 50 waves per round, two independently authenticated reads per wave.
Measure client queuing separately from HTTP latency, and do not hide 503s.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import base64
import hashlib
from io import BytesIO
import json
import math
import sqlite3
import statistics
import subprocess
import sys
import time
import httpx
from PIL import Image, ImageDraw
from measure_resource_app import API, DB, DAY, MODE, CONTAINER, call, login, fixture, sample

ROUTES={'summary':'/api/stats/summary','catalog':'/api/animals/page?page_size=12'}
QUESTIONS=('accept_not_dewormed','accept_unvaccinated','accept_unsterilized','accept_injured')
QUERIES=('我想找一隻棕色的狗，耳朵垂下來','我想找一隻黑白長毛的狗')
MIB=1024*1024

def percentile(values,p):
    assert values
    ordered=sorted(values)
    return round(ordered[max(0,math.ceil(len(ordered)*p)-1)],2)

def summarize(records):
    by={}
    for key in ROUTES:
        subset=[x for x in records if x['route']==key]
        ok=[x for x in subset if x['status']==200]
        def tails(rows,field):
            return {f'p{int(p*100)}':percentile([r[field] for r in rows],p) for p in (.5,.95,.99)} if rows else None
        by[key]={'n':len(subset),'status':dict(Counter(str(x['status']) for x in subset)),
                 'all_e2e_ms':tails(subset,'e2e_ms'),'success_e2e_ms':tails(ok,'e2e_ms'),
                 'success_http_ms':tails(ok,'http_ms'),
                 'completed_while_preview_pending':sum(x['during_preview'] for x in ok)}
    return by

def read(key,headers,submitted,preview):
    start=time.monotonic()
    try:
        with httpx.Client(base_url=API,timeout=240,trust_env=False) as c:
            res=c.get(ROUTES[key],headers=headers)
        if res.status_code==200:
            body=res.json()
            if key=='summary':assert body['in_care_count']==80
            else:assert body['total']==80 and len(body['items'])==12
        elif res.status_code==503:
            assert res.headers.get('Retry-After')=='5'
        else:raise AssertionError((key,res.status_code))
        status=res.status_code
    except httpx.HTTPError:
        status='transport_error'
    end=time.monotonic()
    return dict(route=key,status=status,http_ms=(end-start)*1000,
                e2e_ms=(end-submitted)*1000,during_preview=not preview.done())

def image_url(seed):
    im=Image.new('RGB',(224,224),(70,120,190))
    draw=ImageDraw.Draw(im)
    for i in range(8):
        x=(seed*19+i*31)%200;y=(seed*7+i*43)%200
        draw.rectangle((x,y,x+19,y+19),fill=(seed*17%255,i*31,20))
    out=BytesIO();im.save(out,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(out.getvalue()).decode()

def observe_child(preview):
    deadline=time.monotonic()+30
    while time.monotonic()<deadline and not preview.done():
        processes=subprocess.check_output(['docker','top',CONTAINER,'-eo','pid,args'],text=True)
        if 'low_memory_worker.py schedule' in processes:return
        time.sleep(.1)
    raise AssertionError('Actual schedule worker not observed')

def business_digest():
    # Include complete business rows and source photo hashes; derived preview/cache rows
    # intentionally excluded. Source image bytes verified directly, one at a time.
    digest=hashlib.sha256()
    with closing(sqlite3.connect(DB)) as db:
        for table in ('animals','weekly_tasks','weekly_reports','bifor_showcase_source'):
            for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid'):
                digest.update(repr(row).encode())
        for identity,expected,raw in db.execute('SELECT id,sha256,content FROM bifor_showcase_photos ORDER BY id'):
            actual=hashlib.sha256(raw).hexdigest()
            assert actual==expected
            digest.update(repr((identity,actual)).encode())
    return digest.hexdigest()

def main():
    assert MODE in ('supervised','overlap')
    manager=login('01');staff=login('02');second=login('03')
    aid=fixture()
    original=business_digest()
    with closing(sqlite3.connect(DB)) as db:
        original_age=db.execute('SELECT age_months FROM animals WHERE id=?',(aid,)).fetchone()[0]
    call('GET','/api/animals/page?task=care',staff,expected=403)
    call('POST','/api/schedule/initial-preview',staff,expected=403)
    records=[];rounds=[]
    for index in range(2):
        # Force a new live profile in this isolated fixture, preserving source data.
        with closing(sqlite3.connect(DB)) as db,db:
            db.execute('UPDATE animals SET age_months=? WHERE id=?',(299-index,aid))
        try:
            before=sample()
            preview_path='/api/schedule/preview?week='+DAY+'&rolling=true&strategy=global&priority_policy=coverage_first'
            with ThreadPoolExecutor(max_workers=12) as pool:
                preview=pool.submit(call,'POST',preview_path,manager)
                observe_child(preview)
                start=time.monotonic()
                reads=[]
                for wave in range(50):
                    delay=start+wave-time.monotonic()
                    if delay>0:time.sleep(delay)
                    for key,headers in (('summary',staff),('catalog',second)):
                        reads.append(pool.submit(read,key,headers,time.monotonic(),preview))
                records.extend(f.result() for f in reads)
                plan,solver_ms=preview.result()
            assert plan['solver_status'] in ('OPTIMAL','FEASIBLE') and plan['plan_id']
            quality=plan['rescheduling']['quality']
            after_solve=sample()
            scores,adoption_ms=call('POST','/api/adoption/recommendations',manager,
                {'questionnaire_version':'adoption-priority-v1','answers':dict.fromkeys(QUESTIONS,2)})
            assert len(scores['recommendations'])==80
            assert scores['recommendations']==sorted(scores['recommendations'],key=lambda v:(-v['predicted_adoption_speed'],v['animal_id']))
            image,clip_ms=call('POST','/api/animals/clip/check-preview',manager,{'photo_url':image_url(70+index)})
            assert image['mode']=='clip_embedding' and image['confirmation_required']
            text,text_ms=call('POST','/api/adoption/browse',manager,{'query':QUERIES[index]})
            assert text['search_mode']=='clip_text' and text['translation_model_version'] and text['changed'] is False
            after_models=sample()
            assert all(after_models['events'][k]==0 for k in ('oom','oom_kill'))
            rounds.append({'round':index+1,'solver_ms':solver_ms,'quality':quality,'adoption_ms':adoption_ms,
                'clip_ms':clip_ms,'translation_and_text_ms':text_ms,'before':before,'after_solve':after_solve,'after_models':after_models})
        finally:
            with closing(sqlite3.connect(DB)) as db,db:
                db.execute('UPDATE animals SET age_months=? WHERE id=?',(original_age,aid))
        assert business_digest()==original,'Business or source photo rows changed'
    result={'mode':MODE,'rounds':rounds,'reads':summarize(records),'raw_read_observations':records,
            'business_unchanged':True,'scope':'fixed 2x50 waves, 100 requests per route, two independent roles; no production; model calls alternate with preview'}
    assert all(x['n']==100 for x in result['reads'].values())
    assert all('transport_error' not in x['status'] for x in result['reads'].values())
    path=sys.argv[2]
    with open(path,'w') as f:json.dump(result,f,allow_nan=False)
    print(json.dumps({k:v for k,v in result.items() if k!='raw_read_observations'},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
