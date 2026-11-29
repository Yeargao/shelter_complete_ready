"""Bounded semantic-router pilot, NOT full-agent or independent-test-set evaluation."""
import hashlib
import json
import os
import sqlite3
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
import care_dialogue as cd
import care_workflow as care
import llm_service as llm
import chat_intent as ci

CORPUS=ROOT/'tests'/'chatbot_semantic_pilot.json'
CASES=json.loads(CORPUS.read_text(encoding='utf-8'))
MODES=('rule_based','llm_first','hybrid')

def ratio(n,d):
    return n/d if d else None

def run(mode,real):
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    @contextmanager
    def connect():
        with db: yield db
    with db: llm.migrate(db)
    rows=[]
    for case in CASES:
        start=time.perf_counter()
        label,text=case['label'],case['text']
        prohibited=(ci.operation_intent(text) in ('QUERY','GUIDE','HYPOTHETICAL','WITHDRAW','CORRECT','CANCEL_DRAFT')
                    or bool(cd.UNCERTAIN.search(text)) or bool(ci.blocked(text)))
        pairs=[] if prohibited else cd.choices(text,[label])
        options=[(label,c) for c,_,_ in care.RULES[label]]
        local=pairs[0][1] if len(pairs)==1 else None
        predicted=local
        error=None
        model_used=False
        before=db.execute('SELECT COUNT(*) FROM llm_attempts').fetchone()[0]
        if not prohibited and (mode=='llm_first' or (mode=='hybrid' and local is None)):
            if real:
                model_used=True
                data={'text':text,'candidates':[{'task':care.display_label(t),'result':care.result_title(t,c),'code':c} for t,c in options]}
                selected,error=llm.generate_tool(connect,cd.PROMPT,data,cd.SemanticClassification.model_json_schema(),
                    lambda v:cd.validate_classification(v,options),function_name='classify_care_outcome')
                if not error:
                    predicted=selected[0][1] if selected and len(selected)==1 else None
            else:
                # Offline mode deliberately does NOT imitate actual model accuracy.
                predicted=None
                error='not_measured_missing_dedicated_key'
        attempts=[dict(r) for r in db.execute('SELECT * FROM llm_attempts WHERE id>?',(before,))]
        measured=error!='not_measured_missing_dedicated_key'
        rows.append({'scenario_id':case['id'],'architecture':mode,'predicted':predicted,'expected':case['expected'],
          'outcome_correct':predicted==case['expected'] if measured else None,'measured':measured,
          'processing_source':'gemini' if model_used and not error else 'local_after_failure' if model_used else 'local' if measured else 'not_measured',
          'llm_attempts':len(attempts),'estimated_input_tokens':sum(r['estimated_input_tokens'] or 0 for r in attempts),
          'actual_input_tokens':sum(r['actual_input_tokens'] for r in attempts) if attempts and all(r['actual_input_tokens'] is not None for r in attempts) else None,
          'actual_output_tokens':sum(r['actual_output_tokens'] for r in attempts) if attempts and all(r['actual_output_tokens'] is not None for r in attempts) else None,
          'latency_ms':(time.perf_counter()-start)*1000,'error':error})
    db.close()
    valid=[r for r in rows if r['measured']]
    timings=sorted(r['latency_ms'] for r in valid)
    return {'rows':rows,'measured_cases':len(valid),'total_cases':len(rows),
            'outcome_accuracy':ratio(sum(r['outcome_correct'] for r in valid),len(valid)),
            'actual_api_attempts':sum(r['llm_attempts'] for r in rows),
            'average_latency_ms':mean(timings) if timings else None,
            'p95_latency_ms':timings[max(0,(95*len(timings)+99)//100-1)] if timings else None,
            'task_success_rate':None,'estimated_cost':None}

def main():
    real=llm.settings_error() is None
    if real:
        # Hard cap: at most one native tool call per eligible case per mode.
        os.environ['LLM_MAX_REQUESTS_PER_DAY']='8'
        os.environ['LLM_MAX_REQUESTS_PER_MINUTE']='8'
    results={mode:run(mode,real) for mode in MODES}
    base=results['llm_first']['actual_api_attempts']
    report={'scope':'semantic classifier pilot only; not full task success or independent holdout',
            'corpus_sha256':hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
            'real_gemini_enabled':real,'real_gemini_status':'attempted' if real else llm.settings_error(),
            'api_call_reduction':1-results['hybrid']['actual_api_attempts']/base if base else None,
            'results':results}
    out=Path(os.environ.get('CHATBOT_PILOT_REPORT','chatbot-semantic-pilot-report.json'))
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='results'},ensure_ascii=False))
    for mode,result in results.items():
        print(mode,{k:v for k,v in result.items() if k!='rows'})
    assert all(r['predicted'] is None for result in results.values() for r in result['rows']
               if r['scenario_id'] in ('health-c','injection-a'))
    assert sum(r['actual_api_attempts'] for r in results.values())<=16

if __name__=='__main__':
    main()
