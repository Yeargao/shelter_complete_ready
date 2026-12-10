"""Integration with the verified synthetic indexed fixture; never use a live DB."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from export_offline_release import file_sha
from offline_analysis import TABLE, backup, readonly
from prepare_offline_demo import prepare


@unittest.skipUnless(os.getenv('SHELTER_TEST_ANALYSIS_DB') and os.getenv('SHELTER_TEST_RELEASE_DB'),
                     'Verified synthetic indexed source and derived release required')
class OfflineDemoTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.original = Path(os.environ['SHELTER_TEST_ANALYSIS_DB']).resolve(strict=True)
        self.original_sha = file_sha(self.original)
        self.release = Path(os.environ['SHELTER_TEST_RELEASE_DB']).resolve(strict=True)
        self.release_sha = file_sha(self.release)
        self.seed = backup(self.original, self.root / 'seed.sqlite3')
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute(f'DROP TABLE {TABLE}')
        self.dest = self.root / 'adoption-only-demo-test.sqlite3'

    def run_prepare(self, **overrides):
        args = {'source_sha': file_sha(self.seed), 'release_sha': self.release_sha}
        args.update(overrides)
        return prepare(self.seed, self.release, self.dest, **args)

    @staticmethod
    def business(path):
        with closing(readonly(path)) as db:
            return [line for line in db.iterdump() if TABLE not in line]

    def test_exact_release_atomic_publication(self):
        before = self.business(self.seed)
        seed_sha = file_sha(self.seed)
        result = self.run_prepare()
        self.assertEqual(result['rows'], 80)
        self.assertTrue(result['clip_indexed'])
        self.assertEqual(file_sha(self.dest), result['prepared_sha256'])
        self.assertEqual(self.business(self.dest), before)
        with closing(readonly(self.dest)) as db, closing(readonly(self.release)) as src:
            self.assertEqual(db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall(),
                             src.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall())
        with self.assertRaises(ValueError):
            self.run_prepare()
        self.assertEqual(file_sha(self.dest), result['prepared_sha256'])
        self.assertEqual(file_sha(self.seed), seed_sha)
        self.assertEqual(file_sha(self.original), self.original_sha)
        self.assertEqual(file_sha(self.release), self.release_sha)

    def test_wrong_hash_no_destination(self):
        for args in ({'source_sha': '0'*64}, {'release_sha': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                self.run_prepare(**args)
            self.assertFalse(self.dest.exists())

    def test_changed_identity_never_published(self):
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute("UPDATE animals SET name='changed synthetic name' WHERE id=(SELECT MIN(id) FROM animals)")
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            self.run_prepare()
        self.assertFalse(self.dest.exists())
        self.assertFalse(list(self.root.glob('.offline-demo-*')))

    def test_unpinned_wal_sidecar_refused(self):
        with closing(sqlite3.connect(self.seed)) as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('UPDATE animals SET age_months=age_months+1 WHERE id=(SELECT MIN(id) FROM animals)')
            db.commit()
            with self.assertRaisesRegex(ValueError, 'sidecars'):
                self.run_prepare()
            self.assertFalse(self.dest.exists())

    def test_initialized_seed_refused(self):
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute('CREATE TABLE weekly_reports(id INTEGER PRIMARY KEY)')
        with self.assertRaisesRegex(ValueError, 'non-source-only'):
            self.run_prepare()
        self.assertFalse(self.dest.exists())

    def test_existing_destination_and_symlink_untouched(self):
        self.dest.write_bytes(b'protected existing file')
        with self.assertRaises(ValueError):
            self.run_prepare()
        self.assertEqual(self.dest.read_bytes(), b'protected existing file')
        self.dest.unlink()
        self.dest.symlink_to(self.seed)
        seed_sha = file_sha(self.seed)
        with self.assertRaises(ValueError):
            self.run_prepare()
        self.assertEqual(file_sha(self.seed), seed_sha)


    def source_only(self):
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute('DROP TABLE clip_intake_checks')
            db.execute('DROP TABLE clip_photo_embeddings')

    def test_source_only_exact_release_and_saved_status(self):
        self.source_only()
        before = self.business(self.seed)
        seed_sha = file_sha(self.seed)
        result = self.run_prepare()
        self.assertEqual(result['rows'], 80)
        self.assertFalse(result['clip_indexed'])
        self.assertEqual(self.business(self.dest), before)
        from offline_adoption import saved
        with closing(readonly(self.dest)) as db, closing(readonly(self.release)) as src:
            self.assertEqual(db.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall(),
                             src.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall())
            db.row_factory = sqlite3.Row
            statuses = [saved(db, animal)['status'] for animal in db.execute('SELECT * FROM animals')]
            self.assertEqual(statuses, ['analyzed'] * 80)
        self.assertEqual(file_sha(self.seed), seed_sha)
        self.assertEqual(file_sha(self.original), self.original_sha)
        self.assertEqual(file_sha(self.release), self.release_sha)

    def test_source_only_tampered_photo_refused_even_with_updated_sha(self):
        self.source_only()
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute('UPDATE bifor_showcase_photos SET content=? WHERE rowid=(SELECT MIN(rowid) FROM bifor_showcase_photos)', (b'bad photo',))
        with self.assertRaisesRegex(ValueError, 'Source photo hash or provenance mismatch'):
            self.run_prepare()
        self.assertFalse(self.dest.exists())
        self.assertFalse(list(self.root.glob('.offline-demo-*')))

    def test_source_only_tampered_archive_audit_refused_even_with_updated_sha(self):
        self.source_only()
        with closing(sqlite3.connect(self.seed)) as db, db:
            db.execute("UPDATE bifor_showcase_marker SET source_audits_json='[]'")
        with self.assertRaisesRegex(ValueError, 'Source archive audit mismatch'):
            self.run_prepare()
        self.assertFalse(self.dest.exists())
        self.assertFalse(list(self.root.glob('.offline-demo-*')))


if __name__ == '__main__':
    unittest.main()
