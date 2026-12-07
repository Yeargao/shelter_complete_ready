"""Paired scripted journeys, not a human usability or production performance study."""
import argparse
import json
import statistics
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from test_chatbot_visual_regression import ORIGIN


def collect(out):
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (390,1280):
            for password in ('01','02'):
                for trial in range(3):
                    context=browser.new_context(viewport={'width':width,'height':900},timezone_id='Asia/Taipei',locale='zh-TW',reduced_motion='reduce')
                    try:
                        page=context.new_page()
                        page.goto(ORIGIN)
                        # Compare the same read-only journeys, not login dispatch.
                        page.evaluate("sessionStorage.setItem('shelter-smart-v1:initial-dispatch','done')")
                        page.get_by_label('密碼').fill(password)
                        page.get_by_role('button',name='登入',exact=True).click()
                        expect(page.get_by_role('button',name='收容所助理')).to_be_visible(timeout=60000)
                        actions=[]
                        started=time.perf_counter()
                        def step(name,action):
                            start=time.perf_counter()
                            action()
                            actions.append({'action':name,'ms':round((time.perf_counter()-start)*1000,2)})
                        def animals():
                            page.locator('nav a[href="/animals"]:visible').click()
                            expect(page.get_by_role('heading',name='動物列表')).to_be_visible()
                        step('open animal list',animals)
                        def search():
                            page.get_by_label('搜尋名稱或編號').fill('小橘001')
                            expect(page.locator('.ux-animal-card a:visible, .ux-animal-table a:visible').filter(has_text='小橘001').first).to_be_visible(timeout=30000)
                        step('filter animal',search)
                        def detail():
                            page.locator('.ux-animal-card a:visible, .ux-animal-table a:visible').filter(has_text='小橘001').first.click()
                            expect(page.get_by_role('heading',name='小橘001',exact=False)).to_be_visible()
                        step('open detail',detail)
                        def back():
                            page.get_by_role('link',name='← 返回動物列表').click()
                            expect(page.get_by_label('搜尋名稱或編號')).to_have_value('小橘001')
                        step('return with filter',back)
                        results.append({'role':password,'width':width,'trial':trial,'journey':'find animal','actions':actions,'ms':round((time.perf_counter()-started)*1000,2),'success':True})
                        actions=[]
                        started=time.perf_counter()
                        step('open assistant',lambda:page.get_by_role('button',name='收容所助理').click())
                        def guide():
                            page.get_by_role('button',name='新手入門',exact=True).click()
                            expect(page.locator('.chat-turn').first).to_be_visible(timeout=30000)
                        step('ask first-use guide',guide)
                        step('close assistant',lambda:page.get_by_role('button',name='關閉聊天').click())
                        expect(page.get_by_role('dialog')).to_have_count(0)
                        results.append({'role':password,'width':width,'trial':trial,'journey':'first-use guide','actions':actions,'ms':round((time.perf_counter()-started)*1000,2),'success':True})
                    finally:
                        context.close()
        browser.close()
    assert len(results)==24
    out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')


def compare(root):
    data={n:json.loads((root/n/'interaction-cost.json').read_text()) for n in ('before','after')}
    key=lambda r:(r['role'],r['width'],r['trial'],r['journey'])
    assert {key(r) for r in data['before']}=={key(r) for r in data['after']}
    summary={}
    for journey in ('find animal','first-use guide'):
        summary[journey]={}
        for version,records in data.items():
            rows=[r for r in records if r['journey']==journey]
            assert len(rows)==12 and all(r['success'] for r in rows)
            summary[journey][version]={'n':len(rows),'success':sum(r['success'] for r in rows),
                                       'actions_median':statistics.median(len(r['actions']) for r in rows),
                                       'elapsed_ms_median':statistics.median(r['ms'] for r in rows)}
    (root/'diff'/'interaction-cost-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print('N3 scripted journey costs: '+json.dumps(summary))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--out',type=Path)
    group.add_argument('--compare',type=Path)
    args=parser.parse_args()
    collect(args.out) if args.out else compare(args.compare)
