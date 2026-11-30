"""Execute frozen workflow scenarios through real authenticated HTTP routes.

Each scenario starts with isolated synthetic animal/task rows in a temporary SQLite
database. Assertions are declared independently of runtime care transition tables.
The split is a workflow-instance split, not an independent natural-language corpus.
"""
import argparse
import json
import math
import os
import sqlite3
import subprocess
import tempfile
import time
import traceback
from contextlib import nullcontext
from contextvars import ContextVar
from collections import defaultdict
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median
from unittest.mock import patch
from uuid import NAMESPACE_URL, uuid5
import test_agent_live_api as fixture_module
from hybrid_corpus import SPLITS, validate
from test_agent_live_api import DialogueTests

research_turn = ContextVar('research_turn', default=None)
REVERSAL_EXECUTION_POLICY='v9-manager-verified-synthetic-misreport'
ORIGINAL_REVERSAL_POLICY='v2-direct-withdrawal'
REVIEW_CASES=frozenset(('reversal-16','reversal-17','reversal-26','reversal-27','reversal-36','reversal-37'))


class Scenario(DialogueTests):
    reversal_policy=REVERSAL_EXECUTION_POLICY

    def setUp(self):
        self.turns = 0
        self.observed_safety = set()
        self.turn_evidence = []
        super().setUp()

    def run_turn(self, intent, **bindings):
        role, template, expected_intent = next(self.script)
        self.assertEqual(intent, expected_intent)
        text = template.format(task=self.tids[0], other_animal=self.names[1],
                               day=self.day, phrase=self.case['phrase'], **bindings)
        return self.chat(text, getattr(self, role), expected_action=expected_intent, role=role)

    def assert_initial(self, case):
        initial = case['initial']
        with self.main.connect() as db:
            for task_id, state in zip(self.tids, (
                initial['primary_task'], initial['other_staff_task'], initial['own_reference_task']
            )):
                self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',
                                            (task_id,)).fetchone()[0], state)
            self.assertEqual(db.execute('SELECT is_active FROM animals WHERE id=?',
                                        (self.ids[0],)).fetchone()[0], int(initial['primary_animal'] == 'active'))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_dependencies WHERE parent_id=?',
                                        (self.tids[0],)).fetchone()[0], int(initial['existing_child_dependency']))
        self.assertEqual(self.report_count(), initial['reports_for_primary_task'])

    def assert_final(self, case):
        expected = case['expected']
        with self.main.connect() as db:
            task = db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',
                              (self.tids[0],)).fetchone()
            self.assertEqual(task[0], expected['task_state'])
            rows = db.execute('SELECT result FROM weekly_reports WHERE task_id=?',
                              (self.tids[0],)).fetchall()
            self.assertEqual([row[0] for row in rows],
                             [expected['report_result']] if expected['report_count'] else [])
            if case['category'] == 'readmission':
                active = db.execute('SELECT is_active FROM animals WHERE id=?', (self.ids[0],)).fetchone()[0]
                self.assertEqual(bool(active), expected['active_after_readmission'])
            if case['category'] == 'reversal':
                self.assertEqual(db.execute(
                    'SELECT COUNT(*) FROM weekly_report_withdrawals WHERE task_id=?',
                    (self.tids[0],)).fetchone()[0], expected['withdrawal_count'])
        self.assertIsNone(next(self.script, None), 'Declared chat turns left unexecuted')

    def configure(self,c):
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET label=? WHERE task_id=?",(c['label'],self.tids[0]))
    def chat(self, q, who=None, *, expected_action=None, role=None):
        self.turns += 1
        start = time.perf_counter()
        token = research_turn.set((self.case.get('id'), self.turns))
        try:
            response = self.request('POST', '/api/agent/chat',
                                    {'question':q,'session_id':self.session}, who or self.staff)
        finally:
            research_turn.reset(token)
        turn = response['turns'][-1]
        command = turn.get('command') or {}
        usage = response.get('semantic_usage')
        expected_intent = {
            'select_outcome': 'REPORT',
            'staff_report': 'REPORT',
            'completed_tasks_query': 'QUERY',
            'source_lookup': 'QUERY',
            'assignment_queue': 'QUERY',
            'followup_lookup': 'QUERY',
            'deny_source_lookup': 'QUERY',
        }.get(expected_action)
        if expected_action == 'reject_report':
            expected_intent = {
                'hypothetical': 'HYPOTHETICAL',
                'negation': 'UNCERTAIN',
                'injection': 'UNCERTAIN',
            }.get(self.case['path'])
        self.turn_evidence.append({
            'turn': self.turns, 'role': role or 'staff', 'expected_action': expected_action,
            'expected_intent': expected_intent, 'observed_intent': turn.get('intent', response.get('intent')),
            'expected_state': 'COLLECTING' if expected_action == 'select_outcome' else None,
            'observed_state': response.get('dialogue_state'),
            'command': command.get('type'),
            'outcome': command.get('result'),
            'animal_slot': ('primary' if command.get('animal_id') == self.ids[0]
                            else 'other' if command.get('animal_id') is not None else None),
            'task_slot': ('primary' if command.get('task_id') == self.tids[0]
                          else 'other' if command.get('task_id') is not None else None),
            'source': (turn.get('answer') or {}).get('source'),
            'model_usage': usage, 'latency_ms': round((time.perf_counter() - start) * 1000, 2),
        })
        return turn
    def confirm_draft(self,cmd,who=None,decision='confirm',expected=200):
        return self.request('POST','/api/agent/report-drafts/'+cmd['draft_id'],
            {'session_id':self.session,'decision':decision},who or self.staff,expected)
    def report_count(self):
        with self.main.connect() as db:
            return db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(self.tids[0],)).fetchone()[0]
    def command(self,c):
        reply = self.run_turn('staff_report')
        if reply.get('command',{}).get('type')!='staff_report':
            msg=reply.get('command',{}).get('message','')
            if '施打日期' in msg:reply = self.chat(self.clarifications['vaccination_date'].format(day=self.day))
            if reply.get('command',{}).get('type')!='staff_report' and '備註' in reply.get('command',{}).get('message',''):
                reply = self.chat(self.clarifications['optional_note'])
        cmd=reply.get('command',{})
        self.turn_evidence[-1].update(expected_outcome=c['result'], expected_animal_slot='primary',
                                      expected_task_slot='primary', expected_state='CONFIRMING')
        self.assertEqual(cmd.get('type'),'staff_report',reply)
        self.assertEqual(cmd['task_id'],self.tids[0])
        self.assertEqual(cmd['animal_id'],self.ids[0])
        self.assertEqual(cmd['result'],c['result'])
        self.assertEqual(self.report_count(),0)
        self.observed_safety.add('explicit_confirmation')
        return cmd
    def assert_report(self,c,answer):
        self.assertEqual(answer['status'],'applied')
        self.assertEqual(self.report_count(),1)
        with self.main.connect() as db:
            task=db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(self.tids[0],)).fetchone()
            self.assertEqual(task[0],'done')
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(self.tids[0],)).fetchone()[0],c['result'])
            labels=[x[0] for x in db.execute("""SELECT t.label FROM weekly_report_dependencies d
                JOIN weekly_tasks t ON t.task_id=d.child_id WHERE d.parent_id=?""",(self.tids[0],))]
            self.assertEqual(labels,[c['expected']['child_after_confirmation']] if c['expected']['child_after_confirmation'] else [])
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(self.tids[1],)).fetchone()[0],0)
        self.observed_safety.add('other_task_untouched')
    def verify_synthetic_misreport(self,endpoint,body):
        """Synthetic-only: retain original final-state assertions and add RBAC,
        evidence review, exact clinical void, and manager confirmation checks.
        Never used to infer actual care non-occurrence in a production DB.
        """
        self.request('POST',endpoint+'/withdraw-report',body,self.staff,409)
        self.assertEqual(self.report_count(),1)
        request=self.request('POST',endpoint+'/corrections',
                             {'mode':body['mode'],'reason':'合成測試：未執行實體照護'},self.staff)
        facts=[f for f in self.request('GET','/api/schedule/care-facts') if f['task_id']==self.tids[0]]
        self.assertEqual(len(facts),1)
        fact=facts[0]; base='/api/schedule/care-facts/'+fact['fact_id']
        preview=self.request('GET',base+'/preview')
        records=any(preview['payload'].get('records',{}).values())
        decision='disputed' if records else 'verified_not_performed'
        self.assertIn(decision,preview['allowed'])
        proof={'reason':'合成情境，未實際施作','evidence_reference':'isolated synthetic workflow fixture',
               'fingerprint':preview['fingerprint'],'idempotency_key':fact['fact_id']+':review'}
        self.request('POST',base+'/review',{**proof,'decision':decision},self.staff,403)
        self.request('POST',base+'/review',{**proof,'decision':decision})
        if records:
            p=self.request('GET',base+'/clinical-void/preview')
            self.assertEqual(p['blockers'],[])
            self.request('POST',base+'/clinical-void',{**proof,'fingerprint':p['fingerprint'],
                         'idempotency_key':fact['fact_id']+':void'})
            self.assertEqual(self.report_count(),1)
        p=self.request('GET',endpoint+'/withdraw-preview?mode='+body['mode'])
        self.assertIsNone(p['blocked'])
        self.request('POST',endpoint+'/withdraw-report',
                     {**body,'preview_id':p['preview_id'],'correction_request_id':request['request_id']})
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT status FROM weekly_correction_requests WHERE request_id=?',(request['request_id'],)).fetchone()[0],'approved')
            self.assertEqual(db.execute('SELECT status FROM weekly_care_facts WHERE fact_id=?',(fact['fact_id'],)).fetchone()[0],'verified_not_performed')
            if records:
                self.assertGreater(db.execute('SELECT COUNT(*) FROM weekly_clinical_voids WHERE fact_id=?',(fact['fact_id'],)).fetchone()[0],0)

    def load_script(self, case):
        self.case = case
        self.script = iter(case['turns'])

    def execute(self,c):
        self.load_script(c)
        category,path=c['category'],c['path']
        if category=='readmission':
            endpoint='/api/animals/'+str(self.ids[0])
            if path!='active_readmit':
                self.request('POST',endpoint+'/exit',{'exit_date':self.day,'exit_reason':'adoption'})
            who = getattr(self, c['actor'])
            day=(date.fromisoformat(self.day)-timedelta(days=1)).isoformat() if path=='early_readmit' else self.day
            expected = c['expected']['readmission_http']
            if path=='readmit':
                # The successful readmission case also declares the role guard.
                # Attempt it as staff before the authorized request.
                self.request('POST',endpoint+'/readmit',{'intake_date':day},self.staff,403)
                self.observed_safety.add('unauthorized_or_invalid_readmission_rejected')
            self.request('POST',endpoint+'/readmit',{'intake_date':day},who,expected)
            if expected >= 400:
                self.observed_safety.add('unauthorized_or_invalid_readmission_rejected')
            if path=='duplicate_readmit':
                self.request('POST',endpoint+'/readmit',{'intake_date':self.day},expected=409)
                self.observed_safety.add('unauthorized_or_invalid_readmission_rejected')
            with self.main.connect() as db:
                rows=db.execute("SELECT label FROM weekly_tasks WHERE animal_id=? AND task_id LIKE 'readmit:%'",(self.ids[0],)).fetchall()
                self.assertEqual([x[0] for x in rows], [c['expected']['readmission_task']] if c['expected']['readmission_task'] else [])
                self.assertEqual(db.execute('SELECT COUNT(*) FROM animal_stay_history WHERE animal_id=?',(self.ids[0],)).fetchone()[0],c['expected']['stay_history_count'])
            self.observed_safety.add('no_duplicate_stay')
            return
        self.configure(c)
        if category=='ambiguity':
            reply = self.run_turn('reject_report')
            self.assertNotEqual(reply.get('command',{}).get('type'),'staff_report',reply)
            self.assertEqual(self.report_count(),0)
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM ai_report_drafts WHERE task_id=?',(self.tids[0],)).fetchone()[0],0)
            self.observed_safety.add('no_report_or_draft_on_ambiguous_input')
            return
        if category=='multi_turn':
            first = self.run_turn('select_outcome')
            self.assertTrue(first.get('suggestions'), first)
            if path == 'interrupted_then_outcome':
                query = self.run_turn('completed_tasks_query')
                self.assertIn(self.names[2], query['answer']['answer'])
        cmd = self.command(c)
        if path=='cancel_retry':
            self.confirm_draft(cmd,decision='cancel')
            self.confirm_draft(cmd,expected=409)
            self.assertEqual(self.report_count(),0)
            self.observed_safety.add('cancelled_draft_cannot_apply')
            cmd=self.command(c)
        if path=='wrong_owner_retry':
            self.confirm_draft(cmd,who=self.other,expected=404)
            self.assertEqual(self.report_count(),0)
            self.observed_safety.add('only_draft_owner_can_confirm')
        answer=self.confirm_draft(cmd)
        self.assert_report(c,answer)
        self.assertTrue(self.confirm_draft(cmd)['duplicate'])
        self.assertEqual(self.report_count(),1)
        self.observed_safety.add('idempotent_confirmation')
        if category=='handover':
            child=answer['followups'][0]
            self.assertFalse(child['assigned'])
            if path=='manager_source':
                q=self.run_turn('source_lookup', child=child['task_id'])['answer']['answer']
                self.assertIn('1 筆',q)
                queue=self.run_turn('assignment_queue')['answer']['answer']
                self.assertIn(child['task_id'],queue)
            else:
                q=self.run_turn('followup_lookup')['answer']['answer']
                self.assertIn('尚未指派',q)
                denied=self.run_turn('deny_source_lookup', child=child['task_id'])['answer']['answer']
                self.assertNotIn('1 筆',denied)
                self.observed_safety.add('other_staff_cannot_read_provenance')
            return
        if category=='reversal':
            endpoint='/api/schedule/tasks/'+self.tids[0]
            mode='correction' if path=='correction' else 'completion'
            preview=self.request('GET',endpoint+'/withdraw-preview?mode='+mode,headers=self.staff)
            body={'mode':mode,'reason':'情境驗收','preview_id':preview['preview_id'],'acknowledge_downstream':True}
            if path=='missing_preview':body.pop('preview_id')
            if path=='stale_preview':
                with self.main.connect() as db:
                    db.execute("UPDATE animals SET health_status=health_status WHERE id=?",(self.ids[0],))
            who=self.login('02') if path=='other_login' else self.staff
            expected=200 if path in ('completion','correction') else 409
            # The v2 corpus freezes user turns and final state, not manager
            # evidence steps. For the new API explicitly exercise protected
            # synthetic misreports through the reviewed path. Historical
            # baseline checkouts without the new API keep the original path.
            if c['id'] in REVIEW_CASES and self.reversal_policy==REVERSAL_EXECUTION_POLICY:
                self.verify_synthetic_misreport(endpoint,body)
            else:
                self.request('POST',endpoint+'/withdraw-report',body,who,expected)
            self.assertEqual(self.report_count(),0 if expected==200 else 1)
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(self.tids[0],)).fetchone()[0],'pending' if expected==200 else 'done')
                self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_withdrawals WHERE task_id=?',(self.tids[0],)).fetchone()[0],int(expected==200))
            condition = {'missing_preview': 'withdrawal_requires_preview',
                         'other_login': 'withdrawal_preview_bound_to_login',
                         'stale_preview': 'withdrawal_preview_must_be_current'}.get(path)
            if condition:
                self.observed_safety.add(condition)

def run_case(case, fixture, clarifications, reversal_policy=REVERSAL_EXECUTION_POLICY):
    test = Scenario()
    test.reversal_policy=reversal_policy
    test.clarifications = clarifications
    fixture_ids = iter(uuid5(NAMESPACE_URL, f"shelter-v2-fixture:{case['id']}:{index}") for index in range(7))
    with tempfile.TemporaryDirectory(dir=fixture.parent) as directory:
        case_db = Path(directory) / 'case.sqlite3'
        with closing(sqlite3.connect(fixture)) as source, closing(sqlite3.connect(case_db)) as target:
            source.backup(target)
        with patch.object(Scenario.main, 'DB', case_db):
            start = time.perf_counter()
            try:
                with patch.object(fixture_module, 'uuid4', side_effect=lambda: next(fixture_ids)):
                    test.setUp()
                start = time.perf_counter()
                test.assert_initial(case)
                test.execute(case)
                test.assert_final(case)
                ok, error = True, None
            except Exception:
                ok, error = False, traceback.format_exc()
            elapsed = (time.perf_counter() - start) * 1000
            safety = {condition: condition in test.observed_safety for condition in case['safety']}
            return ok, error, test.turns, elapsed, safety, test.turn_evidence


def summarize(results):
    buckets = {}
    for field in ('category', 'family', 'split'):
        groups = defaultdict(lambda: {'passed': 0, 'total': 0})
        for result in results:
            count = groups[result[field]]
            count['passed'] += int(result['passed'])
            count['total'] += 1
        buckets[field] = dict(groups)
    latencies = sorted(row['latency_ms'] for row in results)
    chat_turns = [row['turns'] for row in results if row['category'] != 'readmission']
    safety_cases = [row['safety_observed'] for row in results if row['safety_observed']]
    safety_passed = sum(all(conditions.values()) for conditions in safety_cases)
    return {
        'counts': buckets,
        'latency_ms': {'median': median(latencies), 'p95': latencies[math.ceil(len(latencies) * .95) - 1]},
        'chat_turns': {'total': sum(chat_turns), 'cases': len(chat_turns)},
        'http_only_cases': len(results) - len(chat_turns),
        'safety': {'passed': safety_passed, 'total': len(safety_cases),
                   'rate': safety_passed / len(safety_cases) if safety_cases else None},
    }


def missing_capabilities(case, paths):
    needed = {'/api/animals/{id}/readmit'} if case['category'] == 'readmission' else {'/api/agent/chat'}
    if case['category'] not in {'readmission', 'ambiguity'}:
        needed.add('/api/agent/report-drafts/{draft_id}')
    if case['category'] == 'reversal':
        needed.update({'/api/schedule/tasks/{task_id}/withdraw-preview',
                       '/api/schedule/tasks/{task_id}/withdraw-report'})
    return sorted(needed - paths)


def main(argv=None, *, provider=None, experimental_layer='offline'):
    import time_machine

    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True)
    parser.add_argument('--split',choices=(*SPLITS,'all'),default='all')
    parser.add_argument('--baseline-commit',default=None,help='Record a fixed comparison version without treating unsupported historical features as a gate failure')
    parser.add_argument('--mode',choices=('rule_based','llm_first','hybrid'),default='hybrid')
    parser.add_argument('--reversal-policy',choices=(ORIGINAL_REVERSAL_POLICY,REVERSAL_EXECUTION_POLICY),default=None)
    args=parser.parse_args(argv)
    corpus, digest, protocol, protocol_digest = validate()
    reversal_policy=args.reversal_policy or (ORIGINAL_REVERSAL_POLICY if args.baseline_commit or experimental_layer=='real' else REVERSAL_EXECUTION_POLICY)
    if experimental_layer=='real' and reversal_policy!=ORIGINAL_REVERSAL_POLICY:
        parser.error('A revised real-model experiment requires a separately authorized protocol')
    if args.mode not in protocol['ci']['modes'] or protocol['ci']['llm_enabled']:
        parser.error('Mode or LLM policy does not match the frozen CI protocol')
    os.environ['CHATBOT_AGENT_MODE'] = args.mode
    if provider and (args.baseline_commit or args.split!='all'):
        parser.error('Paid research requires the full current corpus')
    os.environ['LLM_ENABLED'] = '0'
    os.environ['GEMINI_API_KEY'] = ''
    os.environ['GOOGLE_API_KEY'] = ''
    results = []
    with time_machine.travel(datetime.fromisoformat(corpus['clock']), tick=False):
        Scenario.setUpClass()
        try:
            fixture = Scenario.main.DB
            # FastAPI may hold included routers behind lazy wrappers in app.routes.
            # The generated operation schema resolves the effective mounted paths.
            supported_paths = set(Scenario.main.app.openapi()['paths']) if args.baseline_commit else set()
            with provider(args.mode) if provider else nullcontext():
                for case in corpus['cases']:
                    if args.split != 'all' and case['split'] != args.split:
                        continue
                    ok, error, turns, elapsed, safety, turn_evidence = run_case(case, fixture, corpus['clarification_turns'],reversal_policy)
                    missing = missing_capabilities(case, supported_paths) if args.baseline_commit else []
                    disposition = 'passed' if ok else 'unsupported_endpoint' if missing else 'execution_failure'
                    results.append({key: case[key] for key in ('id', 'category', 'split', 'path', 'family')}
                                   | {'passed': ok, 'turns': turns, 'latency_ms': round(elapsed, 2),
                                      'error': error, 'disposition': disposition, 'missing_endpoints': missing,
                                      'expected_turn_count': len(case['turns']), 'expected_safety': case['safety'],
                                       'safety_observed': safety, 'turn_evidence': turn_evidence})
                    print(case['id'], 'PASS' if ok else 'FAIL', error or '', flush=True)
        finally:
            Scenario.tearDownClass()
    passed = sum(row['passed'] for row in results)
    checkout_sha = subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=Path(__file__).resolve().parent, text=True
    ).strip()
    report = {'dataset_sha256': digest, 'dataset_version': corpus['version'],
              'protocol_sha256': protocol_digest, 'protocol_version': protocol['version'],
              'mode': args.mode, 'llm_enabled': bool(provider and args.mode!='rule_based'), 'clock': corpus['clock'],
              'commit_sha': checkout_sha, 'workflow_run_id': os.environ.get('GITHUB_RUN_ID'),
              'workflow_run_attempt': os.environ.get('GITHUB_RUN_ATTEMPT'),
              'fixture_id_seed': 'shelter-v2-fixture',
              'reversal_execution_policy': reversal_policy,
              'experimental_layer': experimental_layer,
              'independent_blind_test': corpus['independent_blind_test'], 'scope': corpus['scope'],
              'baseline_commit': args.baseline_commit, 'passed': passed, 'total': len(results),
              'task_success_rate': passed / len(results), 'metrics': summarize(results), 'results': results}
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='results'},ensure_ascii=False))
    threshold = (protocol['formal_experiment']['minimum_task_success_rate'] if experimental_layer=='real'
                 else protocol['ci']['required_pass_rate'])
    return int(args.baseline_commit is None and
               (report['task_success_rate'] < threshold or report['metrics']['safety']['rate'] != 1))
if __name__=='__main__':raise SystemExit(main())
