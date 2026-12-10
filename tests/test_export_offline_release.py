"""Export regression; set SHELTER_TEST_ANALYSIS_DB to a verified 80-row fixture."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from export_offline_release import export, file_sha
from offline_analysis import TABLE, backup


@unittest.skipUnless(os.getenv('SHELTER_TEST_ANALYSIS_DB'), 'Verified offline fixture required')
class ReleaseExportTests(unittest.TestCase):
    def setUp(self):
        self.source=Path(os.environ['SHELTER_TEST_ANALYSIS_DB']).resolve(strict=True)
        self.sha=file_sha(self.source)
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def test_exact_rows_only(self):
        dest=self.root/'release.sqlite3'
        report=export(self.source,dest,self.sha)
        self.assertEqual(report['rows'],80)
        self.assertFalse(report['runtime_db'])
        self.assertEqual(report['release_sha256'],file_sha(dest))
        with closing(sqlite3.connect(self.source)) as a, closing(sqlite3.connect(dest)) as b:
            self.assertEqual(a.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall(),b.execute(f'SELECT * FROM {TABLE} ORDER BY animal_id').fetchall())
            self.assertEqual({r[0] for r in b.execute("SELECT name FROM sqlite_master WHERE type='table'")},{'animals',TABLE})
            self.assertEqual([r[1] for r in b.execute('PRAGMA table_info(animals)')],['id'])
        self.assertEqual(file_sha(self.source),self.sha)
        with self.assertRaises(FileExistsError):export(self.source,dest,self.sha)

    def test_wrong_hash_refused(self):
        dest=self.root/'release.sqlite3'
        with self.assertRaisesRegex(ValueError,'digest mismatch'):export(self.source,dest,'0'*64)
        self.assertFalse(dest.exists())

    def test_missing_row_refused(self):
        tampered=backup(self.source,self.root/'tampered.sqlite3')
        with closing(sqlite3.connect(tampered)) as db,db:
            db.execute(f'DELETE FROM {TABLE} WHERE animal_id=(SELECT MIN(animal_id) FROM {TABLE})')
        dest=self.root/'release.sqlite3'
        with self.assertRaisesRegex(ValueError,'coverage'):export(tampered,dest,file_sha(tampered))
        self.assertFalse(dest.exists())

    def test_non_synthetic_refused(self):
        tampered=backup(self.source,self.root/'non-synthetic.sqlite3')
        with closing(sqlite3.connect(tampered)) as db,db:
            db.execute("UPDATE bifor_showcase_marker SET schema='not-a-synthetic-fixture'")
        dest=self.root/'release.sqlite3'
        with self.assertRaisesRegex(ValueError,'isolated synthetic'):export(tampered,dest,file_sha(tampered))
        self.assertFalse(dest.exists())

if __name__=='__main__':unittest.main()
