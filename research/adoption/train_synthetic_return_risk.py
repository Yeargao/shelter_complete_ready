"""Train four candidate models on the explicit synthetic contract; no production loading."""
import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score,roc_auc_score,brier_score_loss,
    accuracy_score,precision_score,recall_score,f1_score,confusion_matrix,precision_recall_curve)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from synthetic_return_risk import EVENT_FIELDS,DISPLAY_FIELDS,EVENT_COUNT,DISPLAY_COUNT,sha,write_json
from adoption_return_risk_features import FEATURES,DOG,CATEGORICAL,NUMERIC,VERSION,validate

def metrics(y,p,threshold):
    pred=(p>=threshold).astype(int)
    return dict(AP=float(average_precision_score(y,p)),ROC_AUC=float(roc_auc_score(y,p)),
        Brier=float(brier_score_loss(y,p)),Accuracy=float(accuracy_score(y,pred)),
        Precision=float(precision_score(y,pred,zero_division=0)),Recall=float(recall_score(y,pred,zero_division=0)),
        F1=float(f1_score(y,pred,zero_division=0)),confusion_matrix=confusion_matrix(y,pred,labels=[0,1]).tolist(),
        threshold=float(threshold))

def threshold_for(y,p):
    precision,recall,t=precision_recall_curve(y,p)
    scores=2*precision[:-1]*recall[:-1]/np.maximum(precision[:-1]+recall[:-1],1e-15)
    return float(t[np.argmax(scores)])

def probability(model,x):
    index=list(model.classes_).index(1)
    p=np.asarray(model.predict_proba(x)[:,index])
    if not np.all(np.isfinite(p)) or not np.all((0<=p)&(p<=1)):
        raise ValueError("Invalid model probability")
    return p

def preprocessing():
    return ColumnTransformer([
        ("numeric",StandardScaler(),NUMERIC),
        ("categorical",OneHotEncoder(categories=[list(FEATURES[k][1:]) for k in CATEGORICAL],
            handle_unknown="error",sparse_output=False),CATEGORICAL),
    ])

def run(data,out,seed=42):
    data,out=Path(data),Path(out)
    manifest=json.loads((data/"dataset_manifest.json").read_text())
    if manifest["version"]!=VERSION or manifest["seed"]!=seed or not manifest["synthetic"]:
        raise ValueError("Source version or seed mismatch")
    expected={"events.csv","display_dogs.csv","feature_schema.json"}
    if set(manifest["sha256"])!=expected or any(sha(data/k)!=v for k,v in manifest["sha256"].items()):
        raise ValueError("Source checksum mismatch")
    df=pd.read_csv(data/"events.csv")
    display=pd.read_csv(data/"display_dogs.csv")
    if list(df.columns)!=EVENT_FIELDS or list(display.columns)!=DISPLAY_FIELDS or len(df)!=EVENT_COUNT or len(display)!=DISPLAY_COUNT:
        raise ValueError("Dataset shape or feature order mismatch")
    for k in ("adoption_id","dog_id","adopter_id"):
        if df[k].isna().any() or not df[k].is_unique:raise ValueError("Repeated or missing identity")
    if not display["dog_id"].is_unique or set(df.dog_id)&set(display.dog_id):
        raise ValueError("Display leakage")
    for row in df[list(FEATURES)].to_dict("records"):validate(row,FEATURES)
    for row in display[list(DOG)].to_dict("records"):validate(row,DOG)
    y=df["returned"]
    if set(y.unique())!={0,1}:raise ValueError("Expected both classes")
    X=df[list(FEATURES)]
    train,rest=train_test_split(np.arange(len(df)),test_size=12576,stratify=y,random_state=seed)
    val,test=train_test_split(rest,test_size=6288,stratify=y.iloc[rest],random_state=seed)
    if len(set(train)&set(val)) or len(set(train)&set(test)) or len(set(val)&set(test)):raise ValueError("Split leakage")
    candidates={
        "dummy":DummyClassifier(strategy="prior"),
        "logistic":LogisticRegression(max_iter=500,random_state=seed),
        "random_forest":RandomForestClassifier(n_estimators=120,max_depth=10,min_samples_leaf=15,n_jobs=2,random_state=seed),
        "xgboost":xgboost.XGBClassifier(objective="binary:logistic",n_estimators=180,max_depth=4,
            learning_rate=.05,subsample=.9,colsample_bytree=.9,n_jobs=2,random_state=seed,eval_metric="logloss"),
    }
    results={};models={}
    for name,estimator in candidates.items():
        model=Pipeline([("preprocess",preprocessing()),("classifier",estimator)])
        model.fit(X.iloc[train],y.iloc[train])
        p=probability(model,X.iloc[val])
        results[name]=metrics(y.iloc[val],p,threshold_for(y.iloc[val],p))
        models[name]=model
    selected=min(results,key=lambda k:(-results[k]["AP"],results[k]["Brier"],k))
    model=models[selected]
    test_metrics=metrics(y.iloc[test],probability(model,X.iloc[test]),results[selected]["threshold"])
    baseline=results["dummy"]
    eligible=selected!="dummy" and results[selected]["AP"]>baseline["AP"] and results[selected]["Brier"]<baseline["Brier"]
    out.mkdir(parents=True,exist_ok=False)
    model_path=out/"model.joblib"
    joblib.dump(model,model_path,compress=3)
    # Reload only this locally produced trusted artifact; never load an arbitrary upload.
    golden_x=X.iloc[test[:8]]
    golden=probability(model,golden_x)
    if not np.allclose(golden,probability(joblib.load(model_path),golden_x),atol=1e-12,rtol=0):
        raise ValueError("Model round-trip mismatch")
    splits={"train":train,"validation":val,"test":test}
    split_rows={k:df.iloc[v]["adoption_id"].tolist() for k,v in splits.items()}
    write_json(out/"splits.json",split_rows)
    report=dict(synthetic=True,selected=selected,selection="validation AP descending then Brier ascending",
        validation=results,test_selected=test_metrics,validation_improves_dummy=eligible,
        split_counts={k:len(v) for k,v in splits.items()},
        split_class_counts={k:{str(i):int((y.iloc[v]==i).sum()) for i in (0,1)} for k,v in splits.items()},
        calibration="none; synthetic probability only; threshold chosen on validation")
    write_json(out/"metrics.json",report)
    write_json(out/"golden.json",dict(features=golden_x.to_dict("records"),class_1=golden.tolist()))
    write_json(out/"model_manifest.json",dict(version=VERSION,synthetic=True,selected=selected,
        eligible_for_simulation=eligible,feature_order=list(FEATURES),classes=[int(i) for i in model.classes_],
        source_manifest_sha256=sha(data/"dataset_manifest.json"),seed=seed,
        versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
            sklearn=sklearn.__version__,xgboost=xgboost.__version__,joblib=joblib.__version__),
        sha256={k:sha(out/k) for k in ("model.joblib","metrics.json","splits.json","golden.json")}))
    print(json.dumps(report,ensure_ascii=False,allow_nan=False))
    if not eligible:raise RuntimeError("Selected model did not improve both AP and Brier over dummy")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--seed",type=int,default=42)
    args=p.parse_args();run(args.data,args.out,args.seed)
