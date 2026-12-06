"""Independent external face-crop evaluation, not operational release acceptance.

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

def choose(z,prior):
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
    ids=sorted(valid,key=order)[:N_CAL+N_TEST]
    if len(ids)!=N_CAL+N_TEST:raise ValueError("Insufficient eligible distinct identities")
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

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights",type=Path,required=True)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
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
        selected,eligible=choose(z,prior)
        embeddings=[]
        for index,(identity,items) in enumerate(selected):
            vectors=[]
            for role,(entry,digest) in zip(("gallery","query1","query2"),items):
                vectors.append(model.embed([z.read(entry)])[0])
                manifest.append(dict(identity=identity,path=entry.filename,sha256=digest,
                                     split="calibration" if index<N_CAL else "heldout",role=role))
            embeddings.append(vectors)
    assert len({m["sha256"] for m in manifest})==3*(N_CAL+N_TEST)
    assert len({m["identity"] for m in manifest if m["split"]=="calibration"} &
               {m["identity"] for m in manifest if m["split"]=="heldout"})==0
    e=np.asarray(embeddings,dtype=np.float64)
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
