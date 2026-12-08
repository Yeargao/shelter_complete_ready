"""Enabled adoption UI on actual isolated main.py and Vite. Fixture-only, no empirical claim."""
import itertools,os,sqlite3,unittest
from contextlib import closing
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

ORIGIN='http://127.0.0.1:8000'
WIDTHS=(320,360,390,768,1024,1280,1440)
QUESTIONS=('accept_not_dewormed','accept_unvaccinated','accept_unsterilized','accept_injured')

class AdoptionSpeedBrowser(unittest.TestCase):
    def snapshot(self):
        with closing(sqlite3.connect(self.db)) as c:
            return (tuple(c.execute('SELECT * FROM animals ORDER BY id')),tuple(c.execute('SELECT * FROM adoption_speed_profiles ORDER BY animal_id')),
                    tuple(c.execute('SELECT * FROM vaccination_records ORDER BY id')),tuple(c.execute('SELECT * FROM deworming_events ORDER BY animal_id,intake_date')))
    def setUp(self):
        self.db=Path(os.environ['SHELTER_DB_PATH'])
        self.assertEqual(self.db.name,'adoption-speed-demo-browser.sqlite3')
        with closing(sqlite3.connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM animals').fetchone()[0],80)
            self.assertFalse(c.execute('PRAGMA foreign_key_check').fetchall())
        self.pw=sync_playwright().start();self.addCleanup(self.pw.stop)
        self.browser=self.pw.chromium.launch();self.addCleanup(self.browser.close)
    def login(self,width,password='01'):
        context=self.browser.new_context(viewport={'width':width,'height':900},timezone_id='Asia/Taipei')
        self.addCleanup(context.close);page=context.new_page()
        page.goto(ORIGIN)
        # Adoption-only test intentionally isolates read-only model inference.
        # Actual initial dispatch is covered in chatbot browser acceptance.
        page.evaluate("sessionStorage.setItem('shelter-smart-v1:initial-dispatch','done')")
        page.get_by_label('密碼').fill(password);page.get_by_role('button',name='登入',exact=True).click()
        expect(page.get_by_role('button',name='收容所助理')).to_be_visible(timeout=60000)
        return page
    def fit(self,page):
        self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'))
        self.assertTrue(page.locator('#main-content').evaluate('(e) => e.scrollWidth <= e.clientWidth + 1'))
    def submit(self,page,value):
        page.locator('#main-content input[type=checkbox]').check()
        submit=page.get_by_role('button',name='取得推薦')
        expect(submit).to_be_disabled()
        for q in QUESTIONS:page.locator('input[name="item-'+q+'"][value="'+str(value)+'"]').check()
        expect(submit).to_be_enabled()
        with page.expect_response(lambda r:r.url.endswith('/api/adoption/recommendations') and r.request.method=='POST') as response:
            submit.click()
        self.assertEqual(response.value.status,200,response.value.text())
        d=response.value.json();rec=d['recommendations']
        self.assertEqual(d['candidate_count'],80)
        self.assertEqual(len(rec)+d['excluded_count']+d['needs_review_count'],80)
        self.assertEqual(rec,sorted(rec,key=lambda r:(-r['predicted_adoption_speed'],r['animal_id'])))
        if value==1:
            for r in rec:self.assertEqual((r['dewormed'],r['vaccinated'],r['sterilized'],r['health']),('yes','yes','yes','healthy'))
        expect(page.get_by_role('heading',name='領養優先推薦',exact=True)).to_be_visible()
        expect(page.locator('#main-content article')).to_have_count(len(rec))
        if not rec:expect(page.get_by_text('目前沒有符合條件的動物。',exact=True)).to_be_visible()
        self.fit(page)
        return rec
    def test_enabled_reflow_and_real_auth(self):
        before=self.snapshot()
        for width in WIDTHS:
            with self.subTest(width=width):
                page=self.login(width)
                # Direct route exercises actual manager gate at every viewport; desktop nav checked separately.
                if width==1280:page.get_by_role('navigation',name='主要導覽').get_by_role('link',name='領養',exact=True).click()
                else:page.goto(ORIGIN+'/adoption')
                expect(page.get_by_text('領養搜尋暫時無法使用',exact=True)).to_be_visible(timeout=60000)
                expect(page.get_by_role('heading',name='領養媒合問卷')).to_have_count(0)
                self.fit(page)
                page.goto(ORIGIN+'/ai-tools/adoption-questionnaire')
                expect(page.get_by_role('heading',name='領養媒合問卷')).to_be_visible(timeout=60000)
                self.fit(page)
                strict=self.submit(page,1)
                page.get_by_role('button',name='重新填寫').click()
                permissive=self.submit(page,2)
                self.assertGreater(len(permissive),0)
                self.assertTrue({r['animal_id'] for r in strict}<={r['animal_id'] for r in permissive})
                token=page.evaluate("sessionStorage.getItem('shelter_token')")
                ident=permissive[0]['animal_id']
                detail=page.request.get(ORIGIN+'/api/animals/'+str(ident),headers={'Authorization':'Bearer '+token})
                self.assertEqual(detail.status,200);self.assertEqual(detail.json()['dataset_scope'],'historical_demo')
                page.context.close()
        employee=self.login(1280,'02')
        expect(employee.get_by_role('navigation',name='主要導覽').get_by_role('link',name='領養',exact=True)).to_have_count(0)
        token=employee.evaluate("sessionStorage.getItem('shelter_token')")
        headers={'Authorization':'Bearer '+token}
        self.assertEqual(employee.request.get(ORIGIN+'/api/adoption/questionnaire',headers=headers).status,403)
        self.assertEqual(employee.request.post(ORIGIN+'/api/adoption/recommendations',headers=headers,data={'questionnaire_version':'adoption-priority-v1','answers':dict.fromkeys(QUESTIONS,2)}).status,403)
        self.assertEqual(employee.request.get(ORIGIN+'/api/adoption/questionnaire').status,401)
        employee.goto(ORIGIN+'/ai-tools/adoption-questionnaire')
        expect(employee.get_by_role('heading',name='領養研究驗證')).to_have_count(0)
        expect(employee.get_by_role('heading',name='領養媒合問卷')).to_have_count(0)
        self.assertTrue(employee.url.rstrip('/') == ORIGIN)
        self.assertEqual(self.snapshot(),before)

if __name__=='__main__':unittest.main(verbosity=2)
