"""Assemble experimental full bundle from pinned human source scores and keys."""
import argparse
import csv
import hashlib
import json
import math
import shutil
import statistics
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"backend"))
from adoption_model import DogModel,FILES,HUMAN_FILES
from adoption_human import TRAITS,SOURCE,SCORE_VERSION,COMPATIBILITY_VERSION,validate_profile,validate_questionnaire
from download_data import HUMAN

COLUMNS={"O":"openness_score","C":"conscientiousness_score","E":"extraversion_score","A":"agreeable_score","N":"neuroticism_score"}
def verify_source(path):
    raw=path.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=HUMAN[path.name]:raise ValueError("Pinned IPIP source mismatch")
    return hashlib.sha256(raw).hexdigest()

def questionnaire(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    items=[]
    for row in rows:
        sign=row["sign"]
        if len(sign)!=3 or sign[0] not in "+-" or sign[1:]!=row["key"] or sign[1] not in TRAITS:
            raise ValueError("Invalid IPIP scoring key")
        items.append({"id":str(int(row["full_position"])),"text":row["item"],"trait":sign[1],"reverse":sign[0]=="-"})
    items.sort(key=lambda i:int(i["id"]))
    q={"source":SOURCE,"scoring_version":SCORE_VERSION,"language":"en","version":"ipip-neo-300-en-v1","items":items}
    validate_questionnaire(q)
    return q

def profile(path):
    values={t:[] for t in TRAITS};ids=set();rows=withheld=skipped=0
    with path.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            key=row["case_id"].strip()
            if not key or key in ids:raise ValueError("Duplicate or missing human case ID")
            ids.add(key)
            try:vals={t:float(row[col]) for t,col in COLUMNS.items()}
            except (ValueError,TypeError):skipped+=1;continue
            if any(not math.isfinite(v) or not .2<=v<=1 for v in vals.values()):skipped+=1;continue
            if int(hashlib.sha256(key.encode()).hexdigest()[:8],16)%5==0:
                withheld+=1;continue
            for t in TRAITS:values[t].append(vals[t])
            rows+=1
    if rows<100:raise ValueError("Too few usable human scores")
    cuts={t:dict(zip(("low","high"),statistics.quantiles(values[t],n=3,method="inclusive"))) for t in TRAITS}
    result={"scoring_version":SCORE_VERSION,"classification_version":"quantile-rules-v1",
            "development_rows":rows,"withheld_rows":withheld,"skipped_rows":skipped,
            "thresholds":cuts,"interpretation":"exploratory quantile rules; no ground-truth human class labels"}
    validate_profile(result)
    return result

def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--dog-bundle",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    dog=DogModel(args.dog_bundle)
    digests={name:verify_source(args.data/name) for name in HUMAN}
    q=questionnaire(args.data/"trait_scoring_keys.csv");human=profile(args.data/"big_five_scores.csv")
    human["source_sha256"]=digests
    args.out.mkdir(parents=True,exist_ok=False)
    for name in FILES:shutil.copyfile(args.dog_bundle/name,args.out/name)
    write_json(args.out/"questionnaire.json",q)
    write_json(args.out/"human_profile.json",human)
    write_json(args.out/"compatibility.json",{"version":COMPATIBILITY_VERSION,"scope":"experimental",
        "formula":"equal-weight OCEAN cosine using paper section 5.1 directional mapping, not exact section 5.3 composite",
        "human_normalization":"mean keyed item/5 then 5*score-1; source score scaling assumption",
        "validation":"no observed adoption outcomes"})
    m=dict(dog.manifest)
    m["sha256"]={name:hashlib.sha256((args.out/name).read_bytes()).hexdigest() for name in FILES+HUMAN_FILES}
    m.update(questionnaire_version=q["version"],scoring_version=SCORE_VERSION,compatibility_version=COMPATIBILITY_VERSION)
    m["model_version"]=hashlib.sha256(json.dumps(m["sha256"],sort_keys=True).encode()).hexdigest()[:16]
    write_json(args.out/"manifest.json",m)
    from adoption_service import AdoptionService
    AdoptionService(args.out)
    print(json.dumps({k:v for k,v in human.items() if k!="source_sha256"},indent=2))
if __name__=="__main__":main()
