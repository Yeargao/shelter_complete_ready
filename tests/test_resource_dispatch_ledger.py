"""Actual process/restart tests, only a disposable derived SQLite ledger."""
from multiprocessing import get_context
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_dispatch_ledger import DurableDispatch
from resource_initial_dispatch import DispatchConflict,DispatchCapacity,DispatchRegistry

PLAN={'solver_status':'FEASIBLE','plan_id':'plan','changes':[{'task_id':'a'}]}
DAY='2026-12-08'

def crash(path,mode,ready=None,release=None):
    g=DurableDispatch(path)
    if mode=='pending':g.preview('a',DAY,lambda:'r1',lambda:os._exit(23))
    if mode=='applying':g.apply('a','plan',lambda:'r1',lambda p:os._exit(24))
    if mode=='busy':
        def build():
            ready.set()
            if not release.wait(5):raise RuntimeError('fixture timed out')
            return PLAN
        g.preview('a',DAY,lambda:'r1',build)

@unittest.skipUnless(os.name in ('nt','posix'),'requires an OS file lock')
class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'derived.sqlite3';self.build=Mock(return_value=PLAN)
        self.rev='r1';self.ctx=get_context('spawn')
    def g(self):return DurableDispatch(self.path)
    def preview(self,owner='a'):return self.g().preview(owner,DAY,lambda:self.rev,self.build)
    def commit(self,p):self.rev='r2';return self.rev
    def apply(self,owner='a'):return self.g().apply(owner,'plan',lambda:self.rev,self.commit)
    def run_crash(self,mode,code):
        p=self.ctx.Process(target=crash,args=(self.path,mode));p.start();p.join(8)
        if p.is_alive():p.kill();p.join();self.fail('fixture process did not exit')
        self.assertEqual(p.exitcode,code)
    def test_restart_shares_one_plan(self):
        self.assertEqual(self.preview(),self.preview('b'));self.build.assert_called_once()
        self.assertTrue(self.apply()['changed']);self.assertFalse(self.apply('b')['changed'])
        self.assertEqual(self.preview('c'),{'initial_status':'completed'})
    def test_wrong_owner_denied_after_restart(self):
        self.preview()
        with self.assertRaises(DispatchConflict):self.apply('b')
    def test_crash_during_preview_blocks_same_revision(self):
        self.run_crash('pending',23)
        for owner in ('a','b'):
            with self.assertRaises(DispatchConflict):self.preview(owner)
        self.build.assert_not_called()
        self.rev='r2';self.preview('c');self.build.assert_called_once()
    def test_crash_during_apply_blocks_new_revision(self):
        self.preview();self.run_crash('applying',24)
        self.rev='r2'
        with self.assertRaises(DispatchConflict):self.preview('b')
        with self.assertRaises(DispatchConflict):self.apply()
        self.build.assert_called_once()
    def test_process_contention_and_release(self):
        ready=self.ctx.Event();release=self.ctx.Event();p=self.ctx.Process(target=crash,args=(self.path,'busy',ready,release));p.start()
        try:
            self.assertTrue(ready.wait(5))
            with self.assertRaises(DispatchCapacity):self.preview('b')
        finally:
            release.set();p.join(8)
            if p.is_alive():p.kill();p.join()
        self.assertEqual(p.exitcode,0);self.preview('b');self.build.assert_not_called()
    @unittest.skipUnless(os.name == "posix", "POSIX file mode; Windows inherits directory ACL")
    def test_sidecar_permissions(self):
        self.preview();self.assertEqual(self.path.stat().st_mode&0o777,0o600)
    def test_corrupt_sidecar_fails_closed(self):
        self.path.write_bytes(b'invalid sqlite')
        with self.assertRaises(DispatchCapacity):self.preview()
        self.build.assert_not_called()
    def test_symlink_refusal(self):
        other=Path(self.tmp.name)/'business.sqlite3';other.write_bytes(b'not ours')
        try:self.path.symlink_to(other)
        except OSError as exc:
            if os.name == 'nt' and getattr(exc, 'winerror', None) == 1314:
                self.skipTest('Windows does not grant symlink creation in this session')
            raise
        with self.assertRaises(DispatchCapacity):self.preview()
        self.assertEqual(other.read_bytes(),b'not ours')
    def test_context_does_not_share_across_database_copies(self):
        a=Path(self.tmp.name)/'a.sqlite3';b=Path(self.tmp.name)/'b.sqlite3';a.touch();b.touch()
        registry=DispatchRegistry()
        first=registry.for_database(a);first.preview('a',DAY,lambda:'r1',self.build)
        self.assertIs(registry.for_database(a),first)
        second=registry.for_database(b);second.preview('b',DAY,lambda:'r1',self.build)
        self.assertIsNot(first,second);self.assertEqual(self.build.call_count,2)
    def test_replaced_database_refuses_old_sidecar(self):
        a=Path(self.tmp.name)/'business.sqlite3';a.touch();replacement=Path(self.tmp.name)/'replacement.sqlite3';replacement.touch()
        registry=DispatchRegistry();registry.for_database(a,durable=True).preview('a',DAY,lambda:'r1',self.build)
        replacement.replace(a)
        with self.assertRaises(DispatchCapacity):registry.for_database(a,durable=True).preview('b',DAY,lambda:'r1',self.build)
        self.build.assert_called_once()
    def test_no_retry_after_ambiguous_callback_error(self):
        self.preview()
        def fail(_):self.rev='r2';raise RuntimeError('receipt lost')
        with self.assertRaises(RuntimeError):self.g().apply('a','plan',lambda:self.rev,fail)
        with self.assertRaises(DispatchConflict):self.preview('b')
        self.build.assert_called_once()

if __name__=='__main__':unittest.main(verbosity=2)
