"""Synthetic import integrity tests, not real ManyDogs research evidence."""
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"research/adoption"))
sys.path.insert(0,str(ROOT/"backend"))
from adoption_features import FEATURE_NAMES,SCHEMA_VERSION
from audit_manydogs import VERSION
from import_demo import import_demo

class ImportTests(unittest.TestCase):
    def test_atomic_and_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=root/"manifest.json";db=root/"manydogs-demo-test.sqlite3"
            rows=[{"source_record_id":f"test-{i}","sex":"female","sterilized":"no","breed":None,
                "age_months":None,"observation_date":"2023-01-01",
                "features":dict.fromkeys(FEATURE_NAMES,2),"coverage":{}} for i in range(80)]
            m={"source_dataset":"ManyDogs 1","source_version":VERSION,"feature_schema_version":SCHEMA_VERSION,
               "feature_names":list(FEATURE_NAMES),"min_fraction":.8,"seed":42,"records":rows}
            path.write_text(json.dumps(m));d=date(2025,1,1)
            self.assertTrue(import_demo(path,db,d)["created"])
            self.assertFalse(import_demo(path,db,d)["created"])
            with sqlite3.connect(db) as c:
                self.assertEqual(c.execute("SELECT COUNT(*) FROM animals").fetchone()[0],80)
                self.assertEqual(c.execute("SELECT COUNT(*) FROM adoption_dog_features").fetchone()[0],80)
                self.assertEqual(c.execute("SELECT COUNT(*) FROM animals WHERE sterilized='no' AND health_status='unknown'").fetchone()[0],80)
                self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())
            before=db.read_bytes();rows[-1]["features"]["energy"]=9;path.write_text(json.dumps(m))
            with self.assertRaises(FileExistsError):import_demo(path,db,d)
            self.assertEqual(before,db.read_bytes())
            other=root/"manydogs-demo-invalid.sqlite3"
            with self.assertRaises(ValueError):import_demo(path,other,d)
            self.assertFalse(other.exists())
if __name__=="__main__":unittest.main()
