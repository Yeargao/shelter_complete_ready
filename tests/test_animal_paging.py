import sqlite3
import sys
from datetime import date
from pathlib import Path
from unittest import TestCase,main
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from animal_paging import catalog_page,display_item

class AnimalPagingTests(TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:'); self.db.row_factory=sqlite3.Row
        self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,description TEXT,species TEXT,health_status TEXT,intake_date TEXT,is_active INTEGER,photo_url TEXT)')
        self.db.executemany('INSERT INTO animals VALUES(?,?,?,?,?,?,?,?)',[(i,f'dog{i}','target' if i>=20 else 'other','dog' if i%2 else 'cat','healthy' if i%3 else 'injured','2026-01-01' if i%2 else '2026-11-01',int(i!=36),'data:image/jpeg;base64,'+'a'*4096) for i in range(1,37)])
        self.render=Mock(side_effect=lambda row:row['id'])
    def page(self,**kwargs):return catalog_page(self.db,today=date(2026,12,1),render=self.render,**kwargs)
    def test_page_only_full_rows(self):
        statements=[];self.db.set_trace_callback(statements.append)
        result=self.page(offset=12)
        self.assertEqual(result,{'items':list(range(13,25)),'total':35,'offset':12,'limit':12})
        self.assertEqual(self.render.call_count,12)
        self.assertEqual(sum(s.startswith('SELECT * FROM animals') for s in statements),12)
        self.assertTrue(all('WHERE id=' in s for s in statements if s.startswith('SELECT *')))
    def test_filter_before_page(self):
        result=self.page(q='target',species='dog',health='healthy',limit=3)
        self.assertEqual(result['items'],[23,25,29]);self.assertEqual(result['total'],5)
    def test_stay_sort_and_filter(self):
        result=self.page(stay=60,sort='stay',limit=4)
        self.assertEqual(result['items'],[1,3,5,7]);self.assertEqual(result['total'],18)
    def test_intake_sort(self):self.assertEqual(self.page(sort='intake',limit=4)['items'],[2,4,6,8])
    def test_health_sort(self):self.assertEqual(self.page(sort='health',limit=4)['items'],[3,6,9,12])
    def test_task_subset_and_last_page(self):
        result=self.page(allowed_ids={1,21,33,35,36},offset=100,limit=2)
        self.assertEqual(result,{'items':[33,35],'total':4,'offset':2,'limit':2})
    def test_empty(self):self.assertEqual(self.page(q='not-found')['items'],[]);self.render.assert_not_called()
    def test_valid_partial_offset(self):
        self.assertEqual(self.page(offset=34)['items'],[35])
    def test_beyond_old_1000_limit(self):
        self.db.executemany('INSERT INTO animals VALUES(?,?,?,?,?,?,?,?)',[(i,f'dog{i}','late','dog','healthy','2026-01-01',1,'data:image/jpeg;base64,raw') for i in range(37,1201)])
        result=self.page(offset=1188)
        self.assertEqual(result['total'],1199);self.assertEqual(result['items'],list(range(1190,1201)))
        self.assertEqual(self.render.call_count,11)
    def test_invalid(self):
        for kwargs in ({'limit':0},{'limit':25},{'offset':-1},{'stay':-1},{'sort':'id;DROP TABLE animals'}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):self.page(**kwargs)
    def test_preview_does_not_forward_original(self):
        decode=Mock(return_value=b'raw');preview=Mock(return_value='small');row={'id':1,'photo_url':'data:image/jpeg;base64,original','description':'not needed'}
        item=display_item(row,decode,preview)
        self.assertEqual(item['photo_url'],'small');self.assertNotIn('description',item);self.assertFalse(item['photo_preview_unavailable'])
        self.assertEqual(row['photo_url'],'data:image/jpeg;base64,original')
    def test_bad_preview_and_external_url(self):
        decode=Mock(side_effect=ValueError('bad'));preview=Mock()
        bad=display_item({'photo_url':'data:image/jpeg;base64,invalid'},decode,preview)
        self.assertIsNone(bad['photo_url']);self.assertTrue(bad['photo_preview_unavailable']);preview.assert_not_called()
        decode.reset_mock();external=display_item({'photo_url':'https://example.invalid/p.jpg'},decode,preview)
        self.assertEqual(external['photo_url'],'https://example.invalid/p.jpg');decode.assert_not_called()

if __name__=='__main__':main()
