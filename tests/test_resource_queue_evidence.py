import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from measure_resource_queue_evidence import summarize


def worker(kind):
    return f'INFO: model_evicted kind={kind} worker_pid=12 peak_working_mib=159.9 batches=[1, 2] elapsed_ms=124'


class QueueEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.log = '\n'.join(['INFO: resource_admitted priority=1 wait_ms=219 waiters=3',
                             'INFO: resource_queue_full priority=0 waiters=8',
                             *[worker(k) for k in ('schedule','clip','clip_text','translate')]])

    def test_distinguishes_wait_and_execution(self):
        evidence = summarize(self.log + '\nprivate synthetic example')
        self.assertEqual(evidence['server_gate_wait_ms_by_priority'], {'1':[219]})
        self.assertEqual(evidence['server_queue_full_by_priority'], {'0':1})
        self.assertEqual(evidence['native_worker_execution']['schedule'][0]['elapsed_ms'],124)
        self.assertIsNone(evidence['native_queue_wait_ms'])
        self.assertNotIn('private synthetic example', str(evidence))

    def test_missing_native(self):
        with self.assertRaises(ValueError): summarize(self.log.replace(worker('translate'),''))

    def test_no_queue_evidence(self):
        with self.assertRaises(ValueError): summarize(self.log.replace('wait_ms=219','wait_ms=0'))

    def test_forbidden_workers(self):
        for kind in ('adoption','bifor'):
            with self.assertRaises(ValueError): summarize(self.log+'\n'+worker(kind))

if __name__ == '__main__': unittest.main()
