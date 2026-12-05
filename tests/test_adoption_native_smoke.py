"""Real native-XGBoost software contract on synthetic inputs; no empirical claims."""
import csv
import hashlib
import random
import sys
import tempfile
import unittest
from pathlib import Path
from importlib.util import find_spec
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"research/adoption"))
sys.path.insert(0,str(ROOT/"backend"))
from adoption_features import FEATURE_NAMES
from adoption_model import DogModel,REFERENCE_CENTERS
from train import train

@unittest.skipUnless(all(find_spec(p) for p in ("numpy","pandas","sklearn","imblearn","xgboost")),"optional native ML dependencies not installed; dedicated workflow installs them")
class NativeSmokeTests(unittest.TestCase):
    def test_native_roundtrip_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=root/"dogs.csv";bundle=root/"bundle"
            rng=random.Random(42)
            with data.open("w",newline="") as f:
                w=csv.writer(f);w.writerow(["DogID",*FEATURE_NAMES])
                for i,center in enumerate(REFERENCE_CENTERS):
                    for j in range(40):
                        w.writerow([f"{i}-{j}",*[max(0,min(4,v+rng.uniform(-.05,.05))) for v in center]])
            train(data,bundle,42,hashlib.sha256(data.read_bytes()).hexdigest())
            m=DogModel(bundle)
            self.assertEqual(len(m.predict([dict(zip(FEATURE_NAMES,row)) for row in REFERENCE_CENTERS])),5)
            p=bundle/"preprocessing.json";p.write_text(p.read_text()+" ")
            with self.assertRaises(ValueError):DogModel(bundle)
if __name__=="__main__":unittest.main()
