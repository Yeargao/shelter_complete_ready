import sqlite3
from contextlib import closing
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from adoption_paging import BrowsePage
from adoption_snapshot import RevisionWatch, SnapshotStore, SnapshotExpired, SnapshotCapacity, session_key

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.db=Path(self.temp.name)/'fixture.sqlite3'
        with closing(sqlite3.connect(self.db)) as c, c:c.execute('CREATE TABLE animals(id INTEGER)')
        self.t=0;self.store=SnapshotStore(clock=lambda:self.t);self.addCleanup(self.store.close)
        self.owner=session_key('Bearer one')
    def rows(self):
        return {'recommendations':[{'animal_id':i,'health':'healthy' if i%2 else 'injured','visual_score':1-i/100} for i in range(1,36)]}
    def put(self,owner=None,rows=None,refs=None,store=None):
        watch=RevisionWatch(self.db)
        try:
            token=(store or self.store).publish(owner or self.owner,watch,rows or self.rows(),refs if refs is not None else {i:SimpleNamespace(source='showcase',key=str(i),animal_id=i,sha256='a'*64) for i in range(1,36)})
        finally:
            if not watch.retained:watch.close()
        return token
    def page(self,token,**kwargs):
        return self.store.page(token,self.owner,self.db,BrowsePage(**kwargs),lambda p:f'photo-{p.key}')
    def write(self):
        with closing(sqlite3.connect(self.db)) as c, c:c.execute('INSERT INTO animals VALUES(1)')
    def test_full_order_and_only_page_photos(self):
        token=self.put();fn=Mock(return_value='photo')
        result=self.store.page(token,self.owner,self.db,BrowsePage(offset=12),fn)
        self.assertEqual([r['animal_id'] for r in result['recommendations']],list(range(13,25)))
        self.assertEqual(fn.call_count,12);self.assertEqual(result['page']['total'],35)
        self.assertNotIn('photo_preview',self.store.entries[token].metadata)
    def test_filter_after_ranking(self):
        token=self.put();result=self.page(token,offset=12,display_filters={'health':'healthy'})
        self.assertEqual([r['rank'] for r in result['recommendations']],[25,27,29,31,33,35])
        self.assertEqual(result['page']['total'],18)
    def test_session_isolation(self):
        token=self.put();fn=Mock()
        with self.assertRaises(SnapshotExpired):self.store.page(token,session_key('Bearer two'),self.db,BrowsePage(),fn)
        fn.assert_not_called();self.assertEqual(self.page(token)['page']['total'],35)
    def test_expiry(self):
        token=self.put();self.t=300
        with self.assertRaises(SnapshotExpired):self.page(token)
        self.assertFalse(self.store.entries)
    def test_db_change(self):
        token=self.put();self.write()
        with self.assertRaises(SnapshotExpired):self.page(token)
    def test_change_during_photo_read(self):
        token=self.put();fn=Mock(side_effect=lambda p:self.write())
        with self.assertRaises(SnapshotExpired):self.store.page(token,self.owner,self.db,BrowsePage(limit=1),fn)
        self.assertNotIn(token,self.store.entries)
    def test_photo_failure_after_db_change_expires(self):
        token=self.put()
        def broken(photo):
            self.write();raise OSError('missing photo')
        with self.assertRaises(SnapshotExpired):self.store.page(token,self.owner,self.db,BrowsePage(limit=1),broken)
        self.assertNotIn(token,self.store.entries)
    def test_discard_only_owner(self):
        token=self.put();self.store.discard(token,session_key('Bearer two'));self.assertIn(token,self.store.entries)
        self.store.discard(token,self.owner);self.assertNotIn(token,self.store.entries)
    def test_change_during_rank_rejects_publish(self):
        watch=RevisionWatch(self.db)
        try:
            self.write()
            with self.assertRaises(SnapshotExpired):self.store.publish(self.owner,watch,self.rows(),{})
        finally:watch.close()
    def test_lru_and_capacity(self):
        first=self.put();second=self.put();self.page(first);third=self.put()
        self.assertEqual(set(self.store.entries),{first,third})
        with self.assertRaises(SnapshotExpired):self.page(second)
    def test_size_limit(self):
        store=SnapshotStore(max_bytes=10);self.addCleanup(store.close)
        with self.assertRaises(SnapshotCapacity):self.put(store=store)
    def test_row_limit(self):
        store=SnapshotStore(max_rows=1);self.addCleanup(store.close)
        with self.assertRaises(SnapshotCapacity):self.put(store=store)
    def test_forbidden_photo(self):
        with self.assertRaises(ValueError):self.put(refs={1:SimpleNamespace(source='task',key='1',animal_id=1,sha256='a'*64)})
    def test_missing_photo(self):
        token=self.put(refs={});self.assertTrue(all(r['photo_preview'] is None for r in self.page(token)['recommendations']))
    def test_replacement_of_db(self):
        token=self.put();replacement=self.db.with_name('new.sqlite3')
        with closing(sqlite3.connect(replacement)) as c, c:c.execute('CREATE TABLE animals(id INTEGER)')
        if sys.platform == 'win32':
            # Win32 SQLite handles deny replacement until the watcher releases its handle.
            with self.assertRaises(PermissionError):
                replacement.replace(self.db)
            self.store.entries[token].watch.close()
        replacement.replace(self.db)
        with self.assertRaises(SnapshotExpired):self.page(token)
    def test_other_sidecar_write_does_not_invalidate(self):
        token=self.put()
        with closing(sqlite3.connect(self.db.with_name('sidecar.sqlite3'))) as c,c:c.execute('CREATE TABLE scores(id INTEGER)')
        self.assertEqual(self.page(token)['page']['total'],35)

if __name__=='__main__':unittest.main(verbosity=2)
