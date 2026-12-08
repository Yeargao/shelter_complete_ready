from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
import os
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_schedule_coalesce import SolveCoalescer,SolveBusy,scope_key

class CoalesceTests(unittest.TestCase):
    def setUp(self):
        self.t=0;self.c=SolveCoalescer(clock=lambda:self.t,capacity=2,ttl=30,wait_seconds=.2)
        self.compute=Mock(return_value=([{'task_id':'x','after':(1,'2026-12-08',36)}],'FEASIBLE',{'phases':[]}))
    def test_cross_intent_reuse_but_not_plan_or_mutation(self):
        a=self.c.get('v1','automatic',self.compute);a[0][0]['after']=None
        b=self.c.get('v1','manual',self.compute)
        self.assertEqual(b[0][0]['after'],(1,'2026-12-08',36));self.assertEqual(self.compute.call_count,1)
        self.c.get('v1','manual',self.compute);self.assertEqual(self.compute.call_count,2)
    def test_manual_repeat_recomputes(self):
        self.c.get('v1','manual',self.compute);self.c.get('v1','manual',self.compute);self.assertEqual(self.compute.call_count,2)
    def test_revision_and_expiry(self):
        self.c.get('v1','automatic',self.compute);self.c.get('v2','manual',self.compute)
        self.t=31;self.c.get('v1','manual',self.compute);self.assertEqual(self.compute.call_count,3)
    def test_no_failure_cache(self):
        with self.assertRaises(ValueError):self.c.get('v1','automatic',Mock(side_effect=ValueError('bad')))
        self.c.get('v1','manual',self.compute);self.compute.assert_called_once()
    def test_no_unknown_cache(self):
        f=Mock(return_value=([],'UNKNOWN',{}));self.c.get('v1','automatic',f);self.c.get('v1','manual',f);self.assertEqual(f.call_count,2)
    def test_bound(self):
        self.c.max_bytes=1;self.c.get('v1','automatic',self.compute);self.c.get('v1','manual',self.compute);self.assertEqual(self.compute.call_count,2)
    def test_unserializable_diagnostic_not_cached_or_lost(self):
        f=Mock(return_value=([],'FEASIBLE', {'metric': float('inf')}))
        self.assertEqual(self.c.get('v1','automatic',f)[1],'FEASIBLE')
        self.c.get('v1','manual',f);self.assertEqual(f.call_count,2)
    def test_concurrent_cross_intent(self):
        entered=threading.Event();release=threading.Event()
        def build():entered.set();release.wait(2);return self.compute()
        with ThreadPoolExecutor(max_workers=2) as pool:
            a=pool.submit(self.c.get,'v1','automatic',build);self.assertTrue(entered.wait(1))
            b=pool.submit(self.c.get,'v1','manual',build)
            deadline=time.monotonic()+.1
            while self.c.waiters==0 and time.monotonic()<deadline:time.sleep(.001)
            self.assertEqual(self.c.waiters,1);release.set();self.assertEqual(a.result(),b.result())
        self.compute.assert_called_once()
    def test_wait_timeout_does_not_cancel_owner(self):
        entered=threading.Event();release=threading.Event()
        def build():entered.set();release.wait(2);return self.compute()
        with ThreadPoolExecutor(max_workers=2) as pool:
            a=pool.submit(self.c.get,'v1','automatic',build);self.assertTrue(entered.wait(1))
            try:
                with self.assertRaises(SolveBusy):self.c.get('v1','manual',build)
            finally:release.set()
            a.result()
        self.assertEqual(self.c.waiters,0);self.compute.assert_called_once()
    def test_key_exact_inputs_and_db_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'a';p.touch();q=Path(tmp)/'b';q.touch()
            d='2026-12-08';t=dict(task_id='x',quarters=1,state='pending',locked=0,staff_id=None,day=None,start=None,is_active=True,earliest=d,skill='care',due=d,priority=1,reason=None,animal_name='x',label='care')
            def key(path=p,rev='r1',task=t,policy='coverage_first'):
                return scope_key(path,rev,[task],{1:{}},{(1,d):dict(attending=True,skills=['care'])},[d],today=date.fromisoformat(d),windows=lambda s:[(36,40)],daily_limit=lambda s:4,policy=policy,time_limit=None,diagnostics={})
            base=key();self.assertEqual(base,key(task={**t,'photo_url':'not included'}))
            for other in [key(q),key(rev='r2'),key(task={**t,'locked':1}),key(policy='urgent_first')]:self.assertNotEqual(base,other)
            with patch.dict(os.environ,{'SHELTER_SOLVER_TOTAL_SECONDS':'123'}):self.assertNotEqual(base,key())

if __name__=='__main__':unittest.main(verbosity=2)
