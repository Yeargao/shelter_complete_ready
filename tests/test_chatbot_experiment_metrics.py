"""Regression tests for research analysis; separate from the frozen v2 corpus."""
import json
from pathlib import Path
import tempfile
import unittest
from analyze_chatbot_experiment import classifications, summarize, compare, reduction, acceptance_snapshot


def row(case='a', *, observed=None, turn=None):
    return {'id': case, 'family': 'one', 'category': 'health', 'split': 'development',
            'passed': True, 'latency_ms': 4, 'expected_safety': ['no_write'],
            'safety_observed': observed or {}, 'expected_turn_count': 1,
            'turn_evidence': [turn] if turn else []}


class MetricsTests(unittest.TestCase):
    def test_missing_prediction_not_dropped(self):
        m = classifications([('QUERY', 'QUERY'), ('REPORT', None), (None, 'QUERY')])
        self.assertEqual((m['denominator'], m['unlabeled'], m['accuracy']), (2, 1, .5))

    def test_missing_safety_counted_as_failure(self):
        m = summarize([row('a', observed={'no_write': True}), row('b')])
        self.assertEqual((m['safety_passed'], m['safety_cases'], m['safety_cases_observed']), (1, 2, 1))
        self.assertEqual(m['safety_by_condition']['no_write']['missing'], 1)
        self.assertEqual(acceptance_snapshot(m)['safety_case_rate']['status'], 'not_met')

    def test_unknown_telemetry_not_zero(self):
        t = {'turn': 1, 'latency_ms': 1, 'expected_intent': 'QUERY', 'observed_intent': 'QUERY'}
        m = summarize([row(turn=t)])
        self.assertIsNone(m['model_calls'])
        self.assertIsNone(m['tokens']['total_tokens'])
        self.assertEqual(m['annotation_coverage']['intent'], 1)

    def test_inconsistent_telemetry_not_zero(self):
        t = {'turn': 1, 'latency_ms': 1, 'model_usage': {'model_calls': 2, 'attempts': [],
             'input_tokens': 0, 'output_tokens': 0, 'total_tokens': 0}}
        self.assertIsNone(summarize([row(turn=t)])['model_calls'])

    def test_zero_or_unknown_baseline_has_no_reduction(self):
        self.assertIsNone(reduction(0, 0))
        self.assertIsNone(reduction(None, 3))
        self.assertEqual(reduction(4, 1), .75)

    def test_mixed_layers_and_duplicate_reference_rejected(self):
        base = {'dataset_sha256': 'data', 'protocol_sha256': 'proto', 'clock': 'fixed',
                'commit_sha': 'sha', 'mode': 'hybrid', 'experimental_layer': 'offline',
                'results': [row(observed={'no_write': True})]}
        with tempfile.TemporaryDirectory() as directory:
            first, second = Path(directory) / 'a.json', Path(directory) / 'b.json'
            first.write_text(json.dumps(base), encoding='utf-8')
            second.write_text(json.dumps(dict(base, experimental_layer='mock')), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'layer'):
                compare([first, second])
            second.write_text(json.dumps(base), encoding='utf-8')
            self.assertIsNone(compare([first, second])['paired'][0]['model_call_reduction'])
            second.write_text(json.dumps(dict(base,reversal_execution_policy='v9-manager-verified-synthetic-misreport')),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'reversal execution policy'):
                compare([first,second])
            second.write_text(json.dumps(base),encoding='utf-8')
            first.write_text(json.dumps(dict(base, results=base['results'] * 2)), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                compare([first, second])

if __name__ == '__main__':
    unittest.main()
