"""Actual paired React browser network/JS heap on synthetic photo fixtures.
Measure matching search query with 80 images, not the native model or production.
CDP heap is V8 JS heap, not total browser process/image/GPU memory.
"""
import base64
from contextlib import closing
from datetime import date
from io import BytesIO
import json
import os
from pathlib import Path
import random
import sqlite3
import statistics
import sys
import time
from urllib.parse import urlparse,parse_qs
from PIL import Image
from playwright.sync_api import sync_playwright,expect

MODE=sys.argv[1]
DB=Path(os.environ['SHELTER_DB_PATH'])
assert MODE in ('before','after') and DB.name==f'resource-browser-{MODE}.sqlite3'
ORIGIN='http://127.0.0.1:8000'
QUERY='ResourcePhotoFixture'

def seed():
    rng=random.Random(162)
    ids=[]
    with closing(sqlite3.connect(DB,timeout=15)) as db,db:
        for i in range(80):
            with Image.frombytes('RGB',(640,480),rng.randbytes(640*480*3)) as im:
                buf=BytesIO();im.save(buf,format='JPEG',quality=85)
            photo='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
            ids.append(db.execute("""INSERT INTO animals(name,species,health_status,vaccinated,dewormed,sterilized,intake_date,photo_url)
                          VALUES (?,'dog','healthy','yes','yes','yes',?,?)""",
                          (f'{QUERY}-{i:03}',date.today().isoformat(),photo)).lastrowid)
    return ids

def run():
    ids=seed()
    records=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--disable-gpu'])
        for width in (390,1280):
            for trial in range(3):
                context=browser.new_context(viewport={'width':width,'height':900},timezone_id='Asia/Taipei',locale='zh-TW')
                try:
                    page=context.new_page()
                    page.goto(ORIGIN)
                    page.evaluate("sessionStorage.setItem('shelter-smart-v1:initial-dispatch','done')")
                    page.get_by_label('密碼').fill('01')
                    page.get_by_role('button',name='登入',exact=True).click()
                    expect(page.get_by_role('button',name='收容所助理')).to_be_visible(timeout=60000)
                    cdp=context.new_cdp_session(page)
                    cdp.send('Network.enable')
                    cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
                    cdp.send('HeapProfiler.enable')
                    cdp.send('HeapProfiler.collectGarbage')
                    baseline=cdp.send('Runtime.getHeapUsage')['usedSize']
                    requests={}
                    sizes=[]
                    failed=[]
                    received={}
                    def req(event):
                        url=urlparse(event['request']['url'])
                        if url.path in ('/api/animals','/api/animals/page') and parse_qs(url.query).get('q')==[QUERY]:
                            requests[event['requestId']]=url.path
                    def data_received(event):
                        rid=event['requestId']
                        if rid in requests:received[rid]=received.get(rid,0)+event.get('encodedDataLength',0)
                    def finish(event):
                        if event['requestId'] in requests:sizes.append(event['encodedDataLength'])
                    def failure(event):
                        rid=event['requestId']
                        if rid in requests:
                            failed.append({'canceled':bool(event.get('canceled')),'encoded_body_bytes':received.get(rid,0)})
                    cdp.on('Network.requestWillBeSent',req)
                    cdp.on('Network.dataReceived',data_received)
                    cdp.on('Network.loadingFinished',finish)
                    cdp.on('Network.loadingFailed',failure)
                    path='/api/animals/page' if MODE=='after' else '/api/animals'
                    def is_catalog(r):
                        return urlparse(r.url).path==path and QUERY in r.url
                    start=time.monotonic()
                    with page.expect_response(is_catalog,timeout=60000) as response:
                        page.goto(ORIGIN+'/animals?q='+QUERY)
                    res=response.value
                    assert res.ok
                    expected=12 if MODE=='after' else 80
                    cards=page.locator('.ux-animal-card')
                    expect(cards).to_have_count(expected,timeout=60000)
                    first_ms=round((time.monotonic()-start)*1000,2)
                    def dom_ids():
                        hrefs=cards.locator('a[href^="/animals/"]').evaluate_all("els=>els.map(el=>el.getAttribute('href'))")
                        return [int(urlparse(x).path.rsplit('/',1)[1]) for x in hrefs]
                    def timing():
                        return page.evaluate("""({path,q})=>performance.getEntriesByType('resource').filter(e=>{
                           const url=new URL(e.name);return url.pathname===path&&url.searchParams.get('q')===q
                        }).map(e=>({offset:Number(new URL(e.name).searchParams.get('skip')||0),decoded:e.decodedBodySize,encoded:e.encodedBodySize,transfer:e.transferSize}))""",{'path':path,'q':QUERY})
                    def successful(entries,offsets):
                        done=[e for e in entries if e['decoded']>0 and e['transfer']>0]
                        assert sorted(e['offset'] for e in done)==offsets,entries
                        # StrictMode may cancel the first fetch. Preserve those attempts
                        # in the diagnostic counters rather than treating them as pages.
                        incomplete=[e for e in entries if e not in done]
                        assert len(incomplete)<=len(failed), (entries,failed)
                        assert all(f['canceled'] for f in failed),failed
                        return done
                    first=timing()
                    first_ok=successful(first,[0])
                    first_bytes=first_ok[0]['decoded']
                    first_failed=len(failed)
                    first_partial=sum(f['encoded_body_bytes'] for f in failed)
                    cdp.send('HeapProfiler.collectGarbage')
                    first_heap=cdp.send('Runtime.getHeapUsage')['usedSize']
                    first_encoded=sum(sizes)
                    all_ids=dom_ids()
                    if MODE=='after':
                        pager=page.get_by_role('navigation',name='動物列表分頁')
                        for n in range(1,7):
                            with page.expect_response(is_catalog,timeout=60000) as next_response:
                                pager.get_by_role('button',name='下一頁').click()
                            rr=next_response.value;assert rr.ok
                            expect(pager.get_by_role('status')).to_have_text(f'第 {n+1} / 7 頁',timeout=60000)
                            expect(cards).to_have_count(12 if n<6 else 8,timeout=60000)
                            all_ids.extend(dom_ids())
                    assert all_ids==ids,(len(all_ids),len(ids))
                    all_timing=timing()
                    all_ok=successful(all_timing,list(range(0,80,12)) if MODE=='after' else [0])
                    all_bytes=sum(t['decoded'] for t in all_ok)
                    cdp.send('HeapProfiler.collectGarbage')
                    final_heap=cdp.send('Runtime.getHeapUsage')['usedSize']
                    records.append(dict(mode=MODE,width=width,trial=trial+1,baseline_heap_bytes=baseline,first_heap_bytes=first_heap,
                       final_heap_bytes=final_heap,first_api_json_bytes=first_bytes,all_api_json_bytes=all_bytes,
                       first_cdp_encoded_bytes=first_encoded,all_cdp_encoded_bytes=sum(sizes),
                       first_transfer_bytes=sum(t['transfer'] for t in first),all_transfer_bytes=sum(t['transfer'] for t in all_timing),
                       first_cancelled=first_failed,all_cancelled=len(failed),
                       first_cancelled_encoded_body_bytes=first_partial,all_cancelled_encoded_body_bytes=sum(f['encoded_body_bytes'] for f in failed),
                       first_render_ms=first_ms,ids_equal=True))
                    print(json.dumps(records[-1]),flush=True)
                finally:context.close()
        browser.close()
    print(json.dumps({'mode':MODE,'summary':{str(w):{k:statistics.median(x[k] for x in records if x['width']==w) for k in ('first_heap_bytes','final_heap_bytes','first_api_json_bytes','all_api_json_bytes','first_cdp_encoded_bytes','all_cdp_encoded_bytes','first_transfer_bytes','all_transfer_bytes','first_render_ms')} for w in (390,1280)}}),flush=True)
if __name__=='__main__':run()
