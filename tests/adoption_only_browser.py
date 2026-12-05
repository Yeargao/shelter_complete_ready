"""Actual XGBoost-only browser, original source photos, and isolation checks."""
import itertools
import os
import sqlite3
from contextlib import closing
from pathlib import Path
import httpx
from adoption_speed_browser import AdoptionSpeedBrowser,ORIGIN,WIDTHS,QUESTIONS
from playwright.sync_api import sync_playwright,expect
import unittest

class AdoptionOnlyBrowser(AdoptionSpeedBrowser):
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
        print('Adoption-only: 7 viewports, 16 answer combinations, no BIFOR endpoints or mutations',flush=True)

if __name__=='__main__':unittest.main(verbosity=2)
