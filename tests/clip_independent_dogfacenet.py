"""Independent external face-crop evaluation, not operational release acceptance.

Default v2: fixed metric learning on a new identity-disjoint partition.
Use --original-v1 to reproduce the preserved v1 protocol.
Predeclared v1: no training, fixed model/preprocess, hash-ordered 120 identities
with >=3 distinct JPEGs; first 40 calibration, next 80 held-out; 1 gallery + 2
queries per identity. No tuning on held-out. The archive's MD5 is the publisher
checksum; report SHA256 and exact sample manifest for reproducibility.
"""
import argparse
from collections import defaultdict, Counter
from contextlib import closing
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import sqlite3
import sys
import time
import zipfile

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from clip_onnx import ClipOnnx, SPEC, digest_file
from adoption_only_runtime import SEED, DIGEST

ARCHIVE_MD5="010c207e202bb499039452aa7363b015"
DATASET="DogFaceNet_224resized, Zenodo record 12578449, v1"
SALT="shelter-clip-independent-dogfacenet-v1"
N_CAL=40
N_TEST=80

def order(key):
    return hashlib.sha256((SALT+"\0"+key).encode()).hexdigest()

def choose(z,prior,skip=0,count=N_CAL+N_TEST):
    groups=defaultdict(list)
    counts=Counter()
    entries={}
    for entry in z.infolist():
        path=PurePosixPath(entry.filename)
        if entry.is_dir() or path.suffix.lower() not in (".jpg",".jpeg"):continue
        if any(p.startswith(".") or p=="__MACOSX" for p in path.parts):continue
        if path.is_absolute() or ".." in path.parts or len(path.parts)<2 or not 0<entry.file_size<=5*1024*1024:
            raise ValueError("Unexpected image member")
        if entry.filename in entries:raise ValueError("Duplicate archive path")
        raw=z.read(entry)
        digest=hashlib.sha256(raw).hexdigest()
        entries[entry.filename]=(entry,digest)
        counts[digest]+=1
        groups[str(path.parent)].append(entry.filename)
    if len(groups)!=1393 or len(entries)!=8363:
        raise ValueError(f"Unexpected DogFaceNet inventory: {len(groups)} / {len(entries)}")
    valid={}
    for identity,names in groups.items():
        names=[n for n in names if counts[entries[n][1]]==1 and entries[n][1] not in prior]
        if len(names)>=3:valid[identity]=sorted(names,key=order)[:3]
    ids=sorted(valid,key=order)[skip:skip+count]
    if len(ids)!=count:raise ValueError("Insufficient eligible distinct identities")
    return [(identity,[(entries[n][0],entries[n][1]) for n in valid[identity]]) for identity in ids],len(valid)

def metrics(scores,threshold):
    n=scores.shape[1]
    labels=np.repeat(np.arange(n),2)
    same=np.arange(n)[None,:]==labels[:,None]
    orderings=np.argsort(-scores,axis=1,kind="stable")
    ranks=np.argmax(orderings==labels[:,None],axis=1)+1
    predicted=scores>=threshold
    tp=int(np.sum(predicted & same));fn=int(np.sum(~predicted & same))
    fp=int(np.sum(predicted & ~same));tn=int(np.sum(~predicted & ~same))
    return dict(identities=n,queries=len(labels),rank1=float(np.mean(ranks==1)),
                rank5=float(np.mean(ranks<=5)),mAP=float(np.mean(1/ranks)),
                tp=tp,fp=fp,tn=tn,fn=fn,precision=tp/(tp+fp) if tp+fp else 0,
                recall=tp/(tp+fn),fpr=fp/(fp+tn),fnr=fn/(tp+fn),
                latency_note="One gallery image per identity; mAP equals mean reciprocal rank.")

def calibrate(scores):
    n=scores.shape[1]
    same=np.arange(n)[None,:]==np.repeat(np.arange(n),2)[:,None]
    flat=scores.ravel()
    labels=same.ravel()
    # Sort descending; at each unique threshold include all tied scores.
    idx=np.argsort(-flat,kind="stable")
    s=flat[idx];y=labels[idx]
    tp=np.cumsum(y,dtype=np.int64);fp=np.cumsum(~y,dtype=np.int64)
    ends=np.flatnonzero(np.r_[s[1:]!=s[:-1],True])
    errors=fp[ends]/np.sum(~labels)+(np.sum(labels)-tp[ends])/np.sum(labels)
    best=int(np.argmin(errors))
    # The all-rejected operating point has FNR=1, FPR=0.
    if errors[best]>=1:return float(np.nextafter(s[0],np.inf))
    return float(s[ends[best]])

# Exclude all 120 previously observed v1 identities. Fixed parameters;
# never choose a method or tune weights on either held-out split.
N_TRAIN=240
V2="shelter-clip-dogfacenet-diagonal-metric-v2"

def fit_metric(train):
    """Regularized Fisher-style diagonal feature weighting using training labels."""
    x=np.asarray(train,dtype=np.float64)
    if x.shape!=(N_TRAIN,3,SPEC.dimension) or not np.isfinite(x).all():
        raise ValueError("Invalid training tensor")
    centroids=x.mean(axis=1)
    within=np.mean((x-centroids[:,None,:])**2,axis=(0,1))
    between=np.var(centroids,axis=0)
    floor=max(float(np.mean(within))*0.5,1e-12)
    ratio=(between+floor)/(within+floor)
    ratio=ratio/np.mean(ratio)
    weights=np.sqrt(np.clip(0.5+0.5*ratio,0.25,4.0))
    if not np.isfinite(weights).all() or np.any(weights<=0):
        raise ValueError("Invalid metric weights")
    return weights

def score_matrix(x,weights=None):
    x=np.asarray(x,dtype=np.float64)
    if weights is not None:
        x=x*weights
    norm=np.linalg.norm(x,axis=-1,keepdims=True)
    if np.any(norm<=0) or not np.isfinite(norm).all():
        raise ValueError("Invalid metric embedding")
    x=x/norm
    return np.clip(x[:,1:,:].reshape(-1,SPEC.dimension) @ x[:,0,:].T,-1,1)

def evaluate_metric(e):
    train=e[:N_TRAIN]
    cal=e[N_TRAIN:N_TRAIN+N_CAL]
    test=e[N_TRAIN+N_CAL:]
    assert len(test)==N_TEST
    weights=fit_metric(train)
    results={}
    for name,w in (("native_cosine",None),("supervised_diagonal",weights)):
        cs=score_matrix(cal,w);ts=score_matrix(test,w)
        threshold=calibrate(cs)
        results[name]=dict(threshold=threshold,calibration=metrics(cs,threshold),
                           heldout=metrics(ts,threshold))
    baseline=results["native_cosine"]["heldout"]
    candidate=results["supervised_diagonal"]["heldout"]
    return dict(method="fixed regularized diagonal Fisher-style metric",
                training_identities=N_TRAIN,excluded_v1_identities=N_CAL+N_TEST,
                weights=weights.tolist(),results=results,
                heldout_delta={k:candidate[k]-baseline[k] for k in
                               ("rank1","rank5","mAP","precision","recall","fpr","fnr")},
                operational_release=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights",type=Path,required=True)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--original-v1",action="store_true",help="Reproduce preserved v1; not a new holdout")
    args=parser.parse_args()
    if not 0<args.archive.stat().st_size<100*1024*1024:raise ValueError("Unexpected archive size")
    md5=hashlib.md5(usedforsecurity=False)
    with args.archive.open("rb") as fp:
        for b in iter(lambda:fp.read(1024*1024),b""):md5.update(b)
    if md5.hexdigest()!=ARCHIVE_MD5:raise ValueError("Publisher checksum mismatch")
    if digest_file(SEED)!=DIGEST.read_text().strip():raise ValueError("Seed checksum mismatch")
    with closing(sqlite3.connect(SEED.as_uri()+"?mode=ro",uri=True)) as db:
        prior={hashlib.sha256(row[0]).hexdigest() for row in db.execute("SELECT content FROM bifor_showcase_photos")}
    if len(prior)!=240:raise ValueError("Unexpected source digest count")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    manifest=[]
    start=time.perf_counter()
    model=ClipOnnx(args.weights)
    with zipfile.ZipFile(args.archive) as z:
        skip=0 if args.original_v1 else N_CAL+N_TEST
        n_train=0 if args.original_v1 else N_TRAIN
        selected,eligible=choose(z,prior,skip,n_train+N_CAL+N_TEST)
        embeddings=[]
        for index,(identity,items) in enumerate(selected):
            vectors=[]
            for role,(entry,digest) in zip(("gallery","query1","query2"),items):
                vectors.append(model.embed([z.read(entry)])[0])
                manifest.append(dict(identity=identity,path=entry.filename,sha256=digest,
                                     split="train" if index<n_train else ("calibration" if index<n_train+N_CAL else "heldout"),role=role))
            embeddings.append(vectors)
    assert len({m["sha256"] for m in manifest})==3*(n_train+N_CAL+N_TEST)
    assert len({m["identity"] for m in manifest if m["split"]=="calibration"} &
               {m["identity"] for m in manifest if m["split"]=="heldout"})==0
    e=np.asarray(embeddings,dtype=np.float64)
    if not args.original_v1:
        split_ids={split:{m["identity"] for m in manifest if m["split"]==split}
                   for split in ("train","calibration","heldout")}
        assert [len(split_ids[k]) for k in ("train","calibration","heldout")]==[N_TRAIN,N_CAL,N_TEST]
        assert len(set.union(*split_ids.values()))==N_TRAIN+N_CAL+N_TEST
        result=dict(protocol=V2,dataset=DATASET,license="CC BY 4.0",
                    source="https://zenodo.org/records/12578449",
                    archive_sha256=digest_file(args.archive),publisher_md5=ARCHIVE_MD5,
                    model_version=SPEC.model_version,preprocess=SPEC.preprocess_version,
                    eligible_identities=eligible,manifest=manifest,
                    native_inference_calls=model.inference_calls,
                    native_seconds=time.perf_counter()-start,
                    limitations=["Fresh identity-disjoint partition within the same external archive; not a new independent dataset.",
                                 "Aligned faces only, unknown pretrained overlap and cross-dataset identities.",
                                 "No production weight or threshold change; no whole-body or long-term suitability claim."],
                    metric_learning=evaluate_metric(e))
        args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
        summary={k:v for k,v in result.items() if k not in ("manifest","metric_learning")}
        summary["metric_learning"]={k:v for k,v in result["metric_learning"].items() if k!="weights"}
        print(json.dumps(summary,indent=2))
        return
    def matrix(x):
        return np.clip(x[:,1:,:].reshape(-1,SPEC.dimension) @ x[:,0,:].T,-1,1)
    cal=matrix(e[:N_CAL]);test=matrix(e[N_CAL:])
    threshold=calibrate(cal)
    result=dict(protocol=SALT,dataset=DATASET,license="CC BY 4.0",
                source="https://zenodo.org/records/12578449",archive_sha256=digest_file(args.archive),
                publisher_md5=ARCHIVE_MD5,model_version=SPEC.model_version,preprocess=SPEC.preprocess_version,
                eligible_identities=eligible,manifest=manifest,native_inference_calls=model.inference_calls,
                elapsed_seconds=time.perf_counter()-start,threshold=threshold,
                threshold_method="min calibration pair FPR+FNR, highest threshold on tie",
                calibration=metrics(cal,threshold),heldout=metrics(test,threshold),
                limitations=["Aligned dog face crops, not operational whole-body or long-term shelter data.",
                             "Source identity labels may contain errors; cross-dataset individual overlap cannot be ruled out; exact duplicate bytes excluded.",
                             "No training or held-out tuning. Unknown training-data overlap of pretrained CLIP.",
                             "No accepted deployment threshold or intended-use clearance. Report metrics, not a release pass."])
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="manifest"},indent=2))

if __name__=="__main__":
    main()
