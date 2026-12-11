"""Configuration boundaries only; actual native and HTTP smoke remain separate."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('launcher', ROOT / 'scripts/start_temporary_demo.py')
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class TemporaryDemoLauncherTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='shelter-temporary-demo-')
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        self.assets = Path(other.name)
        self.release = Path(os.environ.get('SHELTER_TEST_HISTORICAL_RELEASE_DB', self.assets / 'fixture.sqlite3'))
        if not os.environ.get('SHELTER_TEST_HISTORICAL_RELEASE_DB'):
            import hashlib
            self.release.write_bytes(b'configuration fixture; not a database')
            pin = patch.object(launcher, 'RELEASE_SHA', hashlib.sha256(self.release.read_bytes()).hexdigest())
            pin.start()
            self.addCleanup(pin.stop)
        self.inherited = {'SHELTER_DB_PATH': '/unrelated/production.db', 'SHELTER_CLIP_ENABLED': '1',
                          'SHELTER_SOLVER_WORKER_ENABLED': '1', 'SHELTER_SOLVER_RESERVE_MIB': '1',
                          'LLM_ENABLED': '1', 'LLM_DATA_APPROVED': '1', 'GEMINI_API_KEY': 'fixture-only'}

    def env(self, **kwargs):
        return launcher.demo_environment(self.release, self.workspace, self.inherited, **kwargs)

    def resume(self, native=True):
        (self.workspace / launcher.MARKER).write_text(launcher.marker_value(native))
        (self.workspace / launcher.DB_NAME).touch()

    def test_offline_default_stays_isolated(self):
        e = self.env()
        self.assertEqual(e['SHELTER_DB_PATH'], str(self.workspace / launcher.DB_NAME))
        for k in ('SHELTER_CLIP_ENABLED','SHELTER_LOW_MEMORY_MODE','SHELTER_SOLVER_WORKER_ENABLED','LLM_ENABLED','LLM_DATA_APPROVED'):
            self.assertEqual(e[k], '0')
        self.assertEqual(e['GEMINI_API_KEY'], '')

    def test_native_default_uses_direct_solver_and_preserves_llm_off(self):
        e = self.env(clip_assets=self.assets)
        self.assertEqual(e['SHELTER_CLIP_ENABLED'], '1')
        self.assertEqual(e['SHELTER_LOW_MEMORY_MODE'], '1')
        self.assertEqual(e['SHELTER_MEMORY_LIMIT_MIB'], '2048')
        self.assertEqual(e['SHELTER_SOLVER_WORKER_ENABLED'], '0')
        self.assertEqual(e['SHELTER_SOLVER_RESERVE_MIB'], '')
        self.assertEqual(e['LLM_ENABLED'], '0')

    def test_measured_worker_is_opt_in(self):
        e = self.env(clip_assets=self.assets, solver_reserve_mib=300)
        self.assertEqual((e['SHELTER_SOLVER_WORKER_ENABLED'],e['SHELTER_SOLVER_RESERVE_MIB']),('1','300'))
        for kwargs in ({'solver_reserve_mib':300},{'clip_assets':self.assets,'solver_reserve_mib':4097},
                       {'clip_assets':self.assets,'solver_reserve_mib':500,'memory_limit_mib':512}):
            with self.assertRaises(ValueError): self.env(**kwargs)

    def test_llm_cannot_activate_on_fresh_or_unverified_demo(self):
        with self.assertRaises(ValueError): self.env(clip_assets=self.assets, enable_llm=True, free_tier_verified=True)
        self.resume()
        with self.assertRaises(ValueError): self.env(clip_assets=self.assets, resume=True, enable_llm=True)
        self.inherited['GEMINI_API_KEY']=''
        with self.assertRaises(ValueError): self.env(clip_assets=self.assets, resume=True, enable_llm=True, free_tier_verified=True)

    def test_final_llm_configuration_reuses_same_db(self):
        self.resume()
        e = self.env(clip_assets=self.assets, resume=True, enable_llm=True, free_tier_verified=True)
        self.assertEqual(e['LLM_ENABLED'], '1')
        self.assertEqual(e['LLM_DATA_APPROVED'], '1')
        self.assertEqual(e['GEMINI_API_KEY'], 'fixture-only')
        self.assertEqual(e['SHELTER_DB_PATH'], str(self.workspace / launcher.DB_NAME))
        self.assertEqual((self.workspace / launcher.DB_NAME).stat().st_size,0)

    def test_no_offline_to_native_resume_without_index(self):
        self.resume(native=False)
        with self.assertRaises(ValueError): self.env(clip_assets=self.assets, resume=True)
        with self.assertRaises(ValueError): self.env()

    def test_cli_can_use_an_alternate_loopback_port(self):
        args = ['start_temporary_demo.py', str(self.release), '--port', '18101']
        with patch.object(launcher.sys, 'argv', args), patch.object(
            launcher.tempfile, 'mkdtemp', return_value=str(self.workspace)
        ), patch.object(launcher, 'preflight'), patch.object(launcher.subprocess, 'call', return_value=0) as call:
            self.assertEqual(launcher.main(), 0)
        self.assertEqual(call.call_args.args[0][-6:], ['--host','127.0.0.1','--port','18101','--workers','1'])

    def test_preflight_never_calls_llm_and_runs_native_checks_in_order(self):
        e = self.env(clip_assets=self.assets)
        with patch.object(launcher.sys, 'platform', 'linux'), patch.object(launcher.subprocess, 'run') as run:
            launcher.preflight(e)
            self.assertEqual(run.call_count, 2)
            self.assertIn('resource_solver_native_acceptance.py',run.call_args_list[0].args[0][1])
            self.assertIn('clip_release import verify',run.call_args_list[1].args[0][2])
            for call in run.call_args_list:
                self.assertEqual(call.kwargs['env']['LLM_ENABLED'],'0')
                self.assertEqual(call.kwargs['env']['GEMINI_API_KEY'],'')


if __name__ == '__main__':
    unittest.main()
