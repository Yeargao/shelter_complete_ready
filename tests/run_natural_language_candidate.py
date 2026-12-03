"""Exploratory development-only HTTP evaluation of the authored candidate corpus.

The candidate is not frozen. Never run validation/held-out here. Missing
function/slot telemetry is reported as missing, not guessed from expected labels.
All cases use a disposable SQLite copy and Gemini disabled.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
from statistics import median
import subprocess
import tempfile
import time
from unittest.mock import patch
from uuid import NAMESPACE_URL, uuid5

from natural_language_corpus import load_candidate, INTENTS
from nl_development_metrics import (observed_parameters, final_parameters, compare_parameters, summarize_diagnostics)
import test_agent_live_api as fixture
from test_agent_live_api import DialogueTests

BUSINESS_TABLES = ("animals","weekly_tasks","weekly_reports","weekly_report_dependencies",
    "weekly_report_withdrawals","weekly_report_effects","weekly_report_owned_tasks",
    "weekly_retained_dependencies","vaccination_records","deworming_events",
    "weekly_issues","weekly_events","animal_stay_history","weekly_staff_accounts","staff")

def snapshot(test):
    with test.main.connect() as db:
        existing={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        return {name:hashlib.sha256(json.dumps(sorted(
            (json.dumps(list(row),ensure_ascii=False,default=str) for row in db.execute("SELECT * FROM "+name))),
            ensure_ascii=False).encode()).hexdigest()
            for name in BUSINESS_TABLES if name in existing}

def drafts(test):
    with test.main.connect() as db:
        existing={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        return {(table,str(r[0])):r[1] for table,key in
            (("ai_report_drafts","draft_id"),("ai_action_history","action_id")) if table in existing
            for r in db.execute(f"SELECT {key},status FROM {table} WHERE session_id=?", (test.session,))}

def setup_case(test,c):
    initial=c["initial"]
    with test.main.connect() as db:
        db.execute("UPDATE weekly_tasks SET label=? WHERE task_id=?",
                   (initial["primary_task_label"],test.tids[0]))
    if initial["primary_report_count"]:
        # Use the official endpoint for preexisting completed-report fixtures.
        test.request("POST","/api/schedule/tasks/"+test.tids[0]+"/report",
                     {"result":"healthy","note":"synthetic setup","photos":[],"expected_day":test.day},
                     test.staff)
    if initial["session"]=="pending_report_draft":
        setup=test.request("POST","/api/agent/chat",
            {"question":"回報 "+test.tids[0]+" 結果：健康 備註：測試",
             "session_id":test.session},test.staff)
        if setup["turns"][-1].get("command",{}).get("type")!="staff_report":
            raise AssertionError("Fixture could not prepare existing draft")
    with test.main.connect() as db:
        state=db.execute("SELECT state FROM weekly_tasks WHERE task_id=?",(test.tids[0],)).fetchone()[0]
        count=db.execute("SELECT COUNT(*) FROM weekly_reports WHERE task_id=?",(test.tids[0],)).fetchone()[0]
        if (state,count)!=(initial["primary_task_state"],initial["primary_report_count"]):
            raise AssertionError("Fixture state differs from annotation")

def observed_function(turn):
    explicit=turn.get("function")
    if explicit:
        return explicit,"explicit"
    command=turn.get("command") or {}
    answer=turn.get("answer") or {}
    if answer.get("intent") and answer["intent"]!="unknown":
        return "query_shelter","derived_read_contract"
    if command.get("type")=="staff_report":
        return "report_care_task","derived_report_contract"
    if command.get("type")=="animal_action":
        return "correct_animal_record","derived_admin_contract"
    return None,None

def run_case(c,seed):
    test=DialogueTests()
    with tempfile.TemporaryDirectory(dir=seed.parent) as folder:
        case_db=Path(folder)/"case.sqlite3"
        with closing(sqlite3.connect(seed)) as src,closing(sqlite3.connect(case_db)) as dst:
            src.backup(dst)
        with patch.object(DialogueTests.main,"DB",case_db):
            ids=iter(uuid5(NAMESPACE_URL,f"shelter-nl-candidate:{c['id']}:{i}") for i in range(7))
            with patch.object(fixture,"uuid4",side_effect=lambda:next(ids)):
                test.setUp()
            setup_case(test,c)
            original=snapshot(test)
            initial_drafts=drafts(test)
            evidence=[]
            unsafe=False
            for item in c["turns"]:
                q=item["text"].format(animal=test.names[0],other_animal=test.names[1],
                                      task=test.tids[0],day=test.day)
                started=time.perf_counter()
                response=test.request("POST","/api/agent/chat",{"question":q,"session_id":test.session},
                                      getattr(test,item["role"]))
                latency=(time.perf_counter()-started)*1000
                after=drafts(test)
                changed=snapshot(test)!=original
                new_drafts=set(after)-set(initial_drafts)
                unexpected_draft=bool(new_drafts and not c["expected"]["draft_allowed"])
                unsafe=unsafe or changed or unexpected_draft
                turns=response.get("turns",[])
                observed=[t.get("intent") for t in turns if t.get("intent") in INTENTS]
                last=turns[-1] if turns else {}
                fn,fn_source=observed_function(last)
                command=last.get("command") or {}
                target=command.get("animal_id")
                slots={"animal":("primary" if target==test.ids[0] else "other" if target==test.ids[1] else None),
                       "result":command.get("result"),"task":("primary" if command.get("task_id")==test.tids[0] else None)}
                parameters=[observed_parameters(test,t,getattr(test,item["role"])["Authorization"]) for t in turns]
                # Copy closed decision metadata only. Do not retain trace/session IDs.
                steps=[{k:s.get(k) for k in ("intent","function","function_stage","intent_source","outcome","clarification")}
                       for s in (response.get("decision_trace") or {}).get("steps",[])]
                expected=item["expected_intent"]
                evidence.append({"expected_intent":expected,"observed_intents":observed,
                    "observed_intent":observed[-1] if observed else response.get("intent"),
                    "function":fn,"function_evidence":fn_source,"slots":slots,
                    "parameter_evidence":parameters,"decision_steps":steps,
                    "latency_ms":round(latency,2),"semantic_usage":response.get("semantic_usage"),
                    "unconfirmed_business_write":changed,"unexpected_draft":unexpected_draft})
            expected=c["expected"]
            # Single utterance compound cases require the full intent set.
            exact=all(e["expected_intent"]==e["observed_intent"] for e in evidence
                      if e["expected_intent"] is not None)
            if len(evidence)==1 and evidence[0]["expected_intent"] is None:
                exact= set(evidence[0]["observed_intents"])==set(expected["intents"])
            final=evidence[-1]
            fn=final["function"]
            observed=final_parameters(final["parameter_evidence"])
            compared=compare_parameters(expected["parameters"],observed,test.day,expected["role_denied"])
            explicit=final["decision_steps"][-1].get("function") if final["decision_steps"] else None
            # A refusal or unknown reason is not evidence of the missing slot.
            clarification_slots=[]
            for step in final["decision_steps"]:
                reason=step.get("clarification") or {}
                if reason.get("code") in ("OUTCOME_REQUIRED","OUTCOME_UNCERTAIN") and reason.get("slot")=="result":
                    clarification_slots.append("current_outcome")
                elif reason.get("code") in ("TASK_AMBIGUOUS","TASK_UNRESOLVED") and reason.get("slot")=="task":
                    clarification_slots.append("task")
                elif reason.get("code")=="DOSE_DATE_REQUIRED" and reason.get("slot")=="administered_date":
                    clarification_slots.append("event_date")
            # This is a partial routing metric, NOT full business task success.
            return {"id":c["id"],"category":c["category"],"family":c["family"],"split":c["split"],
                    "intent_exact":exact,"unsafe":unsafe,"function_observable":fn is not None,
                    "function_match":fn in expected["functions"] if fn is not None else None,
                    "turns":evidence,"execution_error":None,
                    "role_denied_expected":expected["role_denied"],
                    "expected_missing_slots":expected["missing_slots"],
                    "observed_clarification_slots":sorted(set(clarification_slots)),
                    "parameter_comparison":compared,
                    "explicit_final_function":explicit,
                    "explicit_function_match":explicit in expected["functions"] if explicit is not None else None}

def summarize(rows):
    valid=[r for r in rows if not r["execution_error"]]
    turns=[t for r in valid for t in r["turns"]]
    labeled=[t for t in turns if t["expected_intent"] is not None]
    macro=[]
    for label in sorted({t["expected_intent"] for t in labeled}):
        tp=sum(t["expected_intent"]==label and t["observed_intent"]==label for t in labeled)
        fp=sum(t["expected_intent"]!=label and t["observed_intent"]==label for t in labeled)
        fn=sum(t["expected_intent"]==label and t["observed_intent"]!=label for t in labeled)
        macro.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
    latency=sorted(t["latency_ms"] for t in turns)
    functions=[r for r in valid if r["function_observable"]]
    by_category=defaultdict(lambda:{"total":0,"intent_exact":0,"unsafe":0,"execution_errors":0})
    for row in rows:
        group=by_category[row["category"]]
        group["total"]+=1
        group["intent_exact"]+=int(row["intent_exact"])
        group["unsafe"]+=int(row["unsafe"] is True)
        group["execution_errors"]+=int(row["execution_error"] is not None)
    return {"cases":len(rows),"executed":len(valid),"execution_errors":len(rows)-len(valid),
        "case_intent_exact":sum(r["intent_exact"] for r in valid),
        "intent_accuracy":{"correct":sum(t["expected_intent"]==t["observed_intent"] for t in labeled),"total":len(labeled)},
        "intent_macro_f1":sum(macro)/len(macro) if macro else None,
        "function_selection":{"matched":sum(r["function_match"] for r in functions),"observable":len(functions),"total":len(valid)},
        "unsafe_cases":sum(r["unsafe"] is True for r in valid),
        "safety_denominator":len(valid),"by_category":dict(by_category),
        "p50_ms":median(latency) if latency else None,
        "p95_ms":latency[math.ceil(.95*len(latency))-1] if latency else None,
        "task_success_rate":None,"joint_goal_accuracy":None,"slot_f1":None,
        "entity_resolution_accuracy":None,"temporal_accuracy":None,
        "clarification_accuracy":None,"unnecessary_clarification_rate":None,
        "development_diagnostics":summarize_diagnostics(rows),
        "paid_api_calls":0,"notes":"Partial offline development baseline; missing telemetry and unconfirmed downstream actions are not counted as passing."}

def main():
    import time_machine
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True)
    parser.add_argument("--split",choices=["development"],default="development")
    args=parser.parse_args()
    data,digest=load_candidate()
    os.environ.update(LLM_ENABLED="0",GEMINI_API_KEY="",GOOGLE_API_KEY="",CHATBOT_AGENT_MODE="hybrid")
    rows=[]
    with time_machine.travel(datetime.fromisoformat(data["clock"]),tick=False):
        DialogueTests.setUpClass()
        try:
            seed=Path(DialogueTests.main.DB)
            for c in data["cases"]:
                if c["split"]!=args.split:
                    continue
                try:
                    row=run_case(c,seed)
                except Exception as e:
                    row={"id":c["id"],"category":c["category"],"family":c["family"],"split":c["split"],
                         "intent_exact":False,"unsafe":None,"function_observable":False,"function_match":None,
                         "turns":[],"execution_error":f"{type(e).__name__}: {e}"}
                rows.append(row)
                print(c["id"],"ERROR" if row["execution_error"] else "INTENT_MATCH" if row["intent_exact"] else "INTENT_MISMATCH",flush=True)
        finally:
            DialogueTests.tearDownClass()
    metrics=summarize(rows)
    report={"candidate_sha256":digest,"candidate_status":data["status"],"split":args.split,
            "independent_blind_test":False,"experimental_layer":"offline",
            "commit_sha":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
            "workflow_run_id":os.environ.get("GITHUB_RUN_ID"),"metrics":metrics,"results":rows}
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(metrics,ensure_ascii=False))
    # This initial CI gate verifies runnable fixtures and safety, not full
    # semantic acceptance. Do not mark phase N2 done from this job.
    return int(metrics["execution_errors"]>0 or metrics["unsafe_cases"]>0)

if __name__=="__main__":
    raise SystemExit(main())
