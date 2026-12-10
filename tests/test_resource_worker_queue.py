from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

BACKEND = Path(__file__).resolve().parents[1] / 'backend'
sys.path.insert(0, str(BACKEND))
from resource_worker_queue import DurableWorkerQueue, QueueUnavailable, LEASE_SECONDS


class Pressure(RuntimeError):
    pass


class WorkerQueueTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'jobs.sqlite3'
        self.now = 1000
        self.queue = DurableWorkerQueue(self.path, lambda: self.now)

    def test_priority_and_single_lease(self):
        self.queue.enqueue('low', 'clip', 2, None)
        self.queue.enqueue('urgent', 'schedule', 0, '{}')
        self.assertIsNone(self.queue.claim('low'))
        lease = self.queue.claim('urgent')
        self.assertIsNotNone(lease)
        self.assertIsNone(self.queue.claim('low'))
        self.queue.settle('urgent', lease, 'done', '[]')
        self.assertIsNotNone(self.queue.claim('low'))

    def test_transient_pressure_waits_and_simultaneous_call_reuses_execution(self):
        ready, proceed = threading.Event(), threading.Event()
        calls = []
        def worker(kind, request, crops):
            calls.append(kind)
            if len(calls) == 1:
                raise Pressure('Wait')
            return [42]
        def pause(_):
            ready.set()
            if not proceed.wait(5):
                raise AssertionError('Pressure release not observed')
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.queue.run, 'schedule', {}, (), worker, Pressure, pause=pause)
            self.assertTrue(ready.wait(5))
            duplicate = pool.submit(self.queue.run, 'schedule', {}, (), worker, Pressure, pause=pause)
            proceed.set()
            self.assertEqual(first.result(6), [42])
            self.assertEqual(duplicate.result(6), [42])
        self.assertEqual(calls, ['schedule','schedule'])

    def test_failed_worker_does_not_create_success_receipt(self):
        def broken(*_):
            raise ValueError('Worker failed')
        with self.assertRaises(ValueError):
            self.queue.run('clip_text', {'query':'private sample'}, (), broken, Pressure)
        with self.queue.transaction() as db:
            state, payload, result = db.execute('SELECT state,payload,result FROM worker_jobs').fetchone()
        self.assertEqual((state,payload,result),('failed',None,None))

    def test_real_solver_subprocess_and_unsupported_model(self):
        sys.path.insert(0, str(BACKEND.parent / 'scripts'))
        from measure_resource_solver import fixture, verify
        from low_memory_runtime import MemoryUnavailable, run_worker

        payload = fixture(8, 2)
        directory = self.path.parent
        (directory / 'request.json').write_text(json.dumps(payload), encoding='utf-8')
        env = dict(os.environ, SHELTER_SOLVER_THREADS='1', SHELTER_SOLVER_PHASE_SECONDS='0.2')

        def worker(kind, request, crops):
            subprocess.run([sys.executable, str(BACKEND / 'low_memory_worker.py'), kind, str(directory)],
                           env=env, timeout=30, check=True)
            return json.loads((directory / 'result.json').read_text())['values']

        result = self.queue.run('schedule', payload, (), worker, Pressure)
        self.assertGreater(verify(payload, result[0])[1], 0)
        with self.assertRaisesRegex(MemoryUnavailable, 'Unsupported production worker'):
            run_worker('adoption', {})

    def test_process_exit_lease_recovery_and_fencing(self):
        code = """
import os,sys
from resource_worker_queue import DurableWorkerQueue
q=DurableWorkerQueue(sys.argv[1],lambda:1000)
q.enqueue('key','schedule',1,'{}')
print(q.claim('key'),flush=True)
os._exit(23)
"""
        crashed = subprocess.run([sys.executable,'-c',code,str(self.path)], cwd=BACKEND,
                                 capture_output=True, text=True, timeout=10)
        self.assertEqual(crashed.returncode,23)
        old_token = crashed.stdout.strip()
        self.now += LEASE_SECONDS + 1
        restarted = DurableWorkerQueue(self.path, lambda: self.now)
        self.assertEqual(restarted.recoverable(), [('key','{}')])
        new_token = restarted.claim('key')
        self.assertTrue(new_token)
        self.assertNotEqual(old_token,new_token)
        with self.assertRaises(QueueUnavailable):
            restarted.settle('key',old_token,'done','[1]')
        restarted.settle('key',new_token,'done',json.dumps([2]))
        self.assertEqual(restarted.enqueue('key','schedule',1,'{}'),[2])

    def test_startup_recovers_current_solver_job_and_drops_obsolete_revision(self):
        from low_memory_runtime import recover_native_jobs

        stop = threading.Event()
        payload = '{}'
        outdated = self.queue.identity('schedule', payload, (), 'old')
        current = self.queue.identity('schedule', payload, (), 'current')
        self.queue.enqueue(outdated, 'schedule', 1, payload)
        self.now += 1
        self.queue.enqueue(current, 'schedule', 1, payload)
        self.queue.claim(outdated)
        self.now += LEASE_SECONDS + 1

        def solve(*_):
            stop.set()
            return [42]

        with patch.dict(os.environ, {'SHELTER_DB_PATH': str(self.path)}), \
             patch('low_memory_runtime.native_queue', return_value=self.queue), \
             patch('low_memory_runtime._queue_revision', return_value='current'), \
             patch('low_memory_runtime._execute_worker', side_effect=solve) as worker:
            recover_native_jobs(stop)
        worker.assert_called_once()
        self.assertEqual(self.queue.enqueue(current, 'schedule', 1, payload), [42])
        self.assertEqual(self.queue.recoverable(), [])


if __name__ == '__main__':
    unittest.main()
