"""Real model / original-source showcase HTTP and browser acceptance.
Only disposable CI copy. No inference accuracy or clinical claim.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime
import hashlib
from io import BytesIO
import itertools
import json
import os
from pathlib import Path
import sqlite3
import unittest
from uuid import uuid4
from zoneinfo import ZoneInfo

import httpx
from PIL import Image
from playwright.sync_api import sync_playwright, expect
import bifor_browser as bb
import adoption_speed_browser as ab

ORIGIN=bb.ORIGIN
WIDTHS=bb.WIDTHS
QUESTIONS=ab.QUESTIONS
YES=dict.fromkeys(QUESTIONS,2)

class NativeShowcaseBrowser(unittest.TestCase):
    def setUp(self):
        self.db=Path(os.environ['SHELTER_DB_PATH']).resolve()
        self.assertEqual(self.db.name,'bifor-demo-showcase-e2e.sqlite3')
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0],80)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM bifor_showcase_vectors').fetchone()[0],240)
            self.dog,self.photo=db.execute('SELECT animal_id,content FROM bifor_showcase_photos ORDER BY id LIMIT 1').fetchone()
        self.pw=sync_playwright().start();self.addCleanup(self.pw.stop)
        self.browser=self.pw.chromium.launch();self.addCleanup(self.browser.close)
        self.http=httpx.Client(base_url=ORIGIN,timeout=120);self.addCleanup(self.http.close)
        login=self.http.post('/api/auth/login',json={'password':'01'})
        self.assertEqual(login.status_code,200,login.text)
        self.headers={'Authorization':'Bearer '+login.json()['token']}

    def api(self,method,path,body=None,headers=None,status=200):
        r=self.http.request(method,path,json=body,headers=self.headers if headers is None else headers)
        self.assertEqual(r.status_code,status,r.text[:2000])
        return r.json()

    def snapshot(self):
        with closing(sqlite3.connect(self.db)) as db:
            return tuple(tuple(db.execute('SELECT * FROM '+table+' ORDER BY rowid')) for table in
                ('animals','animal_stay_history','bifor_showcase_source','bifor_showcase_photos','bifor_showcase_vectors','vaccination_records','deworming_events'))

    login=bb.BiforBrowser.login
    fit=bb.BiforBrowser.fit
    review=bb.BiforBrowser.review
    submit=ab.AdoptionSpeedBrowser.submit

    def recommendations(self,answers=YES):
        return self.api('POST','/api/adoption/recommendations',{'questionnaire_version':'adoption-priority-v1','answers':answers})

    def check_body(self,photo,name='Native E2E test'):
        return {'request_key':uuid4().hex,'animal':{'name':name,'species':'dog','breed':'米克斯（合成）',
            'age_months':24,'sex':'male','health_status':'healthy','vaccinated':'no','dewormed':'no','sterilized':'no',
            'intake_date':datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat(),'photo_url':None},
            'photos':[base64.b64encode(photo).decode()],'verified_single_dog':True,
            'source_and_permission':'Official CC BY 4.0 source; disposable research E2E copy'}

    def check(self,body):
        return self.api('POST','/api/animals/bifor/check-preview',body)

    def confirmation(self,body,result,decision='existing',existing_id=None):
        return {**body,'check_id':result['check_id'],'decision':decision,'existing_id':existing_id,
                'reason':'Known source identity; test-only explicit confirmation'}

    def test_native_http_browser_concurrency_and_care(self):
        before=self.snapshot()
        # Actual app, actual model, two feature UIs at every required width.
        passed_widths=[]
        for width in WIDTHS:
            with self.subTest(width=width):
                page=self.login(width)
                section,result=self.review(page,'Native source test')
                self.assertEqual(len(result['candidates']),5)
                for c in result['candidates']:
                    self.assertTrue(c['photo_preview'].startswith('data:image/jpeg;base64,'))
                    locator=section.get_by_alt_text('候選比對照片 '+str(c['image_id']),exact=True)
                    expect(locator).to_have_count(1)
                    expect(locator).to_be_visible()
                    expect(locator).to_have_attribute('src',c['photo_preview'])
                section.get_by_role('button',name='不確定／返回表單（不儲存）').click()
                expect(page.get_by_label('名稱（必填）')).to_have_value('Native source test')
                page.goto(ORIGIN+'/adoption')
                expect(page.get_by_role('heading',name='領養媒合問卷')).to_be_visible(timeout=60000)
                self.fit(page)
                strict=self.submit(page,1)
                page.get_by_role('button',name='重新填寫').click()
                permissive=self.submit(page,2)
                self.assertEqual(len(permissive),80)
                self.assertTrue({r['animal_id'] for r in strict}<={r['animal_id'] for r in permissive})
                page.context.close()
                passed_widths.append(width)
                print('Native browser width passed:',width,flush=True)
        self.assertEqual(self.snapshot(),before)
        # Real model exact indexed photograph; verify persisted candidate metadata.
        body=self.check_body(self.photo)
        result=self.check(body)
        self.assertIn(self.dog,[c['animal_id'] for c in result['candidates']])
        with closing(sqlite3.connect(self.db)) as db:
            for c in result['candidates']:
                row=db.execute('SELECT animal_id,sha256,content FROM bifor_showcase_photos WHERE id=?',(c['image_id'],)).fetchone()
                self.assertEqual((c['animal_id'],c['photo_sha256']),(row[0],row[1]))
                self.assertEqual(hashlib.sha256(row[2]).hexdigest(),row[1])
        # Exact same crop cannot create another identity. Existing confirmation is idempotent.
        invalid=self.confirmation(body,result,'new')
        self.api('POST','/api/animals/bifor/confirm',invalid,status=409)
        self.assertEqual(self.snapshot(),before)
        valid=self.confirmation(body,result,existing_id=self.dog)
        for _ in range(2):
            self.assertEqual(self.api('POST','/api/animals/bifor/confirm',valid)['animal_id'],self.dog)
        self.assertEqual(self.snapshot(),before)
        # Distinct encoded crop of same known source dog: two competing checks; only one writes.
        with Image.open(BytesIO(self.photo)) as image:
            buf=BytesIO();image.convert('RGB').save(buf,'PNG')
        extra=buf.getvalue()
        self.assertNotEqual(hashlib.sha256(extra).hexdigest(),hashlib.sha256(self.photo).hexdigest())
        a=self.check_body(extra);b=self.check_body(extra)
        ra=self.check(a);rb=self.check(b)
        self.assertIn(self.dog,[c['animal_id'] for c in ra['candidates']])
        self.assertIn(self.dog,[c['animal_id'] for c in rb['candidates']])
        ca=self.confirmation(a,ra,existing_id=self.dog);cb=self.confirmation(b,rb,existing_id=self.dog)
        def worker(payload):
            with httpx.Client(base_url=ORIGIN,timeout=120) as client:
                return client.post('/api/animals/bifor/confirm',json=payload,headers=self.headers)
        with ThreadPoolExecutor(max_workers=2) as pool:
            replies=list(pool.map(worker,(ca,cb)))
        self.assertEqual(sorted(r.status_code for r in replies),[200,409],[r.text[:500] for r in replies])
        winner=ca if replies[0].status_code==200 else cb
        self.assertEqual(self.api('POST','/api/animals/bifor/confirm',winner)['animal_id'],self.dog)
        after=self.snapshot()
        self.assertEqual(after[:3],before[:3]);self.assertEqual(after[5:],before[5:])
        self.assertEqual(len(after[3]),241);self.assertEqual(len(after[4]),241)
        self.assertEqual(len(self.check(self.check_body(extra))['candidates']),5)
        # Every questionnaire combination uses current facts, stable descending order.
        for options in itertools.product((1,2),repeat=len(QUESTIONS)):
            answers=dict(zip(QUESTIONS,options));r=self.recommendations(answers);rows=r['recommendations']
            self.assertEqual(r['candidate_count'],80)
            self.assertEqual(len(rows)+r['excluded_count']+r['needs_review_count'],80)
            self.assertEqual(rows,sorted(rows,key=lambda row:(-row['predicted_adoption_speed'],row['animal_id'])))
            self.assertTrue(all(0<=row['predicted_adoption_speed']<=4 for row in rows))
        # Operational API: shared resource and care task records, actual care update.
        summary=self.api('GET','/api/stats/summary')
        self.assertEqual((summary['in_care_count'],summary['dog_count']),(80,80))
        overview=self.api('GET','/api/schedule/overview')
        with closing(sqlite3.connect(self.db)) as db:
            food,care=db.execute('SELECT SUM(food_grams_per_day)/1000,SUM(routine_care_hours_per_day) FROM animals WHERE is_active=1').fetchone()
            self.assertEqual(overview['current_count'],80)
            self.assertAlmostEqual(overview['daily_food_kg'],round(food,2),places=2)
            self.assertAlmostEqual(overview['daily_care_hours'],round(care,2),places=2)
            target=db.execute("SELECT id FROM animals WHERE vaccinated='no' AND health_status='healthy' ORDER BY id LIMIT 1").fetchone()[0]
        tasks=self.api('GET','/api/schedule/health-tasks')
        self.assertTrue(tasks)
        self.assertTrue(all(1<=t['animal_id']<=80 for t in tasks))
        strict={**YES,'accept_unvaccinated':1}
        self.assertNotIn(target,[r['animal_id'] for r in self.recommendations(strict)['recommendations']])
        self.api('PUT','/api/tasks',{'animal_id':target,'label':'疫苗施打','state':'done','result':'yes','note':'Synthetic E2E care update'})
        self.assertIn(target,[r['animal_id'] for r in self.recommendations(strict)['recommendations']])
        self.assertTrue(self.api('GET',f'/api/animals/{target}/vaccinations'))
        # Real auth gate (not mock RBAC).
        staff=self.api('POST','/api/auth/login',{'password':'02'},headers={})
        staff_headers={'Authorization':'Bearer '+staff['token']}
        for path in ('/api/animals/bifor/status','/api/adoption/questionnaire'):
            self.api('GET',path,headers=staff_headers,status=403)
            self.api('GET',path,headers={},status=401)
        self.api('POST','/api/animals/bifor/check-preview',body,headers=staff_headers,status=403)
        self.api('POST','/api/adoption/recommendations',{'questionnaire_version':'adoption-priority-v1','answers':YES},headers=staff_headers,status=403)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
            self.assertEqual(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0],80)
        self.assertEqual(tuple(passed_widths),WIDTHS,'Every required viewport must pass')
        print('Native app acceptance: 7 viewports, 16 questionnaire combinations, concurrent CAS, RBAC, care and resource integration',flush=True)

if __name__=='__main__':unittest.main(verbosity=2)
