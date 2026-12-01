"""Independent, diagnostic UI baseline at six viewport widths, two roles."""
import argparse
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime
from zoneinfo import ZoneInfo
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from test_chatbot_visual_regression import ORIGIN, PAGES, replay_font_assets

WIDTHS = (320, 360, 390, 768, 1024, 1280, 1440)
N3_PAGES = PAGES + [('manager-animal-create','01','/animals/new'), ('manager-ai-tools','01','/ai-tools'),
                    ('manager-model-evaluation','01','/evaluation'), ('caregiver-animals','02','/animals'),
                    ('caregiver-animal-detail','02','/animals/1')]


def seed_workbench():
    db_path=Path(os.environ['SHELTER_DB_PATH'])
    if db_path.name not in ('visual-before.sqlite3','visual-after.sqlite3') or not db_path.is_file():
        raise RuntimeError('Dedicated N3 visual fixture database required')
    day=datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()
    with closing(sqlite3.connect(db_path,timeout=15)) as db, db:
        animal=db.execute("""INSERT INTO animals(name,species,breed,age_months,sex,health_status,
            vaccinated,dewormed,sterilized,intake_date,is_active)
            VALUES ('N3照護測試動物','dog','Mixed',12,'female','unknown','unknown','unknown','unknown',?,1)""",(day,)).lastrowid
        staff=db.execute("""INSERT INTO staff(profile_id,name,skills,available_hours,scheduled_hours,
            attending,weekly_hours,shift_start,shift_end,break_start,break_end)
            VALUES (1,'N3照護測試員工','["health:observation"]',8,0,1,40,'08:00','17:00','12:00','13:00')""").lastrowid
        db.execute('DELETE FROM weekly_staff_accounts WHERE user_id=2')
        db.execute('INSERT INTO weekly_staff_accounts VALUES (2,?)',(staff,))
        db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
            earliest,due,day,staff_id,start,state)
            VALUES ('n3-visual-fixture',?,'健康狀態待確認','health:observation',1,1,?,?,?,?,36,'pending')""",
            (animal,day,day,day,staff))


def capture(out, historical_model_page):
    seed_workbench()
    out.mkdir(parents=True, exist_ok=True)
    records = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--disable-gpu', '--force-color-profile=srgb'])
        for width in WIDTHS:
            for label, password, path in N3_PAGES:
                context = browser.new_context(viewport={'width': width, 'height': 900 if width >= 768 else 844},
                                              timezone_id='Asia/Taipei', locale='zh-TW', reduced_motion='reduce')
                try:
                    fonts = replay_font_assets(context, out.parent / 'font-cache')
                    page = context.new_page()
                    page_errors=[]
                    page.on('pageerror',lambda error:page_errors.append(str(error)))
                    page.goto(ORIGIN)
                    def snapshot(name,elapsed):
                        axe_path=os.environ.get('N3_AXE_PATH')
                        if not axe_path:
                            raise RuntimeError('N3_AXE_PATH is required for WCAG diagnostics')
                        if not page.evaluate('Boolean(window.axe)'):
                            page.add_script_tag(path=axe_path)
                        audit=page.evaluate("""async () => {const a=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {version:a.testEngine.version,violations:a.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,helpUrl:v.helpUrl,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:a.incomplete.map(v=>({id:v.id,nodes:v.nodes.length,description:v.description,helpUrl:v.helpUrl,tags:v.tags,details:v.nodes.map(n=>({target:n.target,html:n.html,summary:n.failureSummary,impact:n.impact,any:n.any,all:n.all,none:n.none}))})),passes:a.passes.map(v=>v.id)};}""")
                        # Keep aggregate counts compatible with historical comparisons while retaining
                        # node-level evidence for manual review. Incomplete is never a pass.
                        for rule in audit['incomplete']:
                            assert rule['nodes'] == len(rule['details']), rule['id']
                            assert all(node['target'] for node in rule['details']), rule['id']
                        if not historical_model_page and name != 'login':
                            launcher = page.locator('.chat-launcher')
                            dialog = page.locator('#shelter-chat-dialog')
                            expect(launcher).to_have_attribute('aria-haspopup','dialog')
                            expect(launcher).to_have_attribute('aria-controls','shelter-chat-dialog')
                            expect(dialog).to_have_count(1)
                            expect(dialog).to_have_attribute('aria-labelledby','shelter-chat-title')
                            if name.endswith('-chat'):
                                expect(launcher).to_have_attribute('aria-expanded','true')
                                expect(page.get_by_role('dialog',name='收容所助理')).to_be_visible()
                            else:
                                expect(launcher).to_have_attribute('aria-expanded','false')
                                expect(dialog).to_be_hidden()
                            group_names = {
                                'manager-resources': ('任務類別','全員資源概況'),
                                'manager-health': ('健康任務狀態',),
                                'caregiver-workbench': ('篩選照護任務',),
                            }
                            for group_name in group_names.get(name, ()):
                                expect(page.get_by_role('group',name=group_name,exact=True)).to_be_visible()
                            if name == 'manager-resources' and width <= 400:
                                expect(page.locator('.weekly-pool-tabs>button>span')).to_have_count(6)
                                clipped = page.evaluate("""() => [...document.querySelectorAll('.weekly-pool-tabs>button')].flatMap(button => {
                                    const bounds=button.getBoundingClientRect();
                                    return [...button.querySelectorAll(':scope > span')].filter(span=>{
                                        const range=document.createRange();range.selectNodeContents(span);
                                        return [...range.getClientRects()].some(r=>r.left<bounds.left-0.5||r.right>bounds.right+0.5||r.top<bounds.top-0.5||r.bottom>bounds.bottom+0.5);
                                    }).map(span=>span.textContent);
                                })""")
                                assert not clipped, (width, clipped)
                        metrics = page.evaluate("""() => {
                          const main = document.querySelector('main.content')||document.querySelector('main');
                          const controls = [...document.querySelectorAll('button,a[href],input,select,textarea,summary')].filter(e => {
                            const r=e.getBoundingClientRect(), s=getComputedStyle(e);
                            return r.width && r.height && s.visibility==='visible' && !e.disabled;
                          }).map(e => {const r=e.getBoundingClientRect();return {tag:e.tagName,
                            name:(e.getAttribute('aria-label')||e.labels?.[0]?.textContent||e.textContent||'').trim().slice(0,100),
                            width:r.width,height:r.height,x:r.x,y:r.y};});
                          return {viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,
                            mainWidth:main.clientWidth,mainScrollWidth:main.scrollWidth,
                            controls,smallTargets:controls.filter(c=>c.width<24||c.height<24).length,
                            geometry:[...document.querySelectorAll('main.content,.sidebar,.topbar,main h1,.chat-dialog[open]')].map(e=>{const r=e.getBoundingClientRect();return {tag:e.tagName,className:e.className,x:r.x,y:r.y,width:r.width,height:r.height};})};
                        }""")
                        metrics.update(page=name, width=width, navigation_ms=elapsed, axe=audit, page_errors=list(page_errors))
                        records.append(metrics)
                        page.screenshot(path=str(out/f'{name}-{width}.png'),animations='disabled',caret='hide',timeout=60000)
                    if label=='manager-dashboard':
                        expect(page.get_by_role('heading',name='智慧收容所登入')).to_be_visible()
                        page.wait_for_load_state('networkidle',timeout=90000)
                        page.evaluate('document.fonts.ready')
                        snapshot('login',0)
                    page.get_by_label('密碼').fill(password)
                    page.get_by_role('button', name='登入', exact=True).click()
                    expect(page.get_by_role('button', name='收容所助理')).to_be_visible(timeout=60000)
                    start = time.perf_counter()
                    if path == '/health':
                        page.locator('nav a[href="/health"]').click()
                    elif path != '/':
                        page.goto(ORIGIN + path, wait_until='networkidle', timeout=90000)
                    page.wait_for_load_state('networkidle', timeout=90000)
                    expect(page.locator('main.content')).to_be_visible(timeout=60000)
                    if label=='manager-dashboard':
                        overview = page.locator('.shelter-resource-overview')
                        if not historical_model_page:
                            expect(overview).to_be_visible(timeout=60000)
                            expect(page.get_by_role('link').filter(
                                has_text='待審核異常回報')).not_to_contain_text('載入中', timeout=60000)
                    if label=='manager-model-evaluation':
                        if historical_model_page:
                            expect(page.get_by_role('heading',name='模型評估')).to_be_visible(timeout=90000)
                            page.get_by_text('載入 Stage 2 測試結果中…',exact=True).wait_for(state='hidden',timeout=120000)
                            expect(page.get_by_role('heading',name='離所競爭風險模型')).to_be_visible(timeout=120000)
                        else:
                            expect(page).to_have_url(ORIGIN+'/ai-tools',timeout=90000)
                            expect(page.get_by_role('heading',name='AI 評估')).to_be_visible(timeout=90000)
                            expect(page.get_by_role('heading',name='離所競爭風險模型')).to_have_count(0)
                    page.evaluate('document.fonts.ready')
                    if fonts:
                        raise RuntimeError('Font capture failed: ' + '; '.join(fonts))
                    elapsed = round((time.perf_counter() - start)*1000, 2)
                    if label=='caregiver-workbench':
                        expect(page.get_by_text('N3照護測試動物',exact=False).first).to_be_visible(timeout=30000)
                    snapshot(label,elapsed)
                    # Exercise the intentionally scrollable table after the unmodified screenshot.
                    if not historical_model_page and label in ('manager-animals','caregiver-animals') and width in (768,1024):
                        region=page.get_by_role('region',name='在養動物資料表')
                        expect(region).to_be_visible()
                        link=region.locator('tbody tr').first.locator('td:nth-child(8) a')
                        expect(link).to_have_count(1)
                        link.scroll_into_view_if_needed()
                        link.focus()
                        expect(link).to_be_focused()
                        link.click(trial=True)
                        assert link.evaluate("""el=>{const r=el.getBoundingClientRect(),p=el.closest('.ux-animal-table').getBoundingClientRect();return r.left>=p.left-0.5&&r.right<=p.right+0.5&&r.top>=p.top-0.5&&r.bottom<=p.bottom+0.5;}"""), (label,width)
                    if label in ('manager-dashboard','caregiver-workbench'):
                        page.get_by_role('button',name='收容所助理').click()
                        expect(page.get_by_role('dialog')).to_be_visible()
                        snapshot(label+'-chat',elapsed)
                finally:
                    context.close()
        browser.close()
    assert len(records) == (len(N3_PAGES)+3)*len(WIDTHS)
    (out/'metrics.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'captures':len(records),'widths':list(WIDTHS),
                      'document_overflow':sum(r['documentWidth']>r['viewport'] for r in records),
                      'main_overflow':sum(r['mainScrollWidth']>r['mainWidth'] for r in records),
                      'small_targets_diagnostic':sum(r['smallTargets'] for r in records),
                      'axe_rule_ids':sorted({v['id'] for r in records for v in r['axe']['violations']}),
                      'axe_violating_nodes':sum(len(v['nodes']) for r in records for v in r['axe']['violations']),
                      'page_errors':sum(len(r['page_errors']) for r in records)},ensure_ascii=False))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--historical-model-page',action='store_true',help='Require the original model UI for the pinned historical baseline')
    args=parser.parse_args()
    capture(args.out,args.historical_model_page)
