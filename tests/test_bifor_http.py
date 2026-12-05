"""HTTP contract tests on a disposable SQLite DB; fixture inference only."""
import base64
from contextlib import contextmanager
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
from threading import RLock
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fastapi import FastAPI, Request, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import bifor_http as h
from bifor_gallery import SCHEMA
from bifor_inference import DIMENSION, PREPROCESS
from bifor_retrieval import EmbeddingSpec

MODEL_SHA='a'*64
VECTOR=[1.0]+[0.0]*(DIMENSION-1)
class AnimalInput(BaseModel):
    name:str
    species:str
    intake_date:str
class ReadmitInput(BaseModel):
    intake_date:str
class Fixture:
    spec=EmbeddingSpec('bifor-f2:'+MODEL_SHA,PREPROCESS,DIMENSION)
    def embed(self,crops):return [VECTOR for _ in crops]

def photo():
    f=BytesIO();Image.new('RGB',(48,64),'red').save(f,format='PNG')
    return base64.b64encode(f.getvalue()).decode()

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name);self.path=root/'bifor-demo-test.sqlite3'
        @contextmanager
        def connect():
            db=sqlite3.connect(self.path);db.row_factory=sqlite3.Row
            try:
                with db:yield db
            finally:db.close()
        self.connect=connect
        with connect() as db:
            db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,species TEXT,is_active INTEGER,intake_date TEXT,exit_date TEXT)')
            db.execute('CREATE TABLE animal_stay_history(id INTEGER PRIMARY KEY,animal_id INTEGER,intake_date TEXT)')
            db.execute("INSERT INTO animals VALUES(1,'old','dog',0,'2026-01-01','2026-02-01')")
            db.execute("INSERT INTO animals VALUES(2,'cat','cat',1,'2026-01-01',NULL)")
        def insert(db,a):
            return db.execute("INSERT INTO animals(name,species,is_active,intake_date) VALUES(?,?,1,?)",(a.name,a.species,a.intake_date)).lastrowid
        def readmit(db,i,p):
            db.execute('INSERT INTO animal_stay_history(animal_id,intake_date) SELECT id,intake_date FROM animals WHERE id=?',(i,))
            db.execute('UPDATE animals SET is_active=1,intake_date=?,exit_date=NULL WHERE id=?',(p.intake_date,i))
        def get(i):
            with connect() as db:return dict(db.execute('SELECT * FROM animals WHERE id=?',(i,)).fetchone())
        core=SimpleNamespace(DB=self.path,lock=RLock(),connect=connect,AnimalInput=AnimalInput,
                AnimalReadmitInput=ReadmitInput,insert_animal_in_transaction=insert,readmit_in_transaction=readmit,get_animal=get)
        gallery=root/'gallery.json'
        doc={'schema':SCHEMA,'model_version':Fixture.spec.model_version,'preprocess_version':PREPROCESS,
             'dimension':DIMENSION,'rows':[{'animal_id':1,'image_id':10,'sha256':'b'*64,'source':'fixture',
                       'license':'fixture','verified_by':1,'vector':VECTOR}]}
        gallery.write_text(json.dumps(doc))
        self.env={'SHELTER_DB_PATH':str(self.path),'SHELTER_BIFOR_ENABLED':'1','SHELTER_BIFOR_ISOLATED_ACK':'1',
                  'SHELTER_BIFOR_CHECKPOINT':str(root/'fixture.pth'),'SHELTER_BIFOR_CHECKPOINT_SHA256':MODEL_SHA,
                  'SHELTER_BIFOR_GALLERY':str(gallery),'SHELTER_BIFOR_GALLERY_SHA256':hashlib.sha256(gallery.read_bytes()).hexdigest()}
        env=patch.dict(os.environ,self.env);env.start();self.addCleanup(env.stop)
        mock=patch.object(h,'load_model',return_value=Fixture());mock.start();self.addCleanup(mock.stop)
        app=FastAPI()
        @app.middleware('http')
        async def auth(request:Request,call_next):
            request.state.user_id=int(request.headers.get('x-fixture-user','0'))
            return await call_next(request)
        app.include_router(h.mount(core));self.client=TestClient(app);self.addCleanup(self.client.close)
        self.headers={'x-fixture-user':'1'}
        self.body={'request_key':'r1','animal':{'name':'new','species':'dog','intake_date':'2026-12-05'},
                   'photos':[photo()],'verified_single_dog':True,'source_and_permission':'fixture consent'}
    def check(self,body=None,headers=None):
        return self.client.post('/api/animals/bifor/check-preview',json=body or self.body,headers=headers or self.headers)
    def confirm(self,check_id,**changes):
        body={**self.body,'check_id':check_id,'decision':'new','reason':'human reviewed',**changes}
        return self.client.post('/api/animals/bifor/confirm',json=body,headers=self.headers)
    def test_manager_and_opt_in(self):
        status=self.client.get('/api/animals/bifor/status',headers=self.headers).json()
        self.assertEqual((status['enabled'],status['required']),(True,True))
        with patch.dict(os.environ,{'SHELTER_BIFOR_GALLERY':''}):
            status=self.client.get('/api/animals/bifor/status',headers=self.headers).json()
            self.assertEqual((status['enabled'],status['required']),(False,True))
        with patch.dict(os.environ,{'SHELTER_BIFOR_ENABLED':'0'}):
            status=self.client.get('/api/animals/bifor/status',headers=self.headers).json()
            self.assertEqual((status['enabled'],status['required']),(False,False))
        self.assertEqual(self.check(headers={'x-fixture-user':'2'}).status_code,403)
        with patch.dict(os.environ,{'SHELTER_BIFOR_ENABLED':'0'}):self.assertEqual(self.check().status_code,503)
        with patch.dict(os.environ,{'SHELTER_DB_PATH':'other.sqlite3'}):self.assertEqual(self.check().status_code,503)
    def test_check_and_new_retry(self):
        r=self.check();self.assertEqual(r.status_code,200,r.text)
        d=r.json();self.assertEqual(d['state'],'NEEDS_REVIEW');self.assertEqual(d['candidates'][0]['animal_id'],1)
        self.assertEqual(self.check().json()['check_id'],d['check_id'])
        a=self.confirm(d['check_id']);self.assertEqual(a.status_code,200,a.text)
        b=self.confirm(d['check_id']);self.assertEqual(b.status_code,200,b.text);self.assertEqual(a.json()['animal_id'],b.json()['animal_id'])
        with self.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0],3)
            saved=json.loads(db.execute('SELECT snapshot_json FROM bifor_check_evidence').fetchone()[0])
            self.assertEqual(saved['candidates'][0]['similarity'],1.0)
        self.assertEqual(self.check({**self.body,'request_key':'r2'}).status_code,503)
    def test_readmit_preserves_identity(self):
        key=self.check().json()['check_id']
        r=self.confirm(key,decision='existing',existing_id=1);self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['animal_id'],1)
        with self.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0],2)
            self.assertEqual(db.execute('SELECT animal_id FROM animal_stay_history').fetchone()[0],1)
    def test_stale_and_tampered_payload(self):
        key=self.check().json()['check_id']
        self.assertEqual(self.confirm(key,animal={**self.body['animal'],'name':'changed'}).status_code,409)
        self.assertEqual(self.confirm(key,decision='existing',existing_id=2).status_code,409)
        with self.connect() as db:db.execute("UPDATE animals SET name='changed' WHERE id=1")
        self.assertEqual(self.confirm(key).status_code,409)
    def test_invalid_inputs_and_gallery(self):
        self.assertEqual(self.check({**self.body,'verified_single_dog':False}).status_code,422)
        self.assertEqual(self.check({**self.body,'photos':['bad']}).status_code,422)
        self.assertEqual(self.check({**self.body,'photos':[photo(),photo()]}).status_code,422)
        with patch.dict(os.environ,{'SHELTER_BIFOR_GALLERY_SHA256':'0'*64}):self.assertEqual(self.check().status_code,503)
    def test_no_model_fallback(self):
        with patch.object(h,'load_model',side_effect=RuntimeError('unavailable')):
            self.assertEqual(self.check().status_code,503)
        with self.connect() as db:self.assertFalse(db.execute("SELECT 1 FROM sqlite_master WHERE name='bifor_intake_checks'").fetchone())

if __name__=='__main__':unittest.main()
