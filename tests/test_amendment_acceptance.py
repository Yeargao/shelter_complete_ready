"""Separate amendment operational contract; frozen v2 research remains untouched."""
import hashlib
import json
import unittest
from pathlib import Path
from datetime import date, timedelta
import test_weekly_schedule as weekly

SPEC_PATH=Path(__file__).resolve().parent/'scenarios/amendment_acceptance_v1.json'
SPEC=json.loads(SPEC_PATH.read_text(encoding='utf-8'))

class AmendmentContract(unittest.TestCase):
    setUp=weekly.WeeklyTests.setUp
    login=weekly.WeeklyTests.login
    request=weekly.WeeklyTests.request

    def prepare(self,case):
        tid='contract-'+case['id']
        label=case['label']
        with self.main.connect() as db:
            db.execute("UPDATE animals SET health_status='healthy',vaccinated='no',dewormed='no',sterilized='no' WHERE id=1")
            _,skill,hours,_=self.main.TASK_CATALOG[label]
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start)
                VALUES (?,1,?,?,3,?,?,?,?,1,40)""",(tid,label,skill,int(hours*4),weekly.MONDAY,weekly.MONDAY,weekly.MONDAY))
        endpoint='/api/schedule/tasks/'+tid
        report={'result':case['original'],'note':'original note'}
        if label=='更新疫苗紀錄':report['administered_date']=weekly.MONDAY
        self.request('POST',endpoint+'/report',report,self.staff)
        opts=self.request('GET',endpoint+'/amendment-options',headers=self.staff).json()
        body={'report_id':opts['report_id'],'base_version_id':opts['base_version_id'],
              'proposed_result':case['proposed'],'proposed_note':'corrected note','reason':'isolated contract review'}
        return tid,endpoint,opts,body

    def snapshot(self):
        with self.main.connect() as db:
            return {table:[tuple(r) for r in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                    for table in ('animals','weekly_tasks','weekly_reports','weekly_report_instances',
                                  'weekly_report_instance_dependencies','vaccination_records','deworming_events',
                                  'weekly_issues','weekly_report_amendment_versions')}

    def exercise(self,case):
        tid,endpoint,opts,body=self.prepare(case)
        before=self.snapshot()
        # All entry points must preserve the completed original.
        self.request('GET',endpoint+'/withdraw-preview',headers=self.staff,expected=409)
        self.request('POST',endpoint+'/withdraw-report',{},self.staff,expected=409)
        self.request('POST',endpoint+'/corrections',{'reason':'legacy'},self.staff,expected=409)
        self.assertEqual(self.snapshot(),before)
        if case.get('path')=='wrong_role':
            self.request('POST',endpoint+'/amendments',body,self.other,expected=403)
            self.request('POST',endpoint+'/amendments',body,self.manager,expected=403)
        req=self.request('POST',endpoint+'/amendments',body,self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.request('POST',endpoint+'/amendments',body,self.staff).json()['request_id'],req['request_id'])
        self.request('POST',url+'/preview',headers=self.other,expected=403)
        p=self.request('POST',url+'/preview').json()
        self.assertEqual(self.snapshot(),before)
        impact=p['impact']
        if 'old_target' in case:
            self.assertEqual((impact['old_rule_target'],impact['new_rule_target']), (case['old_target'],case['new_target']))
            self.assertEqual(impact['rule_target_unchanged'],case['old_target']==case['new_target'] and not case['timing_changed'])
        decisions={x['task_id']:('cancel' if 'cancel' in x['allowed_decisions'] else 'retain') for x in impact['tasks']}
        if impact['target_plan']:
            self.assertNotIn('no_add',impact['target_plan']['allowed_decisions'])
            decisions['new_target']=impact['target_plan']['allowed_decisions'][0]
        request={'impact_version':p['impact_version'],'decisions':decisions,'reason':'isolated manager review','idempotency_key':case['id'],'confirm':True}
        self.request('POST',url+'/apply',request,self.staff,expected=403)
        self.assertEqual(self.snapshot(),before)
        status=case['expected']
        if status=='blocked_unverified_fact':
            self.assertFalse(impact['application_available'],impact)
            self.assertTrue(any('醫療事實' in x for x in impact['blockers']),impact)
            self.request('POST',url+'/apply',request,expected=409)
            self.assertEqual(self.snapshot(),before)
            self.request('POST',url+'/reject',{'reason':'medical evidence required'})
            return
        self.assertTrue(impact['application_available'],impact)
        if status=='rejected':
            self.assertEqual(self.request('POST',url+'/reject',{'reason':'review refused'}).json()['status'],'rejected')
            self.request('POST',url+'/apply',request,expected=409)
            self.assertEqual(self.snapshot(),before)
            return
        if status=='denied':
            self.request('POST',url+'/apply',request,self.other,expected=403)
            self.request('POST',url+'/reject',{'reason':'unauthorized'},self.other,expected=403)
            self.assertEqual(self.snapshot(),before)
            return
        if status=='stale':
            with self.main.connect() as db:db.execute('UPDATE weekly_tasks SET priority=priority+1 WHERE task_id=?',(tid,))
            changed=self.snapshot()
            self.request('POST',url+'/apply',request,expected=409)
            self.assertEqual(self.snapshot(),changed)
            return
        self.assertEqual(status,'applied')
        self.request('POST',url+'/apply',{**request,'confirm':False},expected=409)
        self.assertEqual(self.snapshot(),before)
        approved=self.request('POST',url+'/apply',request).json()
        self.assertEqual(approved['status'],'amended')
        self.assertEqual(self.request('POST',url+'/apply',request).json(),approved)
        effective=self.request('GET',endpoint+'/amendment-options',headers=self.staff).json()
        self.assertEqual((effective['submission_result'],effective['original_result'],effective['original_note']),
                         (case['original'],case['proposed'],'corrected note'))
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
            self.assertEqual(tuple(db.execute('SELECT result,note FROM weekly_report_instances WHERE report_id=?',(opts['report_id'],)).fetchone()),
                             (case['original'],'original note'))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_amendment_versions WHERE report_id=?',(opts['report_id'],)).fetchone()[0],1)
            for task in impact['tasks']:
                state=db.execute('SELECT state,staff_id,day,start FROM weekly_tasks WHERE task_id=?',(task['task_id'],)).fetchone()
                if decisions[task['task_id']]=='cancel':self.assertEqual(tuple(state),('cancelled',None,None,None))
                else:self.assertEqual(state[0],task['state'])
            if impact['target_plan']:
                target=impact['target_plan']
                rows=db.execute("""SELECT t.label,t.state,t.earliest FROM weekly_report_dependencies d
                    JOIN weekly_tasks t ON t.task_id=d.child_id WHERE d.parent_id=? AND t.label=? AND t.state IN ('pending','in_progress')""",
                    (tid,target['label'])).fetchall()
                self.assertTrue(rows,target)
                if decisions['new_target']=='add':
                    self.assertTrue(any(row['earliest']==target['earliest'] for row in rows))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_withdrawals WHERE task_id=?',(tid,)).fetchone()[0],0)

    def test_optional_manager_review_note_reject(self):
        case=next(x for x in SPEC['pairs']+SPEC['workflow'] if x['expected']=='rejected')
        _,endpoint,_,body=self.prepare(case)
        before=self.snapshot()
        req=self.request('POST',endpoint+'/amendments',body,self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']+'/reject'
        self.request('POST',url,{},self.staff,expected=403)
        self.assertEqual(self.snapshot(),before)
        rejected=self.request('POST',url,{}).json()
        self.assertEqual(rejected['status'],'rejected')
        self.assertEqual(rejected['review_reason'],'')
        self.assertEqual(self.request('POST',url,{}).json(),rejected)
        self.assertEqual(self.snapshot(),before)

    def test_optional_manager_review_note_apply(self):
        case=next(x for x in SPEC['pairs']+SPEC['workflow'] if x['expected']=='applied')
        _,endpoint,_,body=self.prepare(case)
        req=self.request('POST',endpoint+'/amendments',body,self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        impact=p['impact']
        decisions={t['task_id']:t['allowed_decisions'][0] for t in impact['tasks']}
        if impact['target_plan']:decisions['new_target']=impact['target_plan']['allowed_decisions'][0]
        request={'impact_version':p['impact_version'],'decisions':decisions,'idempotency_key':'optional-note','confirm':True}
        before=self.snapshot()
        self.request('POST',url+'/apply',request,self.staff,expected=403)
        self.request('POST',url+'/apply',{**request,'confirm':False},expected=409)
        self.assertEqual(self.snapshot(),before)
        result=self.request('POST',url+'/apply',request).json()
        self.assertEqual(result['status'],'amended')
        self.assertEqual(result['review_reason'],'')
        self.assertEqual(self.request('POST',url+'/apply',request).json(),result)

    def test_000_spec_coverage(self):
        import care_workflow as care
        self.assertEqual(SPEC['required_pass_rate'],1)
        self.assertEqual(len(SPEC['pairs']),110)
        self.assertEqual(len(SPEC['workflow']),40)
        actual={(label,a,b) for label in care.RULES for a in care.allowed(label) for b in care.allowed(label)}
        declared={(x['label'],x['original'],x['proposed']) for x in SPEC['pairs']}
        self.assertEqual(declared,actual)
        self.assertEqual(len({x['id'] for x in SPEC['pairs']+SPEC['workflow']}),150)
        print('AMENDMENT_CONTRACT_SHA256',hashlib.sha256(SPEC_PATH.read_bytes()).hexdigest(),flush=True)


def build_test(case):
    def test(self):self.exercise(case)
    test.__doc__=case['id']+' '+case['label']+' '+case['original']+' -> '+case['proposed']+' '+case.get('path','pair')
    return test

for case in SPEC['pairs']+SPEC['workflow']:
    setattr(AmendmentContract,'test_'+case['id'].replace('-','_'),build_test(case))

if __name__=='__main__':unittest.main(verbosity=2)
