"""Deterministic synthetic data contract, not real-world validity evidence."""
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"research/adoption"))
from synthetic_return_risk import generate,simulated_logit,EVENT_FIELDS,DISPLAY_FIELDS
from adoption_return_risk_features import DOG,ADOPTER,FEATURES,validate

class SyntheticReturnRiskTests(unittest.TestCase):
    def test_counts_and_schema(self):
        rows,display=generate(42,500,80)
        self.assertEqual((len(DOG),len(ADOPTER),len(FEATURES)),(14,7,21))
        self.assertEqual((len(rows),len(display)),(500,80))
        self.assertEqual(set(rows[0]),set(EVENT_FIELDS))
        self.assertEqual(set(display[0]),set(DISPLAY_FIELDS))
        self.assertEqual({r["returned"] for r in rows},{0,1})
        for k in ("adoption_id","dog_id","adopter_id"):
            self.assertEqual(len({r[k] for r in rows}),500)
        self.assertFalse({r["dog_id"] for r in rows}&{r["dog_id"] for r in display})
        self.assertTrue(all("returned" not in r and "adopter_id" not in r for r in display))

    def test_repeatability_and_reserve_independent(self):
        self.assertEqual(generate(42,20,5),generate(42,20,5))
        self.assertNotEqual(generate(42,20,5),generate(43,20,5))
        self.assertEqual(generate(42,20,5)[1],generate(42,50,5)[1])

    def test_simulated_mismatch_direction(self):
        row=generate(42,2,1)[0][0]
        d={k:row[k] for k in DOG};a={k:row[k] for k in ADOPTER}
        d.update(energy_level=4,separation_anxiety=4)
        self.assertGreater(simulated_logit(d,{**a,"activity_minutes":15,"alone_hours":12}),
                           simulated_logit(d,{**a,"activity_minutes":180,"alone_hours":0}))

    def test_reject_invalid(self):
        r=generate(42,2,1)[0][0]
        a={k:r[k] for k in ADOPTER}
        for bad in ({**a,"alone_hours":25},{**a,"yard":True},{**a,"home_type":"unknown"},{**a,"returned":0}):
            with self.assertRaises(ValueError):validate(bad,ADOPTER)

if __name__=="__main__":unittest.main()
