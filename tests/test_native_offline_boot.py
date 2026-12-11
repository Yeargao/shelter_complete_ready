"""Exercise the actual main.py provisioning block, not a duplicate of its logic.
Full FastAPI and Docker acceptance with pinned assets remains separate.
"""
import ast
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


class NativeOfflineBootTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dest = self.root / 'adoption-only-demo-test.sqlite3'
        self.env = {'ADOPTION_ONLY_MODE': '1', 'ADOPTION_SHOWCASE_ISOLATED_ACK': '1',
                    'SHELTER_V8_DEMO_ENRICH': '1', 'SHELTER_DB_PATH': str(self.dest)}
        runtime = ModuleType('adoption_only_runtime')
        runtime.enabled = lambda: os.getenv('ADOPTION_ONLY_MODE') == '1'
        runtime.is_path = lambda p: p.name.startswith('adoption-only-demo-') and p.suffix == '.sqlite3'
        runtime.provision = Mock(side_effect=lambda *a, **k: self.assertTrue(self.dest.exists()))
        clip = ModuleType('clip_release')
        clip.provision_prepared = Mock()
        preboot = ModuleType('start_offline_demo')
        preboot.prepare_before_start = Mock(side_effect=self.prepare)
        self.runtime, self.clip, self.preboot = runtime, clip, preboot
        stack = patch.dict(sys.modules, {m.__name__: m for m in (runtime, clip, preboot)})
        stack.start()
        self.addCleanup(stack.stop)
        saved_path = sys.path[:]
        self.addCleanup(lambda: sys.path.__setitem__(slice(None), saved_path))
        # Extract the exact committed provisioning statements by their boundary
        # assignments. Never import the app or touch a production database.
        path = ROOT / 'backend' / 'main.py'
        tree = ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
        def assignment(name):
            return next(i for i, n in enumerate(tree.body) if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
        block = ast.Module(body=tree.body[assignment('ROOT'):assignment('lock')], type_ignores=[])
        self.code = compile(block, str(path), 'exec')

    def prepare(self, env):
        self.assertEqual(env['SHELTER_DB_PATH'], str(self.dest))
        if not self.dest.exists():
            with closing(sqlite3.connect(self.dest)) as db, db:
                db.execute('CREATE TABLE offline_adoption_analysis (score REAL)')
                db.execute('INSERT INTO offline_adoption_analysis VALUES (2.5)')

    def boot(self, **overrides):
        with patch.dict(os.environ, dict(self.env, **overrides), clear=True):
            exec(self.code, {'__file__': str(ROOT / 'backend' / 'main.py'), 'Path': Path,
                             'os': os, 'sys': sys, 'sqlite3': sqlite3, 'closing': closing})

    def test_native_fresh_release_prepares_before_normal_provision(self):
        self.boot(SHELTER_OFFLINE_ANALYSIS_RELEASE='pinned.sqlite3')
        self.preboot.prepare_before_start.assert_called_once()
        self.runtime.provision.assert_called_once()
        self.clip.provision_prepared.assert_not_called()
        with closing(sqlite3.connect(self.dest)) as db:
            self.assertEqual(db.execute('SELECT score FROM offline_adoption_analysis').fetchall(), [(2.5,)])

    def test_native_clip_fresh_release_uses_prepared_database(self):
        self.boot(SHELTER_OFFLINE_ANALYSIS_RELEASE='pinned.sqlite3', SHELTER_CLIP_ENABLED='1')
        self.preboot.prepare_before_start.assert_called_once()
        self.runtime.provision.assert_called_once()
        self.clip.provision_prepared.assert_not_called()

    def test_native_restart_preserves_database(self):
        self.prepare(self.env)
        before = self.dest.read_bytes()
        self.boot(SHELTER_OFFLINE_ANALYSIS_RELEASE='pinned.sqlite3')
        self.assertEqual(self.dest.read_bytes(), before)
        self.preboot.prepare_before_start.assert_called_once()

    def test_failure_cannot_fall_back_to_unanalysed_seed(self):
        self.preboot.prepare_before_start.side_effect = ValueError('Pinned release rejected')
        with self.assertRaisesRegex(ValueError, 'Pinned release rejected'):
            self.boot(SHELTER_OFFLINE_ANALYSIS_RELEASE='pinned.sqlite3')
        self.runtime.provision.assert_not_called()
        self.clip.provision_prepared.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_no_release_keeps_ordinary_source_provision(self):
        self.prepare(self.env)
        self.boot()
        self.preboot.prepare_before_start.assert_not_called()
        self.runtime.provision.assert_called_once()

    def test_no_release_keeps_ordinary_clip_provision(self):
        self.clip.provision_prepared.side_effect = lambda *a, **k: self.prepare(self.env)
        self.boot(SHELTER_CLIP_ENABLED='1')
        self.preboot.prepare_before_start.assert_not_called()
        self.clip.provision_prepared.assert_called_once()
        self.runtime.provision.assert_not_called()


if __name__ == '__main__':
    unittest.main()
