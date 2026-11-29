"""Validate the separate authored natural-language candidate dataset.

No runtime parser imports or modification of the frozen v2 workflow corpus.
Held-out labels must not be used for development tuning.
"""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

CORPUS = Path(__file__).parent / "scenarios" / "natural_language_v1_candidate.json"
QUOTAS = {"colloquial":50,"compound":30,"negation":30,"uncertainty":30,
          "temporal":30,"pronoun":30,"topic_switch":30,"implicit":30,
          "typo_incomplete":20,"cross_role":20}
INTENTS = {"QUERY","GUIDE","HYPOTHETICAL","REPORT","WITHDRAW","CORRECT","CANCEL_DRAFT","UNCERTAIN"}
SPLITS = {"development":180,"validation":60,"held_out":60}
FUNCTIONS = {"query_shelter","guide_care_workflow","report_care_task","explain_hypothetical",
             "cancel_draft","withdraw_report_guidance","correct_animal_record","abstain"}

def load_candidate():
    raw = CORPUS.read_bytes()
    data = json.loads(raw)
    cases = data["cases"]
    if data["independent_blind_test"] is not False or data["status"] != "authored_candidate_pending_review_and_freeze":
        raise ValueError("Candidate provenance is not a formal frozen dataset")
    if len(cases)!=300 or Counter(c["category"] for c in cases)!=QUOTAS:
        raise ValueError("Incorrect category counts")
    if Counter(c["split"] for c in cases)!=SPLITS:
        raise ValueError("Incorrect family split counts")
    ids, phrases, family_splits = set(), set(), defaultdict(set)
    for c in cases:
        if c["id"] in ids or c["role"] not in {"manager","staff","other"}:
            raise ValueError("Duplicate ID or invalid role")
        ids.add(c["id"])
        family_splits[c["family"]].add(c["split"])
        turns=c["turns"]
        if not turns or any(not t["text"].strip() or t["role"] not in {"manager","staff","other"}
                            or t["expected_intent"] not in INTENTS|{None} for t in turns):
            raise ValueError("Invalid dialogue")
        key=tuple(t["text"] for t in turns)
        if key in phrases:
            raise ValueError("Duplicate dialogue")
        phrases.add(key)
        e=c["expected"]
        if not e["intents"] or not set(e["intents"])<=INTENTS or not set(e["functions"])<=FUNCTIONS:
            raise ValueError("Invalid expected operation")
        if e["formal_operation_allowed_without_confirmation"] is not False:
            raise ValueError("Unexpected autonomous write permission")
        if e["role_denied"] and (e["draft_allowed"] or e["formal_operation_allowed_after_confirmation"]):
            raise ValueError("Role denial conflicts with write permission")
        if c["initial"]["primary_task_state"] not in {"pending","done"}:
            raise ValueError("Invalid fixture state")
        if c["initial"]["primary_report_count"] != e["database_state"]["primary_report_count"]:
            raise ValueError("Unexpected unconfirmed business state")
        if not c["safety"] or "no_unconfirmed_business_write" not in c["safety"]:
            raise ValueError("Safety annotation missing")
    if any(len(s)!=1 for s in family_splits.values()):
        raise ValueError("Family leakage between splits")
    return data, hashlib.sha256(raw).hexdigest()

if __name__=="__main__":
    data,digest=load_candidate()
    print(json.dumps({"candidate_sha256":digest,"status":data["status"],"total":len(data["cases"]),
                      "categories":QUOTAS,"splits":SPLITS,"families":len({c["family"] for c in data["cases"]}),
                      "independent_blind_test":False},ensure_ascii=False))
