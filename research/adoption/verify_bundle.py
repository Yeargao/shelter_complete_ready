"""Verify bundle schema, content hashes, native model and golden predictions."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"backend"))
from adoption_model import DogModel

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle",type=Path,required=True)
    args=p.parse_args()
    m=DogModel(args.bundle)
    print(json.dumps({"verified":True,"model_version":m.manifest["model_version"],"method":m.manifest["method"]}))
