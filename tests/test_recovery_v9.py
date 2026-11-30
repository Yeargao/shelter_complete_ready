"""Historical migration evidence and clinical scope regression tests."""
import sqlite3
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import historical_recovery as archive
import test_recovery_v4 as v4
import clinical_record_correction as clinical

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE animal_stay_history(id INTEGER,animal_id INTEGER,intake_date TEXT,exit_date TEXT)')
        self.db.executemany('INSERT INTO animal_stay_history VALUES (?,?,?,?)',[(1,7,'2026-01-01','2026-01-02'),(2,7,'2026-01-02','2026-01-02'),(3,8,None,None)])
        self.db.execute('CREATE TABLE task_report_history(id INTEGER,note TEXT)')
        self.db.executemany('INSERT INTO task_report_history VALUES (?,?)',[(1,'舊紀錄'),(1,'舊紀錄')])
    def test_snapshot_preserves_duplicates_same_day_and_null(self):
        before=self.db.execute('SELECT * FROM animal_stay_history').fetchall()
        archive.migrate(self.db);p=archive.verify(self.db,True)
        self.assertTrue(p['archive_integrity']);self.assertEqual(p['archived_rows'],5)
        self.assertEqual(before,self.db.execute('SELECT * FROM animal_stay_history').fetchall())
        self.assertFalse(p['authorizes_automatic_correction'])
        self.assertEqual(p['provenance'],'observed_unverified')
    def test_idempotency_and_live_edits_do_not_rewrite_history(self):
        archive.migrate(self.db);old=archive.verify(self.db,True)
        self.db.execute('DELETE FROM animal_stay_history');archive.migrate(self.db)
        self.assertEqual(old,archive.verify(self.db,True))
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute('DELETE FROM weekly_legacy_recovery_archive')
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute('UPDATE weekly_legacy_recovery_manifest SET row_count=0')
    def test_manager_only_and_corruption_detection(self):
        archive.migrate(self.db)
        with self.assertRaises(PermissionError):archive.verify(self.db,False)
        self.db.execute("INSERT INTO weekly_legacy_recovery_archive VALUES ('task_report_history',99,'{}','bad')")
        self.assertFalse(archive.verify(self.db,True)['archive_integrity'])
    def test_outer_transaction_rollback(self):
        self.db.commit();self.db.execute('BEGIN');archive.migrate(self.db);self.db.rollback()
        self.assertIsNone(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='weekly_legacy_recovery_archive'").fetchone())

class ClinicalScopeTests(unittest.TestCase):
    def setUp(self):
        self.fixture=v4.V4Tests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups);self.db=self.fixture.db
    def test_raw_state_change_blocks_date_amendment(self):
        with self.db:
            _,fid,_=self.fixture.attested()
            self.db.execute("UPDATE weekly_tasks SET state='pending' WHERE task_id='d'")
            with self.assertRaisesRegex(ValueError,'原始回報任務已變動'):clinical.records(self.db,fid,True)

class FunctionRegistryTests(unittest.TestCase):
    def test_named_read_only_specs(self):
        # Full application checks its actual module; offline candidate verifies
        # the exact registry excerpt and transform without importing missing dependencies.
        root=Path(__file__).resolve().parents[1]
        if (root/'backend/chat_semantic.py').exists():
            from chat_semantic import resolve_function
        else:
            from dataclasses import dataclass
            from patch_chat_dispatch import semantic
            from verify_exact_sources import fnv
            source=(root/'verification_sources/chat_semantic_registry_excerpt.txt').read_text()
            self.assertEqual(fnv(source),0xa15984cc)
            scope={'dataclass':dataclass};exec(compile(semantic(source),'registry_excerpt','exec'),scope)
            resolve_function=scope['resolve_function']
        for name in ('list_correction_requests','query_amendment_capability','verify_legacy_recovery'):
            spec=resolve_function(name,'manager','QUERY')
            self.assertFalse(spec.writes);self.assertFalse(spec.confirmation)
            self.assertIsNone(spec.model_schema)
            with self.assertRaises(ValueError):resolve_function(name,'manager','QUERY','QueryTimeSelection')
        with self.assertRaises(ValueError):resolve_function('verify_legacy_recovery','caregiver')
