"""Actual XGBoost-only browser, original source photos, and isolation checks."""
import itertools
import os
import sqlite3
from contextlib import closing
from pathlib import Path
import httpx
import adoption_speed_browser as ab
ORIGIN,WIDTHS,QUESTIONS=ab.ORIGIN,ab.WIDTHS,ab.QUESTIONS
from playwright.sync_api import sync_playwright,expect
import unittest

class AdoptionOnlyBrowser(ab.AdoptionSpeedBrowser):
    def setUp(self):
        self.db=Path(os.environ['SHELTER_DB_PATH'])
        self.assertEqual(self.db.name,'adoption-only-demo-e2e.sqlite3')
        with closing(sqlite3.connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM animals').fetchone()[0],80)
            self.assertEqual(c.execute('SELECT COUNT(*) FROM bifor_showcase_photos').fetchone()[0],240)
            self.assertIsNone(c.execute("SELECT 1 FROM sqlite_master WHERE name='bifor_showcase_vectors'").fetchone())
        self.pw=sync_playwright().start();self.addCleanup(self.pw.stop)
        self.browser=self.pw.chromium.launch();self.addCleanup(self.browser.close)
    def snapshot(self):
        with closing(sqlite3.connect(self.db)) as c:
            return tuple(tuple(c.execute('SELECT * FROM '+t+' ORDER BY rowid')) for t in ('animals','bifor_showcase_source','bifor_showcase_photos','vaccination_records','deworming_events'))
    def test_enabled_reflow_and_real_auth(self):
        before=self.snapshot()
        for width in WIDTHS:
            page=self.login(width);page.goto(ORIGIN+'/adoption')
            expect(page.get_by_role('heading',name='領養媒合問卷')).to_be_visible(timeout=60000)
            self.fit(page);strict=self.submit(page,1)
            page.get_by_role('button',name='重新填寫').click()
            all_rows=self.submit(page,2)
            self.assertEqual(len(all_rows),80)
            self.assertTrue({r['animal_id'] for r in strict}<={r['animal_id'] for r in all_rows})
            page.context.close()
            print('Adoption-only viewport:',width,flush=True)
        with httpx.Client(base_url=ORIGIN,timeout=180) as h:
            token=h.post('/api/auth/login',json={'password':'01'}).json()['token']
            headers={'Authorization':'Bearer '+token}
            status=h.get('/api/animals/bifor/status',headers=headers).json()
            self.assertEqual((status['enabled'],status['required']),(False,False))
            self.assertEqual(h.post('/api/animals/bifor/check-preview',json={},headers=headers).status_code,404)
            self.assertEqual(h.post('/api/animals/bifor/confirm',json={},headers=headers).status_code,404)
            for opts in itertools.product((1,2),repeat=4):
                r=h.post('/api/adoption/recommendations',headers=headers,json={'questionnaire_version':'adoption-priority-v1','answers':dict(zip(QUESTIONS,opts))})
                self.assertEqual(r.status_code,200,r.text)
                d=r.json();self.assertEqual(d['candidate_count'],80)
                self.assertEqual(d['recommendations'],sorted(d['recommendations'],key=lambda r:(-r['predicted_adoption_speed'],r['animal_id'])))
            detail=h.get('/api/animals/1',headers=headers).json()
            self.assertTrue(detail['photo_url'].startswith('data:image/jpeg;base64,'))
            staff={'Authorization':'Bearer '+h.post('/api/auth/login',json={'password':'02'}).json()['token']}
            self.assertEqual(h.get('/api/adoption/questionnaire',headers=staff).status_code,403)
            self.assertEqual(h.get('/api/adoption/questionnaire').status_code,401)
        self.assertEqual(self.snapshot(),before)
        # New intake must work normally with no BIFOR review or index.
        page=self.login(390);page.goto(ORIGIN+'/animals/new')
        page.get_by_label('名稱（必填）').fill('Adoption-only new intake')
        with page.expect_response(lambda r:r.url.endswith('/api/animals') and r.request.method=='POST') as response:
            page.get_by_role('button',name='儲存動物',exact=True).click()
        self.assertEqual(response.value.status,200,response.value.text())
        ident=response.value.json()['id'];expect(page).to_have_url(ORIGIN+'/animals/'+str(ident))
        self.assertEqual(page.get_by_role('region',name='犬隻重複建檔檢查（隔離研究）').count(),0)
        after=self.snapshot()
        self.assertEqual(len(after[0]),81);self.assertEqual(after[0][:80],before[0]);self.assertEqual(after[1:],before[1:])
        with closing(sqlite3.connect(self.db)) as db:
            self.assertIsNone(db.execute("SELECT 1 FROM sqlite_master WHERE name='bifor_showcase_vectors'").fetchone())
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
        # The unreviewed new dog is not auto-approved for adoption. It is not part of the seed.
        with httpx.Client(base_url=ORIGIN,timeout=180) as h:
            token=h.post('/api/auth/login',json={'password':'01'}).json()['token']
            r=h.post('/api/adoption/recommendations',headers={'Authorization':'Bearer '+token},json={'questionnaire_version':'adoption-priority-v1','answers':dict.fromkeys(QUESTIONS,2)})
            self.assertEqual(r.status_code,200,r.text);d=r.json()
            self.assertEqual(d['candidate_count'],81);self.assertEqual(len(d['recommendations']),80);self.assertNotIn(ident,[x['animal_id'] for x in d['recommendations']])
        print('Adoption-only: 7 viewports, 16 answer combinations, normal intake, no BIFOR endpoints or vectors',flush=True)

if __name__=='__main__':unittest.main(verbosity=2)
