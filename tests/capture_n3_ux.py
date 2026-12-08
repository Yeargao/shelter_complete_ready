"""Independent, diagnostic UI baseline at seven viewport widths, two roles."""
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
    return day


def capture(out, historical_model_page):
    fixture_day=seed_workbench()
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
                        audit=page.evaluate("""async () => {
                          const a=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
                          // Preserve incomplete observations. Collect bounded style and semantic
                          // evidence, not text, field values, HTML, images or user records.
                          const detail=target=>{
                            if(!Array.isArray(target)||target.length!==1||typeof target[0]!=='string')return {matches:null};
                            let matches;try{matches=document.querySelectorAll(target[0]);}catch{return {matches:null};}
                            if(matches.length!==1)return {matches:matches.length};
                            const el=matches[0],r=el.getBoundingClientRect(),s=getComputedStyle(el);
                            const bg=[];for(let p=el;p&&bg.length<10;p=p.parentElement){
                              const q=getComputedStyle(p);
                              bg.push({tag:p.tagName,color:q.backgroundColor,image:q.backgroundImage==='none'?'none':q.backgroundImage.startsWith('linear-gradient(')?q.backgroundImage:'other',opacity:q.opacity});
                            }
                            const pseudo=getComputedStyle(el,'::after');
                            const control=el.getAttribute('aria-controls');
                            const controlled=control?Array.from(document.querySelectorAll('[id]')).filter(n=>n.id===control):[];
                            return {matches:1,tag:el.tagName,role:el.getAttribute('role'),ariaHidden:!!el.closest('[aria-hidden="true"]'),
                              hasLabel:el.hasAttribute('aria-label'),expanded:el.getAttribute('aria-expanded'),haspopup:el.getAttribute('aria-haspopup'),
                              controlledCount:controlled.length,controlledTag:controlled[0]?.tagName??null,controlledOpen:controlled[0]?.hasAttribute('open')??null,
                              directText:Array.from(el.childNodes).some(n=>n.nodeType===Node.TEXT_NODE&&!!n.textContent.trim()),
                              color:s.color,fontSize:s.fontSize,fontWeight:s.fontWeight,visibility:s.visibility,
                              rect:{x:r.x,y:r.y,width:r.width,height:r.height},backgrounds:bg,
                              after:pseudo.content==='none'?null:{color:pseudo.color,fontSize:pseudo.fontSize,fontWeight:pseudo.fontWeight}};
                          };
                          return {version:a.testEngine.version,violations:a.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,helpUrl:v.helpUrl,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),
                            incomplete:a.incomplete.map(v=>({id:v.id,nodes:v.nodes.length,targets:v.nodes.map(n=>n.target??null),details:v.nodes.map(n=>detail(n.target))})),passes:a.passes.map(v=>v.id)};
                        }""")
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
                        if not historical_model_page and name!='login':
                            # The historical baseline is not modified. Validate the actual current
                            # DOM on every captured signed-in state, including open/closed dialogs.
                            shell=page.evaluate("""() => {
                              const b=document.querySelector('.chat-launcher'), m=document.querySelector('.main-column');
                              const d=document.getElementById('shelter-chat-dialog');
                              const t=document.getElementById('shelter-chat-title');
                              if(!b||!m||!d||!t)return null;
                              const r=b.getBoundingClientRect(),s=m.getBoundingClientRect();
                              const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
                              return {open:d.open,modal:d.matches(':modal'),expanded:b.getAttribute('aria-expanded'),
                                controls:b.getAttribute('aria-controls'),haspopup:b.getAttribute('aria-haspopup'),
                                uniqueDialog:document.querySelectorAll('#shelter-chat-dialog').length===1,
                                labelled:d.getAttribute('aria-labelledby')===t.id&&d.contains(t),
                                position:getComputedStyle(b).position,mainBottom:s.bottom,launcherTop:r.top,
                                launcherBottom:r.bottom,launcherLeft:r.left,launcherRight:r.right,
                                launcherHeight:r.height,launcherWidth:r.width,hit:b.contains(hit),viewportHeight:innerHeight};
                            }""")
                            assert shell is not None, (name,width,'missing assistant or scroll viewport')
                            opened=name.endswith('-chat')
                            assert shell['uniqueDialog'] and shell['labelled'] and shell['controls']=='shelter-chat-dialog' and shell['haspopup']=='dialog', (name,width,shell)
                            assert shell['open']==opened and shell['modal']==opened and shell['expanded']==str(opened).lower(), (name,width,shell)
                            if width<=680 and not opened:
                                assert shell['position']!='fixed' and shell['mainBottom']<=shell['launcherTop']+0.5, (name,width,'assistant overlaps scroll viewport',shell)
                                assert shell['hit'] and shell['launcherHeight']>=44 and shell['launcherWidth']>=44, (name,width,shell)
                                assert shell['launcherLeft']>=0 and shell['launcherRight']<=width+0.5 and shell['launcherBottom']<=shell['viewportHeight']+0.5, (name,width,shell)
                            if name=='manager-health':
                                filters=page.get_by_role('group',name='健康任務狀態')
                                expect(filters).to_be_visible()
                                expect(filters.get_by_role('button')).to_have_count(4)
                                expect(filters.locator('button[aria-pressed="true"]')).to_have_count(1)
                            metrics['assistant_shell']=shell
                        records.append(metrics)
                        page.screenshot(path=str(out/f'{name}-{width}.png'),animations='disabled',caret='hide',timeout=60000)
                    if label=='manager-dashboard':
                        expect(page.get_by_role('heading',name='智慧收容所登入')).to_be_visible()
                        page.wait_for_load_state('networkidle',timeout=90000)
                        page.evaluate('document.fonts.ready')
                        snapshot('login',0)
                    # Preserve the fixed visual fixture; startup scheduling has its
                    # own actual isolated browser test and must not alter these tasks.
                    page.evaluate("sessionStorage.setItem('shelter-smart-v1:initial-dispatch','done')")
                    page.get_by_label('密碼').fill(password)
                    page.get_by_role('button', name='登入', exact=True).click()
                    expect(page.get_by_role('button', name='收容所助理')).to_be_visible(timeout=60000)
                    start = time.perf_counter()
                    if path == '/health':
                        if historical_model_page:
                            # The frozen historical app predates named navigation landmarks.
                            page.locator('nav a[href="/health"]').click()
                        else:
                            nav = page.get_by_role('navigation', name='主要導覽')
                            more = nav.get_by_role('button', name='更多')
                            if more.is_visible():
                                more.click()
                                nav = page.get_by_role('navigation', name='完整導覽')
                            nav.get_by_role('link', name='健康行政核對').click()
                    elif path != '/':
                        page.goto(ORIGIN + path, wait_until='networkidle', timeout=90000)
                    page.wait_for_load_state('networkidle', timeout=90000)
                    expect(page.locator('main.content')).to_be_visible(timeout=60000)
                    if label=='manager-model-evaluation':
                        if historical_model_page:
                            expect(page.get_by_role('heading',name='模型評估')).to_be_visible(timeout=90000)
                            page.get_by_text('載入 Stage 2 測試結果中…',exact=True).wait_for(state='hidden',timeout=120000)
                            expect(page.get_by_role('heading',name='離所競爭風險模型')).to_be_visible(timeout=120000)
                        else:
                            expect(page).to_have_url(ORIGIN+'/ai-tools',timeout=90000)
                            expect(page.get_by_role('heading',name='使用說明',exact=True)).to_be_visible(timeout=90000)
                            expect(page.get_by_role('heading',name='離所競爭風險模型')).to_have_count(0)
                    page.evaluate('document.fonts.ready')
                    if fonts:
                        raise RuntimeError('Font capture failed: ' + '; '.join(fonts))
                    if label=='caregiver-workbench':
                        # The fixture is intentionally fixed for the paired captures, even across midnight.
                        if datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()!=fixture_day:
                            date_input=page.get_by_label('排程日期',exact=True)
                            if date_input.input_value()!=fixture_day:
                                date_input.fill(fixture_day)
                                page.wait_for_load_state('networkidle',timeout=90000)
                            expect(date_input).to_have_value(fixture_day)
                        expect(page.get_by_text('N3照護測試動物',exact=False).first).to_be_visible(timeout=30000)
                    elapsed = round((time.perf_counter() - start)*1000, 2)
                    # Capture the recovered dashboard after its chained real-data queries,
                    # rather than accepting a screenshot of a loading placeholder.
                    # The existing navigation timing remains measured before this readiness wait.
                    if label=='manager-dashboard' and page.locator('.shelter-dashboard-recovered').count():
                        expect(page.get_by_role('progressbar',name='今日照護任務完成進度')).to_be_visible(timeout=90000)
                        expect(page.locator('.shelter-stat-card').get_by_text('載入中',exact=True)).to_have_count(0,timeout=90000)
                        expect(page.locator('.shelter-recent-card').get_by_text('載入中',exact=True)).to_have_count(0,timeout=90000)
                    snapshot(label,elapsed)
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
