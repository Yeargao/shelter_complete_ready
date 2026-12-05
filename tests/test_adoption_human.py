import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from adoption_human import *
from adoption_features import FEATURE_NAMES
class HumanTests(unittest.TestCase):
    def setUp(self):
        self.q={"source":SOURCE,"scoring_version":SCORE_VERSION,"items":[{"id":str(i+1),"trait":TRAITS[i//60],
            "reverse":i%2==1,"text":"synthetic test item"} for i in range(300)]}
        self.p={"scoring_version":SCORE_VERSION,"classification_version":"quantile-rules-v1",
            "development_rows":100,"thresholds":{t:{"low":.4,"high":.7} for t in TRAITS}}
    def test_score_reverse_and_validation(self):
        a={i["id"]:5 if not i["reverse"] else 1 for i in self.q["items"]}
        self.assertEqual(human_scores(self.q,a),dict.fromkeys(TRAITS,1))
        a.pop("1")
        with self.assertRaises(ValueError):human_scores(self.q,a)
        a["1"]=True
        with self.assertRaises(ValueError):human_scores(self.q,a)
    def test_mapping_and_zero(self):
        f=dict.fromkeys(FEATURE_NAMES,2)
        self.assertEqual(dog_ocean(f),dict.fromkeys(TRAITS,2))
        self.assertAlmostEqual(cosine(dog_ocean(f),dog_ocean(f)),1)
        self.assertIsNone(cosine(dict.fromkeys(TRAITS,0),dog_ocean(f)))
        self.assertEqual(human_ocean(dict.fromkeys(TRAITS,.6)),dict.fromkeys(TRAITS,2))
    def test_profile_abstains_and_specific_rule(self):
        s=dict.fromkeys(TRAITS,.5)
        self.assertEqual(classify(s,self.p),"unclassified")
        self.assertEqual(classify(dict(s,C=.9,E=.3),self.p),"overcontrolled")
        self.assertEqual(classify(dict(s,A=.9,N=.3),self.p),"resilient")
if __name__=="__main__":unittest.main()
