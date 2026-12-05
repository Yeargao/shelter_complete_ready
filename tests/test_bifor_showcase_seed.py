"""Synthetic fixture integration; actual native XGBoost, no actual BIFOR weights."""
import tempfile
import unittest
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from test_bifor_dataset import archive
from bifor_showcase_seed import create_showcase, SyntheticShowcaseAdoptionService, ARCHIVE, MODEL_SHA, SCHEMA
from adoption_speed import AdoptionSpeedPredictor
from adoption_priority_policy import QUESTIONS

class ShowcaseSeedTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.sib=archive(root/'s.zip','Sibetan',{str(i):[2*i+1,2*i+2] for i in range(59)},{str(i):[i] for i in range(59)})
        self.yt=archive(root/'y.zip','YT-BB-Dog',{str(i):[200+2*i,201+2*i] for i in range(21)})
        self.db=root/'bifor-demo-showcase-test.sqlite3'
        self.ref=date(2026,12,5)

    def test_seed_integrity_and_live_adoption(self):
        result=create_showcase(self.sib,self.yt,self.db,self.ref)
        self.assertEqual(result['adoption_inference_count'],80)
        self.assertEqual(result['photos'],160)
        self.assertFalse(result['bifor_index_ready'])
        with closing(sqlite3.connect(self.db)) as db:
            db.row_factory=sqlite3.Row
            self.assertEqual(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0],80)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM bifor_showcase_source WHERE synthetic_rule=?",(SCHEMA,)).fetchone()[0],80)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM animals a WHERE (a.vaccinated='yes') != EXISTS(SELECT 1 FROM vaccination_records v WHERE v.animal_id=a.id)").fetchone()[0],0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM animals a WHERE (a.dewormed='yes') != EXISTS(SELECT 1 FROM deworming_events d WHERE d.animal_id=a.id)").fetchone()[0],0)
            svc=SyntheticShowcaseAdoptionService(AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA))
            yes={k:2 for k in QUESTIONS}
            rows=svc.recommendations(db,yes)['recommendations']
            self.assertEqual(len(rows),80)
            self.assertEqual([r['predicted_adoption_speed'] for r in rows],sorted([r['predicted_adoption_speed'] for r in rows],reverse=True))
            db.execute("UPDATE animals SET vaccinated='no' WHERE id=1")
            strict={**yes,'accept_unvaccinated':1}
            self.assertNotIn(1,[r['animal_id'] for r in svc.recommendations(db,strict)['recommendations']])
            db.execute("UPDATE animals SET vaccinated='yes' WHERE id=1")
            self.assertIn(1,[r['animal_id'] for r in svc.recommendations(db,strict)['recommendations']])
            db.execute("UPDATE animals SET health_status='unknown' WHERE id=1")
            self.assertNotIn(1,[r['animal_id'] for r in svc.recommendations(db,yes)['recommendations']])
        before=self.db.read_bytes()
        with self.assertRaises(FileExistsError):create_showcase(self.sib,self.yt,self.db,self.ref)
        self.assertEqual(before,self.db.read_bytes())

    def test_incomplete_does_not_create_database(self):
        with self.assertRaises(ValueError):create_showcase(self.sib,None,self.db,self.ref)
        self.assertFalse(self.db.exists())

if __name__=='__main__':unittest.main()
