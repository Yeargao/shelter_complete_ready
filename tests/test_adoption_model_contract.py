import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from adoption_features import FEATURE_NAMES,SCHEMA_VERSION
from adoption_model import CLASS_LABELS,REFERENCE_CENTERS,validate_preprocessing

class ModelContractTests(unittest.TestCase):
    def test_reference_and_parameters(self):
        self.assertEqual(len(REFERENCE_CENTERS),5)
        self.assertTrue(all(len(r)==14 for r in REFERENCE_CENTERS))
        p={"schema":SCHEMA_VERSION,"feature_names":list(FEATURE_NAMES),
           "class_labels":list(CLASS_LABELS),"mean":[2.0]*14,"imputation":[2.0]*14,"scale":[1.0]*14}
        validate_preprocessing(p)
        for bad in (dict(p,scale=[0]*14),dict(p,feature_names=list(reversed(FEATURE_NAMES))),
                    dict(p,class_labels=["wrong"]*5),dict(p,imputation=[5]*14)):
            with self.subTest(bad=bad),self.assertRaises(ValueError):validate_preprocessing(bad)
if __name__=="__main__":unittest.main()
