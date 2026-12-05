"""PetMatch contract tests; fixture pairs are not research evidence."""
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
sys.path.insert(0,str(ROOT/"research/adoption"))
from petmatch import *
from petmatch_pipeline import load_records,pairs
class PetMatchTests(unittest.TestCase):
    def setUp(self):
        self.f=dict(zip(FIELDS,("adult","small","female","yes","no","unknown")))
        self.a=dict(zip(FIELDS,(5,5,3,1,1,1)))
    def test_unrestricted_and_hard_constraints(self):
        self.assertEqual(proxy_label(self.f,self.a),1)
        for k in ("good_with_dogs","good_with_cats"):
            a={**self.a,k:2}
            self.assertFalse(compatible(self.f,a));self.assertEqual(proxy_label(self.f,a),0)
        self.assertTrue(compatible(self.f,{**self.a,"good_with_children":2}))
    def test_validation_and_order(self):
        self.assertEqual(len(pair_vector(self.f,self.a)),12)
        self.assertEqual(pair_vector(self.f,self.a)[:6],[2,0,1,1,0,-1])
        for bad in ({**self.a,"age":True},{**self.a,"size":6},{**self.a,"good_with_cats":3},{"age":1}):
            with self.assertRaises(ValueError):validate_answers(bad)
        self.assertEqual(len(questions()),6)
    def test_complete_rows_only(self):
        raw=b"id,species,breed_primary,fixed,age,size,sex,env_children,env_dogs,env_cats\n1,Dog,Mix,TRUE,Adult,Small,Female,TRUE,FALSE,TRUE\n2,Dog,Mix,FALSE,Adult,Small,Male,NA,TRUE,TRUE\n"
        rows,audit=load_records(raw)
        self.assertEqual(audit["complete_rows"],1);self.assertEqual(audit["missing_by_feature"]["good_with_children"],1)
        self.assertEqual(rows[0]["features"]["good_with_dogs"],"no")
        x,y=pairs(rows,42);self.assertEqual(len(x),6);self.assertEqual(y[0],1)
        with self.assertRaises(ValueError):load_records(raw+raw.splitlines(keepends=True)[1])
if __name__=="__main__":unittest.main()
