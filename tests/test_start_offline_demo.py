"""Startup orchestration tests; actual pinned-release acceptance is separate."""
from contextlib import closing
import hashlib
import os
import subprocess
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import ModuleType
import unittest
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from start_offline_demo import prepare_before_start, RELEASE_ENV, RELEASE_SHA


class StartOfflineDemoTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dest = self.root / 'adoption-only-demo-test.sqlite3'
        self.seed = self.root / 'seed.sqlite3'
        self.digest = self.root / 'seed.sha256'
        self.digest.write_text('a' * 64)
        self.release = self.root / 'release.sqlite3'
        self.env = {RELEASE_ENV: str(self.release), 'ADOPTION_ONLY_MODE': '1',
                    'ADOPTION_SHOWCASE_ISOLATED_ACK': '1', 'SHELTER_V8_DEMO_ENRICH': '1',
                    'SHELTER_DB_PATH': str(self.dest)}
        runtime = ModuleType('adoption_only_runtime')
        runtime.SEED, runtime.DIGEST = self.seed, self.digest
        runtime.is_path = lambda p: p.name.startswith('adoption-only-demo-') and p.suffix == '.sqlite3'
        runtime.validate_db = Mock()
        analysis = ModuleType('offline_analysis')
        analysis.TABLE = 'offline_adoption_analysis'
        analysis.readonly = lambda p: sqlite3.connect(p.resolve().as_uri() + '?mode=ro', uri=True)
        analysis.validate_analysis = Mock()
        prep = ModuleType('prepare_offline_demo')
        prep.prepare = Mock()
        clip = ModuleType('clip_release')
        clip.assets_dir = Mock(return_value=self.root / 'clip')
        clip.verify = Mock(return_value=(self.root / 'indexed.sqlite3', {'indexed_seed_sha256': 'b' * 64}))
        self.runtime, self.analysis, self.prep, self.clip = runtime, analysis, prep, clip
        showcase = ModuleType('bifor_showcase_seed')
        showcase.MODEL_SHA = 'd0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49'
        showcase.TARGET = 80
        self.model_sha = showcase.MODEL_SHA
        modules = {m.__name__: m for m in (runtime, analysis, prep, clip, showcase)}
        stack = patch.dict(sys.modules, modules)
        stack.start()
        self.addCleanup(stack.stop)

    def test_default_command_is_executed(self):
        env = {k: v for k, v in os.environ.items() if k != RELEASE_ENV}
        result = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'start_offline_demo.py'),
                                 sys.executable, '-c', 'print("server command reached")'],
                                env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'server command reached')

    def test_default_path_is_unchanged(self):
        prepare_before_start({})
        self.prep.prepare.assert_not_called()
        self.runtime.validate_db.assert_not_called()

    def test_only_explicit_isolated_v8_can_prepare(self):
        for key in ('ADOPTION_ONLY_MODE', 'ADOPTION_SHOWCASE_ISOLATED_ACK', 'SHELTER_V8_DEMO_ENRICH', 'SHELTER_DB_PATH'):
            with self.subTest(key=key), self.assertRaises(ValueError):
                prepare_before_start(dict(self.env, **{key: ''}))
        with self.assertRaises(ValueError):
            prepare_before_start(dict(self.env, SHELTER_BIFOR_ENABLED='1'))
        self.prep.prepare.assert_not_called()

    def test_fresh_source_uses_pinned_release(self):
        prepare_before_start(self.env)
        self.prep.prepare.assert_called_once_with(self.seed, self.release, self.dest,
                                                source_sha='a' * 64, release_sha=RELEASE_SHA, enrich_v8=True)
        self.clip.verify.assert_not_called()

    def test_fresh_clip_uses_verified_indexed_seed(self):
        prepare_before_start(dict(self.env, SHELTER_CLIP_ENABLED='1'))
        self.clip.verify.assert_called_once_with(self.root / 'clip')
        self.prep.prepare.assert_called_once_with(self.root / 'indexed.sqlite3', self.release, self.dest,
                                                source_sha='b' * 64, release_sha=RELEASE_SHA, enrich_v8=True)

    def create_existing_analysis(self):
        with closing(sqlite3.connect(self.dest)) as db, db:
            db.execute('CREATE TABLE animals (id INTEGER PRIMARY KEY, is_active INTEGER, intake_date TEXT)')
            db.execute('CREATE TABLE bifor_showcase_source (animal_id INTEGER PRIMARY KEY REFERENCES animals(id))')
            db.execute('CREATE TABLE offline_adoption_analysis (animal_id INTEGER PRIMARY KEY REFERENCES animals(id), status TEXT, model_sha256 TEXT, reason TEXT, score REAL)')
            db.executemany("INSERT INTO animals VALUES (?,1,'2026-10-23')", [(i,) for i in range(1, 81)])
            db.executemany('INSERT INTO bifor_showcase_source VALUES (?)', [(i,) for i in range(1, 81)])
            db.executemany("INSERT INTO offline_adoption_analysis VALUES (?,'analyzed',?,NULL,2.5)",
                           [(i, self.model_sha) for i in range(1, 81)])

    def test_existing_analysis_is_preserved_without_release_or_clip(self):
        self.create_existing_analysis()
        before = hashlib.sha256(self.dest.read_bytes()).hexdigest()
        prepare_before_start(dict(self.env, SHELTER_CLIP_ENABLED='1'))
        self.prep.prepare.assert_not_called()
        self.clip.verify.assert_not_called()
        self.analysis.validate_analysis.assert_called_once()
        self.assertEqual(hashlib.sha256(self.dest.read_bytes()).hexdigest(), before)

    def assert_existing_rejected(self, statement, args=()):
        self.create_existing_analysis()
        with closing(sqlite3.connect(self.dest)) as db, db:
            db.execute('PRAGMA foreign_keys=ON')
            db.execute("INSERT INTO animals VALUES (81,1,'2026-12-01')")
            db.execute(statement, args)
        before = self.dest.read_bytes()
        with self.assertRaisesRegex(ValueError, 'coverage mismatch'):
            prepare_before_start(self.env)
        self.prep.prepare.assert_not_called()
        self.analysis.validate_analysis.assert_not_called()
        self.assertEqual(self.dest.read_bytes(), before)

    def test_empty_analysis_rejected(self):
        self.assert_existing_rejected('DELETE FROM offline_adoption_analysis')

    def test_partial_analysis_rejected(self):
        self.assert_existing_rejected('DELETE FROM offline_adoption_analysis WHERE animal_id=80')

    def test_wrong_model_rejected(self):
        self.assert_existing_rejected('UPDATE offline_adoption_analysis SET model_sha256=? WHERE animal_id=80', ('0' * 64,))

    def test_unavailable_analysis_rejected(self):
        self.assert_existing_rejected("UPDATE offline_adoption_analysis SET status='unavailable',reason='missing',score=NULL WHERE animal_id=80")

    def test_wrong_source_id_rejected(self):
        self.assert_existing_rejected('UPDATE offline_adoption_analysis SET animal_id=81 WHERE animal_id=80')

    def test_extra_non_source_analysis_rejected(self):
        self.assert_existing_rejected("INSERT INTO offline_adoption_analysis VALUES (81,'analyzed',?,NULL,2.5)", (self.model_sha,))

    def test_business_changes_do_not_invalidate_coverage(self):
        self.create_existing_analysis()
        with closing(sqlite3.connect(self.dest)) as db, db:
            db.execute("UPDATE animals SET is_active=0 WHERE id=1")
            db.execute("UPDATE animals SET intake_date='2026-12-01' WHERE id=2")
            db.execute("INSERT INTO animals VALUES (81,1,'2026-12-01')")
        before = self.dest.read_bytes()
        prepare_before_start(self.env)
        self.prep.prepare.assert_not_called()
        self.analysis.validate_analysis.assert_called_once()
        self.assertEqual(self.dest.read_bytes(), before)

    def test_existing_missing_analysis_is_not_reseeded(self):
        with closing(sqlite3.connect(self.dest)) as db, db:
            db.execute('CREATE TABLE animals (id INTEGER PRIMARY KEY)')
        before = self.dest.read_bytes()
        with self.assertRaisesRegex(ValueError, 'refuse to reseed'):
            prepare_before_start(self.env)
        self.prep.prepare.assert_not_called()
        self.assertEqual(self.dest.read_bytes(), before)

    def test_invalid_destination_is_rejected(self):
        with self.assertRaises(ValueError):
            prepare_before_start(dict(self.env, SHELTER_DB_PATH=str(self.seed)))
        self.dest.symlink_to(self.seed)
        with self.assertRaises(ValueError):
            prepare_before_start(self.env)
        self.prep.prepare.assert_not_called()

    def test_prepare_failure_is_propagated(self):
        self.prep.prepare.side_effect = ValueError('Pinned seed or release digest mismatch')
        with self.assertRaisesRegex(ValueError, 'digest mismatch'):
            prepare_before_start(self.env)
        self.assertFalse(self.dest.exists())


if __name__ == '__main__':
    unittest.main()
