import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from adoption_features import FEATURE_NAMES, GROUPS, item_column, item_value, score_row, vector

class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.row={item_column(n):"Never" for n in range(1,101)}
        for n in range(9,36): self.row[item_column(n)]="No aggression"
        for n in range(36,54): self.row[item_column(n)]="No fear"
        for n in range(62,68): self.row[item_column(n)]="No excitability"
    def test_mapping(self):
        self.assertEqual(len(FEATURE_NAMES),14)
        self.assertEqual(len({item_column(n) for n in range(1,101)}),100)
        self.assertEqual(item_column(91),"cbarq_miscellaneous_18")
        self.assertEqual(item_column(27),"cbarq_aggression_19")
        self.assertEqual(item_value(5,"Never"),4)
        self.assertEqual(item_value(5,"Always"),0)
        self.assertEqual(item_value(9,"Serious aggression"),4)
        self.assertIsNone(item_value(9,"Not Observed"))
        with self.assertRaises(ValueError): item_value(9,"Never")
    def test_scores_and_missing(self):
        scores,cov=score_row(self.row)
        self.assertEqual(scores["trainability"],1.5)
        self.assertEqual(scores["strangeraggr"],0)
        self.assertEqual(len(vector(scores)),14)
        for n in GROUPS["strangeraggr"][:2]: self.row[item_column(n)]="NA"
        self.assertEqual(score_row(self.row)[0]["strangeraggr"],0)
        self.row[item_column(GROUPS["strangeraggr"][2])]="NA"
        self.assertIsNone(score_row(self.row)[0]["strangeraggr"])
        self.row[item_column(32)]="Not observed"
        self.assertIsNone(score_row(self.row,min_fraction=.8)[0]["dogrivalry"])
        self.assertEqual(score_row(self.row,min_fraction=.75)[0]["dogrivalry"],0)
    def test_vector_fail_closed(self):
        scores,_=score_row(self.row)
        for bad in (None,float("nan"),True,5,-1):
            with self.subTest(bad=bad),self.assertRaises(ValueError): vector(dict(scores,energy=bad))
        with self.assertRaises(ValueError): vector(dict(scores,extra=0))

if __name__=="__main__": unittest.main()
