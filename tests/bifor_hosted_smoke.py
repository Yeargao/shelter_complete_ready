"""Actual protected hosted activation in hard-capped container; no live writes."""
import base64
from datetime import datetime
import itertools
import json
import os
from pathlib import Path
import sqlite3
import time
from uuid import uuid4
from zoneinfo import ZoneInfo
import httpx

with httpx.Client(base_url='http://127.0.0.1:8001',timeout=200) as client:
    health=client.get('/healthz');health.raise_for_status()
    assert client.post('/api/auth/login',json={'password':'01'}).status_code==401
    login=client.post('/api/auth/login',json={'password':os.environ['HOSTED_TEST_PASSWORD']});login.raise_for_status()
    headers={'Authorization':'Bearer '+login.json()['token']}
    status=client.get('/api/animals/bifor/status',headers=headers);status.raise_for_status();assert status.json()['enabled']
    q=client.get('/api/adoption/questionnaire',headers=headers);q.raise_for_status();assert q.json()['data_scope']=='bifor_synthetic_showcase'
    start=time.monotonic()
    r=client.post('/api/adoption/recommendations',headers=headers,json={'questionnaire_version':q.json()['questionnaire_version'],'answers':dict.fromkeys((i['id'] for i in q.json()['items']),2)})
    r.raise_for_status();assert len(r.json()['recommendations'])==80
    print('Hosted XGBoost 80 recommendations, seconds',round(time.monotonic()-start,3),flush=True)
    with sqlite3.connect(Path(os.environ['HOSTED_SEED']).resolve().as_uri()+'?mode=ro',uri=True) as db:
        ident=db.execute('SELECT animal_id FROM bifor_showcase_photos ORDER BY id LIMIT 1').fetchone()[0]
        crops=[base64.b64encode(x[0]).decode() for x in db.execute('SELECT content FROM bifor_showcase_photos WHERE animal_id=? ORDER BY id LIMIT 3',(ident,))]
    start=time.monotonic()
    r=client.post('/api/animals/bifor/check-preview',headers=headers,json={'request_key':uuid4().hex,'animal':{'name':'Hosted CI check','species':'dog','breed':'米克斯（合成）','age_months':24,'sex':'male','health_status':'healthy','vaccinated':'no','dewormed':'no','sterilized':'no','intake_date':datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat(),'photo_url':None},'photos':crops,'verified_single_dog':True,'source_and_permission':'CC BY 4.0 research CI'})
    r.raise_for_status();assert len(r.json()['candidates'])==5 and r.json()['candidates'][0]['animal_id']==ident
    print('Hosted BIFOR three crops, seconds',round(time.monotonic()-start,3),flush=True)
    assert client.get('/api/adoption/questionnaire').status_code==401
print('Protected hosted activation OK',flush=True)
