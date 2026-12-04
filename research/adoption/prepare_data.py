"""Produce a deterministic, de-identified 80-dog dry-run manifest. No DB writes."""
import argparse
import hashlib
import json
import random
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"backend"))
from adoption_features import SCHEMA_VERSION, FEATURE_NAMES, score_row, vector
from audit_manydogs import VERSION, FILES, verified_bytes, csv_rows, audit

def prepare(data, *, seed=42, count=80, min_fraction=0.8):
    audit(data)
    _, rows = csv_rows(data)
    candidates = []
    diagnostics = {str(p):0 for p in (0.75,0.8,1.0)}
    for row in rows:
        for p in (0.75,0.8,1.0):
            scores, coverage = score_row(row,min_fraction=p)
            if all(v is not None for v in scores.values()):
                diagnostics[str(p)] += 1
            if p == min_fraction:
                chosen, chosen_coverage = scores, coverage
        if any(v is None for v in chosen.values()):
            continue
        vector(chosen)
        raw_age = row["age"].strip()
        age = None if raw_age.casefold() in ("","na","not observed") else float(raw_age)
        if age is not None and not 0 <= age <= 35:
            raise ValueError("Invalid research age")
        observed = row["date"].strip()
        if observed.casefold() not in ("","na"):
            date.fromisoformat(observed)
        else:
            observed = None
        sex = {"male":"male","female":"female","na":"unknown","":"unknown"}[row["sex"].strip().casefold()]
        desexed = {"yes":"yes","no":"no","na":"unknown","":"unknown"}[row["desexed"].strip().casefold()]
        breed = row["breed"].strip()
        if breed.casefold() in ("","na","not observed"): breed = None
        candidates.append({"source_record_id":row["subject_id"],"breed":breed,
            "sex":sex,"sterilized":desexed,"age_months":None if age is None else round(age*12),
            "observation_date":observed,"features":chosen,"coverage":chosen_coverage})
    candidates.sort(key=lambda row:row["source_record_id"])
    if len(candidates)<count:
        raise ValueError(f"Only {len(candidates)} eligible research records; need {count}")
    selected = random.Random(seed).sample(candidates,count)
    return {"source_dataset":"ManyDogs 1","source_version":VERSION,
        "data_sha256":hashlib.sha256(data).hexdigest(),"feature_schema_version":SCHEMA_VERSION,
        "feature_names":list(FEATURE_NAMES),"seed":seed,"min_fraction":min_fraction,
        "eligible_count":len(candidates),"coverage_diagnostics":diagnostics,
        "records":selected,"scope":"research participants; not shelter records"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--download",action="store_true")
    args=p.parse_args()
    sources={name:verified_bytes(args.data,name,args.download) for name in FILES}
    manifest=prepare(sources["manydogs_etal_2024_data.csv"],seed=args.seed)
    manifest["codebook_sha256"]=hashlib.sha256(sources["manydogs_etal_2024_codebook.csv"]).hexdigest()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open("x",encoding="utf-8") as f:
        json.dump(manifest,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in manifest.items() if k!="records"},ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
