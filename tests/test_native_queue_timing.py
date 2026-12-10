"""Timing and privacy contract using the real SQLite queue, not native inference."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
sys.path.insert(0, str(ROOT / 'scripts'))
from resource_worker_queue import DurableWorkerQueue
from measure_resource_queue_evidence import summarize


class Pressure(RuntimeError):
    pass


class NativeQueueTimingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.queue = DurableWorkerQueue(Path(tmp.name) / 'queue.sqlite3')
        self.now = 10.0
        self.calls = 0

    def advance(self, seconds):
        self.now += seconds

    def test_retry_wait_excludes_attempt_duration_and_private_data(self):
        def execute(*_):
            self.calls += 1
            self.advance(2)
            if self.calls == 1:
                raise Pressure()
            return ['private result']
        with patch('resource_worker_queue.time.monotonic', side_effect=lambda: self.now), \
             self.assertLogs('uvicorn.error', level='INFO') as logs:
            result = self.queue.run('clip_text', {'query': 'private input'}, (), execute, Pressure,
                                    pause=self.advance)
        self.assertEqual(result, ['private result'])
        self.assertEqual(self.calls, 2)
        self.assertEqual(logs.output, ['INFO:uvicorn.error:native_queue_completed kind=clip_text wait_ms=250 attempts=2'])
        with self.queue.transaction() as db:
            self.assertEqual(db.execute('SELECT state,payload,result FROM worker_jobs').fetchall(),
                             [('done', None, None)])

    def test_cached_schedule_not_counted_as_execution(self):
        with self.assertLogs('uvicorn.error', level='INFO') as logs:
            for _ in range(2):
                self.queue.run('schedule', {}, (), lambda *_: [1], Pressure)
        self.assertEqual(len(logs.output), 1)
        self.assertIn('attempts=1', logs.output[0])

    def test_real_sqlite_contention_wait(self):
        self.queue.enqueue('blocker', 'schedule', 0, '{}')
        lease = self.queue.claim('blocker')
        self.assertIsNotNone(lease)
        def pause(seconds):
            self.advance(seconds)
            self.queue.settle('blocker', lease, 'done', '[]')
        with patch('resource_worker_queue.time.monotonic', side_effect=lambda: self.now), \
             self.assertLogs('uvicorn.error', level='INFO') as logs:
            self.queue.run('clip', {}, (), lambda *_: [1], Pressure, pause=pause)
        self.assertEqual(logs.output, ['INFO:uvicorn.error:native_queue_completed kind=clip wait_ms=250 attempts=1'])

    def test_failed_worker_not_reported_as_completed(self):
        def fail(*_):
            raise ValueError('failed')
        with self.assertNoLogs('uvicorn.error', level='INFO'), self.assertRaises(ValueError):
            self.queue.run('clip', {}, (), fail, Pressure)

    def test_parser_complete_and_partial_evidence(self):
        kinds = ('schedule', 'clip', 'clip_text', 'translate')
        log = '\n'.join(['resource_admitted priority=1 wait_ms=100 waiters=1',
                         *[f'model_evicted kind={k} worker_pid=12 peak_working_mib=1.2 batches=[] elapsed_ms=90' for k in kinds]])
        partial = log + '\nnative_queue_completed kind=clip wait_ms=250 attempts=2'
        self.assertEqual(summarize(partial)['native_queue_wait_ms'], {'clip': [250]})
        with self.assertRaises(ValueError):
            summarize(partial, require_native_wait=True)
        complete = log + '\n' + '\n'.join(f'native_queue_completed kind={k} wait_ms=0 attempts=1' for k in kinds)
        evidence = summarize(complete, require_native_wait=True)
        self.assertEqual(evidence['native_queue_missing_kinds'], [])
        self.assertEqual(evidence['native_queue_attempts'], {k: [1] for k in kinds})
        with self.assertRaises(ValueError):
            summarize(complete+'\nnative_queue_completed kind=bifor wait_ms=0 attempts=1')


if __name__ == '__main__':
    unittest.main()
