"""Independent, diagnostic UI baseline at six viewport widths, two roles."""
import argparse
import json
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
                    page.evaluate('document.fonts.ready')
                    if fonts:
                        raise RuntimeError('Font capture failed: ' + '; '.join(fonts))
                    elapsed = round((time.perf_counter() - start)*1000, 2)
                    def snapshot(name):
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
                        metrics.update(page=name, width=width, navigation_ms=elapsed)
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
                      'small_targets_diagnostic':sum(r['smallTargets'] for r in records)},ensure_ascii=False))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    capture(parser.parse_args().out)
