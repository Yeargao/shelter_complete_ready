from concurrent.futures import ThreadPoolExecutor
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_translation_cache import TranslationCache

class TranslationTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
        (self.root/'translation').mkdir();(self.root/'translation/verified.json').write_text('model1');(self.root/'text_manifest.json').write_text('text1')
        self.t=0;self.cache=TranslationCache(capacity=2,ttl=10,clock=lambda:self.t)
        self.run=Mock(return_value=['a brown dog']);self.verify=Mock();self.prompt=lambda text:text
    def get(self,q='狗',version='v1',preprocess='p1'):
        return self.cache.get(self.root,q,version,preprocess,self.run,self.verify,self.prompt)
    def test_hit_verifies_assets(self):
        self.assertEqual(self.get(),self.get());self.assertEqual(self.run.call_count,1);self.verify.assert_called_once_with(self.root)
    def test_version_preprocess_and_query(self):
        self.get();self.get('貓');self.get(version='v2');self.get(version='v2',preprocess='p2');self.assertEqual(self.run.call_count,4)
    def test_manifest_change(self):
        self.get();(self.root/'text_manifest.json').write_text('text2');self.get();self.assertEqual(self.run.call_count,2)
    def test_missing_asset_hit_fails_closed(self):
        self.get();self.verify.side_effect=OSError('missing model')
        with self.assertRaises(OSError):self.get()
        self.assertFalse(self.cache.entries)
    def test_worker_failure_not_cached(self):
        self.run.side_effect=ValueError('bad')
        with self.assertRaises(ValueError):self.get()
        self.assertFalse(self.cache.entries)
    def test_capacity_and_ttl(self):
        self.get();self.get('貓');self.get('黑狗');self.assertEqual(len(self.cache.entries),2)
        self.get();self.assertEqual(self.run.call_count,4);self.t=10;self.get();self.assertEqual(self.run.call_count,5)
    def test_concurrent_same_key_one_worker(self):
        with ThreadPoolExecutor(max_workers=4) as pool:self.assertEqual(list(pool.map(lambda _:self.get(),range(8))),['a brown dog']*8)
        self.assertEqual(self.run.call_count,1)
    def test_manifest_changed_during_worker(self):
        def work(*args):
            (self.root/'translation/verified.json').write_text('model2');return ['dog']
        self.run.side_effect=work
        with self.assertRaises(ValueError):self.get()
        self.assertFalse(self.cache.entries)
if __name__=='__main__':unittest.main(verbosity=2)
