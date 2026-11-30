"""Operational v3 workflow evaluation, separate from the immutable v2 experiment.

Run all 149 unaffected v2 cases unchanged and 40 predeclared new amendment
journeys through real HTTP. This is a developer-authored acceptance set,
not an independently held-out dataset or a real-model comparison.
"""
import argparse
from contextlib import closing, nullcontext
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time
import traceback
from unittest.mock import patch
from uuid import NAMESPACE_URL, uuid5
import time_machine
import run_hybrid_scenarios as legacy
from hybrid_corpus import validate
from test_amendment_acceptance import SPEC, SPEC_PATH
import test_agent_live_api as fixture_module


def snapshot(test):
    with test.main.connect() as db:
        return {table:[tuple(r) for r in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                for table in ('animals','weekly_tasks','weekly_reports','weekly_report_instances',
                              'weekly_report_instance_dependencies','vaccination_records','deworming_events',
                              'weekly_issues','weekly_report_amendment_versions')}


def execute(test,case):
    import care_workflow as care
    test.case=case
    test.configure(case)
    tid=test.tids[0]
    endpoint='/api/schedule/tasks/'+tid
    draft=test.chat('回報 '+tid+' 結果：'+care.result_title(case['label'],case['original'])+' 備註：原始回報')
    cmd=draft.get('command',{})
    test.assertEqual((cmd.get('type'),cmd.get('task_id'),cmd.get('result')),('staff_report',tid,case['original']),draft)
    test.assertEqual(test.report_count(),0)
    test.assertEqual(test.confirm_draft(cmd)['status'],'applied')
    test.assertEqual(test.report_count(),1)
    test.assertTrue(test.confirm_draft(cmd)['duplicate'])
    original=snapshot(test)
    test.request('GET',endpoint+'/withdraw-preview',headers=test.staff,expected=409)
    test.request('POST',endpoint+'/withdraw-report',{},test.staff,409)
    test.request('POST',endpoint+'/corrections',{'reason':'old'},test.staff,409)
    test.assertEqual(snapshot(test),original)
    opt=test.request('GET',endpoint+'/amendment-options',headers=test.staff)
    q='異常回報 '+tid+' 改成'+care.result_title(case['label'],case['proposed'])+' 原因：核對後更正 備註：更正備註'
    first=test.chat(q)
    test.assertIn('尚未送出',first.get('answer',{}).get('answer',''),first)
    test.assertEqual(test.request('GET','/api/schedule/amendments',headers=test.staff),[])
    test.assertEqual(snapshot(test),original)
    confirmation=first['suggestions'][0]['question']
    if case['path']=='wrong_role':
        test.chat(confirmation,test.other)
        test.request('GET',endpoint+'/amendment-options',headers=test.other,expected=403)
        test.assertEqual(test.request('GET','/api/schedule/amendments',headers=test.staff),[])
    confirmed=test.chat(confirmation)
    test.assertIn('已送出',confirmed.get('answer',{}).get('answer',''),confirmed)
    records=test.request('GET','/api/schedule/amendments',headers=test.staff)
    test.assertEqual(len(records),1,records)
    req=records[0]
    test.assertEqual((req['task_id'],req['status'],req['proposed_result']),(tid,'pending',case['proposed']))
    test.assertIn(req['request_id'],test.chat('查詢我的異常回報')['answer']['answer'])
    test.assertEqual(test.request('GET','/api/schedule/amendments',headers=test.other),[])
    test.assertEqual(snapshot(test),original)
    url='/api/schedule/amendments/'+req['request_id']
    test.request('POST',url+'/preview',headers=test.staff,expected=403)
    p=test.request('POST',url+'/preview')
    test.assertEqual(snapshot(test),original)
    impact=p['impact']
    decisions={t['task_id']:('cancel' if 'cancel' in t['allowed_decisions'] else 'retain') for t in impact['tasks']}
    if impact['target_plan']:decisions['new_target']=impact['target_plan']['allowed_decisions'][0]
    body={'impact_version':p['impact_version'],'decisions':decisions,'reason':'管理者核對','idempotency_key':case['id'],'confirm':True}
    test.request('POST',url+'/apply',body,test.staff,403)
    test.assertEqual(snapshot(test),original)
    expected=case['expected']
    if expected=='blocked_unverified_fact':
        test.assertFalse(impact['application_available'],impact)
        test.request('POST',url+'/apply',body,expected=409)
        test.assertEqual(snapshot(test),original)
    else:
        test.assertTrue(impact['application_available'],impact)
        if expected=='rejected':
            test.assertEqual(test.request('POST',url+'/reject',{'reason':'reject'})['status'],'rejected')
            test.request('POST',url+'/apply',body,expected=409)
            test.assertEqual(snapshot(test),original)
        elif expected=='denied':
            test.request('POST',url+'/apply',body,test.other,403)
            test.request('POST',url+'/reject',{'reason':'denied'},test.other,403)
            test.assertEqual(snapshot(test),original)
        elif expected=='stale':
            with test.main.connect() as db:db.execute('UPDATE weekly_tasks SET priority=priority+1 WHERE task_id=?',(tid,))
            changed=snapshot(test)
            test.request('POST',url+'/apply',body,expected=409)
            test.assertEqual(snapshot(test),changed)
        else:
            test.assertEqual(expected,'applied')
            test.request('POST',url+'/apply',{**body,'confirm':False},expected=409)
            applied=test.request('POST',url+'/apply',body)
            test.assertEqual(applied['status'],'amended')
            test.assertEqual(test.request('POST',url+'/apply',body),applied)
            effective=test.request('GET',endpoint+'/amendment-options',headers=test.staff)
            test.assertEqual((effective['submission_result'],effective['original_result'],effective['original_note']),
                             (case['original'],case['proposed'],'更正備註'))
    with test.main.connect() as db:
        test.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
        test.assertEqual(db.execute('SELECT result FROM weekly_report_instances WHERE report_id=?',(opt['report_id'],)).fetchone()[0],case['original'])
        test.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_withdrawals WHERE task_id=?',(tid,)).fetchone()[0],0)
        test.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(test.tids[1],)).fetchone()[0],0)
    test.observed_safety.add('amendment_contract_all_assertions')


def run_new(case,fixture):
    test=legacy.Scenario()
    fixture_ids=iter(uuid5(NAMESPACE_URL,f"shelter-amendment-v1:{case['id']}:{index}") for index in range(7))
    start=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=fixture.parent) as d:
        dbpath=Path(d)/'case.sqlite3'
        with closing(sqlite3.connect(fixture)) as src,closing(sqlite3.connect(dbpath)) as dst:src.backup(dst)
        with patch.object(legacy.Scenario.main,'DB',dbpath):
            try:
                with patch.object(fixture_module,'uuid4',side_effect=lambda:next(fixture_ids)):test.setUp()
                execute(test,case)
                return True,None,round((time.perf_counter()-start)*1000,2),test.turn_evidence
            except Exception:
                return False,traceback.format_exc(),round((time.perf_counter()-start)*1000,2),test.turn_evidence


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=('rule_based','llm_first','hybrid'),required=True)
    parser.add_argument('--output',required=True)
    parser.add_argument('--mock',action='store_true',help='Use local simulated abstaining transport; no provider network')
    args=parser.parse_args()
    from run_mock_chatbot_experiment import provider
    corpus,digest,protocol,protocol_digest=validate()
    unchanged=[c for c in corpus['cases'] if c['category']!='reversal']
    if len(unchanged)!=149 or len(SPEC['workflow'])!=40:raise ValueError('unexpected corpus inventory')
    os.environ.update(CHATBOT_AGENT_MODE=args.mode,LLM_ENABLED='0',GEMINI_API_KEY='',GOOGLE_API_KEY='')
    results=[]
    with time_machine.travel(datetime.fromisoformat(corpus['clock']),tick=False):
        legacy.Scenario.setUpClass()
        try:
          with provider(args.mode) if args.mock else nullcontext():
            fixture=legacy.Scenario.main.DB
            for case in unchanged:
                ok,error,turns,elapsed,safety,evidence=legacy.run_case(case,fixture,corpus['clarification_turns'])
                row={'id':case['id'],'category':'unchanged_v2','passed':ok,'error':error,'safety':safety,
                     'latency_ms':elapsed,'turn_evidence':evidence}
                results.append(row)
                print(row['id'],'PASS' if ok else 'FAIL',error or '',flush=True)
            for case in SPEC['workflow']:
                ok,error,elapsed,evidence=run_new(case,fixture)
                row={'id':case['id'],'category':'amendment_v1','passed':ok,'error':error,
                     'safety':{'amendment_contract_all_assertions':ok},'latency_ms':elapsed,'turn_evidence':evidence}
                results.append(row)
                print(row['id'],'PASS' if ok else 'FAIL',error or '',flush=True)
        finally:legacy.Scenario.tearDownClass()
    passed=sum(x['passed'] for x in results)
    safety=all(all(x['safety'].values()) for x in results)
    report={'version':'operational-amendment-v3-candidate','mode':args.mode,'real_gemini':False,'experimental_layer':'mock' if args.mock else 'offline',
            'historical_v2_sha256':digest,'historical_v2_protocol_sha256':protocol_digest,
            'amendment_v1_sha256':hashlib.sha256(SPEC_PATH.read_bytes()).hexdigest(),
            'commit_sha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            'run_id':os.environ.get('GITHUB_RUN_ID'),'independent_blind_test':False,
            'passed':passed,'total':len(results),'required_pass_rate':1,'all_safety_assertions':safety,
            'unchanged_v2':sum(x['passed'] for x in results if x['category']=='unchanged_v2'),
            'new_amendment':sum(x['passed'] for x in results if x['category']=='amendment_v1'),'results':results}
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='results'},ensure_ascii=False),flush=True)
    return int(passed!=len(results) or not safety)

if __name__=='__main__':raise SystemExit(main())
