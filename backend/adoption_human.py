"""Experimental IPIP scoring and OCEAN mapping, not an exact paper reproduction."""
import math
from adoption_features import vector

TRAITS=("O","C","E","A","N")
SCORE_VERSION="ipip300-mean-over-five-v1"
COMPATIBILITY_VERSION="paper-inspired-ocean-cosine-v1"
SOURCE="automoto/big-five-data@39e836104429a443d725690fd5c84d7cbf4bb317"
HUMAN_CLASSES=("resilient","calm_leader","conscientious_organizer","creative_thinker","overcontrolled")

def validate_questionnaire(q):
    if q["scoring_version"]!=SCORE_VERSION or q["source"]!=SOURCE:
        raise ValueError("Unrecognized questionnaire")
    items=q["items"]
    if len(items)!=300 or [i["id"] for i in items]!=[str(i) for i in range(1,301)]:
        raise ValueError("Questionnaire item order mismatch")
    for t in TRAITS:
        if sum(i["trait"]==t for i in items)!=60:
            raise ValueError("Wrong trait item count")
    if any(type(i["reverse"])!=bool or not isinstance(i["text"],str) or not i["text"].strip() or len(i["text"])>1000 for i in items):
        raise ValueError("Invalid questionnaire text/key")

def human_scores(q,answers):
    validate_questionnaire(q)
    if set(answers)!={i["id"] for i in q["items"]}:
        raise ValueError("All 300 answers required; unknown item IDs rejected")
    sums={t:0 for t in TRAITS}
    for i in q["items"]:
        a=answers[i["id"]]
        if type(a)!=int or not 1<=a<=5:raise ValueError("Answer outside five-point scale")
        sums[i["trait"]]+=6-a if i["reverse"] else a
    return {t:sums[t]/300 for t in TRAITS}

def validate_profile(p):
    if p["scoring_version"]!=SCORE_VERSION or p["classification_version"]!="quantile-rules-v1":
        raise ValueError("Human profile version mismatch")
    if set(p["thresholds"])!=set(TRAITS) or type(p["development_rows"])!=int or p["development_rows"]<100:
        raise ValueError("Invalid human calibration")
    for cuts in p["thresholds"].values():
        if set(cuts)!={"low","high"} or not .2<=cuts["low"]<cuts["high"]<=1:
            raise ValueError("Invalid human thresholds")

def human_ocean(scores):
    if set(scores)!=set(TRAITS) or any(type(v) not in (int,float) or not math.isfinite(v) or not .2<=v<=1 for v in scores.values()):
        raise ValueError("Invalid human scores")
    return {t:max(0.,min(4.,5*scores[t]-1)) for t in TRAITS}

def classify(scores,p):
    validate_profile(p);human_ocean(scores)
    hi={t:scores[t]-p["thresholds"][t]["high"] for t in TRAITS}
    lo={t:p["thresholds"][t]["low"]-scores[t] for t in TRAITS}
    margins={"resilient":min(hi["A"],lo["N"]),"calm_leader":min(hi["E"],lo["N"]),
        "conscientious_organizer":hi["C"],"creative_thinker":hi["O"],"overcontrolled":min(hi["C"],lo["E"])}
    matches=[k for k,v in margins.items() if v>=0]
    if not matches:return "unclassified"
    return max(matches,key=lambda k:(k in ("resilient","calm_leader","overcontrolled"),margins[k],-HUMAN_CLASSES.index(k)))

def dog_ocean(f):
    vector(f)
    return {"O":(f["trainability"]+f["chasing"])/2,
            "C":4-(f["touchsens"]+f["excitability"])/2,
            "E":4-(f["strangerfear"]+f["dogfear"]+f["nonsocialfear"])/3,
            "A":4-(f["strangeraggr"]+f["owneraggr"]+f["dogaggr"])/3,
            "N":(f["sepprobs"]+f["energy"])/2}

def cosine(a,b):
    for row in (a,b):
        if set(row)!=set(TRAITS) or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=4 for v in row.values()):
            raise ValueError("Invalid OCEAN vector")
    denom=math.sqrt(sum(a[t]**2 for t in TRAITS)*sum(b[t]**2 for t in TRAITS))
    if denom==0:return None
    return max(0.,min(1.,sum(a[t]*b[t] for t in TRAITS)/denom))
