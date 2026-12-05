import sqlite3
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import bifor_intake as b

class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY, name TEXT)')
        self.db.execute("INSERT INTO animals VALUES(1,'existing')")
        b.initialize(self.db);self.db.commit()
        self.payload={'species':'dog','name':'new'}
    def tearDown(self): self.db.close()
    def revision(self,db): return str(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0])
    def record(self,**kwargs):
        d=dict(user_id=1,request_key='r1',payload=self.payload,gallery_revision='1',model_version='fixture',candidate_ids=[1]);d.update(kwargs)
        return b.record_check(self.db,**d)
    def writer(self,db,payload,existing_id):
        if existing_id is not None:return existing_id
        return db.execute('INSERT INTO animals(name) VALUES(?)',(payload['name'],)).lastrowid
    def confirm(self,key,**kwargs):
        d=dict(user_id=1,check_id=key,payload=self.payload,decision='new',existing_id=None,reason='reviewed',current_revision=self.revision,current_model='fixture',write_intake=self.writer);d.update(kwargs)
        return b.confirm(self.db,**d)
    def test_idempotent_new(self):
        key=self.record();self.assertEqual(self.record(),key)
        self.assertEqual(self.confirm(key),2);self.assertEqual(self.confirm(key),2)
        self.assertEqual(self.revision(self.db),'2')
        with self.assertRaises(b.CheckConflict):self.confirm(key,reason='different')
    def test_existing_requires_reviewed_candidate(self):
        key=self.record()
        with self.assertRaises(b.CheckConflict):self.confirm(key,decision='existing',existing_id=2)
        self.assertEqual(self.confirm(key,decision='existing',existing_id=1),1)
        self.assertEqual(self.revision(self.db),'1')
    def test_stale_or_changed_payload(self):
        key=self.record()
        for args in ({'payload':{'name':'other'}},{'current_model':'other'},{'current_revision':lambda db:'2'}):
            with self.assertRaises(b.CheckConflict):self.confirm(key,**args)
        self.assertEqual(self.revision(self.db),'1')
    def test_expiry(self):
        with patch.object(b,'_now',return_value=100):key=self.record(ttl_seconds=1)
        with patch.object(b,'_now',return_value=101),self.assertRaises(b.CheckConflict):self.confirm(key)
    def test_permissions_and_key_reuse(self):
        with self.assertRaises(PermissionError):self.record(user_id=2)
        key=self.record()
        with self.assertRaises(PermissionError):self.confirm(key,user_id=2)
        with self.assertRaises(b.CheckConflict):self.record(candidate_ids=[])
    def test_rollback(self):
        key=self.record()
        def broken(db,payload,existing_id):
            self.writer(db,payload,existing_id);raise RuntimeError('failure')
        with self.assertRaises(RuntimeError):self.confirm(key,write_intake=broken)
        self.assertEqual(self.revision(self.db),'1');self.assertEqual(self.confirm(key),2)
    def test_concurrent_snapshot_invalidated(self):
        a=self.record();c=self.record(request_key='r2');self.confirm(a)
        with self.assertRaises(b.CheckConflict):self.confirm(c)
    def test_no_automatic_decision_on_empty_gallery(self):
        key=self.record(candidate_ids=[])
        self.assertEqual(self.db.execute('SELECT state FROM bifor_intake_checks').fetchone()[0],'NEEDS_REVIEW')
        with self.assertRaises(b.CheckConflict):self.confirm(key,decision='existing',existing_id=1)

if __name__=='__main__':unittest.main()
