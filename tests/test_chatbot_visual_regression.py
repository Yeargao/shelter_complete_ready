"""Capture real application pages with only the chatbot overlay hidden.

The fixed seed and same browser build are used for both checkouts. Pixel differences
are reported, never hidden by masking page content. Diagnostic screenshots retained.
"""
import argparse,hashlib,json,re
from pathlib import Path
from PIL import Image,ImageChops

ORIGIN='http://127.0.0.1:8000'
PAGES=[('manager-dashboard','01','/'),('manager-animals','01','/animals'),
       ('manager-animal-detail','01','/animals/1'),('manager-resources','01','/resources'),
       ('manager-health','01','/health'),('caregiver-workbench','02','/')]


def replay_font_assets(context, cache):
    cache.mkdir(parents=True, exist_ok=True)
    failures = []

    def route_font(route):
        url = route.request.url
        asset = cache / hashlib.sha256(url.encode()).hexdigest()
        content_type = 'text/css' if url.startswith('https://fonts.googleapis.com/') else 'font/woff2'
        try:
            if not asset.exists():
                response = route.fetch(timeout=15000)
                if not response.ok:
                    raise RuntimeError(f'font asset returned HTTP {response.status}')
                asset.write_bytes(response.body())
            route.fulfill(body=asset.read_bytes(), content_type=content_type,
                          headers={'access-control-allow-origin': '*'})
        except Exception as exc:
            failures.append(f'{url}: {exc}')
            route.abort()

    context.route(re.compile(r'^https://fonts\.(?:googleapis|gstatic)\.com/'), route_font)
    return failures


def capture(out):
    from playwright.sync_api import sync_playwright,expect

    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        # Use software compositing as well as software rasterization. Rounded
        # edges can differ by one channel value when the compositor varies.
        browser=pw.chromium.launch(args=['--disable-gpu','--disable-lcd-text',
                                        '--disable-gpu-rasterization','--force-color-profile=srgb',
                                        '--num-raster-threads=1','--disable-partial-raster',
                                        '--disable-threaded-animation'])
        for label,password,path in PAGES:
            for width,height in [(1280,900),(390,844)]:
                context=browser.new_context(viewport={'width':width,'height':height},timezone_id='Asia/Taipei',locale='zh-TW',reduced_motion='reduce')
                try:
                    font_failures=replay_font_assets(context,out.parent.parent/'chatbot-visual-font-cache')
                    page=context.new_page();page.goto(ORIGIN)
                    page.get_by_label('密碼').fill(password);page.get_by_role('button',name='登入',exact=True).click()
                    expect(page.get_by_role('button',name='收容所助理')).to_be_visible(timeout=60000)
                    # /health is also an API proxy prefix in Vite; navigate via
                    # React Router links, exactly as a logged-in user would.
                    if path=='/health':
                        page.locator('nav a[href="/health"]').click()
                    elif path!='/':
                        page.goto(ORIGIN+path,wait_until='networkidle',timeout=90000)
                    page.wait_for_load_state('networkidle',timeout=90000)
                    expect(page.locator('main.content')).to_be_visible(timeout=60000)
                    page.evaluate("document.fonts.ready")
                    if font_failures:
                        raise RuntimeError('Visual comparison font load failed: ' + '; '.join(font_failures))
                    page.add_style_tag(content='.chat-launcher,.chat-dialog{visibility:hidden!important}')
                    page.mouse.move(0, 0)
                    page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                    geometry=page.locator('main.content').evaluate("""main =>
                        [main, ...main.querySelectorAll('*')].flatMap(element => {
                            const style = getComputedStyle(element);
                            const rect = element.getBoundingClientRect();
                            if (!rect.width || !rect.height || style.visibility !== 'visible') return [];
                            const {x, y, width, height} = rect;
                            return [{tag: element.tagName, role: element.getAttribute('role'),
                                x, y, width, height, borderRadius: style.borderRadius,
                                overflow: style.overflow, transform: style.transform}];
                        })""")
                    (out/f'{label}-{width}.geometry.json').write_text(
                        json.dumps(geometry,indent=2),encoding='utf-8')
                    page.screenshot(path=str(out/f'{label}-{width}.png'),animations='disabled',caret='hide',timeout=60000)
                finally:context.close()
        browser.close()
def compare(before,after,out):
    out.mkdir(parents=True,exist_ok=True);rows=[]
    for old in sorted(before.glob('*.png')):
        new=after/old.name
        assert new.exists(),new
        with Image.open(old) as a,Image.open(new) as b:
            a=a.convert('RGB');b=b.convert('RGB');assert a.size==b.size
            diff=ImageChops.difference(a,b);diff.save(out/old.name)
            # Count a changed pixel once, rather than counting channels.
            maximum=ImageChops.lighter(ImageChops.lighter(*diff.split()[:2]),diff.split()[2])
            histogram=maximum.histogram()
            geometry_name=f'{old.stem}.geometry.json'
            before_geometry,after_geometry=before/geometry_name,after/geometry_name
            rows.append({'page':old.name,'changed_pixels':sum(histogram[1:]),'total_pixels':a.width*a.height,
                         'ratio':sum(histogram[1:])/(a.width*a.height),
                         'diff_bounds':maximum.getbbox(),
                         'geometry_match':(before_geometry.read_bytes()==after_geometry.read_bytes()
                                           if before_geometry.exists() and after_geometry.exists() else None)})
    assert len(rows)==12,rows
    report={'comparison':'main vs PR; chatbot overlay excluded, no other content masked','pages':rows,
            'exact_matches':sum(x['changed_pixels']==0 for x in rows),'total':len(rows)}
    (out/'summary.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))
    return int(any(x['changed_pixels'] or x['geometry_match'] is not True for x in rows))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','compare']);p.add_argument('--out',type=Path,required=True);p.add_argument('--before',type=Path);p.add_argument('--after',type=Path)
    a=p.parse_args()
    if a.mode=='capture':capture(a.out)
    else:raise SystemExit(compare(a.before,a.after,a.out))
