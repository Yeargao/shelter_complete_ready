"""Bridge contract tests; no native model is substituted in application code."""
from datetime import date
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import Mock,patch
from fastapi import HTTPException
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_solver_bridge import solve,reserve_bytes

class MemoryUnavailable(RuntimeError):pass

class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.day=date(2026,12,8);self.core=Mock(return_value=([],'FEASIBLE'))
        self.worker=Mock(return_value=[{'changes':[],'status':'FEASIBLE','diagnostics':{'phases':[]}}])
        self.today=Mock(return_value=self.day)
        self.diag={'scope':'global'}
        self.opts=dict(core=self.core,run_worker=self.worker,memory_error=MemoryUnavailable,enabled=True,
                       today=self.today,placement=lambda t:None,fixed_task=lambda t:False,eligible=lambda t,s,d:True,
                       windows=lambda s:[],daily_limit=lambda s:0,tasks=[],workers={},shifts={},days=[self.day.isoformat()],diagnostics=self.diag)
    def call(self,**kw):return solve(**{**self.opts,**kw})
    def test_disabled_uses_original_core(self):
        self.assertEqual(self.call(enabled=False),([], 'FEASIBLE'));self.core.assert_called_once();self.worker.assert_not_called()
        self.assertIs(self.core.call_args.kwargs['today'],self.today)
    @patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'128'})
    def test_enabled_worker_result(self):
        self.assertEqual(self.call(),([], 'FEASIBLE'));self.core.assert_not_called()
        self.assertEqual(self.worker.call_args.args[0],'schedule');self.assertEqual(self.diag,{'scope':'global','phases':[]})
    def test_missing_or_invalid_reserve_refuses_launch(self):
        for raw in ('','0','NaN','-1'):
            with self.subTest(raw=raw),patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':raw}),self.assertRaises(HTTPException) as exc:self.call()
            self.assertEqual(exc.exception.status_code,503)
        self.worker.assert_not_called();self.core.assert_not_called()
    @patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'128'})
    def test_worker_failure_no_fallback(self):
        self.worker.side_effect=MemoryUnavailable('pressure')
        with self.assertRaises(HTTPException) as exc:self.call()
        self.assertEqual(exc.exception.status_code,503);self.core.assert_not_called()
    @patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'128'})
    def test_date_change_fails_closed(self):
        self.today.side_effect=[self.day,date(2026,12,9)]
        with self.assertRaises(HTTPException) as exc:self.call()
        self.assertEqual(exc.exception.status_code,409)
    @patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'128'})
    def test_http_error_preserved(self):
        self.worker.return_value=[{'http_error':409,'detail':'fixed'}]
        with self.assertRaises(HTTPException) as exc:self.call()
        self.assertEqual((exc.exception.status_code,exc.exception.detail),(409,'fixed'))
    @patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'128'})
    def test_malformed_envelope(self):
        for value in (None,[],[None],[{'changes':[],'status':'FAKE','diagnostics':{}}]):
            self.worker.return_value=value
            with self.subTest(value=value),self.assertRaises(HTTPException) as exc:self.call()
            self.assertEqual(exc.exception.status_code,503)
    def test_reserve_bytes(self):self.assertEqual(reserve_bytes('128',1024*1024),128*1024*1024)

if __name__=='__main__':unittest.main(verbosity=2)
