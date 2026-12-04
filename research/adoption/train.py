"""Train generalized K-means/XGBoost from original C-BARQ factor data.

This deliberately excludes IDs as features and resamples training only.
Not a bitwise reproduction of authors' undisclosed pipeline.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"backend"))
from adoption_features import FEATURE_NAMES, SCHEMA_VERSION, vector
from adoption_model import BUNDLE_VERSION, METHOD, REFERENCE_CENTERS, CLASS_LABELS, FILES, DogModel

def read_dogs(path):
    import numpy as np
    with path.open(encoding="utf-8-sig",newline="") as handle:
        # Original source delimiter is not assumed; explicit headers required.
        sample=handle.read(65536); handle.seek(0)
        dialect=csv.Sniffer().sniff(sample,delimiters=",\t;")
        reader=csv.DictReader(handle,dialect=dialect)
        headers={s.strip().casefold():s for s in (reader.fieldnames or [])}
        if len(headers)!=len(reader.fieldnames or []) or not set(FEATURE_NAMES).issubset(headers) or "dogid" not in headers:
            raise ValueError("Original source must contain unique DogID and all 14 named factors")
        ids=set(); rows=[]
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError("Ragged training row")
            dog_id=row[headers["dogid"]].strip()
            if not dog_id or dog_id.casefold() in ("na","nan") or dog_id in ids:
                raise ValueError("Missing or duplicate dog ID")
            ids.add(dog_id)
            vals=[]
            for key in FEATURE_NAMES:
                v=row[headers[key]].strip()
                if v.casefold() in ("","na","nan","null","?"):
                    vals.append(float("nan"));continue
                f=float(v)
                if not math.isfinite(f) or not 0<=f<=4:
                    raise ValueError("Invalid factor "+key)
                vals.append(f)
            rows.append(vals)
        if len(rows)<100:raise ValueError("Insufficient dog training rows")
        return np.asarray(rows,dtype=float)

def write_json(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def train(dog_csv, out, seed, source_sha256, selected=None):
    import numpy as np
    import pandas as pd
    import sklearn
    import scipy
    import imblearn
    import xgboost as xgb
    from scipy.optimize import linear_sum_assignment
    from sklearn.cluster import KMeans
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score,f1_score,confusion_matrix,silhouette_score,davies_bouldin_score
    from imblearn.over_sampling import SMOTE
    if hashlib.sha256(dog_csv.read_bytes()).hexdigest()!=source_sha256:
        raise ValueError("Training data SHA256 differs from verified source manifest")
    x=read_dogs(dog_csv)
    # Split unique dogs before fitting any transformation or cluster.
    train_idx,test_idx=train_test_split(np.arange(len(x)),test_size=.2,random_state=seed)
    if np.isnan(x[train_idx]).all(axis=0).any():raise ValueError("Empty training feature")
    imputer=SimpleImputer(strategy="mean").fit(x[train_idx])
    train_raw=imputer.transform(x[train_idx]); test_raw=imputer.transform(x[test_idx])
    scaler=StandardScaler().fit(train_raw)
    xt=scaler.transform(train_raw); xv=scaler.transform(test_raw)
    km=KMeans(n_clusters=5,n_init=20,random_state=seed).fit(xt)
    reference=scaler.transform(np.asarray(REFERENCE_CENTERS))
    costs=np.linalg.norm(km.cluster_centers_[:,None,:]-reference[None,:,:],axis=2)
    a,b=linear_sum_assignment(costs)
    mapping=dict(zip(a.tolist(),b.tolist()))
    yt=np.asarray([mapping[int(i)] for i in km.labels_])
    yv=np.asarray([mapping[int(i)] for i in km.predict(xv)])
    counts=np.bincount(yt,minlength=5)
    if counts.min()<2 or len(set(yv.tolist()))!=5:
        raise ValueError("Insufficient class coverage for honest evaluation")
    # SMOTE only in training; never in held-out dogs.
    xb,yb=SMOTE(random_state=seed,k_neighbors=min(5,int(counts.min())-1)).fit_resample(xt,yt)
    model=xgb.XGBClassifier(objective="multi:softprob",num_class=5,n_estimators=200,
        max_depth=5,learning_rate=.1,subsample=1,colsample_bytree=1,
        random_state=seed,n_jobs=1,tree_method="hist",eval_metric="mlogloss")
    model.fit(pd.DataFrame(xb,columns=FEATURE_NAMES),yb)
    pred=model.predict(pd.DataFrame(xv,columns=FEATURE_NAMES))
    metrics={"method":METHOD,"seed":seed,"source_sha256":source_sha256,
        "train_rows":len(yt),"heldout_rows":len(yv),"train_class_counts":counts.tolist(),
        "heldout_class_counts":np.bincount(yv,minlength=5).tolist(),
        "smote_train_rows":len(yb),"accuracy":float(accuracy_score(yv,pred)),
        "macro_f1":float(f1_score(yv,pred,labels=list(range(5)),average="macro",zero_division=0)),
        "confusion_matrix":confusion_matrix(yv,pred,labels=list(range(5))).tolist(),
        "silhouette_train":float(silhouette_score(xt,yt,sample_size=min(2000,len(yt)),random_state=seed)),
        "davies_bouldin_train":float(davies_bouldin_score(xt,yt)),
        "cluster_alignment_costs":{str(mapping[int(i)]):float(costs[i,mapping[int(i)]]) for i in a},
        "cluster_centers_raw":{str(mapping[i]):scaler.inverse_transform(km.cluster_centers_[i:i+1])[0].tolist() for i in mapping},
        "test_target":"train-fitted KMeans pseudo-label, not real adoption compatibility",
        "split_index_sha256":hashlib.sha256(np.asarray(test_idx,dtype="<i8").tobytes()).hexdigest(),
        "external_inference_count":0}
    if selected:
        selection=json.loads(selected.read_text(encoding="utf-8"))
        if selection["feature_schema_version"]!=SCHEMA_VERSION or len(selection["records"])!=80 or len({r["source_record_id"] for r in selection["records"]})!=80:
            raise ValueError("Invalid 80-dog manifest")
        external=np.asarray([vector(r["features"]) for r in selection["records"]])
        ext=model.predict(pd.DataFrame(scaler.transform(external),columns=FEATURE_NAMES))
        metrics["external_inference_count"]=len(ext)
        metrics["external_class_counts"]=np.bincount(ext,minlength=5).tolist()
        metrics["external_manifest_sha256"]=hashlib.sha256(selected.read_bytes()).hexdigest()
    out.mkdir(parents=True,exist_ok=False)
    model.get_booster().save_model(str(out/"dog_model.json"))
    write_json(out/"preprocessing.json",{"schema":SCHEMA_VERSION,"feature_names":list(FEATURE_NAMES),
        "class_labels":list(CLASS_LABELS),"mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),
        "imputation":imputer.statistics_.tolist(),"inference_missing_policy":"reject"})
    write_json(out/"metrics.json",metrics)
    golden=[]
    # Use actual held-out complete or training-imputed factor vectors for loader consistency.
    for row,label in zip(test_raw[:16],pred[:16]):
        golden.append({"features":dict(zip(FEATURE_NAMES,row.tolist())),"class_id":int(label)})
    write_json(out/"golden_cases.json",golden)
    digests={name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in FILES}
    write_json(out/"manifest.json",{"bundle_version":BUNDLE_VERSION,"method":METHOD,
        "feature_schema_version":SCHEMA_VERSION,"model_version":digests["dog_model.json"][:16],
        "xgboost_version":xgb.__version__,"packages":{"numpy":np.__version__,
        "pandas":pd.__version__,"scikit-learn":sklearn.__version__,"scipy":scipy.__version__,
        "imbalanced-learn":imblearn.__version__},"sha256":digests})
    DogModel(out) # Verify actual native artifact and golden predictions before reporting.
    print(json.dumps(metrics,indent=2,allow_nan=False))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--source-sha256",help="Verified SHA256 for manually obtained original data")
    p.add_argument("--selected",type=Path)
    args=p.parse_args()
    manifest=args.data/"data_manifest_dog.json"
    digest=args.source_sha256 or json.loads(manifest.read_text())["sources"]["dog_training.csv"]["sha256"]
    train(args.data/"dog_training.csv",args.out,args.seed,digest,args.selected)

if __name__=="__main__":main()
