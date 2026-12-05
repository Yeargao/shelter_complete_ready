"""Test the actual tracked source-only seed and bootstrap protections."""
from contextlib import closing
import hashlib
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from adoption_only_runtime import SEED,DIGEST,provision,validate_db
from adoption_speed import AdoptionSpeedPredictor
from bifor_showcase_seed import ARCHIVE,MODEL_SHA,SyntheticShowcaseAdoptionService
from adoption_priority_policy import QUESTIONS

class AdoptionOnly(unittest.TestCase):
    def test_actual_seed_and_no_overwrite(self):
        self.assertEqual(hashlib.sha256(SEED.read_bytes()).hexdigest(),DIGEST.read_text().strip())
        validate_db(SEED,seed=True)
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'adoption-only-demo-test.sqlite3'
            self.assertEqual(provision(dest),dest)
            with closing(sqlite3.connect(dest)) as db:
                db.row_factory=sqlite3.Row
                svc=SyntheticShowcaseAdoptionService(AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA))
                rows=svc.recommendations(db,dict.fromkeys(QUESTIONS,2))['recommendations']
                self.assertEqual(len(rows),80)
                db.execute("UPDATE animals SET vaccinated='no' WHERE id=1");db.commit()
            before=dest.read_bytes()
            provision(dest)
            self.assertEqual(dest.read_bytes(),before)
            with self.assertRaises(ValueError):provision(Path(td)/'showcase.sqlite3')
            wrong=Path(td)/'adoption-only-demo-bad.sqlite3'
            wrong.write_bytes(b'not a database')
            with self.assertRaises((ValueError,sqlite3.Error)):provision(wrong)
            self.assertEqual(wrong.read_bytes(),b'not a database')
            self.assertEqual(hashlib.sha256(SEED.read_bytes()).hexdigest(),DIGEST.read_text().strip())

if __name__=='__main__':unittest.main()
