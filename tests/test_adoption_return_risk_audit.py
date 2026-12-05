"""Fixture-only tests: never evidence of original data or model performance."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "adoption"))
from return_risk_audit import audit

class ReturnRiskAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv = Path(self.temp.name) / "events.csv"
        self.dictionary = Path(self.temp.name) / "data_dictionary.csv"
        self.dictionary.write_text("column,type,description\nadoption_id,string,id\nreturned,int,target\nsize,string,size\n", encoding="utf-8")

    def run_audit(self, body):
        self.csv.write_text(body, encoding="utf-8")
        return audit(self.csv, self.dictionary, "fixture", "fixture only")

    def test_audit(self):
        result = self.run_audit("adoption_id,returned,size\na,0,small\nb,1,\nb,1,\n")
        self.assertEqual(result["target_counts"], {"0": 1, "1": 2})
        self.assertEqual(result["duplicate_id_count"], 1)
        self.assertEqual(result["duplicate_row_count"], 1)
        self.assertEqual(result["columns"]["size"]["blank_count"], 2)
        self.assertFalse(result["license_review_verified"])
        self.assertEqual(len(result["csv_sha256"]), 64)

    def test_invalid_target(self):
        for target in ("", "unknown", "2"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.run_audit(f"adoption_id,returned,size\na,0,small\nb,1,large\nc,{target},small\n")

    def test_schema_mismatch(self):
        with self.assertRaises(ValueError):
            self.run_audit("adoption_id,returned,weight\na,0,2\nb,1,3\n")

    def test_malformed_row(self):
        with self.assertRaises(ValueError):
            self.run_audit("adoption_id,returned,size\na,0\nb,1,large\n")

if __name__ == "__main__":
    unittest.main()
