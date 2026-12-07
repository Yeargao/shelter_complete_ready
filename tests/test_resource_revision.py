import sys
from pathlib import Path
import hashlib
import json
import sqlite3
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_revision import update_rows_digest

class RevisionTests(unittest.TestCase):
    def compare(self,rows):
        old=hashlib.sha256(json.dumps([dict(r) for r in rows],sort_keys=True,default=str).encode()).digest()
        new=hashlib.sha256();update_rows_digest(new,iter(rows));self.assertEqual(new.digest(),old)
    def test_empty(self):self.compare([])
    def test_unicode_and_values(self):self.compare([{'z':None,'a':'中文😀','b':b'\x00','c':1.2},{'z':False,'a':'a\\b\n'}])
    def test_large_photos(self):self.compare([{'id':i,'photo_url':'data:image/jpeg;base64,'+'A'*200000} for i in range(20)])
    def test_multiple_tables_exact(self):
        with sqlite3.connect(':memory:') as db:
            db.row_factory=sqlite3.Row
            db.execute('CREATE TABLE a(id INTEGER,p TEXT)');db.execute('CREATE TABLE b(x BLOB)')
            db.executemany('INSERT INTO a VALUES(?,?)',[(i,str(i)) for i in range(10)])
            db.execute('INSERT INTO b VALUES(?)',(b'x',))
            old=hashlib.sha256();new=hashlib.sha256()
            for table in ('a','b'):
                sql='SELECT * FROM '+table+' ORDER BY rowid'
                old.update(json.dumps([dict(r) for r in db.execute(sql)],sort_keys=True,default=str).encode())
                update_rows_digest(new,db.execute(sql))
            for h in (old,new):h.update(b'2026-12-08')
            self.assertEqual(new.hexdigest(),old.hexdigest())
    def test_each_row_serialized_before_next(self):
        events=[]
        class Digest:
            def update(self,data):events.append(data)
        def stream():
            yield {'a':1};self.assertEqual(events[-1],b'{"a": 1}');yield {'a':2}
        update_rows_digest(Digest(),stream())
        self.assertEqual(b''.join(events),b'[{"a": 1}, {"a": 2}]')

if __name__=='__main__':unittest.main(verbosity=2)
