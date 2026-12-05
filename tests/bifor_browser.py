"""Actual app and Vite, seven widths, independently synthetic image/model fixture."""
import os
from io import BytesIO
from pathlib import Path
import sqlite3
import unittest
from contextlib import closing
from PIL import Image
from playwright.sync_api import sync_playwright,expect

ORIGIN='http://127.0.0.1:8000'
WIDTHS=(320,360,390,768,1024,1280,1440)

class BiforBrowser(unittest.TestCase):
    def setUp(self):
        self.db=Path(os.environ['SHELTER_DB_PATH'])
        self.assertEqual(self.db.name,'bifor-demo-browser.sqlite3')
        self.pw=sync_playwright().start();self.addCleanup(self.pw.stop)
        self.browser=self.pw.chromium.launch();self.addCleanup(self.browser.close)
        self.before=self.snapshot()
        f=BytesIO();Image.new('RGB',(80,80),'red').save(f,format='PNG');self.photo=f.getvalue()
    def snapshot(self):
        with closing(sqlite3.connect(self.db)) as db:
            return (tuple(db.execute('SELECT * FROM animals ORDER BY id')),tuple(db.execute('SELECT * FROM animal_stay_history ORDER BY id')))
    def login(self,width,password='01'):
        ctx=self.browser.new_context(viewport={'width':width,'height':900},timezone_id='Asia/Taipei')
        self.addCleanup(ctx.close);page=ctx.new_page()
        page.goto(ORIGIN);page.get_by_label('密碼').fill(password);page.get_by_role('button',name='登入',exact=True).click()
        expect(page.get_by_role('button',name='收容所助理')).to_be_visible(timeout=60000)
        page.goto(ORIGIN+'/animals/new')
        return page
    def fit(self,page):
        self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'))
        self.assertTrue(page.locator('#main-content').evaluate('(e)=>e.scrollWidth <= e.clientWidth+1'))
    def review(self,page,name):
        page.get_by_label('名稱（必填）').fill(name)
        page.get_by_role('button',name='儲存動物',exact=True).click()
        section=page.get_by_role('region',name='犬隻重複建檔檢查（隔離研究）')
        expect(section).to_be_visible(timeout=60000)
        submit=section.get_by_role('button',name='執行重複建檔檢查')
        expect(submit).to_be_disabled()
        section.locator('input[type=file][multiple]').set_input_files({'name':'test.png','mimeType':'image/png','buffer':self.photo})
        expect(section.get_by_alt_text('檢索照片 1')).to_be_visible()
        section.get_by_label('照片來源與使用權').fill('Independent synthetic browser fixture')
        section.get_by_role('checkbox').check()
        expect(submit).to_be_enabled()
        with page.expect_response(lambda r:r.url.endswith('/api/animals/bifor/check-preview')) as res:
            submit.click()
        self.assertEqual(res.value.status,200,res.value.text())
        expect(section.get_by_role('heading',name='候選犬隻（最多五隻）')).to_be_visible()
        expect(section.get_by_role('button',name='確認並儲存')).to_be_disabled()
        self.fit(page)
        return section,res.value.json()
    def test_seven_widths_and_confirmation(self):
        for width in WIDTHS:
            with self.subTest(width=width):
                page=self.login(width)
                section,d=self.review(page,'bifor fixture')
                self.assertLessEqual(len(d['candidates']),5)
                self.assertEqual(self.snapshot(),self.before)
                if width!=1440:
                    section.get_by_role('button',name='不確定／返回表單（不儲存）').click()
                    expect(page.get_by_label('名稱（必填）')).to_have_value('bifor fixture')
                    self.assertEqual(self.snapshot(),self.before)
                else:
                    existing=next(c for c in d['candidates'] if not c['is_active'])
                    section.get_by_role('radio',name='同一犬隻，以原編號重新入所').first.check()
                    section.get_by_label('人工確認依據').fill('Fixture reviewer verified existing dog')
                    with page.expect_response(lambda r:r.url.endswith('/api/animals/bifor/confirm')) as response:
                        section.get_by_role('button',name='確認並儲存').click()
                    self.assertEqual(response.value.status,200,response.value.text())
                    self.assertEqual(response.value.json()['animal_id'],existing['animal_id'])
                    expect(page).to_have_url(ORIGIN+'/animals/'+str(existing['animal_id']))
                    after=self.snapshot()
                    self.assertEqual(len(after[0]),len(self.before[0]));self.assertEqual(len(after[1]),len(self.before[1])+1)
                page.context.close()
        page=self.login(390)
        section,_=self.review(page,'bifor new fixture')
        section.get_by_role('radio',name='人工確認為不同犬隻，建立新個體').check()
        section.get_by_label('人工確認依據').fill('Fixture reviewer confirmed new dog')
        with page.expect_response(lambda r:r.url.endswith('/api/animals/bifor/confirm')) as response:
            section.get_by_role('button',name='確認並儲存').click()
        self.assertEqual(response.value.status,200,response.value.text())
        expect(page).to_have_url(ORIGIN+'/animals/'+str(response.value.json()['animal_id']))
        self.assertEqual(len(self.snapshot()[0]),len(self.before[0])+1)
        employee=self.login(1280,'02')
        token=employee.evaluate("sessionStorage.getItem('shelter_token')")
        self.assertEqual(employee.request.get(ORIGIN+'/api/animals/bifor/status',headers={'Authorization':'Bearer '+token}).status,403)
        self.assertEqual(employee.request.get(ORIGIN+'/api/animals/bifor/status').status,401)

if __name__=='__main__':unittest.main(verbosity=2)
