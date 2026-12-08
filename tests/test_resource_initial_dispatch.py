from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_initial_dispatch import InitialDispatch,DispatchConflict,DispatchCapacity

class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.rev='r1';self.t=0;self.g=InitialDispatch(clock=lambda:self.t,max_sessions=4,ttl=100)
        self.build=Mock(return_value={'solver_status':'FEASIBLE','plan_id':'plan','changes':[{'task_id':'a'}]})
        self.apply=Mock(side_effect=self.commit)
    def revision(self):return self.rev
    def commit(self,p):self.rev='r2';return self.rev
    def preview(self,s='a',day='day'):return self.g.preview(s,day,self.revision,self.build)
    def execute(self,s='a',p='plan'):return self.g.apply(s,p,self.revision,self.apply)
    def test_same_session_once(self):
        self.assertEqual(self.preview(),self.preview());self.assertEqual(self.build.call_count,1)
    def test_concurrent_sessions_share_plan(self):
        with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(self.preview,['a','b','c','d']))
        self.assertEqual(self.build.call_count,1);self.assertTrue(all(x==results[0] for x in results))
    def test_shared_apply_once_and_post_revision_reuse(self):
        self.preview('a');self.preview('b');self.assertTrue(self.execute('a')['changed']);self.assertFalse(self.execute('b')['changed'])
        self.assertEqual(self.preview('c'),{'initial_status':'completed'});self.assertEqual(self.apply.call_count,1);self.assertEqual(self.build.call_count,1)
    def test_no_apply_without_membership_or_wrong_plan(self):
        self.preview()
        for s,p in [('other','plan'),('a','wrong')]:
            with self.assertRaises(DispatchConflict):self.execute(s,p)
        self.apply.assert_not_called()
    def test_stale_apply_denied(self):
        self.preview();self.rev='r3'
        with self.assertRaises(DispatchConflict):self.execute()
        self.apply.assert_not_called()
    def test_new_revision_new_session(self):
        self.preview();self.execute();self.rev='r3';self.preview('b');self.assertEqual(self.build.call_count,2)
        with self.assertRaises(DispatchConflict):self.preview('a')
    def test_no_change(self):
        self.build.return_value={'solver_status':'NO_CHANGE','plan_id':None,'changes':[]}
        self.assertEqual(self.preview(),{'initial_status':'completed'});self.assertEqual(self.preview('b'),{'initial_status':'completed'});self.build.assert_called_once();self.apply.assert_not_called()
    def test_failure_no_same_session_retry(self):
        self.build.side_effect=ValueError('failed')
        with self.assertRaises(ValueError):self.preview()
        with self.assertRaises(DispatchConflict):self.preview()
        self.build.assert_called_once()
    def test_revision_change_during_build(self):
        def build():self.rev='changed';return {'solver_status':'FEASIBLE','changes':[]}
        self.build.side_effect=build
        with self.assertRaises(DispatchConflict):self.preview()
    def test_capacity_fail_closed_and_expire(self):
        for s in 'abcd':self.preview(s)
        with self.assertRaises(DispatchCapacity):self.preview('e')
        self.t=100;self.preview('e');self.assertEqual(len(self.g.sessions),1)
    def test_failed_apply_no_retry(self):
        self.preview();self.apply.side_effect=ValueError('fail')
        with self.assertRaises(ValueError):self.execute()
        with self.assertRaises(DispatchConflict):self.execute()
        self.apply.assert_called_once()
if __name__=='__main__':unittest.main(verbosity=2)
