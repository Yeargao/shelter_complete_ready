"""Exercise the read-only consistency diagnostic against a disposable SQLite fixture."""
import importlib.util
import json
import subprocess
import sys
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

spec=importlib.util.spec_from_file_location("inspect_consistency_findings",Path(__file__).resolve().parents[1]/"backend/tools/inspect_consistency_findings.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DiagnosticTest(unittest.TestCase):
    def test_reports_real_inconsistency_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"test.sqlite3"
            with sqlite3.connect(path) as db:
                db.executescript("""
                CREATE TABLE animals(id INTEGER,name TEXT,is_active INTEGER,intake_date TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT);
                CREATE TABLE vaccination_records(animal_id INTEGER,administered_date TEXT);
                CREATE TABLE deworming_events(animal_id INTEGER,intake_date TEXT,completed_date TEXT);
                CREATE TABLE weekly_issues(animal_id INTEGER,resolved_at TEXT);
                INSERT INTO animals VALUES(1,'test',1,'2026-01-01','healthy','yes','no');
                INSERT INTO animals VALUES(2,'inactive',0,'2026-01-01','healthy','yes','no');
                """)
            before=path.read_bytes()
            result=module.diagnose(path,date(2026,2,1))
            self.assertEqual(result["animals_checked"],1)
            self.assertEqual(len(result["findings"]),1)
            self.assertEqual(result["findings"][0]["animal_id"],1)
            self.assertEqual(result["findings"][0]["source"],"animals / vaccination_records")
            self.assertEqual(result["write_operations"],0)
            self.assertEqual(path.read_bytes(),before)
            self.assertEqual(module.diagnose(path,date(2026,2,1),2)["findings"],[])
            with sqlite3.connect(path) as db:
                db.execute("CREATE TABLE consistency_cache(animal_id INTEGER PRIMARY KEY,findings TEXT)")
                db.execute("INSERT INTO consistency_cache VALUES (1,'[]')")
                db.execute("CREATE TABLE weekly_reports(task_id TEXT,note TEXT)")
                db.execute("INSERT INTO weekly_reports VALUES ('old','private note')")
            before=path.read_bytes()
            result=module.diagnose(path,date(2026,2,1),include_evidence=True)
            e=result["evidence"][0]
            self.assertEqual(e["animal_id"],1)
            self.assertEqual(e["sources"]["animals"][0]["vaccinated"],"yes")
            self.assertTrue(e["cache_differs"])
            self.assertEqual(len(e["source_fingerprint"]),64)
            self.assertNotIn("weekly_reports",e["sources"])
            self.assertEqual(path.read_bytes(),before)
            for flag in ([],["--include-evidence"]):
                cli=subprocess.run([sys.executable,str(spec.origin),str(path),"--date","2026-02-01","--animal-id","1",*flag],check=True,capture_output=True,text=True,encoding="utf-8")
                parsed=json.loads(cli.stdout)
                self.assertEqual(parsed["findings"],result["findings"])
                self.assertEqual("evidence" in parsed,bool(flag))
                if flag:self.assertEqual(parsed["evidence"],result["evidence"])
                self.assertEqual(parsed["write_operations"],0)
                self.assertEqual(path.read_bytes(),before)


if __name__=="__main__":
    unittest.main()
