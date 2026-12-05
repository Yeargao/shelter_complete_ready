"""Hard-limit actual HTTP probe at Render Free's CPU quota; optional pressure rejection."""
import argparse
import base64
from contextlib import closing
from datetime import datetime
import os
from pathlib import Path
import sqlite3
import time
from uuid import uuid4
from zoneinfo import ZoneInfo
import httpx

def snapshot(db):
    return tuple(tuple(db.execute('SELECT * FROM '+table+' ORDER BY rowid')) for table in
        ('animals','animal_stay_history','bifor_showcase_source','bifor_showcase_photos','bifor_showcase_vectors','vaccination_records','deworming_events'))

def main():
    p=argparse.ArgumentParser();p.add_argument('--pressure',action='store_true');args=p.parse_args()
    dbpath=Path(os.environ['SHELTER_DB_PATH']).resolve()
    assert dbpath.name=='bifor-demo-showcase-e2e.sqlite3'
    with closing(sqlite3.connect(dbpath)) as db:
        before=snapshot(db)
        ident=db.execute('SELECT animal_id FROM bifor_showcase_photos ORDER BY id LIMIT 1').fetchone()[0]
        crops=[base64.b64encode(r[0]).decode() for r in db.execute('SELECT content FROM bifor_showcase_photos WHERE animal_id=? ORDER BY id LIMIT 3',(ident,))]
    assert len(crops)==3
    body={'request_key':uuid4().hex,'animal':{'name':'CPU quota check','species':'dog','breed':'米克斯（合成）','age_months':24,'sex':'male','health_status':'healthy','vaccinated':'no','dewormed':'no','sterilized':'no','intake_date':datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat(),'photo_url':None},'photos':crops,'verified_single_dog':True,'source_and_permission':'Official CC BY 4.0; isolated CI'}
    answers={'questionnaire_version':'adoption-priority-v1','answers':dict.fromkeys(('accept_unvaccinated','accept_unsterilized','accept_injured','accept_not_dewormed'),2)}
    with httpx.Client(base_url='http://127.0.0.1:8001',timeout=210) as client:
        login=client.post('/api/auth/login',json={'password':'01'});login.raise_for_status()
        headers={'Authorization':'Bearer '+login.json()['token']}
        paths=[('/api/animals/bifor/check-preview',body),('/api/adoption/recommendations',answers),('/api/animals/bifor/check-preview',{**body,'request_key':uuid4().hex})]
        for path,payload in paths:
            start=time.monotonic();r=client.post(path,json=payload,headers=headers);elapsed=time.monotonic()-start
            if args.pressure:
                assert r.status_code==503 and r.headers.get('retry-after')=='5',(r.status_code,r.text[:300])
            else:
                assert r.status_code==200,(r.status_code,r.text[:300])
                result=r.json()
                if 'bifor' in path:assert len(result['candidates'])==5 and result['candidates'][0]['animal_id']==ident
                else:
                    assert len(result['recommendations'])==80
                    assert result['recommendations']==sorted(result['recommendations'],key=lambda row:(-row['predicted_adoption_speed'],row['animal_id']))
            print(f'Pressure={args.pressure} {path} status={r.status_code} elapsed_seconds={elapsed:.3f}',flush=True)
    with closing(sqlite3.connect(dbpath)) as db:assert snapshot(db)==before
if __name__=='__main__':main()
