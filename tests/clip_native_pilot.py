"""Actual-model exploratory T01–T04 pilot on preserved 80-source-label seed.
Never run on a live DB; write a separate research index and JSON evidence.
Calibration and held-out labels disjoint; not release acceptance.
"""
import argparse
from collections import defaultdict
from contextlib import closing
import hashlib
from io import BytesIO
import json
from pathlib import Path
import resource
import shutil
import sqlite3
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from clip_index import initialize, store, rank, source_photos, cosine
from clip_onnx import ClipOnnx, SPEC, REPOSITORY, REVISION, WEIGHT_SHA256, digest_file

SEED_SHA = "bb1165f73668f90178de19b28a4fb3f8341c694c71f59c1cb95586f22c0bf4e6"


def ordered(ids):
    return sorted(ids,key=lambda i:hashlib.sha256(("clip-pilot-v1:"+str(i)).encode()).digest())


def split_labels(metadata):
    by_dataset=defaultdict(list)
    for aid,doc in metadata.items():
        by_dataset[doc["dataset"]].append(aid)
    calibration,test=[],[]
    for dataset,ids in sorted(by_dataset.items()):
        ids=ordered(ids)
        n=max(2,len(ids)//5)
        calibration.extend(ids[:n]);test.extend(ids[n:])
    assert not set(calibration)&set(test)
    return calibration,test


def transform(raw,kind):
    from PIL import Image, ImageEnhance
    with Image.open(BytesIO(raw)) as original:
        image=original.convert("RGB")
        w,h=image.size
        if kind=="resize":
            image=image.resize((max(1,int(w*.7)),max(1,int(h*.7))),Image.Resampling.LANCZOS)
        elif kind=="brightness":
            image=ImageEnhance.Brightness(image).enhance(1.2)
        elif kind=="crop":
            image=image.crop((w//10,h//10,w-w//10,h-h//10))
        elif kind!="jpeg":
            raise ValueError("Unknown transform")
        out=BytesIO();image.save(out,format="JPEG",quality=60 if kind=="jpeg" else 92)
        return out.getvalue()


def evaluate_pairs(scores,threshold):
    tp=sum(s>=threshold for s,y in scores if y)
    fn=sum(s<threshold for s,y in scores if y)
    fp=sum(s>=threshold for s,y in scores if not y)
    tn=sum(s<threshold for s,y in scores if not y)
    return {"tp":tp,"fn":fn,"fp":fp,"tn":tn,
            "precision":tp/(tp+fp) if tp+fp else None,
            "recall":tp/(tp+fn),"fpr":fp/(fp+tn),"fnr":fn/(tp+fn)}


def retrieval(ids,records,vectors,tracks,strict=False):
    """One distinct query photo, two gallery photos per label; no SHA overlap.
    Strict subset removes same-tracklet relevant gallery frames.
    Candidate-level pairs use max per label, mAP uses image-level AP.
    """
    ranks=[];aps=[];pairs=[];strict_queries=0
    gallery=[p for aid in ids for p in records[aid][1:]]
    for aid in ids:
        query=records[aid][0]
        relevant=[p for p in records[aid][1:] if tracks[p.sha256]!=tracks[query.sha256]]
        if strict and not relevant:
            continue
        if relevant:strict_queries+=1
        images=[]
        for p in gallery:
            if strict and p.animal_id==aid and tracks[p.sha256]==tracks[query.sha256]:
                continue
            assert p.sha256!=query.sha256
            score=cosine(vectors[query.sha256],vectors[p.sha256],SPEC)
            images.append((score,p.animal_id,p.key))
        images.sort(key=lambda x:(-x[0],x[1],x[2]))
        good=0;precision=[]
        best={}
        for position,(s,label,key) in enumerate(images,1):
            best.setdefault(label,s)
            if label==aid:
                good+=1;precision.append(good/position)
        aps.append(statistics.mean(precision))
        order=sorted(best,key=lambda label:(-best[label],label))
        ranks.append(order.index(aid)+1)
        pairs.extend((score,label==aid) for label,score in best.items())
    result={"queries":len(ranks),"cross_tracklet_available":strict_queries,
            "rank1":sum(r==1 for r in ranks)/len(ranks) if ranks else None,
            "rank5":sum(r<=5 for r in ranks)/len(ranks) if ranks else None,
            "mAP_image":statistics.mean(aps) if aps else None}
    return result,pairs


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--weights",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    seed=ROOT/"backend/adoption_assets/adoption_only_seed.sqlite3"
    if digest_file(seed)!=SEED_SHA:raise ValueError("Untrusted source seed")
    a.output.mkdir(parents=True,exist_ok=True)
    target=a.output/"clip-research-index.sqlite3"
    if target.exists() or target.resolve()==seed.resolve():raise FileExistsError(target)
    with closing(sqlite3.connect(seed.as_uri()+"?mode=ro",uri=True)) as db:
        photos=list(source_photos(db))
        metadata={aid:json.loads(doc) for aid,doc in db.execute("SELECT animal_id,source_json FROM bifor_showcase_source")}
    records=defaultdict(list);raw_by_sha={};tracks={}
    for aid,doc in metadata.items():
        for photo in doc["photos"]:
            tracks[photo["sha256"]]=photo["tracklet"]
    for p,raw in photos:
        records[p.animal_id].append(p);raw_by_sha[p.sha256]=raw
    assert len(photos)==240 and len(records)==len(metadata)==80
    assert len(raw_by_sha)==240 and set(raw_by_sha)==set(tracks)
    assert all(len(p)==3 for p in records.values())
    model=ClipOnnx(a.weights)
    calibration,test=split_labels(metadata)
    diagnostic_raw=[raw_by_sha[records[aid][0].sha256] for aid in ordered(calibration)[:4]]
    mixed=model._native_batch(diagnostic_raw)
    singleton=model.embed(diagnostic_raw)
    repeat=model.embed([diagnostic_raw[0]])[0]
    diagnostic={"mixed_vs_singleton_cosine":[cosine(x,y,SPEC) for x,y in zip(mixed,singleton)],
                "grouped_vs_independent_singleton_cosine":cosine(singleton[0],repeat,SPEC)}
    assert diagnostic["grouped_vs_independent_singleton_cosine"]>=.999
    vectors={};times=[]
    for offset in range(0,len(photos),4):
        batch=photos[offset:offset+4]
        started=time.perf_counter()
        values=model.embed([raw for p,raw in batch])
        times.append((time.perf_counter()-started)/len(batch))
        for (p,_),v in zip(batch,values):vectors[p.sha256]=v
    shutil.copyfile(seed,target)
    with closing(sqlite3.connect(target)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE")
            initialize(db)
            for p,raw in photos:store(db,p,raw,SPEC,vectors[p.sha256])
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        inventory=[p for p,_ in photos]
        same=[];top1=0;latency=[]
        for aid in sorted(records):
            p=records[aid][0];raw=raw_by_sha[p.sha256]
            start=time.perf_counter()
            v=model.embed([raw])[0]  # separate actual inference, no hash/cached-query shortcut
            result=rank(db,inventory,SPEC,v,p.sha256)
            latency.append(time.perf_counter()-start)
            score=cosine(v,vectors[p.sha256],SPEC)
            same.append(score)
            target_score=next(x["score"] for x in result if x["animal_id"]==aid)
            top1+=int(target_score>=result[0]["score"]-1e-6)
        cal,cal_pairs=retrieval(calibration,records,vectors,tracks)
        test_metrics,test_pairs=retrieval(test,records,vectors,tracks)
        strict,strict_pairs=retrieval(test,records,vectors,tracks,strict=True)
        thresholds=sorted({s for s,_ in cal_pairs}|{1.000001,-1.000001})
        # Exploratory equal-weight error, tie toward higher threshold; no operational approval.
        threshold=min(thresholds,key=lambda t:(evaluate_pairs(cal_pairs,t)["fpr"]+evaluate_pairs(cal_pairs,t)["fnr"],-t))
        transformations={}
        sample=ordered(test)[:8]
        for kind in ("resize","jpeg","brightness","crop"):
            outcomes=[]
            for aid in sample:
                p=records[aid][0]
                raw=transform(raw_by_sha[p.sha256],kind)
                v=model.embed([raw])[0]
                ranked=rank(db,inventory,SPEC,v,hashlib.sha256(raw).hexdigest())
                position=next(i for i,x in enumerate(ranked,1) if x["animal_id"]==aid)
                outcomes.append({"rank":position,"score":ranked[position-1]["score"]})
            transformations[kind]={"n":len(outcomes),"rank1":sum(x["rank"]==1 for x in outcomes)/len(outcomes),
                "rank5":sum(x["rank"]<=5 for x in outcomes)/len(outcomes),"min_score":min(x["score"] for x in outcomes)}
    t01_pass=min(same)>=.999 and top1==len(same)
    report={"status":"exploratory_research_only","release_accepted":False,
        "model_repository":REPOSITORY,"revision":REVISION,"weight_sha256":WEIGHT_SHA256,
        "preprocess":SPEC.preprocess_version,"ort_version":model.ort_version,
        "seed_sha256":SEED_SHA,"source_labels":80,"source_photos":240,
        "source_label_counts":{d:sum(x["dataset"]==d for x in metadata.values()) for d in sorted({x["dataset"] for x in metadata.values()})},
        "calibration_labels":calibration,"heldout_labels":test,
        "batch_context_diagnostic":diagnostic,
        "T01_native":{"n":len(same),"min_cosine":min(same),"mean_cosine":statistics.mean(same),"top_or_tied":top1,"pass":t01_pass},
        "T02_sample":transformations,
        "T03_T04":{"calibration":cal,"heldout":test_metrics,"heldout_cross_tracklet":strict,
            "threshold_method":"minimize calibration FPR+FNR; higher threshold tie; exploratory only",
            "threshold":threshold,"calibration_pairs":evaluate_pairs(cal_pairs,threshold),
            "heldout_pairs":evaluate_pairs(test_pairs,threshold),
            "cross_tracklet_pairs":evaluate_pairs(strict_pairs,threshold) if strict_pairs else None},
        "model_load_seconds":model.load_seconds,"gallery_inference_seconds_per_image_mean":statistics.mean(times),
        "single_query_plus_rank_seconds_median":statistics.median(latency),
        "single_query_plus_rank_seconds_max":max(latency),"native_inference_calls":model.inference_calls,
        "peak_process_rss_mib_linux":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
        "index_sha256":digest_file(target),"seed_unchanged":digest_file(seed)==SEED_SHA,
        "limitations":["Source-label identity, not independently verified biological identity across datasets.",
            "Selected 240 photos, not full source datasets; different SHA is not necessarily different capture time.",
            "Cross-tracklet subset removes same-tracklet relevant frames, but does not guarantee different backgrounds/times.",
            "Exploratory calibration/test split is label-disjoint within existing showcase; not independent prospective evaluation.",
            "This run reuses the already observed pilot split for numerical regression only; not a new untouched held-out set.",
            "CPU CI process RSS is not Render cgroup peak. No resource cap, HTTP flow, T05/T06 or operational threshold acceptance.",
            "Original CLIP model card lists deployed use as out of scope; research-only until separately resolved."]}
    path=a.output/"clip-pilot.json";path.write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps(report,indent=2,allow_nan=False))
    if not t01_pass or not report["seed_unchanged"]:raise SystemExit(1)


if __name__=="__main__":main()
