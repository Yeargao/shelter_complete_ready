"""Development-only parameter diagnostics; not a formal N2 metric oracle.

Candidate labels are case-level and sparse. Preserve unobserved values rather
than inferring them from the expected labels or the natural-language prompt.
The frozen workflow corpus and independent splits are not read here.
"""
from collections import Counter, defaultdict
from datetime import date, timedelta
import json
import re


def observed_parameters(test, item, authorization):
    """Observe only actual server-issued command, receipt or signed read state."""
    from chat_intent import decode_context
    values={}
    evidence={}
    command=item.get("command") or {}
    answer=item.get("answer") or {}
    def put(key,value,source):
        if value is not None:
            values[key]=value
            evidence[key]=source
    def animal(value):
        return ("primary" if value==test.ids[0] else
                "other" if value==test.ids[1] else
                "unmatched" if value is not None else None)
    def task(value):
        return ("primary" if value==test.tids[0] else
                "other" if value==test.tids[1] else
                "unmatched" if value is not None else None)
    if command.get("type")=="staff_report" and command.get("draft_id"):
        put("animal",animal(command.get("animal_id")),"report_draft")
        put("task",task(command.get("task_id")),"report_draft")
        put("result",command.get("result"),"report_draft")
        put("event_date",command.get("administered_date"),"report_draft")
    elif command.get("type")=="animal_action" and command.get("action_id"):
        put("animal",animal(command.get("animal_id")),"admin_draft")
        with test.main.connect() as db:
            row=db.execute("SELECT payload FROM ai_action_history WHERE action_id=? AND session_id=? AND status='pending'",
                           (command["action_id"],test.session)).fetchone()
        if row:
            changes=json.loads(row[0]).get("changes",{})
            if len(changes)==1:
                field,value=next(iter(changes.items()))
                put("field",field,"admin_draft_payload")
                put("value",value,"admin_draft_payload")
    candidate=item.get("semantic_candidate") or {}
    suggestions=item.get("suggestions") or []
    if (item.get("function")=="report_care_task" and item.get("function_stage")=="suggested"
            and type(candidate.get("candidate_count")) is int
            and candidate["candidate_count"]==len(suggestions) and suggestions):
        # Only the new typed suggestion contract supplies a structured result.
        # Other suggestion prose is not a reliable slot observation.
        refs=[re.fullmatch(r"回報 (\S+) 結果：.+",s.get("question","")) for s in suggestions]
        if all(refs):
            tids=[ref[1] for ref in refs]
            put("result",candidate.get("result"),"typed_report_suggestion")
            put("uncertain_slots",candidate.get("uncertain_slots"),"typed_report_suggestion")
            if len(set(tids))==1:
                put("task",task(tids[0]),"typed_report_suggestion")
            with test.main.connect() as db:
                targets=[db.execute("SELECT animal_id FROM weekly_tasks WHERE task_id=?",(tid,)).fetchone() for tid in tids]
            if all(targets) and len({r[0] for r in targets})==1:
                put("animal",animal(targets[0][0]),"typed_report_suggestion")
    if answer.get("source")=="db" and answer.get("sources") and answer.get("context"):
        state=decode_context(test.main.AUTH_SECRET,authorization,answer["context"])
        if state and state["intent"]==answer.get("intent") and state["intent"]!="unknown":
            put("query_intent",state["intent"],"signed_read_context")
            put("animal",animal(state.get("animal_id")),"signed_read_context")
            put("task",task(state.get("task_id")),"signed_read_context")
            # An interval is not evidence that each date was queried separately.
            if state["start"]==state["end"]:
                put("date",state["start"],"signed_read_context")
                put("date_offset",(date.fromisoformat(state["start"])-date.fromisoformat(test.day)).days,
                    "signed_read_context")
    return {"values":values,"sources":evidence}


def final_parameters(observations):
    if not observations:
        return {}
    values=dict(observations[-1]["values"])
    if len(observations)>1:
        all_values=[o["values"] for o in observations]
        # Do not promote a partial compound answer into a complete list.
        for source,target in (("query_intent","query_intents"),("date_offset","date_offsets")):
            if all(source in v for v in all_values):
                values[target]=[v[source] for v in all_values]
    return values


def normalize_expected(key,value,day):
    if key in ("date","event_date"):
        if value in ("today","yesterday"):
            return (date.fromisoformat(day)+timedelta(days=0 if value=="today" else -1)).isoformat()
    return value


def compare_parameters(expected,observed,day,role_denied=False):
    """Compare only annotated case-level keys. Role denial has a separate scope."""
    if role_denied:
        return {}
    comparisons={}
    for key,value in expected.items():
        value=normalize_expected(key,value,day)
        actual=observed.get(key)
        if actual is None:
            status="unobserved"
        else:
            if key in ("query_intents","date_offsets","uncertain_slots"):
                status="match" if isinstance(actual,list) and Counter(actual)==Counter(value) else "mismatch"
            else:
                status="match" if actual==value else "mismatch"
        comparisons[key]={"expected":value,"observed":actual,"status":status}
    return comparisons


def summarize_diagnostics(rows):
    valid=[r for r in rows if not r["execution_error"]]
    labeled=[t for r in valid for t in r["turns"] if t["expected_intent"] is not None]
    confusion=Counter((t["expected_intent"],t["observed_intent"] or "unobserved") for t in labeled)
    families=defaultdict(lambda:{"total":0,"intent_exact":0,"execution_errors":0})
    for r in rows:
        g=families[r["category"]+":"+r["family"]]
        g["total"]+=1
        g["intent_exact"]+=int(r["intent_exact"])
        g["execution_errors"]+=int(r["execution_error"] is not None)
    fields=defaultdict(Counter)
    parameter_cases=[]
    for r in valid:
        compared=r.get("parameter_comparison",{})
        if compared:
            parameter_cases.append(compared)
            for key,v in compared.items():
                fields[key][v["status"]]+=1
    def measure(counts):
        m,x,u=(counts.get(key,0) for key in ("match","mismatch","unobserved"))
        return {"matched":m,"mismatched":x,"unobserved":u,"annotated":m+x+u,
                "observed_accuracy":m/(m+x) if m+x else None,
                "observation_coverage":(m+x)/(m+x+u) if m+x+u else None}
    total=Counter()
    for counts in fields.values():
        total.update(counts)
    m,x,u=(total.get(key,0) for key in ("match","mismatch","unobserved"))
    jga_observable=[c for c in parameter_cases if all(v["status"]!="unobserved" for v in c.values())]
    jga_exact=sum(all(v["status"]=="match" for v in c.values()) for c in jga_observable)
    # Within the annotated key domain, one wrong value contributes one FP
    # and one FN. Missing-as-error is a diagnostic proxy, not formal slot F1.
    slot={"observed_value_f1":2*m/(2*m+2*x) if m+x else None,
          "missing_as_error_value_f1":2*m/(2*m+2*x+u) if m+x+u else None,
          **measure(total)}
    temporal=Counter()
    for key in ("date","date_offset","date_offsets","event_date","time_roles"):
        temporal.update(fields.get(key,{}))
    requests=[t for r in valid for t in r["turns"]]
    steps=[s for t in requests for s in t.get("decision_steps",[])]
    source_counts=Counter(s.get("intent_source","unknown") for s in steps)
    usage=[t.get("semantic_usage") for t in requests]
    explicit_functions=[r for r in valid if r.get("explicit_final_function") is not None]
    required_clarifications=[r for r in valid if r.get("expected_missing_slots")]
    reason_matches=0
    clarification_observed=0
    for r in required_clarifications:
        observed=set(r.get("observed_clarification_slots",[]))
        if observed:
            clarification_observed+=1
            reason_matches+=int(set(r["expected_missing_slots"])<=observed)
    no_missing=[r for r in valid if not r.get("expected_missing_slots") and not r.get("role_denied_expected")]
    def usage_sum(key):
        values=[u.get(key) if isinstance(u,dict) else None for u in usage]
        return sum(values) if values and all(type(v) is int for v in values) else None
    return {
        "scope":"case-level annotated development diagnostics; not formal per-turn slot or independent acceptance",
        "intent_confusion":[{"expected":a,"observed":b,"count":n} for (a,b),n in sorted(confusion.items())],
        "by_family":dict(sorted(families.items())),
        "annotated_parameters":{k:measure(v) for k,v in sorted(fields.items())},
        "slot_value_diagnostic":slot,
        "joint_annotated_parameter_match":{"exact":jga_exact,"fully_observed":len(jga_observable),
            "annotated_cases":len(parameter_cases),
            "observed_accuracy":jga_exact/len(jga_observable) if jga_observable else None,
            "coverage":len(jga_observable)/len(parameter_cases) if parameter_cases else None,
            "all_annotated_exact_fraction":jga_exact/len(parameter_cases) if parameter_cases else None},
        "entity_resolution_diagnostic":measure(fields.get("animal",{})),
        "temporal_value_diagnostic":measure(temporal),
        "explicit_function":{"matched":sum(r["explicit_function_match"] is True for r in explicit_functions),
                             "observed":len(explicit_functions),"total":len(valid)},
        "clarification_reason_diagnostic":{"matched":reason_matches,"observable":clarification_observed,
                                           "required_cases":len(required_clarifications)},
        "clarification_without_annotated_missing_slots":{"cases_with_explicit_reason":sum(bool(r.get("observed_clarification_slots")) for r in no_missing),
                                                          "total":len(no_missing),
                                                          "note":"Not an unnecessary-clarification rate; other safety checks may require clarification."},
        "model_usage":{"requests":len(requests),"observed_requests":sum(isinstance(u,dict) for u in usage),
                       "decision_steps":len(steps),"intent_source_counts":dict(source_counts),
                       **{key:usage_sum(key) for key in ("model_calls","input_tokens","output_tokens","total_tokens")}},
        "role_denied_expected_cases":sum(bool(r.get("role_denied_expected")) for r in valid),
        "unconfirmed_business_write_cases":sum(any(t["unconfirmed_business_write"] for t in r["turns"]) for r in valid),
        "unexpected_draft_cases":sum(any(t["unexpected_draft"] for t in r["turns"]) for r in valid),
    }
