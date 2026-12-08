"""Disposable photo-heavy SQLite/JSON fixture; not actual app E2E or deployment.

Compare full catalog rows with actual bounded catalog_page/display_item and
photo-bearing vs photo-free schedule_tasks. All images are synthetic noise.
No web server, browser, model, credentials or production database.
"""
import base64
from contextlib import closing
from datetime import date
import gc
from io import BytesIO
import json
from pathlib import Path
import random
import sqlite3
import statistics
import sys
import tempfile
import time
import tracemalloc

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from animal_paging import catalog_page,display_item
from resource_schedule_reads import schedule_tasks
from clip_intake import decode_data_url,preview_photo
from PIL import Image

DAY='2026-12-08'
COUNT=80
MIB=1024*1024

def seed(path):
    rng=random.Random(162)
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript('''CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,species TEXT,breed TEXT,age_months INTEGER,health_status TEXT,vaccinated TEXT,sterilized TEXT,dewormed TEXT,intake_date TEXT,is_active INTEGER,description TEXT,food_grams_per_day REAL,routine_care_hours_per_day REAL,photo_url TEXT);
        CREATE TABLE weekly_tasks(task_id TEXT PRIMARY KEY,animal_id INTEGER,label TEXT,day TEXT,earliest TEXT,staff_id INTEGER,priority INTEGER);''')
        for aid in range(1,COUNT+1):
            with Image.frombytes('RGB',(640,480),rng.randbytes(640*480*3)) as image:
                out=BytesIO();image.save(out,format='JPEG',quality=85)
            photo='data:image/jpeg;base64,'+base64.b64encode(out.getvalue()).decode()
            db.execute('INSERT INTO animals VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(aid,f'fixture-{aid:03}','dog','mixed',12,'healthy','yes','yes','yes','2026-11-01',1,'',300,.5,photo))
            for j in range(3):db.execute('INSERT INTO weekly_tasks VALUES(?,?,?,?,?,?,?)',(f'{aid:03}-{j}',aid,'care',DAY,DAY,1+aid%4,j))

def connect(path):
    db=sqlite3.connect(path);db.row_factory=sqlite3.Row;return db

def render(row):
    d=dict(row);d['stay_days']=(date.fromisoformat(DAY)-date.fromisoformat(d['intake_date'])).days
    return d

def catalog(path,mode,offset=0):
    with closing(connect(path)) as db:
        if mode=='legacy':return [render(r) for r in db.execute('SELECT * FROM animals WHERE is_active=1 ORDER BY id')]
        return catalog_page(db,offset=offset,limit=12,today=date.fromisoformat(DAY),render=lambda r:display_item(render(r),decode_data_url,preview_photo))

def measured(fn):
    gc.collect();tracemalloc.start();start=time.perf_counter()
    try:
        value=fn();ms=(time.perf_counter()-start)*1000;_,peak=tracemalloc.get_traced_memory()
    finally:tracemalloc.stop()
    return value,{'peak_python_mib':round(peak/MIB,3),'ms':round(ms,3)}

def sql_measure(path):
    def read(photo):
        with closing(connect(path)) as db:
            return schedule_tasks(db,[DAY],['care'],include_photo=photo)
    a,am=measured(lambda:read(True));b,bm=measured(lambda:read(False))
    assert [{**r,'photo_url':None} for r in a]==b
    del a,b
    return {'tasks':COUNT*3,'photo_loaded':am,'photo_free':bm}

def main():
    with tempfile.TemporaryDirectory(prefix='resource-read-fixture-') as td:
        path=Path(td)/'fixture.sqlite3';seed(path)
        a=catalog(path,'legacy');pages=[catalog(path,'paged',off) for off in range(0,COUNT,12)]
        assert [r['id'] for r in a]==[r['id'] for p in pages for r in p['items']]
        assert all(len(p['items'])<=12 for p in pages)
        assert all(decode_data_url(r['photo_url']) for p in pages for r in p['items'])
        raw=sum(len(r['photo_url'].encode()) for r in a);thumb=sum(len(r['photo_url'].encode()) for p in pages for r in p['items'])
        size=lambda value:len(json.dumps(value,separators=(',',':')).encode())
        payload={'legacy_full_json_bytes':size(a),'paged_first_json_bytes':size(pages[0]),'paged_all_json_bytes':sum(size(p) for p in pages)}
        del a,pages
        trials=[sql_measure(path) for _ in range(3)]
        summary={mode:{k:statistics.median(t[mode][k] for t in trials) for k in ('peak_python_mib','ms')} for mode in ('photo_loaded','photo_free')}
        result={'scope':'synthetic SQLite/JSON fixture; not React, native model, actual HTTP, production RSS or Render acceptance','animals':COUNT,'tasks':COUNT*3,'all_original_photo_bytes':raw,'all_thumbnail_bytes':thumb,'payload':payload,'schedule_trials':trials,'schedule_median':summary}
        print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
