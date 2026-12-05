"""Pinned PetFinder data, separated 80-dog demo, and explicit proxy-label experiment."""
import argparse
import csv
import hashlib
import io
import json
import random
import sys
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"backend"))
from petmatch import SOURCE,SOURCE_VERSION,SOURCE_BLOB,VERSION,FIELDS,CATEGORIES,FEATURES,validate_features,pair_vector,proxy_label,sha,PetMatchModel

URL=f"https://raw.githubusercontent.com/the-pudding/data/{SOURCE_VERSION}/dog-shelters/allDogDescriptions.csv"
COLUMNS=("age","size","sex","env_children","env_dogs","env_cats")
def verify(raw):
    actual=hashlib.sha1(f"blob {len(raw)}".encode()+bytes([0])+raw).hexdigest()
    if actual!=SOURCE_BLOB:raise ValueError("Pinned CSV blob mismatch")
def category(value,choices):
    v=(value or "").strip().casefold()
    if choices==("no","yes"):
        v={"true":"yes","false":"no","1":"yes","0":"no"}.get(v,v)
    return v if v in choices else "unknown"
def load_records(raw):
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    required=set(COLUMNS)|{"id","species","breed_primary","fixed"}
    if not required.issubset(reader.fieldnames or []):raise ValueError("CSV headers mismatch")
    seen=set(); records=[];total=0;missing=dict.fromkeys(FIELDS,0)
    for row in reader:
        if row.get("species","").strip().casefold()!="dog":continue
        total+=1
        id=(row.get("id") or "").strip()
        if not id or id in seen:raise ValueError("Missing/duplicate source ID")
        seen.add(id)
        f={k:category(row.get(c),choices) for k,c,choices in zip(FIELDS,COLUMNS,CATEGORIES)}
        for k in FIELDS:missing[k]+=f[k]=="unknown"
        if "unknown" in f.values():continue
        records.append({"source_record_id":id,"breed":(row.get("breed_primary") or "").strip() or None,"sex":f["gender"],"sterilized":category(row.get("fixed"),("no","yes")),"age_months":None,"observation_date":"2019-09-20","features":f,"coverage":dict.fromkeys(FIELDS,1)})
    records.sort(key=lambda r:r["source_record_id"])
    return records,{"dog_rows":total,"complete_rows":len(records),"missing_by_feature":missing}
def write(path,obj):
    with path.open("x",encoding="utf-8") as stream:json.dump(obj,stream,ensure_ascii=False,indent=2,allow_nan=False)
def prepare(raw,seed):
    verify(raw)
    records,audit=load_records(raw)
    if len(records)<100:raise ValueError("Insufficient complete dogs")
    rng=random.Random(seed)
    rng.shuffle(records)
    display=records[:80]
    pool=records[80:]
    return {"source_dataset":SOURCE,"source_version":SOURCE_VERSION,"source_blob":SOURCE_BLOB,"data_sha256":sha(raw),"feature_schema_version":VERSION,"feature_names":list(FIELDS),"seed":seed,"records":display,"audit":audit,"scope":"historical listings; simulated shelter"},pool
def pairs(records,seed):
    rng=random.Random(seed);x=[];y=[]
    for r in records:
        f=validate_features(r["features"])
        exact={k:CATEGORIES[i].index(f[k])+1 for i,k in enumerate(FIELDS[:3])}
        exact.update({k:2 if f[k]=="yes" and rng.random()<.5 else 1 for k in FIELDS[3:]})
        queries=[exact]
        for _ in range(5):
            queries.append({k:rng.randint(1,len(CATEGORIES[i])+1 if i<3 else 2) for i,k in enumerate(FIELDS)})
        for a in queries:
            x.append(pair_vector(f,a));y.append(proxy_label(f,a))
    return x,y
def train(pool,out,seed,source_sha):
    import numpy as np
    import xgboost as xgb
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score
    # Split by source dog BEFORE generating synthetic pairs; reserve all display dogs.
    split=int(len(pool)*.8);train_rows=pool[:split];test_rows=pool[split:]
    x,y=pairs(train_rows,seed);xt,yt=pairs(test_rows,seed+1)
    x=np.asarray(x);xt=np.asarray(xt)
    models={"xgboost":xgb.XGBClassifier(n_estimators=100,max_depth=5,random_state=seed,n_jobs=2,eval_metric="logloss"),
      "random_forest":RandomForestClassifier(n_estimators=100,random_state=seed,n_jobs=2),
      "knn":KNeighborsClassifier(n_neighbors=5,n_jobs=2)}
    metrics={"scope":"agreement with generated rules, not actual adoption outcomes","seed":seed,"train_dogs":len(train_rows),"test_dogs":len(test_rows),"display_dogs":80,"train_pairs":len(y),"test_pairs":len(yt),"models":{}}
    for name,model in models.items():
        model.fit(x,y);pred=model.predict(xt)
        metrics["models"][name]={"accuracy":accuracy_score(yt,pred),"precision":precision_score(yt,pred,zero_division=0),"recall":recall_score(yt,pred,zero_division=0),"f1":f1_score(yt,pred,zero_division=0)}
    out.mkdir(parents=True,exist_ok=False)
    booster=models["xgboost"].get_booster();booster.feature_names=FEATURES
    booster.save_model(str(out/"model.json"))
    gold=[{"vector":v.tolist(),"prediction":float(p)} for v,p in zip(xt[:12],booster.predict(xgb.DMatrix(xt[:12],feature_names=FEATURES)))]
    write(out/"metrics.json",metrics);write(out/"golden.json",gold)
    write(out/"manifest.json",{"schema":VERSION,"source_version":SOURCE_VERSION,"source_blob":SOURCE_BLOB,"data_sha256":source_sha,"target":"synthetic_rule_agreement","features":FEATURES,"xgboost_version":xgb.__version__,"model_version":VERSION+"-"+sha((out/"model.json").read_bytes())[:12],"sha256":{n:sha((out/n).read_bytes()) for n in ("model.json","metrics.json","golden.json")}})
    PetMatchModel(out)
    print(json.dumps(metrics,indent=2))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--csv",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path);p.add_argument("--seed",type=int,default=42);p.add_argument("--download",action="store_true");a=p.parse_args()
    if a.download and not a.csv.exists():
        with urllib.request.urlopen(URL,timeout=120) as response:raw=response.read(100_000_001)
        verify(raw);a.csv.parent.mkdir(parents=True,exist_ok=True)
        with a.csv.open("xb") as f:f.write(raw)
    raw=a.csv.read_bytes();manifest,pool=prepare(raw,a.seed)
    a.manifest.parent.mkdir(parents=True,exist_ok=True);write(a.manifest,manifest)
    print(json.dumps(manifest["audit"]))
    if a.out:train(pool,a.out,a.seed,manifest["data_sha256"])
if __name__=="__main__":main()
