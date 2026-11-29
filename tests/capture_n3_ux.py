"""Independent, diagnostic UI baseline at six viewport widths, two roles."""
import argparse
import json
import os
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from test_chatbot_visual_regression import ORIGIN, PAGES, replay_font_assets

WIDTHS = (360, 390, 768, 1024, 1280, 1440)
N3_PAGES = PAGES + [('manager-animal-create','01','/animals/new'), ('manager-ai-tools','01','/ai-tools'),
                    ('manager-model-evaluation','01','/evaluation'), ('caregiver-animals','02','/animals'),
                    ('caregiver-animal-detail','02','/animals/1')]


def capture(out):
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
                    if label=='manager-model-evaluation':
                        expect(page.get_by_role('heading',name='模型評估')).to_be_visible(timeout=90000)
                        page.get_by_text('載入 Stage 2 測試結果中…',exact=True).wait_for(state='hidden',timeout=90000)
                    page.evaluate('document.fonts.ready')
                    if fonts:
                        raise RuntimeError('Font capture failed: ' + '; '.join(fonts))
                    elapsed = round((time.perf_counter() - start)*1000, 2)
                    def snapshot(name):
                        axe_path=os.environ.get('N3_AXE_PATH')
                        if not axe_path:
                            raise RuntimeError('N3_AXE_PATH is required for WCAG diagnostics')
                        page.add_script_tag(path=axe_path)
                        audit=page.evaluate("""async () => {const a=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {version:a.testEngine.version,violations:a.violations.map(v=>({id:v.id,impact:v.impact,description:v.description,helpUrl:v.helpUrl,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:a.incomplete.map(v=>({id:v.id,nodes:v.nodes.length})),passes:a.passes.map(v=>v.id)};}""")
                        metrics = page.evaluate("""() => {
                          const main = document.querySelector('main.content');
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
                    snapshot(label)
                    if label in ('manager-dashboard','caregiver-workbench'):
                        page.get_by_role('button',name='收容所助理').click()
                        expect(page.get_by_role('dialog')).to_be_visible()
                        snapshot(label+'-chat')
                finally:
                    context.close()
        browser.close()
    assert len(records) == (len(N3_PAGES)+2)*len(WIDTHS)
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
    capture(parser.parse_args().out)
