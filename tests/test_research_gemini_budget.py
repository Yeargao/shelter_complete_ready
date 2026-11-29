from copy import deepcopy
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from research_gemini_budget import AttemptLedger, BudgetDenied, load_allocation, verify_append_only


class GeminiBudgetTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.entry = {'run_id': 101, 'run_attempt': 1, 'model': 'test-model',
                      'pricing_source': 'fixture', 'attempts': 3, 'estimated_nanodollars': 100}
        self.history = {'reconciled': True, 'attempts': 0,
                        'estimated_nanodollars': 0, 'sources': ['fixture']}
        self.manifest = {'schema': 1, 'history': self.history, 'allocations': [self.entry]}

    def load(self, attempt=1):
        path = self.root / 'manifest.json'
        path.write_text(json.dumps(self.manifest), encoding='utf-8')
        return load_allocation(path, 101, attempt)

    def test_unallocated_rerun_and_unreconciled_history(self):
        self.assertEqual(self.load(), self.entry)
        with self.assertRaises(BudgetDenied):
            self.load(attempt=2)
        self.history['reconciled'] = False
        with self.assertRaises(BudgetDenied):
            self.load()

    def test_duplicate_and_excess_cumulative_allocations(self):
        self.manifest['allocations'].append(self.entry)
        with self.assertRaises(BudgetDenied):
            self.load()
        self.manifest['allocations'].pop()
        self.history['attempts'] = 2998
        with self.assertRaises(BudgetDenied):
            self.load()
        self.history['attempts'] = 0
        self.history['estimated_nanodollars'] = 4_999_999_950
        with self.assertRaises(BudgetDenied):
            self.load()

    def test_parallel_claims(self):
        ledger = AttemptLedger(self.root / 'claims.sqlite', self.load())
        barrier = Barrier(5, timeout=10)

        def try_call(number):
            barrier.wait()
            try:
                ledger.reserve(f'turn-{number}', 0, 40)
                return True
            except BudgetDenied:
                return False

        with ThreadPoolExecutor(max_workers=5) as pool:
            self.assertEqual(sum(pool.map(try_call, range(5))), 2)

    def test_historical_allocations_cannot_be_replaced_or_reset(self):
        next_ledger = deepcopy(self.manifest)
        next_ledger['allocations'].append({**self.entry, 'run_id': 102})
        verify_append_only(self.manifest, next_ledger)
        with self.assertRaises(BudgetDenied):
            verify_append_only(next_ledger, self.manifest)
        next_ledger['history']['reconciled'] = False
        with self.assertRaises(BudgetDenied):
            verify_append_only(self.manifest, next_ledger)

    def test_crash_and_retry(self):
        path = self.root / 'claims.sqlite'
        allocation = self.load()
        AttemptLedger(path, allocation).reserve('turn', 0, 30)
        ledger = AttemptLedger(path, allocation)
        with self.assertRaises(BudgetDenied):
            ledger.reserve('turn', 0, 1)
        with self.assertRaises(BudgetDenied):
            ledger.reserve('turn', 1, 1)
        ledger.settle('turn', 0, 'upstream_error')
        ledger.reserve('turn', 1, 30)
        ledger.settle('turn', 1, 'network_error')
        ledger.reserve('turn', 2, 30)
        with self.assertRaises(BudgetDenied):
            ledger.reserve('turn', 3, 1)
        with self.assertRaises(BudgetDenied):
            ledger.reserve('another-turn', 0, 1)


if __name__ == '__main__':
    unittest.main()
