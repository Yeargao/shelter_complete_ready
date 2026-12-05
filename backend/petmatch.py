"""PetMatch-inspired proxy compatibility, not a validated adoption-outcome model."""
import hashlib
import json
import math
from pathlib import Path

VERSION = "petmatch-six-v1"
SOURCE = "PetFinder US Shelter Dogs"
SOURCE_VERSION = "06700edc46aa423f2c1247cddbad0aa1afd301e8"
SOURCE_BLOB = "592edeae9a4e0c76428cf7c1838475fe30180e42"
FIELDS = ("age", "size", "gender", "good_with_children", "good_with_dogs", "good_with_cats")
CATEGORIES = (("baby","young","adult","senior"), ("small","medium","large","extra large"), ("male","female"), ("no","yes"), ("no","yes"), ("no","yes"))
NAMES = ("偏好的犬隻年齡","偏好的犬隻體型","偏好的犬隻性別","家中是否有孩童","家中是否有其他犬隻","家中是否有貓")
LABELS = (("幼犬","年輕犬","成犬","高齡犬"),("小型","中型","大型","超大型"),("公","母"))
LIMITATIONS = ["歷史 PetFinder 刊登資料，非目前可領養犬或真實收容病歷。",
    "模型以明示規則產生的配對標籤訓練，分數不是實際領養成功率，也不是原論文的驗證結果。",
    "孩童、犬、貓的相容性未知或不相容時，不列入有該家庭條件的推薦；仍需專業評估。"]
FEATURES = [f"dog_{k}" for k in FIELDS] + [f"request_{k}" for k in FIELDS]

def validate_features(f):
    if not isinstance(f,dict) or set(f)!=set(FIELDS):
        raise ValueError("Invalid dog feature schema")
    for k, choices in zip(FIELDS,CATEGORIES):
        if f[k] not in (*choices,"unknown"):
            raise ValueError("Invalid dog category")
    return f

def validate_answers(a):
    if not isinstance(a,dict) or set(a)!=set(FIELDS):
        raise ValueError("請回答全部六題")
    for i,k in enumerate(FIELDS):
        maximum=len(CATEGORIES[i])+1 if i<3 else 2
        if type(a[k]) is not int or not 1<=a[k]<=maximum:
            raise ValueError("問卷選項無效")
    return a

def questions():
    items=[]
    for i,k in enumerate(FIELDS):
        labels=(*LABELS[i],"不限") if i<3 else ("沒有","有")
        items.append({"id":k,"text":NAMES[i],"options":[{"value":j+1,"label":s} for j,s in enumerate(labels)]})
    return items

def compatible(f,a):
    return all(a[k]!=2 or f[k]=="yes" for k in FIELDS[3:])

def pair_vector(f,a):
    validate_features(f);validate_answers(a)
    return [CATEGORIES[i].index(f[k]) if f[k] in CATEGORIES[i] else -1 for i,k in enumerate(FIELDS)] + [a[k]-1 for k in FIELDS]

def proxy_label(f,a):
    return int(compatible(f,a) and all(a[k]==len(CATEGORIES[i])+1 or f[k]==CATEGORIES[i][a[k]-1] for i,k in enumerate(FIELDS[:3])))

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

class PetMatchModel:
    def __init__(self,directory):
        import xgboost as xgb
        d=Path(directory)
        self.manifest=read_json(d/"manifest.json")
        m=self.manifest
        if m.get("schema")!=VERSION or m.get("source_version")!=SOURCE_VERSION or m.get("source_blob")!=SOURCE_BLOB or m.get("features")!=FEATURES or m.get("xgboost_version")!=xgb.__version__ or m.get("target")!="synthetic_rule_agreement":
            raise ValueError("Incompatible PetMatch model")
        if set(m["sha256"])!={"model.json","metrics.json","golden.json"}:
            raise ValueError("Incomplete model")
        for name,digest in m["sha256"].items():
            if sha((d/name).read_bytes())!=digest:raise ValueError("Bundle digest mismatch")
        self.booster=xgb.Booster()
        self.booster.load_model(str(d/"model.json"))
        if self.booster.feature_names!=FEATURES or self.booster.num_features()!=len(FEATURES):
            raise ValueError("Feature order mismatch")
        cases=read_json(d/"golden.json")
        if not cases:raise ValueError("Missing golden predictions")
        pred=self.predict([c["vector"] for c in cases])
        if any(abs(p-c["prediction"])>1e-6 for p,c in zip(pred,cases)):
            raise ValueError("Golden inference mismatch")

    def predict(self,vectors):
        import numpy as np
        import xgboost as xgb
        if not vectors:return []
        scores=self.booster.predict(xgb.DMatrix(np.asarray(vectors,dtype=float),feature_names=FEATURES))
        if scores.shape!=(len(vectors),) or any(not math.isfinite(float(p)) or not 0<=p<=1 for p in scores):
            raise ValueError("Invalid model output")
        return [float(p) for p in scores]

    def public_questionnaire(self):
        return {"questionnaire_version":VERSION,"model_version":self.manifest["model_version"],"language":"zh-TW","limitations":LIMITATIONS,"items":questions(),"options":[]}

    def recommendations(self,db,a):
        validate_answers(a)
        rows=db.execute("""SELECT a.id,a.name,a.breed,a.age_months,a.sex,f.features_json,f.feature_schema_version
            FROM animals a JOIN adoption_dog_features f ON a.id=f.animal_id
            WHERE a.is_active=1 AND a.species='dog' AND f.source_dataset=? AND f.source_version=? ORDER BY a.id""",(SOURCE,SOURCE_VERSION)).fetchall()
        accepted=[]
        for row in rows:
            try:
                if row["feature_schema_version"]!=VERSION:continue
                f=validate_features(json.loads(row["features_json"]))
                if compatible(f,a):accepted.append((row,f))
            except (ValueError,TypeError,KeyError):continue
        scores=self.predict([pair_vector(f,a) for _,f in accepted])
        unrestricted=all(a[k]==len(CATEGORIES[i])+1 for i,k in enumerate(FIELDS[:3])) and all(a[k]==1 for k in FIELDS[3:])
        result=[]
        for (row,f),score in zip(accepted,scores):
            matched=[NAMES[i] for i,k in enumerate(FIELDS[:3]) if a[k]!=len(CATEGORIES[i])+1 and f[k]==CATEGORIES[i][a[k]-1]]
            unmet=[NAMES[i] for i,k in enumerate(FIELDS[:3]) if a[k]!=len(CATEGORIES[i])+1 and f[k]!=CATEGORIES[i][a[k]-1]]
            reason=("符合："+ "、".join(matched) if matched else "無指定或吻合的外觀偏好") + ("；未符合："+"、".join(unmet) if unmet else "")
            result.append({"animal_id":row["id"],"name":row["name"],"breed":row["breed"],"age_months":row["age_months"],"age_class":f["age"],"size_class":f["size"],"trait_label":"家庭條件已篩選","similarity":1.0 if unrestricted else score,"reason":reason,"limitations":LIMITATIONS})
        result.sort(key=lambda r:(-r["similarity"],r["animal_id"]))
        for i,r in enumerate(result,1):r["rank"]=i
        return {"changed":False,"model_version":self.manifest["model_version"],"questionnaire_version":VERSION,"candidate_count":len(rows),"excluded_count":len(rows)-len(result),"limitations":LIMITATIONS,"recommendations":result}
