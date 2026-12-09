from copy import deepcopy
import json
import importlib.util
import os
import sys
import subprocess
import sqlite3
from contextlib import contextmanager, closing
from types import ModuleType, SimpleNamespace
from unittest.mock import patch, Mock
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

    def test_zero_paid_policy_and_observed_history(self):
        self.manifest['policy'] = {'real_transport_enabled': False,
                                   'max_additional_paid_nanodollars': 0,
                                   'max_total_attempts': 3000}
        with self.assertRaises(BudgetDenied):
            self.load()
        altered = deepcopy(self.manifest)
        altered['policy']['real_transport_enabled'] = True
        with self.assertRaises(BudgetDenied):
            verify_append_only(self.manifest, altered)
        removed = deepcopy(self.manifest)
        removed.pop('policy')
        with self.assertRaises(BudgetDenied):
            verify_append_only(self.manifest, removed)
        self.manifest['policy']['real_transport_enabled'] = True
        with self.assertRaises(BudgetDenied):
            self.load()
        self.manifest['policy']['real_transport_enabled'] = False
        self.history['reconciled'] = False
        self.history['observed_usage'] = [{'requests': 80}]
        changed = deepcopy(self.manifest)
        changed['history']['observed_usage'][0]['requests'] = 79
        with self.assertRaises(BudgetDenied):
            verify_append_only(self.manifest, changed)
        unchanged = deepcopy(self.manifest)
        unchanged['history']['observed_usage'].append({'requests': 1})
        verify_append_only(self.manifest, unchanged)

    def test_production_transport_denied_before_sdk_and_database(self):
        spec = importlib.util.spec_from_file_location('zero_paid_llm_fixture',
            Path(__file__).resolve().parents[1] / 'backend' / 'llm_service.py')
        llm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(llm)
        env = {'LLM_ENABLED': '1', 'LLM_DATA_APPROVED': '1',
               'GEMINI_API_KEY': 'local-test-not-a-real-key',
               'GEMINI_MODEL': llm.DEFAULT_MODEL, 'REAL_GEMINI_TRANSPORT_APPROVED': '1',
               'LLM_MAX_REQUESTS_PER_DAY': '20', 'LLM_MAX_REQUESTS_PER_MINUTE': '5',
               'LLM_MAX_INPUT_TOKENS_PER_MINUTE': '20000'}
        connect = Mock(side_effect=AssertionError('database must not be opened'))
        # Exercise the explicit closed-gate state without assuming the production
        # release is permanently disabled. No SDK, network or DB access is allowed.
        self.assertTrue(llm.REAL_GEMINI_TRANSPORT_APPROVED)
        with patch.dict(os.environ, env, clear=True), \
                patch.object(llm, 'REAL_GEMINI_TRANSPORT_APPROVED', False), \
                patch.dict(sys.modules, {'google.genai': None}), \
                patch.object(llm, 'http_client', side_effect=AssertionError('network forbidden')) as transport:
            self.assertEqual(llm.settings_error(), 'zero_paid_transport_disabled')
            self.assertEqual(llm.generate(connect, 'summary', 'fixture', {}, {}, lambda v:v),
                             (None, 'zero_paid_transport_disabled'))
            self.assertEqual(llm._generate(connect, 'summary', 'fixture', {}, {}, lambda v:v,
                                          model='gemini-2.5-flash', images=(b'fixture',)),
                             (None, 'zero_paid_transport_disabled'))
            with self.assertRaises(llm.GeminiTransportDisabled):
                llm.gemini_call('fixture', {}, {}, 1)
            connect.assert_not_called()
            transport.assert_not_called()
            # A test-supplied callable remains usable by the existing mock harness.
            with patch.object(llm, 'gemini_call', Mock()):
                self.assertIsNone(llm.settings_error())
        # The actual released configuration must admit a correctly configured
        # operational request, but not bypass the environment or privacy gates.
        with patch.dict(os.environ, env, clear=True), \
                patch.object(llm, 'http_client', side_effect=AssertionError('network forbidden')) as transport:
            self.assertIsNone(llm.settings_error())
            for key, value, reason in (
                ('LLM_ENABLED', '0', 'disabled'),
                ('GEMINI_API_KEY', '', 'missing_key'),
                ('LLM_DATA_APPROVED', '0', 'data_not_approved'),
                ('GEMINI_MODEL', 'unapproved-model', 'invalid_model'),
                ('LLM_MAX_REQUESTS_PER_DAY', '0', 'local_budget_disabled'),
            ):
                with self.subTest(key=key), patch.dict(os.environ, {key: value}):
                    self.assertEqual(llm.settings_error(), reason)
            transport.assert_not_called()
        connect.assert_not_called()

    def test_default_on_requires_config_and_rejected_model_is_not_switched(self):
        spec = importlib.util.spec_from_file_location('cdx_llm_fixture',
            Path(__file__).resolve().parents[1] / 'backend' / 'llm_service.py')
        llm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(llm)
        with patch.dict(os.environ, {'GEMINI_API_KEY':'mock-only','LLM_DATA_APPROVED':'1'}, clear=True):
            self.assertIsNone(llm.settings_error())
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(llm.settings_error(),'missing_key')
        with patch.object(llm,'_generate',return_value=(None,'configuration_404')) as send:
            self.assertEqual(llm.generate(None,'summary','test',{}, {}, bool),(None,'configuration_404'))
            send.assert_called_once_with(None,'summary','test',{}, {}, bool)

    def test_mock_transport_preserves_local_accounting_and_tool_validation(self):
        # Real source + real temporary SQLite transactions, with no SDK/network.
        # The fake SDK module supplies exception types only; mock callable supplies
        # provider output. This is not a real Gemini model/quality test.
        spec = importlib.util.spec_from_file_location('zero_paid_mock_llm_fixture',
            Path(__file__).resolve().parents[1] / 'backend' / 'llm_service.py')
        llm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(llm)
        database = self.root / 'mock-llm.sqlite'
        @contextmanager
        def connect():
            with closing(sqlite3.connect(database)) as db:
                db.row_factory = sqlite3.Row
                with db:
                    yield db
        with connect() as db:
            llm.migrate(db)
        google = ModuleType('google')
        genai = ModuleType('google.genai')
        errors = ModuleType('google.genai.errors')
        errors.APIError = type('FixtureAPIError', (Exception,), {})
        google.genai = genai
        genai.errors = errors
        genai.Client = Mock(side_effect=AssertionError('SDK must not open a client'))
        # budget-contract uses only the standard library; no HTTP dependency.
        httpx = ModuleType('httpx')
        httpx.HTTPStatusError = type('FixtureHTTPStatusError', (Exception,), {})
        httpx.RequestError = type('FixtureRequestError', (Exception,), {})
        httpx.TimeoutException = type('FixtureTimeout', (httpx.RequestError,), {})
        httpx.Client = Mock(side_effect=AssertionError('HTTP client must not open'))
        telemetry = ModuleType('chat_telemetry')
        telemetry.observation = Mock()
        env = {'LLM_ENABLED': '1', 'LLM_DATA_APPROVED': '1',
               'GEMINI_API_KEY': 'local-test-not-a-real-key', 'GEMINI_MODEL': llm.DEFAULT_MODEL,
               'LLM_MAX_REQUESTS_PER_DAY': '20', 'LLM_MAX_REQUESTS_PER_MINUTE': '5',
               'LLM_MAX_INPUT_TOKENS_PER_MINUTE': '20000'}
        usage = {'promptTokenCount': 12, 'candidatesTokenCount': 4, 'totalTokenCount': 16}
        def response(part):
            return {'usageMetadata': usage, 'modelVersion': 'mock-fixture',
                    'candidates': [{'finishReason': 'STOP', 'content': {'parts': [part]}}]}
        provider = Mock(side_effect=[response({'text': '{"value": 7}'}),
                    response({'functionCall': {'name': 'query_shelter', 'args': {'value': 9}}}),
                    response({'functionCall': {'name': 'unexpected_tool', 'args': {'value': 11}}}), httpx.TimeoutException()])
        validator = Mock(side_effect=lambda value: value['value'])
        with patch.dict(os.environ, env, clear=True), \
                patch.dict(sys.modules, {'google': google, 'google.genai': genai,
                                         'google.genai.errors': errors, 'httpx': httpx,
                                         'chat_telemetry': telemetry}), \
                patch.object(llm, 'gemini_call', provider), \
                patch.object(llm, 'http_client', side_effect=AssertionError('network forbidden')) as network:
            self.assertEqual(llm.generate(connect, 'summary', 'fixture', {}, {}, validator), (7, None))
            self.assertEqual(llm.generate_tool(connect, 'fixture', {}, {}, validator), (9, None))
            self.assertEqual(llm.generate_tool(connect, 'fixture', {}, {}, validator), (None, 'invalid_response'))
            with connect() as db:
                db.execute('DELETE FROM llm_state')
            self.assertEqual(llm.generate_tool(connect, 'fixture', {}, {}, validator), (None, 'timeout'))
            self.assertEqual(provider.call_count, 4)
            self.assertEqual(validator.call_count, 2)
            network.assert_not_called()
            genai.Client.assert_not_called()
            httpx.Client.assert_not_called()
        with connect() as db:
            rows = db.execute('SELECT kind,status,actual_input_tokens,actual_output_tokens,actual_total_tokens,error_category FROM llm_attempts ORDER BY id').fetchall()
        self.assertEqual([tuple(row) for row in rows], [
            ('summary', 'succeeded', 12, 4, 16, None),
            ('chat', 'succeeded', 12, 4, 16, None),
            ('chat', 'failed', 12, 4, 16, 'invalid_response'),
            ('chat', 'failed', None, None, None, 'timeout')])

    def test_real_runner_blocks_committed_legacy_policy_and_tampering(self):
        # Exercise the actual entrypoint and Git history verification without
        # importing the full application, opening a real key, or running a model.
        corpus = ModuleType('hybrid_corpus')
        corpus.validate = Mock(side_effect=AssertionError('corpus must not execute'))
        scenarios = ModuleType('run_hybrid_scenarios')
        scenarios.main = Mock(side_effect=AssertionError('scenario must not execute'))
        scenarios.research_turn = Mock()
        spec = importlib.util.spec_from_file_location('zero_paid_real_runner_fixture',
            Path(__file__).resolve().with_name('run_real_chatbot_experiment.py'))
        runner = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'hybrid_corpus': corpus, 'run_hybrid_scenarios': scenarios}):
            spec.loader.exec_module(runner)
        repo = self.root / 'synthetic-repo'
        repo.mkdir()
        env = {'PATH': os.environ.get('PATH', os.defpath),
               'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
               'GITHUB_ACTIONS': 'true', 'GITHUB_EVENT_NAME': 'workflow_dispatch',
               'GITHUB_REF': runner.BRANCH, 'GITHUB_REPOSITORY': runner.REPOSITORY,
               'GITHUB_RUN_ID': '101', 'GITHUB_RUN_ATTEMPT': '1',
               'CHATBOT_TEST_GEMINI_API_KEY': 'local-test-not-a-real-key'}
        def git(*args, **kwargs):
            return subprocess.check_output(['git', *args], cwd=repo, env=env, **kwargs)
        git('init', '-q', '--template=')
        ledger = repo / runner.LEDGER_PATH
        ledger.parent.mkdir()
        def commit(manifest):
            ledger.write_text(json.dumps(manifest), encoding='utf-8')
            git('add', runner.LEDGER_PATH)
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                'commit', '-q', '--no-gpg-sign', '-m', 'synthetic ledger fixture')
            return git('rev-parse', 'HEAD', text=True).strip()
        legacy = deepcopy(self.manifest)
        legacy_sha = commit(legacy)
        policy = deepcopy(legacy)
        policy['policy'] = {'real_transport_enabled': False,
                            'max_additional_paid_nanodollars': 0,
                            'max_total_attempts': 3000}
        policy_sha = commit(policy)
        forged = deepcopy(policy)
        forged['policy']['real_transport_enabled'] = True
        forged_sha = commit(forged)
        # A separate old-style ledger without the policy cannot revive transport.
        removed_sha = commit(legacy)
        child = Mock(side_effect=AssertionError('research child must not execute'))
        def local_git(args, **kwargs):
            self.assertEqual(args[0], 'git')
            return git(*args[1:], **kwargs)
        with patch.dict(os.environ, env, clear=True), \
                patch.object(runner, 'subprocess', SimpleNamespace(check_output=local_git, run=child)), \
                patch.object(runner, 'provider_factory', side_effect=AssertionError('provider must not execute')) as provider:
            for label, manifest, revision, message in (
                ('legacy', legacy, legacy_sha, 'real Gemini research disabled'),
                ('zero', policy, policy_sha, 'real Gemini research disabled'),
                ('forged', forged, forged_sha, 'zero-paid policy cannot be removed or changed'),
                ('removed', legacy, removed_sha, 'zero-paid policy cannot be removed or changed'),
            ):
                with self.subTest(label=label):
                    ledger.write_text(json.dumps(manifest), encoding='utf-8')
                    output = self.root / label
                    with patch.object(sys, 'argv', ['runner', '--ledger', str(ledger),
                            '--ledger-revision', revision, '--output', str(output),
                            '--repetitions', '1']):
                        self.assertEqual(runner.main(), 2)
                    status = json.loads((output / 'status.json').read_text(encoding='utf-8'))
                    self.assertEqual(status['status'], 'blocked')
                    self.assertIn(message, status['reason'])
                    self.assertFalse((output / 'attempts.sqlite3').exists())
            provider.assert_not_called()
            child.assert_not_called()
            corpus.validate.assert_not_called()
            scenarios.main.assert_not_called()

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
