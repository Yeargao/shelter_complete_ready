"""Strict original merge, then historical-score publication on a fresh V8 copy."""
from contextlib import closing
import hashlib
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'scripts')]
from offline_adoption import saved
from offline_analysis import TABLE, backup, readonly
from prepare_offline_demo import prepare


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def project_v8_inputs(path, *, v8=False):
    """Only the audited model-input projection, not the real alias/description assets."""
    if not v8:
        raise AssertionError('V8 required')
    with closing(sqlite3.connect(path)) as db, db:
        healthy = [r[0] for r in db.execute("SELECT id FROM animals WHERE health_status='healthy' ORDER BY id")]
        sterilized = [r[0] for r in db.execute("SELECT id FROM animals WHERE sterilized='yes' ORDER BY id")]
        db.executemany("UPDATE animals SET health_status='injured' WHERE id=?", [(a,) for a in healthy[:24]])
        db.executemany("UPDATE animals SET health_status='needs_review' WHERE id=?", [(a,) for a in healthy[24:48]])
        db.executemany("UPDATE animals SET sterilized='no' WHERE id=?", [(a,) for a in sterilized[:27]])


@unittest.skipUnless(os.getenv('SHELTER_TEST_HISTORICAL_ANALYSIS_DB') and os.getenv('SHELTER_TEST_HISTORICAL_RELEASE_DB'),
                     'Pinned original synthetic fixture and derived-only release required')
class HistoricalPreparationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.original = Path(os.environ['SHELTER_TEST_HISTORICAL_ANALYSIS_DB'])
        self.release = Path(os.environ['SHELTER_TEST_HISTORICAL_RELEASE_DB'])
        self.original_sha = sha(self.original)
        self.release_sha = sha(self.release)
        self.assertEqual(self.original_sha, '9b08ecd3581a62341aa19c69e444e6d6a5dc0b3e8df86fe4a2ebb240ee375984')
        self.assertEqual(self.release_sha, '1b77c51c8740c09f6560a2ec674b8640ab672fa1f037f7416c5104f28e00ecfa')
        self.seed = backup(self.original, self.root / 'seed.sqlite3')
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute(f'DROP TABLE {TABLE}')
        self.dest = self.root / 'adoption-only-demo-v8.sqlite3'

    def prepare(self):
        return prepare(self.seed, self.release, self.dest, source_sha=sha(self.seed),
                       release_sha=self.release_sha, enrich_v8=True)

    def assert_release(self):
        with closing(readonly(self.dest)) as db, closing(readonly(self.release)) as release:
            self.assertEqual(db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall(),
                             release.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall())
            db.row_factory = sqlite3.Row
            rows = [saved(db, r) for r in db.execute('SELECT * FROM animals')]
            self.assertEqual(sum(r['status']=='stale' for r in rows), 51)
            self.assertEqual(sum(r['status']=='analyzed' for r in rows), 29)
        self.assertEqual(sha(self.original), self.original_sha)
        self.assertEqual(sha(self.release), self.release_sha)

    def test_v8_projection_publication(self):
        seed_sha = sha(self.seed)
        with patch('adoption_only_runtime.enrich_fresh_demo', side_effect=project_v8_inputs):
            result = self.prepare()
            self.assertEqual(result['analysis_status_counts'], {'analyzed': 29, 'stale': 51})
            self.assertTrue(result['v8_enriched'])
            self.assertEqual(result['prepared_sha256'], sha(self.dest))
            self.assert_release()
            with self.assertRaises(ValueError):
                self.prepare()
            self.assertEqual(result['prepared_sha256'], sha(self.dest))
        self.assertEqual(sha(self.seed), seed_sha)

    def test_wrong_original_identity_rejected_before_enrichment(self):
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute("UPDATE animals SET name='unverified' WHERE id=1")
        with patch('adoption_only_runtime.enrich_fresh_demo') as enrich:
            with self.assertRaisesRegex(ValueError, 'identity mismatch'):
                self.prepare()
            enrich.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_enrichment_cannot_change_stay(self):
        def corrupt(path, *, v8):
            project_v8_inputs(path, v8=v8)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE animals SET intake_date='2099-01-01' WHERE id=1")
        with patch('adoption_only_runtime.enrich_fresh_demo', side_effect=corrupt):
            with self.assertRaisesRegex(ValueError, 'changed a verified analysis identity'):
                self.prepare()
        self.assertFalse(self.dest.exists())
        self.assertFalse(list(self.root.glob('.offline-demo-*')))

    def test_real_v8_assets(self):
        # Requires the original repository's pinned alias and description assets.
        result = self.prepare()
        self.assertEqual(result['analysis_status_counts'], {'analyzed': 29, 'stale': 51})
        self.assert_release()
        with closing(readonly(self.dest)) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM v7_demo_aliases').fetchone()[0], 80)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM animals WHERE trim(description)<>''").fetchone()[0], 80)


if __name__ == '__main__':
    unittest.main()
