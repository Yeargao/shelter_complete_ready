"""Generate independently simulated adoption events and reserved display dogs.

The documented coefficients are engineering assumptions, not empirical estimates.
No external dataset, people, real animals, API, or original paper reproduction.
"""
import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"backend"))
from adoption_return_risk_features import DOG,ADOPTER,FEATURES,VERSION,SOURCE,validate

EVENT_IDS=("adoption_id","dog_id","adopter_id")
EVENT_FIELDS=[*EVENT_IDS,*FEATURES,"returned"]
DISPLAY_FIELDS=["dog_id",*DOG]
EVENT_COUNT=41920
DISPLAY_COUNT=80

def bit(rng,p):
    return int(rng.random()<p)

def level(rng):
    return rng.choices(range(5),weights=(2,3,4,2,1))[0]

def dog(rng):
    size=rng.choices(("small","medium","large"),weights=(3,5,3))[0]
    lo,hi={"small":(2,12),"medium":(10,28),"large":(25,65)}[size]
    age=rng.randint(2,216)
    training=level(rng)
    return validate(dict(age=age,size=size,weight=round(rng.uniform(lo,hi),1),
        breed_group=rng.choice(DOG["breed_group"][1:]),length_of_stay=rng.randint(1,730),
        medical_needs=bit(rng,.15),previous_return=bit(rng,.12),
        neutered=bit(rng,.75 if age>=12 else .20),aggression=level(rng),
        separation_anxiety=level(rng),dog_reactivity=level(rng),energy_level=level(rng),
        training_level=training,house_trained=bit(rng,.20+.17*training)),DOG)

def adopter(rng):
    home=rng.choices(("apartment","house","other"),weights=(5,4,1))[0]
    return validate(dict(first_time_owner=bit(rng,.45),has_children=bit(rng,.35),
        has_other_pets=bit(rng,.40),home_type=home,
        yard=bit(rng,.75 if home=="house" else .10),
        alone_hours=rng.randint(0,14),activity_minutes=rng.randint(15,180)),ADOPTER)

def simulated_logit(d,a):
    # Arbitrary simulated incompatibility mechanisms; not causal evidence.
    exercise_gap=max(0,30+25*d["energy_level"]-a["activity_minutes"])/60
    alone_gap=max(0,a["alone_hours"]-4)/8
    return (-3.25 + .38*exercise_gap + .52*d["separation_anxiety"]*alone_gap
        + .20*d["aggression"] + .35*d["aggression"]*a["has_children"]
        + .24*d["dog_reactivity"]*a["has_other_pets"]
        + .25*(4-d["training_level"])*a["first_time_owner"]
        + .42*(1-d["house_trained"]) + .32*d["medical_needs"]
        + .45*d["previous_return"]
        + .30*(d["size"]=="large" and a["home_type"]=="apartment" and not a["yard"]))

def generate(seed=42,events=EVENT_COUNT,display=DISPLAY_COUNT):
    if events<2 or display<1:raise ValueError("Invalid generation count")
    rng=random.Random(seed)
    rows=[]
    for i in range(events):
        d,a=dog(rng),adopter(rng)
        logit=simulated_logit(d,a)+rng.gauss(0,.65)
        p=1/(1+math.exp(-logit))
        rows.append(dict(adoption_id=f"E{i+1:06}",dog_id=f"D{i+1:06}",
            adopter_id=f"A{i+1:06}",**d,**a,returned=bit(rng,p)))
    # A separate PRNG stream and identifier namespace; no adopter or outcome.
    drng=random.Random(f"display:{seed}:{VERSION}")
    reserve=[dict(dog_id=f"DISPLAY{i+1:03}",**dog(drng)) for i in range(display)]
    return rows,reserve

def write_csv(path,fields,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator="\n")
        writer.writeheader();writer.writerows(rows)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path,obj):
    with path.open("x",encoding="utf-8") as f:
        json.dump(obj,f,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)
        f.write("\n")

def prepare(out,seed=42):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    rows,display=generate(seed)
    write_csv(out/"events.csv",EVENT_FIELDS,rows)
    write_csv(out/"display_dogs.csv",DISPLAY_FIELDS,display)
    descriptions={k:dict(type=v[0],domain=list(v[1:]),group="dog" if k in DOG else "adopter") for k,v in FEATURES.items()}
    write_json(out/"feature_schema.json",dict(version=VERSION,fields=list(FEATURES),descriptions=descriptions,
        units=dict(age="months",weight="kg",length_of_stay="days",alone_hours="hours/day",activity_minutes="minutes/day"),
        target={"returned":{"0":"simulated not returned","1":"simulated returned"}},synthetic=True))
    manifest=dict(source=SOURCE,version=VERSION,seed=seed,synthetic=True,
        labeled_events=len(rows),display_dogs=len(display),total=len(rows)+len(display),
        class_counts=dict(Counter(r["returned"] for r in rows)),
        assumptions="One independently generated dog and adopter per labeled event; no repeated identities; display dogs independently generated. Coefficients in simulated_logit are hypothetical.",
        sha256={name:sha(out/name) for name in ("events.csv","display_dogs.csv","feature_schema.json")})
    write_json(out/"dataset_manifest.json",manifest)
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--seed",type=int,default=42)
    args=p.parse_args();print(json.dumps(prepare(args.out,args.seed),ensure_ascii=False))
