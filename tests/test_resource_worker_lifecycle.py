"""Actual OS process lifecycle through existing supervisor, synthetic worker.
Memory measurements are deliberately injected; not a native-model benchmark.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import low_memory_runtime as runtime

FIXTURE='''import json,os,sys,time
from pathlib import Path
p=Path(sys.argv[2]);r=json.loads((p/'request.json').read_text())
if r['mode']=='sleep':time.sleep(15)
if r['mode']=='error':
    (p/'result.json').write_text(json.dumps({'error':'FixtureError'}));sys.exit(7)
if r['mode']=='oversize':
    (p/'result.json').write_bytes(b'x'*(2*1024*1024+1));sys.exit(0)
(p/'result.json').write_text(json.dumps({'values':[{'phase':os.environ.get('SHELTER_SOLVER_PHASE_SECONDS'),'secret':os.environ.get('SHELTER_AUTH_SECRET')}],'batches':[1]}))
'''

@unittest.skipUnless(sys.platform.startswith('linux'),'Linux worker supervisor')
class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name);(root/'low_memory_worker.py').write_text(FIXTURE)
        # Keep the synthetic entry point and supply the real source files
        # hashed by the queue before supervisor admission.
        for name in ('resource_solver_core.py','resource_solver_transport.py'):
            shutil.copyfile(runtime.ROOT / name, root / name)
        runtime._worker_source_revision.cache_clear()
        self.addCleanup(runtime._worker_source_revision.cache_clear)
        self.children=[];self.paths=[]
        real=subprocess.Popen
        def spawn(*a,**kw):
            p=real(*a,**kw);self.children.append(p);self.paths.append(Path(a[0][-1]));return p
        self.enterContext(patch.object(runtime,'ROOT',root))
        self.enterContext(patch.object(runtime.subprocess,'Popen',side_effect=spawn))
        self.enterContext(patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'128','SHELTER_SOLVER_PHASE_SECONDS':'2','SHELTER_AUTH_SECRET':'fixture-only','SHELTER_DB_PATH':str(root / 'fixture.sqlite3')}))
        self.ok=runtime.Memory(128*runtime.MIB,512*runtime.MIB)
        self.sample=self.enterContext(patch.object(runtime,'memory_sample',return_value=self.ok))
        self.enterContext(patch.object(runtime,'WORKER_SECONDS',8))
    def tearDown(self):
        for p in self.children:
            self.assertIsNotNone(p.poll(),'worker not reaped')
        for p in self.paths:self.assertFalse(p.exists(),'IPC directory leaked')
        self.assertFalse(runtime.WORKER_LOCK.locked())
    def run_worker(self,mode):return runtime.run_worker('schedule',{'mode':mode})
    def test_success_and_env_allowlist(self):
        self.assertEqual(self.run_worker('ok'),[{'phase':'2','secret':None}]);self.assertEqual(len(self.children),1)
    def test_error_reaped(self):
        with self.assertRaises(runtime.MemoryUnavailable):self.run_worker('error')
        self.assertEqual(self.children[0].returncode,7)
    def test_timeout_reaped(self):
        with patch.object(runtime,'WORKER_SECONDS',.15),self.assertRaisesRegex(runtime.MemoryUnavailable,'timeout'):self.run_worker('sleep')
        self.assertLess(self.children[0].returncode,0)
    def test_pressure_kills_child(self):
        self.sample.side_effect=[self.ok,runtime.Memory(505*runtime.MIB,512*runtime.MIB)]
        with self.assertRaisesRegex(runtime.MemoryUnavailable,'ceiling'):runtime._execute_worker('schedule', {'mode':'sleep'}, ())
        self.assertLess(self.children[0].returncode,0)
    def test_interruption_reaps(self):
        self.sample.side_effect=[self.ok,KeyboardInterrupt()]
        with self.assertRaises(KeyboardInterrupt):self.run_worker('sleep')
        self.assertLess(self.children[0].returncode,0)
    def test_output_bound(self):
        with self.assertRaisesRegex(runtime.MemoryUnavailable,'Invalid worker response'):self.run_worker('oversize')
    def test_low_reserve_denied_before_spawn(self):
        self.sample.return_value=runtime.Memory(400*runtime.MIB,512*runtime.MIB)
        with self.assertRaises(runtime.MemoryUnavailable):runtime._execute_worker('schedule', {'mode':'ok'}, ())
        self.assertFalse(self.children)
    def test_missing_reserve_denied_before_spawn(self):
        with patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':''}),self.assertRaises(runtime.MemoryUnavailable):self.run_worker('ok')
        self.assertFalse(self.children)

if __name__=='__main__':unittest.main(verbosity=2)
