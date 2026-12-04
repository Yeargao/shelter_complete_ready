"""Versioned JSON/native-XGBoost bundle for an explicitly experimental model.

No model import or file IO until called by an adoption request or offline verifier.
"""
import hashlib
import json
import math
from pathlib import Path
from adoption_features import FEATURE_NAMES, SCHEMA_VERSION, vector

BUNDLE_VERSION = "adoption-bundle-v1"
METHOD = "cbarq14-generalized-experimental-v1"
# Paper Table 1, pp. 68, numerical reference only; labels inferred from
# Table 2/6 and not asserted to be the authors' exact class-ID encoding.
REFERENCE_CENTERS = (
    (1.002,.125,2.192,.968,1.129,2.589,2.874,.505,.735,.555,.682,2.338,2.131,2.094),
    (.281,.046,.491,.384,.313,2.874,1.498,.258,.457,.232,.354,1.449,1.510,1.336),
    (.406,.076,.583,.473,.385,2.656,2.355,.275,.584,.554,.512,2.389,2.170,2.664),
    (1.118,.115,1.252,1.555,.521,2.397,2.261,1.283,1.251,1.517,1.400,1.379,1.549,1.567),
    (1.203,.248,1.347,.654,.662,2.509,1.613,.690,.888,.858,1.100,2.090,2.031,2.132),
)
CLASS_LABELS = ("vigorous_and_spirited","calm_and_compliant","energetic_and_trainable",
                "anxious_but_trainable","energetic_and_assertive")
FILES = ("dog_model.json","preprocessing.json","metrics.json","golden_cases.json")
HUMAN_FILES = ("questionnaire.json","human_profile.json","compatibility.json")
def sha256(raw):
    return hashlib.sha256(raw).hexdigest()

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def validate_preprocessing(p):
    if p["feature_names"]!=list(FEATURE_NAMES) or p["schema"]!=SCHEMA_VERSION:
        raise ValueError("Feature schema mismatch")
    if p["class_labels"]!=list(CLASS_LABELS):
        raise ValueError("Class mapping mismatch")
    for name in ("mean","scale","imputation"):
        vals=p[name]
        if len(vals)!=len(FEATURE_NAMES) or any(type(v) not in (int,float) or not math.isfinite(v) for v in vals):
            raise ValueError("Invalid preprocessing parameters")
    if any(v<=0 for v in p["scale"]) or any(not 0<=v<=4 for v in p["imputation"]):
        raise ValueError("Invalid preprocessing scale or mean")

class DogModel:
    def __init__(self, directory):
        import xgboost as xgb
        directory=Path(directory)
        self.manifest=read_json(directory/"manifest.json")
        m=self.manifest
        if (m["bundle_version"]!=BUNDLE_VERSION or m["method"]!=METHOD
                or m["feature_schema_version"]!=SCHEMA_VERSION or m["xgboost_version"]!=xgb.__version__):
            raise ValueError("Incompatible model bundle")
        if set(m["sha256"]) not in (set(FILES),set(FILES+HUMAN_FILES)):
            raise ValueError("Incomplete bundle")
        for name in m["sha256"]:
            if sha256((directory/name).read_bytes())!=m["sha256"][name]:
                raise ValueError("Bundle digest mismatch: "+name)
        self.preprocessing=read_json(directory/"preprocessing.json")
        validate_preprocessing(self.preprocessing)
        self.booster=xgb.Booster()
        self.booster.load_model(str(directory/"dog_model.json"))
        if self.booster.feature_names!=list(FEATURE_NAMES) or self.booster.num_features()!=14:
            raise ValueError("Model feature ordering mismatch")
        cases=read_json(directory/"golden_cases.json")
        if not isinstance(cases,list) or not cases:
            raise ValueError("Missing golden cases")
        actual=self.predict([c["features"] for c in cases])
        if actual!=[c["class_id"] for c in cases]:
            raise ValueError("Golden inference mismatch")

    def predict(self, rows):
        import numpy as np
        import xgboost as xgb
        if not rows:return []
        p=self.preprocessing
        arr=np.asarray([vector(r) for r in rows],dtype=float)
        arr=(arr-np.asarray(p["mean"]))/np.asarray(p["scale"])
        probabilities=self.booster.predict(xgb.DMatrix(arr,feature_names=list(FEATURE_NAMES)))
        if probabilities.shape!=(len(rows),5) or not np.isfinite(probabilities).all():
            raise ValueError("Invalid prediction output")
        return probabilities.argmax(axis=1).tolist()
