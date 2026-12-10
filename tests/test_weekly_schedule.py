"""HTTP regression tests with real CP-SAT and a separate temporary SQLite per test."""
from contextlib import closing
import base64
import json
from datetime import datetime
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from PIL import Image

BACKEND = Path(__file__).resolve().parents[1] / 'backend'
MONDAY = '2026-11-23'
TUESDAY = '2026-11-24'
WEEK = '/api/schedule/week?week=' + MONDAY
PREVIEW = '/api/schedule/preview?week=' + MONDAY


class Monday(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 11, 23, 8, tzinfo=tz)


class WeeklyTests(unittest.TestCase):
    def setUp(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        database = directory / 'weekly.sqlite3'
        # main imports the showcase seed when the path does not exist. This
        # suite creates its own animal/staff identities, so copying the seed
        # leaves unrelated legacy links and task incarnations behind.
        database.touch(exist_ok=False)
        self.enterContext(patch.dict('os.environ', {
            'SHELTER_DB_PATH': str(database), 'SHELTER_UPLOAD_DIR': str(directory/'uploads'),
            'GEMINI_API_KEY': '', 'LLM_ENABLED': '1', 'SHELTER_PHOTO_BUCKET': '',
            'SHELTER_REQUIRE_OBJECT_STORAGE': '0', 'VERCEL': '',
            'SHELTER_ENABLE_LOCAL_SCHEDULING': '1',  # Preserve explicit local-solver research regression coverage.
        }))
        self.enterContext(patch.object(sys, 'path', [str(BACKEND), *sys.path]))
        import main
        import weekly_schedule
        self.enterContext(patch.object(main, 'DB', database))
        self.enterContext(patch.object(weekly_schedule, 'datetime', Monday))
        main.init()
        main.ensure_weekly_schema()
        with main.connect() as db:
            for table in ('assignment_snapshot','animals','staff','task_overrides','generated_tasks',
                          'vaccination_records','deworming_events','task_metadata'):
                db.execute(f'DELETE FROM {table}')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM task_vaccination_link').fetchone()[0],0)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_tasks').fetchone()[0],0)
            db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,
                intake_date,routine_care_hours_per_day) VALUES
                (1,'Test','dog','healthy','yes','no','yes','2026-11-01',0.25)""")
            db.executemany("""INSERT INTO staff(id,profile_id,name,skills,available_hours,weekly_hours,
                shift_start,shift_end,break_start,break_end) VALUES (?,1,?,?,?,?,'09:00','11:00','09:30','10:00')""",
                [(1,'observer','["health:observation","admin:records"]',1.25,3),
                 (2,'vet','["health:veterinary"]',1,2)])
        self.main = main
        self.client = self.enterContext(TestClient(main.app))
        self.manager, self.staff, self.other = (self.login(x) for x in ('01','02','03'))

    def test_resource_initial_dispatch_actual_http(self):
        with patch.dict('os.environ',{'SHELTER_INITIAL_DISPATCH_DURABLE':'1'}):
            self.add('健康狀態待確認',priority=0)
            preview='/api/schedule/initial-preview'
            other=self.login('01')
            self.request('POST',preview,headers=self.staff,expected=403)
            self.request('POST',preview,headers={},expected=401)
            first=self.request('POST',preview).json()
            self.assertEqual(first['initial_status'],'ready',first)
            plan=first['plan']['plan_id']
            self.assertEqual(self.request('POST',preview,headers=other).json(),first)
            self.request('POST','/api/schedule/apply/'+plan,expected=409)
            self.request('POST','/api/schedule/initial-apply/'+plan,headers=self.staff,expected=403)
            self.assertTrue(self.request('POST','/api/schedule/initial-apply/'+plan).json()['changed'])
            self.assertFalse(self.request('POST','/api/schedule/initial-apply/'+plan,headers=other).json()['changed'])
            self.assertEqual(self.request('POST',preview).json()['initial_status'],'completed')

    def test_resource_queue_preview_and_apply_only_once(self):
        from low_memory_runtime import TemporaryPressure
        from resource_solver_core import solve
        from resource_solver_transport import execute
        from resource_worker_queue import DurableWorkerQueue

        self.add('健康狀態待確認', priority=0)
        queue = DurableWorkerQueue(self.main.DB.with_suffix('.resource-jobs.sqlite3'))
        executions = []
        def worker(kind, request, crops):
            executions.append(kind)
            return [execute(request, solve)]
        def submit(kind, request):
            return queue.run(kind, request, (), worker, TemporaryPressure)
        flags = {'SHELTER_LOW_MEMORY_MODE':'1', 'SHELTER_SOLVER_WORKER_ENABLED':'1',
                 'SHELTER_SOLVER_RESERVE_MIB':'128'}
        with patch.dict('os.environ',flags), patch('low_memory_runtime.run_worker',side_effect=submit):
            first=self.request('POST',PREVIEW).json()
            second=self.request('POST',PREVIEW).json()
            plan=first['plan_id']
            self.assertTrue(plan)
            self.assertEqual(second['plan_id'],plan)
            self.assertEqual(executions,['schedule'])
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT count(*) FROM weekly_plans').fetchone()[0],1)
            self.request('POST','/api/schedule/apply/'+plan)
            with self.main.connect() as db:
                committed=db.execute('SELECT count(*) FROM weekly_applied').fetchone()[0]
            self.assertEqual(committed,1)
            self.request('POST','/api/schedule/apply/'+plan,expected=409)
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT count(*) FROM weekly_applied').fetchone()[0],committed)

    def test_resource_animal_page_real_http(self):
        image=BytesIO()
        Image.new('RGB',(400,300),'red').save(image,format='PNG')
        original='data:image/png;base64,'+base64.b64encode(image.getvalue()).decode()
        with self.main.connect() as db:
            db.executemany("""INSERT INTO animals(name,species,health_status,vaccinated,dewormed,
                sterilized,intake_date,photo_url) VALUES (?, 'dog','healthy','yes','yes',?,'2026-11-01',?)""",
                [(f'resource-page-fixture-{i}', 'no' if i%2==0 else 'yes', original) for i in range(25)])
        url='/api/animals/page?q=resource-page-fixture'
        first=self.request('GET',url).json()
        second=self.request('GET',url+'&skip=12').json()
        third=self.request('GET',url+'&skip=24').json()
        self.assertEqual((first['total'],len(first['items']),len(second['items']),len(third['items'])),(25,12,12,1))
        actual=[a['id'] for page in (first,second,third) for a in page['items']]
        old=self.request('GET','/api/animals?q=resource-page-fixture').json()
        self.assertEqual(actual,[a['id'] for a in old])
        self.assertTrue(all(a['photo_url'].startswith('data:image/jpeg;base64,') and a['photo_url']!=original for a in first['items']))
        self.assertTrue(all(a['photo_url']==original for a in old))
        filtered=self.request('GET',url+'&task=評估絕育安排').json()
        self.assertEqual(filtered['total'],13)
        self.request('GET',url+'&task=評估絕育安排',headers=self.staff,expected=403)
        self.request('GET',url,headers=self.staff)
        self.request('GET',url+'&page_size=25',expected=422)
        self.request('GET',url,headers={},expected=401)

    def test_v7_animal_description_crud_search_and_role(self):
        body=dict(name='V7 description test',species='cat',breed=None,age_months=12,sex='unknown',
                  health_status='unknown',vaccinated='unknown',sterilized='unknown',dewormed='unknown',
                  intake_date=MONDAY,photo_url=None,description='左耳缺口，黑白短毛')
        self.request('POST','/api/animals',body,self.staff,expected=403)
        created=self.request('POST','/api/animals',body).json()
        aid=created['id'];url=f'/api/animals/{aid}'
        self.assertEqual(created['description'],body['description'])
        self.assertEqual([r['id'] for r in self.request('GET','/api/animals?q=左耳缺口').json()],[aid])
        self.request('PATCH',url,{**body,'description':'長毛'},self.staff,expected=403)
        self.request('PATCH',url,{**body,'description':'a'*1001},expected=422)
        updated=self.request('PATCH',url,{**body,'description':'右耳白斑'}).json()
        self.assertEqual(updated['description'],'右耳白斑')
        legacy={k:v for k,v in body.items() if k!='description'}
        self.assertEqual(self.request('PATCH',url,legacy).json()['description'],'右耳白斑')
        self.assertEqual(self.request('GET',url).json()['description'],'右耳白斑')
        self.assertEqual(self.request('GET','/api/animals?q=左耳缺口').json(),[])
        self.assertEqual(self.request('PATCH',url,{**body,'description':''}).json()['description'],'')
        self.assertEqual(self.request('GET','/api/animals?q=右耳白斑').json(),[])
        self.request('PATCH',url,{**body,'description':'離所查詢測試'})
        self.request('POST',url+'/exit',{'exit_date':MONDAY,'exit_reason':'adoption'})
        self.assertEqual([r['id'] for r in self.request('GET','/api/animals/exited?q=離所查詢測試').json()],[aid])

    def login(self, password):
        token = self.client.post('/api/auth/login',json={'password':password}).json()['token']
        return {'Authorization':'Bearer '+token}

    def request(self, method, url, payload=None, headers=None, expected=200):
        response = self.client.request(method,url,json=payload,headers=self.manager if headers is None else headers)
        self.assertEqual(response.status_code,expected,response.text if 'image/' not in response.headers.get('content-type','') else '')
        return response

    def amendment(self, task, headers, result, note=None, cancel=True):
        path='/api/schedule/tasks/'+task
        opts=self.request('GET',path+'/amendment-options',headers=headers).json()
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],
            'base_version_id':opts['base_version_id'],'proposed_result':result,
            'proposed_note':note,'reason':'更正測試'},headers).json()
        url='/api/schedule/amendments/'+req['request_id']
        preview=self.request('POST',url+'/preview').json()
        self.assertTrue(preview['impact']['application_available'],preview)
        decisions={x['task_id']:('cancel' if cancel and 'cancel' in x['allowed_decisions'] else 'retain')
                   for x in preview['impact']['tasks']}
        if preview['impact']['target_plan']:
            decisions['new_target']=preview['impact']['target_plan']['allowed_decisions'][0]
        result=self.request('POST',url+'/apply',{'impact_version':preview['impact_version'],
            'decisions':decisions,'reason':'管理員核對','idempotency_key':req['request_id'],'confirm':True}).json()
        self.assertEqual(result['status'],'amended')
        return preview
    def week(self, headers=None):
        return self.request('GET',WEEK,headers=headers).json()

    def place(self, tid, staff, day=MONDAY, start='09:00', locked=True, expected=200):
        return self.request('PATCH',f'/api/schedule/tasks/{tid}/placement',
                            {'staff_id':staff,'day':day,'start_time':start,'locked':locked},expected=expected)

    def add(self,label,priority=0,animal=1):
        data={'label':label,'animal_id':animal,'earliest':MONDAY,'due':MONDAY,'priority':priority}
        return self.request('POST','/api/schedule/tasks',data).json()['task_id']

    def shift(self, staff=1, day=MONDAY, attending=False, hours=1.25):
        self.request('PUT',f'/api/schedule/shifts/{staff}/{day}',{
            'attending':attending,'shift_start':'09:00','shift_end':'11:00','break_start':'09:30',
            'break_end':'10:00','available_hours':hours,'scheduled_hours':0,
        })

    def test_amendment_intake_matrix_all_allowed_result_pairs(self):
        # Isolated fixture: validate the intake contract, not clinical execution.
        import care_workflow as care
        import report_history
        import report_amendment
        cases=0
        expected_cases=sum(len(care.allowed(label))**2 for label in care.RULES)
        with self.main.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            for index,(label,rules) in enumerate(care.RULES.items()):
                allowed=care.allowed(label)
                for original in allowed:
                    tid=f'amendment-matrix-{index}-{original}'
                    db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,state,staff_id)
                        VALUES (?,1,?,'admin:records',3,1,?,'done',1)""",(tid,label,MONDAY))
                    db.execute('INSERT INTO weekly_reports VALUES (?,?,?,?,?)',(tid,1,original,'original note',MONDAY+'T09:00:00+08:00'))
                    rid=report_history.record_submission(db,tid,1,'2026-11-01',2)
                    choices=report_amendment.options(db,tid,1)['choices']
                    self.assertEqual({c['code'] for c in choices},set(allowed))
                    self.assertEqual({c['code'] for c in choices if not c['compatibility_only']},
                                     {rule[0] for rule in rules})
                    for code in allowed:
                        with self.subTest(label=label,original=original,proposed=code):
                            request=report_amendment.submit(db,tid,2,1,rid,code,'correct report',
                                proposed_note='correct note' if code==original else None)
                            self.assertEqual(request['original_result'],original)
                            self.assertEqual(request['proposed_result'],code)
                            report_amendment.reject(db,request['request_id'],1,True,'matrix review')
                            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()[0],original)
                            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
                            cases+=1
            self.assertEqual(cases,expected_cases)

    def test_amendment_intake_review_is_non_mutating(self):
        tid=next(t['task_id'] for t in self.week()['tasks'] if t['label']=='確認疫苗紀錄')
        self.place(tid,1)
        base='/api/schedule/tasks/'+tid
        self.request('POST',base+'/report',{'result':'yes'},self.staff)
        def clinical_schedule_snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_reports','weekly_report_instances',
                                      'weekly_report_instance_dependencies','vaccination_records','deworming_events')}
        before=clinical_schedule_snapshot()
        options=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        self.assertEqual(options['original_result'],'yes')
        self.assertEqual({x['code'] for x in options['choices']},{'yes','no'})
        self.request('GET',base+'/amendment-options',headers=self.other,expected=403)
        body={'report_id':options['report_id'],'proposed_result':'no','reason':'誤按已施打'}
        self.request('POST',base+'/amendments',body,self.other,expected=403)
        self.request('POST',base+'/amendments',body,self.manager,expected=403)
        self.request('POST',base+'/amendments',{**body,'proposed_result':'invalid'},self.staff,expected=409)
        created=self.request('POST',base+'/amendments',body,self.staff).json()
        self.assertEqual(created['status'],'pending')
        self.request('POST',base+'/corrections',{'mode':'correction','reason':'舊入口'},self.staff,expected=409)
        self.request('POST',base+'/withdraw-report',{'mode':'completion'},self.staff,expected=409)
        self.assertEqual(self.request('POST',base+'/amendments',body,self.staff).json()['request_id'],created['request_id'])
        self.request('POST',base+'/amendments',{**body,'reason':'另一個原因'},self.staff,expected=409)
        url='/api/schedule/amendments/'+created['request_id']
        self.assertEqual(len(self.request('GET','/api/schedule/amendments',headers=self.staff).json()),1)
        self.assertEqual(self.request('GET','/api/schedule/amendments',headers=self.other).json(),[])
        self.request('POST',url+'/preview',headers=self.staff,expected=403)
        preview=self.request('POST',url+'/preview').json()
        self.assertEqual(preview['request']['status'],'awaiting_impact')
        self.assertEqual(preview['impact']['old_rule_target'],'更新疫苗紀錄')
        self.assertEqual(preview['impact']['new_rule_target'],'疫苗施打')
        self.assertIn('allowed_decisions',preview['impact']['tasks'][0])
        self.assertEqual(clinical_schedule_snapshot(),before)
        self.request('POST',url+'/reject',{'reason':'證據不足'},self.staff,expected=403)
        rejected=self.request('POST',url+'/reject',{'reason':'證據不足'}).json()
        self.assertEqual(rejected['status'],'rejected')
        self.assertEqual(clinical_schedule_snapshot(),before)

    def test_amendment_note_only_apply_version_history(self):
        tid=next(t['task_id'] for t in self.week()['tasks'] if t['label']=='確認疫苗紀錄')
        self.place(tid,1)
        base='/api/schedule/tasks/'+tid
        self.request('POST',base+'/report',{'result':'yes','note':'original'},self.staff)
        options=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        req=self.request('POST',base+'/amendments',{'report_id':options['report_id'],
            'proposed_result':'yes','proposed_note':'corrected','reason':'備註誤植'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        preview=self.request('POST',url+'/preview').json()
        self.assertTrue(preview['impact']['application_available'],preview)
        body={'impact_version':preview['impact_version'],
              'decisions':{t['task_id']:'retain' for t in preview['impact']['tasks']},
              'reason':'核對備註','idempotency_key':'note-only-test','confirm':True}
        self.request('POST',url+'/apply',body,self.staff,expected=403)
        self.request('POST',url+'/apply',{**body,'confirm':False},expected=409)
        self.request('POST',url+'/apply',{**body,'decisions':{'invalid':'cancel'}},expected=409)
        with self.main.connect() as db:
            db.execute('UPDATE weekly_tasks SET priority=priority+1 WHERE task_id=?',(tid,))
        self.request('POST',url+'/apply',body,expected=409)
        preview=self.request('POST',url+'/preview').json()
        body.update(impact_version=preview['impact_version'],
                    decisions={t['task_id']:'retain' for t in preview['impact']['tasks']})
        result=self.request('POST',url+'/apply',body).json()
        self.assertEqual(result['status'],'amended')
        self.assertEqual(self.request('POST',url+'/apply',body).json(),result)
        current=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        self.assertEqual(current['submission_note'],'original')
        self.assertEqual(current['original_note'],'corrected')
        self.assertIsNotNone(current['base_version_id'])
        second={'report_id':current['report_id'],'proposed_result':'yes',
                'proposed_note':'second correction','reason':'再次更正'}
        # A form opened before the first approval must not silently rebase.
        self.request('POST',base+'/amendments',second,self.staff,expected=409)
        self.request('POST',base+'/amendments',{**second,'base_version_id':'stale'},self.staff,expected=409)
        second_req=self.request('POST',base+'/amendments',
            {**second,'base_version_id':current['base_version_id']},self.staff).json()
        self.assertEqual(second_req['base_version_id'],current['base_version_id'])
        self.assertEqual(second_req['original_note'],'corrected')
        self.request('POST','/api/schedule/amendments/'+second_req['request_id']+'/reject',
            {'reason':'保留已核對備註'})
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute('SELECT result,note FROM weekly_report_instances WHERE report_id=?',
                (options['report_id'],)).fetchone()),('yes','original'))
            self.assertEqual(tuple(db.execute('SELECT result,note FROM weekly_reports WHERE task_id=?',
                (tid,)).fetchone()),('yes','corrected'))
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_amendment_versions').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_amendment_write_guard').fetchone()[0],0)


    def test_amendment_health_result_cancel_and_add_without_reopening(self):
        tid=self.add('健康狀態待確認')
        self.place(tid,1)
        base='/api/schedule/tasks/'+tid
        self.request('POST',base+'/report',{'result':'sick','note':'original'},self.staff)
        options=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        req=self.request('POST',base+'/amendments',{'report_id':options['report_id'],'proposed_result':'healthy','reason':'誤按'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        preview=self.request('POST',url+'/preview').json()
        self.assertTrue(preview['impact']['application_available'],preview)
        children=[t for t in preview['impact']['tasks'] if 'cancel' in t['allowed_decisions']]
        self.assertTrue(children,preview)
        decisions={t['task_id']:('cancel' if 'cancel' in t['allowed_decisions'] else 'retain') for t in preview['impact']['tasks']}
        body={'impact_version':preview['impact_version'],'decisions':decisions,'reason':'核對健康','idempotency_key':'health-amendment','confirm':True}
        self.request('POST',url+'/apply',body)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=?',(options['animal_id'],)).fetchone()[0],'healthy')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()[0],'healthy')
            self.assertEqual(db.execute('SELECT result FROM weekly_report_instances WHERE report_id=?',(options['report_id'],)).fetchone()[0],'sick')
            for c in children:
                self.assertEqual(tuple(db.execute('SELECT state,staff_id,day,start FROM weekly_tasks WHERE task_id=?',(c['task_id'],)).fetchone()),('cancelled',None,None,None))
        opts=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        request=self.request('POST',base+'/amendments',{'report_id':opts['report_id'],'base_version_id':opts['base_version_id'],'proposed_result':'injured','reason':'後續核對原回報'},self.staff).json()
        url='/api/schedule/amendments/'+request['request_id']
        preview=self.request('POST',url+'/preview').json()
        self.assertTrue(preview['impact']['application_available'],preview)
        plan=preview['impact']['target_plan']
        self.assertEqual(plan['label'],'優先確認健康狀況')
        decisions={t['task_id']:'retain' for t in preview['impact']['tasks']}
        decisions['new_target']=plan['allowed_decisions'][0]
        self.request('POST',url+'/apply',{'impact_version':preview['impact_version'],'decisions':decisions,'reason':'核對受傷','idempotency_key':'health-amendment-2','confirm':True})
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
            self.assertTrue(db.execute("""SELECT 1 FROM weekly_report_dependencies d JOIN weekly_tasks t ON t.task_id=d.child_id
                WHERE d.parent_id=? AND t.state='pending' AND t.label='優先確認健康狀況'""",(tid,)).fetchone())
            for c in children:
                self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(c['task_id'],)).fetchone()[0],'cancelled')

    def test_amendment_no_add_requires_later_verified_completed_care(self):
        original=self.add('健康狀態待確認')
        self.place(original,1)
        path='/api/schedule/tasks/'+original
        self.request('POST',path+'/report',{'result':'healthy'},self.staff)
        # A separate, real report on the exact target is recorded afterwards.
        later=self.add('優先確認健康狀況')
        self.place(later,2,start='10:00')
        self.request('POST','/api/schedule/tasks/'+later+'/report',{'result':'recovered'},self.other)
        opts=self.request('GET',path+'/amendment-options',headers=self.staff).json()
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],'proposed_result':'sick','reason':'更正觀察'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        # The fixed clock makes both reports simultaneous; equal timestamps
        # do not prove ordering. Therefore skipping the target is forbidden.
        self.assertNotIn('no_add',p['impact']['target_plan']['allowed_decisions'])
        self.request('POST',url+'/apply',{'impact_version':p['impact_version'],'decisions':{'new_target':'no_add'},'reason':'skip','idempotency_key':'skip-without-proof','confirm':True},expected=409)
        self.request('POST',url+'/reject',{'reason':'另行核對'})

    def test_amendment_no_add_with_later_verified_care(self):
        import weekly_schedule
        class Later(Monday):
            @classmethod
            def now(cls,tz=None): return cls(2026,11,23,10,tzinfo=tz)
        original=self.add('健康狀態待確認')
        self.place(original,1)
        path='/api/schedule/tasks/'+original
        self.request('POST',path+'/report',{'result':'healthy'},self.staff)
        later=self.add('優先確認健康狀況')
        self.place(later,2,start='10:00')
        with patch.object(weekly_schedule,'datetime',Later):
            self.request('POST','/api/schedule/tasks/'+later+'/report',{'result':'recovered'},self.other)
        opts=self.request('GET',path+'/amendment-options',headers=self.staff).json()
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],'proposed_result':'sick','reason':'更正較早觀察'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        self.assertTrue(p['impact']['application_available'],p)
        target=p['impact']['target_plan']
        self.assertEqual(target['satisfied_by']['task_id'],later)
        self.assertIn('no_add',target['allowed_decisions'])
        self.request('POST',url+'/apply',{'impact_version':p['impact_version'],'decisions':{'new_target':'no_add'},'reason':'後續照護已康復','idempotency_key':'skip-with-proof','confirm':True})
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'healthy')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(later,)).fetchone()[0],'done')
            self.assertFalse(db.execute("SELECT 1 FROM weekly_tasks WHERE animal_id=1 AND label='優先確認健康狀況' AND state IN ('pending','in_progress')").fetchone())

    def test_amendment_cascade_retained_intermediate_protects_descendant(self):
        import cascade_compensation
        task=self.add('健康狀態待確認')
        self.place(task,1)
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/report',{'result':'sick'},self.staff)
        root='followup:'+task
        with self.main.connect() as db:
            for tid in ('cascade-middle','cascade-leaf'):
                db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                    VALUES (?,1,'健康問題追蹤','health:veterinary',3,1,?,?)""",(tid,MONDAY,MONDAY))
            cascade_compensation.register(db,'cascade-middle',[[root]],'test-forward-rule')
            cascade_compensation.register(db,'cascade-leaf',[['cascade-middle']],'test-forward-rule')
        opts=self.request('GET',path+'/amendment-options',headers=self.staff).json()
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],'proposed_result':'healthy','reason':'更正根來源'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        self.assertTrue(p['impact']['application_available'],p)
        for tid in (root,'cascade-middle','cascade-leaf'):
            self.assertIn('cancel',next(t for t in p['impact']['tasks'] if t['task_id']==tid)['allowed_decisions'])
        body={'impact_version':p['impact_version'],'decisions':{root:'cancel','cascade-middle':'retain','cascade-leaf':'cancel'},
              'reason':'核對依賴','idempotency_key':'cascade-review','confirm':True}
        self.request('POST',url+'/apply',body,expected=409)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'sick')
        body['decisions']['cascade-leaf']='retain'
        self.request('POST',url+'/apply',body)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(root,)).fetchone()[0],'cancelled')
            for tid in ('cascade-middle','cascade-leaf'):
                self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'pending')

    def assert_amendment_date_reschedules_bound_annual_vaccine(self,with_note=True):
        # Isolate a dose-owning record update from the generated record-check
        # pool. That unrelated pending check is a deliberate clinical blocker.
        task='isolated-annual-dose'
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start)
                VALUES (?,1,'更新疫苗紀錄','admin:records',3,1,?,?,?,1,40)""",(task,MONDAY,MONDAY,MONDAY))
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/report',{'result':'done','administered_date':'2026-11-20'},self.staff)
        fact=next(f for f in self.request('GET','/api/schedule/care-facts').json() if f['task_id']==task)
        fact_url='/api/schedule/care-facts/'+fact['fact_id']
        proof=self.request('GET',fact_url+'/preview').json()
        self.request('POST',fact_url+'/review',{'decision':'verified_performed','reason':'核對實際日期','evidence_reference':'fixture',
            'fingerprint':proof['fingerprint'],'idempotency_key':'annual-fact'})
        opts=self.request('GET',path+'/amendment-options',headers=self.staff).json()
        self.assertEqual(opts['effective_date'],'2026-11-20')
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],'proposed_result':'done','proposed_date':'2026-11-19',
            'reason':'施打日期誤植','evidence_reference':'原始紀錄'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        self.assertTrue(p['impact']['application_available'],p)
        change=p['impact']['clinical_plan']['schedule_changes'][0]
        self.assertEqual(change['after']['due'],'2027-11-19')
        body={'impact_version':p['impact_version'],'decisions':{t['task_id']:'retain' for t in p['impact']['tasks']},
            'reason':'核對日期','idempotency_key':'annual-date','confirm':True}
        if not with_note:body.pop('reason')
        approved=self.request('POST',url+'/apply',body).json()
        self.assertEqual(approved['review_reason'],'核對日期' if with_note else '')
        with self.main.connect() as db:
            if not with_note:self.assertEqual(db.execute('SELECT reason FROM weekly_clinical_record_amendments').fetchone()[0],'依申請原因核准：施打日期誤植')
            self.assertEqual(tuple(db.execute('SELECT administered_date,next_due_date FROM vaccination_records WHERE animal_id=1').fetchone()),('2026-11-19','2027-11-19'))
            self.assertEqual(tuple(db.execute('SELECT state,due FROM weekly_tasks WHERE task_id=?',(change['before']['task_id'],)).fetchone()),('pending','2027-11-19'))
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
        self.assertEqual(self.request('GET',path+'/amendment-options',headers=self.staff).json()['effective_date'],'2026-11-19')

    def test_amendment_date_reschedules_bound_annual_vaccine(self):
        self.assert_amendment_date_reschedules_bound_annual_vaccine()

    def test_v7_clinical_date_without_manager_note(self):
        self.assert_amendment_date_reschedules_bound_annual_vaccine(False)

    def test_amendment_photo_and_expired_approval_are_scoped(self):
        task=self.add('健康狀態待確認')
        self.place(task,1)
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/report',{'result':'healthy'},self.staff)
        opts=self.request('GET',path+'/amendment-options',headers=self.staff).json()
        buf=BytesIO()
        Image.new('RGB',(16,16),'white').save(buf,format='JPEG')
        photo=base64.b64encode(buf.getvalue()).decode()
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],'proposed_result':'healthy',
            'proposed_note':'photo evidence','reason':'佐證','photos':[photo]},self.staff).json()
        self.assertEqual(len(req['photo_ids']),1)
        url='/api/schedule/amendments/'+req['request_id']
        photo_url=url+'/photos/'+req['photo_ids'][0]
        self.request('GET',photo_url,headers=self.other,expected=403)
        for headers in (self.staff,self.manager):
            response=self.request('GET',photo_url,headers=headers)
            self.assertEqual(response.headers['content-type'],'image/jpeg')
            self.assertIn('no-store',response.headers['cache-control'])
        p=self.request('POST',url+'/preview').json()
        body={'impact_version':p['impact_version'],'decisions':{},'reason':'核對',
              'idempotency_key':'photo-expiry','confirm':True}
        with self.main.connect() as db:
            db.execute("UPDATE weekly_report_amendments SET reviewed_at='2000-01-01T00:00:00+00:00' WHERE request_id=?",(req['request_id'],))
        self.request('POST',url+'/apply',body,expected=409)
        p=self.request('POST',url+'/preview').json()
        self.assertEqual(self.request('POST',url+'/apply',{**body,'impact_version':p['impact_version']}).json()['status'],'amended')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM task_photos WHERE task_id=?',(task,)).fetchone()[0],0)

    def test_retired_weekly_tasks_and_one_click_vaccine_reports(self):
        check = next(t for t in self.week()['tasks'] if t['label']=='確認疫苗紀錄')
        for label in ('疫苗紀錄待確認','補做驅蟲'):
            self.request('POST','/api/schedule/tasks',{'animal_id':1,'label':label,
                'earliest':MONDAY,'due':MONDAY,'priority':3},expected=422)
        self.place(check['task_id'],1)
        self.request('POST',f"/api/schedule/tasks/{check['task_id']}/report",{'result':'yes'},self.staff)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM vaccination_records').fetchone()[0],0)
        self.assertFalse(any(t['label'] in ('疫苗紀錄待確認','補做驅蟲') for t in self.week()['tasks']))
        dose = self.add('疫苗施打')
        self.place(dose,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{dose}/report',{'result':'done'},self.other)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT administered_date FROM vaccination_records').fetchone()[0],MONDAY)

    def test_report_explicit_date_rule_shared_by_preview_writer_and_draft(self):
        from datetime import date
        from fastapi import HTTPException
        import chat_drafts
        tasks={t['label']:t['task_id'] for t in self.week()['tasks']}
        vaccine=tasks['確認疫苗紀錄']
        deworm=tasks['確認驅蟲紀錄']
        self.place(vaccine,1,start='09:00')
        self.place(deworm,1,start='10:00')
        def snapshot():
            with self.main.connect() as db:
                return list(db.iterdump())
        cases=[
            (vaccine,'yes',TUESDAY,'REPORT.DOSE_DATE_FUTURE'),
            (vaccine,'no',TUESDAY,'REPORT.DOSE_DATE_FUTURE'),
            (deworm,'yes',MONDAY,'REPORT.DOSE_DATE_LABEL'),
        ]
        for tid,result,dose,rule in cases:
            payload={'result':result,'administered_date':dose}
            before=snapshot()
            for route in ('report-preview','report'):
                with self.subTest(route=route,rule=rule,result=result):
                    response=self.request('POST',f'/api/schedule/tasks/{tid}/{route}',payload,
                                          self.staff,expected=422)
                    self.assertEqual(response.headers.get('X-Rule-ID'),rule)
                    self.assertEqual(snapshot(),before)
            with self.main.connect() as db:
                row=chat_drafts.task(db,2,tid,date.fromisoformat(MONDAY))
                with self.assertRaises(HTTPException) as error:
                    chat_drafts.validate_payload(db,row,payload,date.fromisoformat(MONDAY))
                self.assertEqual(error.exception.status_code,422)
                self.assertEqual(error.exception.headers.get('X-Rule-ID'),rule)
            self.assertEqual(snapshot(),before)
        # An actual earlier dose on a permitted report remains legal.
        payload={'result':'yes','administered_date':'2026-11-20'}
        before=snapshot()
        with self.main.connect() as db:
            row=chat_drafts.task(db,2,vaccine,date.fromisoformat(MONDAY))
            self.assertEqual(chat_drafts.validate_payload(db,row,payload,date.fromisoformat(MONDAY))['administered_date'],
                             payload['administered_date'])
        path=f'/api/schedule/tasks/{vaccine}'
        preview=self.request('POST',path+'/report-preview',payload,self.staff).json()
        self.assertEqual(snapshot(),before)
        self.request('POST',path+'/report',{**payload,'expected_preview':preview['preview_version']},self.staff)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT administered_date FROM vaccination_records').fetchone()[0],
                             payload['administered_date'])
        print('CORE_REPORT_DATE_RULE_DEV invalid_inputs=3 direct_preview_rejections=6 draft_validator_rejections=3 valid_historical_dose=1')

    def test_generation_independent_completion_and_migration(self):
        first = self.week()
        self.assertEqual(len(first['days']),7)
        self.assertFalse(any(t['label']=='基礎照護' for t in first['tasks']))
        self.assertEqual(first['tasks'],self.week()['tasks'])
        # An animal with no previous stay must first have its deworming
        # history checked; direct basic deworming is the readmission rule.
        checks = [t for t in first['tasks'] if t['label']=='確認驅蟲紀錄']
        self.assertEqual(len(checks),1)
        self.assertFalse(any(t['label']=='基礎驅蟲' for t in first['tasks']))
        check=checks[0]
        self.place(check['task_id'],1,start='09:00')
        self.request('POST',f"/api/schedule/tasks/{check['task_id']}/report",{'result':'no'},self.staff)
        deworm=[t for t in self.week()['tasks'] if t['label']=='基礎驅蟲' and t['state']=='pending']
        self.assertEqual(len(deworm),1)
        task=deworm[0]
        self.place(task['task_id'],1,start='10:00')
        self.request('POST',f"/api/schedule/tasks/{task['task_id']}/report",{'result':'done'},self.staff)
        actual = {t['task_id']:t for t in self.week()['tasks']}
        self.assertEqual(actual[task['task_id']]['state'],'done')
        self.assertTrue(any(t['state']=='pending' for t in actual.values()))
        self.shift()
        plan = self.request('POST',PREVIEW).json()
        self.assertNotIn(task['task_id'],{c['task_id'] for c in plan['changes']})
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports').fetchone()[0],2)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM animals').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT completed_date FROM deworming_events WHERE animal_id=1').fetchone()[0],MONDAY)
            self.assertEqual(db.execute('SELECT count(*) FROM weekly_tasks WHERE label="更新驅蟲紀錄" AND state="pending"').fetchone()[0],1)
            self.assertIsNotNone(db.execute("SELECT 1 FROM consistency_meta WHERE key='checked_at'").fetchone())

    def test_assignable_hours_respect_daily_limit_only(self):
        task = self.add('確認驅蟲紀錄')
        self.place(task, 1, day=TUESDAY)
        with self.main.connect() as db:
            db.execute('UPDATE staff SET weekly_hours=.5 WHERE id=1')
        def available(day, headers=None):
            return next(s['assignable_hours'] for s in self.week(headers)['shifts']
                        if s['id']==1 and s['day']==day)
        self.assertEqual(available(MONDAY), 1.25)
        self.assertEqual(available(TUESDAY, self.staff), 1)
        self.shift(day=MONDAY)
        self.assertEqual(available(MONDAY), 0)

    def test_fixed_lunch_blocks_assignments_crossing_it(self):
        self.request('PUT',f'/api/schedule/shifts/1/{MONDAY}',{
            'attending':True,'shift_start':'09:00','shift_end':'17:00',
            'available_hours':8,'scheduled_hours':0,
        })
        shift = next(s for s in self.week()['shifts'] if s['id']==1 and s['day']==MONDAY)
        self.assertEqual(shift['daily_capacity_hours'],6)
        self.assertIn(['11:30','13:30'],shift['break_windows'])
        task = self.add('基礎驅蟲')
        for start in ('11:15','11:30','13:15'):
            self.place(task,1,start=start,expected=422)
        self.place(task,1,start='13:30')

    def test_rolling_preview_crosses_sunday_to_complete_seven_days(self):
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO vaccination_records (animal_id,administered_date,next_due_date)
                VALUES (1,'2026-11-01','2027-11-01')""")
        query = '?week='+TUESDAY+'&rolling=true'
        self.request('GET','/api/schedule/week'+query)
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,'2026-11-30')""",
                [(f'rolling-{i}',TUESDAY) for i in range(7)])
        plan = self.request('POST','/api/schedule/preview'+query).json()
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        calendar = self.request('GET','/api/schedule/week'+query).json()
        self.assertEqual(calendar['days'][0],TUESDAY)
        self.assertEqual(calendar['days'][-1],'2026-11-30')
        self.assertEqual(sorted(t['day'] for t in calendar['tasks'] if t['task_id'].startswith('rolling-')),calendar['days'])

    def test_injury_report_accepts_optional_note(self):
        task = self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'injured'},self.staff)
        reported = next(t for t in self.week(self.staff)['tasks'] if t['task_id']==task)
        self.assertEqual(reported['report']['note'],'')

    def test_existing_locked_lunch_task_stays_assigned_until_optimization(self):
        task = self.add('基礎驅蟲')
        with self.main.connect() as db:
            db.execute('UPDATE weekly_tasks SET day=?,staff_id=1,start=45,locked=1 WHERE task_id=?',
                       (MONDAY,task))
        restored = next(t for t in self.week()['tasks'] if t['task_id']==task)
        self.assertEqual(restored['staff_id'],1)
        self.assertEqual(restored['start_time'],'11:15')
        self.assertTrue(restored['locked'])
        self.request('PATCH',f'/api/schedule/tasks/{task}/placement',{'staff_id':None},headers=self.staff,expected=403)
        for calendar in (self.week(),self.week(self.staff)):
            current = next(t for t in calendar['tasks'] if t['task_id']==task)
            self.assertEqual(current['staff_id'],1)
            self.assertEqual(current['start_time'],'11:15')
        plan = self.request('POST',PREVIEW).json()
        self.assertEqual(next(t for t in self.week()['tasks'] if t['task_id']==task)['staff_id'],1)
        self.assertTrue(any(c['task_id']==task for c in plan['changes']))
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        updated = next(t for t in self.week()['tasks'] if t['task_id']==task)
        self.assertTrue(updated['staff_id'] is None or updated['start_time']!='11:15')

    def test_optimizer_fills_more_minutes_when_tasks_compete(self):
        self.shift(staff=2,attending=True,hours=1)
        for day in self.week()['days'][1:]:
            self.shift(staff=2,day=day)
        longer = self.add('健康問題追蹤',priority=3)
        shorter = self.add('疫苗施打',priority=0)
        plan = self.request('POST',PREVIEW).json()
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        results = {t['task_id']:t for t in self.week()['tasks']}
        self.assertEqual(results[longer]['staff_id'],2)
        self.assertIsNone(results[shorter]['staff_id'])

    def test_health_followups_and_derived_colours(self):
        check = self.add('健康狀態待確認')
        self.place(check,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{check}/report',{'result':'injured','note':'Observation'},self.staff)
        treatment = next(t for t in self.week()['tasks'] if t['task_id']==f'followup:{check}')
        self.assertEqual(treatment['label'],'優先確認健康狀況')
        self.assertEqual(treatment['display_priority'],0)
        self.place(treatment['task_id'],2,start='10:00')
        self.request('POST',f"/api/schedule/tasks/{treatment['task_id']}/report",
                     {'result':'injured','note':'Continued observation'},self.other)
        self.assertTrue(any(t['label']=='健康問題追蹤' and t['display_priority']==5 for t in self.week()['tasks']))

    def test_amendment_does_not_cancel_unverified_carry(self):
        check=self.add('健康狀態待確認')
        self.place(check,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{check}/report',{'result':'injured'},self.staff)
        self.week()
        child='followup:'+check
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                SELECT 'carry:'||task_id,animal_id,label,skill,priority,quarters,earliest,due
                FROM weekly_tasks WHERE task_id=?""",(child,))
        self.amendment(check,self.staff,'healthy')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(check,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',('carry:'+child,)).fetchone()[0],'pending')
    def test_overdue_health_followup_returns_to_pool_only_after_preview(self):
        self.week()
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,day,staff_id,start)
                VALUES ('followup:past',1,'健康問題追蹤','health:veterinary',0,4,'2026-11-22','2026-11-22',2,40)""")
        for week in (self.week(),self.week()):
            self.assertFalse(any(t['task_id']=='carry:followup:past' for t in week['tasks']))
        with self.main.connect() as db:
            self.assertEqual(db.execute("SELECT staff_id FROM weekly_tasks WHERE task_id='followup:past'").fetchone()[0],2)
        plan = self.request('POST',PREVIEW).json()
        with self.main.connect() as db:
            self.assertIsNone(db.execute("SELECT 1 FROM weekly_tasks WHERE task_id='carry:followup:past'").fetchone())
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        for week in (self.week(),self.week()):
            carried = [t for t in week['tasks'] if t['label']=='健康問題追蹤']
            self.assertEqual([t['task_id'] for t in carried],['carry:followup:past'])
            self.assertTrue(carried[0]['is_derived'])
        self.request('POST','/api/schedule/tasks/followup:past/report',
                     {'result':'reported','note':'Observation'},self.other,409)

    def test_no_role_can_withdraw_or_reopen_completed_report(self):
        task=self.add('確認驅蟲紀錄')
        self.place(task,1)
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/report',{'result':'yes'},self.staff)
        for headers in (self.staff,self.other,self.manager):
            self.request('GET',path+'/withdraw-preview',headers=headers,expected=409)
            self.request('POST',path+'/withdraw-report',{},headers,expected=409)
            self.request('POST',path+'/corrections',{'mode':'correction','reason':'old'},headers,expected=409)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'yes')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_withdrawals WHERE task_id=?',(task,)).fetchone()[0],0)
    def test_manager_single_task_inverse_operations(self):
        task = self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        path = f'/api/schedule/tasks/{task}'
        self.request('PATCH',path+'/placement',{'staff_id':None},self.staff,403)
        self.request('POST',path+'/event',{'event':'start'})
        self.request('PATCH',path+'/placement',{'staff_id':None},expected=409)
        self.request('POST',path+'/event',{'event':'reset_start'})
        self.request('PATCH',path+'/placement',{'staff_id':None})
        with self.main.connect() as db:
            row = db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()
            self.assertEqual((row['state'],row['staff_id'],row['day'],row['start'],row['locked']),
                             ('pending',None,None,None,0))
            events = [r[0] for r in db.execute('SELECT operation FROM weekly_task_operation_history WHERE task_id=? ORDER BY id',(task,))]
            self.assertEqual(events,['assign','start','reset_start','unassign'])
        self.place(task,1,start='10:00')
        self.request('POST',path+'/report',{'result':'injured'},self.staff)
        self.request('POST',path+'/resolve')
        self.request('POST',path+'/reopen-issue',headers=self.staff,expected=403)
        self.request('POST',path+'/reopen-issue')
        with self.main.connect() as db:
            self.assertIsNone(db.execute('SELECT resolved_at FROM weekly_issues WHERE task_id=?',(task,)).fetchone()[0])
            self.assertIsNotNone(db.execute('SELECT 1 FROM weekly_reports WHERE task_id=?',(task,)).fetchone())

    def test_assigned_child_amendment_releases_slot_without_deleting(self):
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'injured'},self.staff)
        child='followup:'+task
        self.place(child,2,start='10:00')
        self.amendment(task,self.staff,'healthy')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'healthy')
            self.assertEqual(tuple(db.execute('SELECT state,staff_id,day,start FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()),('cancelled',None,None,None))
        self.amendment(task,self.staff,'injured')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'cancelled')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
    def assert_unsafe_physical_amendment_blocked(self, task, headers, result):
        path='/api/schedule/tasks/'+task
        opts=self.request('GET',path+'/amendment-options',headers=headers).json()
        req=self.request('POST',path+'/amendments',{'report_id':opts['report_id'],'proposed_result':result,'reason':'醫療結果有疑問'},headers).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        self.assertFalse(p['impact']['application_available'],p)
        self.request('POST',url+'/apply',{'impact_version':p['impact_version'],'decisions':{},'reason':'未核對','idempotency_key':req['request_id'],'confirm':True},expected=409)
        self.request('POST',url+'/reject',{'reason':'須先核對醫療事實'})
    def test_surgery_result_amendment_requires_verified_fact(self):
        task=self.add('絕育手術')
        self.place(task,2,start='10:00')
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/report',{'result':'incomplete'},self.other)
        self.assert_unsafe_physical_amendment_blocked(task,self.other,'done')
        fact=next(f for f in self.request('GET','/api/schedule/care-facts').json() if f['task_id']==task)
        url='/api/schedule/care-facts/'+fact['fact_id']
        p=self.request('GET',url+'/preview').json()
        self.request('POST',url+'/review',{'decision':'verified_performed','reason':'核對實際手術',
            'evidence_reference':'isolated fixture','fingerprint':p['fingerprint'],'idempotency_key':'surgery-fact'})
        self.amendment(task,self.other,'done')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'done')
            self.assertTrue(db.execute("""SELECT 1 FROM weekly_report_dependencies d JOIN weekly_tasks t ON t.task_id=d.child_id
                WHERE d.parent_id=? AND t.label='更新絕育狀態' AND t.state='pending'""",(task,)).fetchone())

    def verified_failed_task(self,label):
        task='isolated-clinical-'+label
        with self.main.connect() as db:
            db.execute("UPDATE animals SET vaccinated='no',dewormed='no' WHERE id=1")
            _,skill,hours,_=self.main.TASK_CATALOG[label]
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start)
                VALUES (?,1,?,?,3,?,?,?,?,2,40)""",(task,label,skill,int(hours*4),MONDAY,MONDAY,MONDAY))
        endpoint='/api/schedule/tasks/'+task
        self.request('POST',endpoint+'/report',{'result':'failed'},self.other)
        fact=next(f for f in self.request('GET','/api/schedule/care-facts').json() if f['task_id']==task)
        base='/api/schedule/care-facts/'+fact['fact_id']
        p=self.request('GET',base+'/preview').json()
        self.request('POST',base+'/review',{'decision':'verified_performed','reason':'核對實際施作',
            'evidence_reference':'isolated verified clinical fixture','fingerprint':p['fingerprint'],'idempotency_key':'fact-'+task})
        return task,endpoint,base

    def clinical_amendment_request(self,endpoint,result,clinical_date=None,evidence='original clinical record'):
        opts=self.request('GET',endpoint+'/amendment-options',headers=self.other).json()
        req=self.request('POST',endpoint+'/amendments',{'report_id':opts['report_id'],
            'base_version_id':opts['base_version_id'],'proposed_result':result,'reason':'核對原報',
            'proposed_date':clinical_date,'evidence_reference':evidence},self.other).json()
        url='/api/schedule/amendments/'+req['request_id']
        p=self.request('POST',url+'/preview').json()
        decisions={x['task_id']:('cancel' if 'cancel' in x['allowed_decisions'] else 'retain') for x in p['impact']['tasks']}
        if p['impact']['target_plan']: decisions['new_target']=p['impact']['target_plan']['allowed_decisions'][0]
        body={'impact_version':p['impact_version'],'decisions':decisions,'reason':'核對原始醫療佐證',
            'idempotency_key':req['request_id'],'confirm':True}
        return url,p,body,opts

    def assert_verified_insert(self,label,table,date_col,with_note=True):
        task,endpoint,fact_url=self.verified_failed_task(label)
        url,p,body,opts=self.clinical_amendment_request(endpoint,'done',MONDAY)
        self.assertTrue(p['impact']['application_available'],p)
        self.assertEqual(p['impact']['clinical_plan']['kind'],'verified_insert')
        if not with_note:body.pop('reason')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'failed')
        self.request('POST',url+'/apply',body,self.other,expected=403)
        # Actual SQL rollback after clinical insert and report/dependency writes.
        with self.main.connect() as db:
            db.execute("""CREATE TRIGGER fail_verified_insert BEFORE UPDATE ON weekly_report_amendments
                WHEN NEW.status='amended' BEGIN SELECT RAISE(ABORT,'fixture rollback'); END""")
        try:
            with TestClient(self.main.app,raise_server_exceptions=False) as client:
                self.assertEqual(client.post(url+'/apply',json=body,headers=self.manager).status_code,500)
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],0)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_clinical_record_amendments').fetchone()[0],0)
                self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'failed')
        finally:
            with self.main.connect() as db:db.execute('DROP TRIGGER fail_verified_insert')
        approved=self.request('POST',url+'/apply',body).json()
        self.assertEqual(approved,self.request('POST',url+'/apply',body).json())
        self.assertEqual(approved['review_reason'],'核對原始醫療佐證' if with_note else '')
        with self.main.connect() as db:
            if not with_note:self.assertEqual(db.execute('SELECT reason FROM weekly_clinical_record_amendments').fetchone()[0],'依申請原因核准：核對原報')
            self.assertEqual(db.execute('SELECT '+date_col+' FROM '+table+' WHERE animal_id=1').fetchone()[0],MONDAY)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],1)
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT result FROM weekly_report_instances WHERE report_id=?',(opts['report_id'],)).fetchone()[0],'failed')
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_clinical_record_origins').fetchone()[0],1)
        self.assertEqual(self.request('GET',endpoint+'/amendment-options',headers=self.other).json()['effective_date'],MONDAY)
        records=self.request('GET',fact_url+'/clinical-records').json()
        # API returns records under its response key.
        if isinstance(records,dict):records=records['records']
        self.assertEqual(len(records),1)
        self.assertTrue(records[0]['matches'])
        self.assertTrue(records[0]['verified'])
        # A pending report amendment must not be bypassed by a separate date write.
        pending=self.clinical_amendment_request(endpoint,'done',MONDAY)[0]
        self.request('POST',fact_url+'/clinical-records/amend',{'table':table,'key':records[0]['key'],
            'new_date':MONDAY,'reason':'bypass attempt','evidence_reference':'fixture',
            'fingerprint':'0'*64,'idempotency_key':'bypass-'+task},expected=409)
        self.request('POST',pending+'/reject',{'reason':'fixture cleanup'})

    def test_verified_failed_vaccine_amendment_creates_exact_record_once(self):
        self.assert_verified_insert('疫苗施打','vaccination_records','administered_date')

    def test_verified_failed_deworm_amendment_creates_exact_record_once(self):
        self.assert_verified_insert('基礎驅蟲','deworming_events','completed_date')

    def test_v7_verified_vaccine_insert_without_manager_note(self):
        self.assert_verified_insert('疫苗施打','vaccination_records','administered_date',False)

    def test_v7_verified_deworm_insert_without_manager_note(self):
        self.assert_verified_insert('基礎驅蟲','deworming_events','completed_date',False)

    def test_verified_occurrence_without_date_or_evidence_stays_blocked(self):
        task,endpoint,_=self.verified_failed_task('疫苗施打')
        for day,evidence in ((None,'proof'),(MONDAY,''),('2026-11-24','proof')):
            url,p,body,_=self.clinical_amendment_request(endpoint,'done',day,evidence)
            self.assertFalse(p['impact']['application_available'],p)
            self.request('POST',url+'/apply',body,expected=409)
            self.request('POST',url+'/reject',{'reason':'缺少日期或佐證'})
        with self.main.connect() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM vaccination_records').fetchone()[0],0)

    def assert_integrated_clinical_void(self,label,table,choice,with_note=True):
        task='isolated-void-'+label
        with self.main.connect() as db:
            db.execute("UPDATE animals SET vaccinated='no',dewormed='no' WHERE id=1")
            _,skill,hours,_=self.main.TASK_CATALOG[label]
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start)
                VALUES (?,1,?,?,3,?,?,?,?,2,40)""",(task,label,skill,int(hours*4),MONDAY,MONDAY,MONDAY))
        endpoint='/api/schedule/tasks/'+task
        self.request('POST',endpoint+'/report',{'result':'done'},self.other)
        fact=next(f for f in self.request('GET','/api/schedule/care-facts').json() if f['task_id']==task)
        fact_url='/api/schedule/care-facts/'+fact['fact_id']
        proof=self.request('GET',fact_url+'/preview').json()
        self.request('POST',fact_url+'/review',{'decision':'disputed','reason':'實際未施作',
            'evidence_reference':'isolated fixture','fingerprint':proof['fingerprint'],'idempotency_key':'dispute-'+task})
        url,p,body,opts=self.clinical_amendment_request(endpoint,'failed')
        self.assertTrue(p['impact']['application_available'],p)
        self.assertIsNotNone(p['impact']['clinical_void_plan'])
        child=p['impact']['clinical_void_plan']['cancellations'][0]['task']['task_id']
        body['decisions'][child]=choice
        if not with_note:body.pop('reason')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],1)
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'pending')
        v=p['impact']['clinical_void_plan']
        self.request('POST',fact_url+'/clinical-void',{'reason':'不應繞過異常申請','evidence_reference':'fixture',
            'fingerprint':v['fingerprint'],'idempotency_key':'bypass'},expected=409)
        with self.main.connect() as db:
            db.execute("""CREATE TRIGGER fail_integrated_void BEFORE UPDATE ON weekly_report_amendments
                WHEN NEW.status='amended' BEGIN SELECT RAISE(ABORT,'fixture rollback'); END""")
        try:
            with TestClient(self.main.app,raise_server_exceptions=False) as client:
                self.assertEqual(client.post(url+'/apply',json=body,headers=self.manager).status_code,500)
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],1)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_clinical_voids').fetchone()[0],0)
                self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'done')
                self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'pending')
        finally:
            with self.main.connect() as db:db.execute('DROP TRIGGER fail_integrated_void')
        approved=self.request('POST',url+'/apply',body).json()
        self.assertEqual(approved,self.request('POST',url+'/apply',body).json())
        self.assertEqual(approved['review_reason'],'核對原始醫療佐證' if with_note else '')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_clinical_voids').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'failed')
            self.assertEqual(db.execute('SELECT result FROM weekly_report_instances WHERE report_id=?',(opts['report_id'],)).fetchone()[0],'done')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'cancelled' if choice=='cancel' else 'pending')
            self.assertIsNone(db.execute('SELECT 1 FROM weekly_report_instance_dependencies WHERE report_id=? AND child_task_id=?',(opts['report_id'],child)).fetchone())
            if choice=='retain':self.assertIsNotNone(db.execute('SELECT 1 FROM weekly_new_tasks WHERE task_id=?',(child,)).fetchone())
            self.assertTrue(db.execute("""SELECT 1 FROM weekly_report_dependencies d JOIN weekly_tasks t ON t.task_id=d.child_id
                WHERE d.parent_id=? AND t.label=? AND t.state='pending'""",(task,label)).fetchone())

    def test_disputed_vaccine_void_and_amendment_cancel_are_atomic(self):
        self.assert_integrated_clinical_void('疫苗施打','vaccination_records','cancel')

    def test_disputed_deworm_void_and_amendment_retain_are_atomic(self):
        self.assert_integrated_clinical_void('基礎驅蟲','deworming_events','retain')

    def test_v7_vaccine_void_without_manager_note(self):
        self.assert_integrated_clinical_void('疫苗施打','vaccination_records','cancel',False)

    def test_v7_deworm_void_without_manager_note(self):
        self.assert_integrated_clinical_void('基礎驅蟲','deworming_events','retain',False)

    def test_vaccine_unverified_result_amendment_preserves_records(self):
        task=self.add('疫苗施打')
        self.place(task,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'done'},self.other)
        self.assert_unsafe_physical_amendment_blocked(task,self.other,'failed')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM vaccination_records').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'done')
    def test_withdrawal_preview_matches_real_correction_and_is_read_only(self):
        import report_reversal as reversal
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        path=f'/api/schedule/tasks/{task}'
        self.request('POST',path+'/report',{'result':'injured'},self.staff)
        child='followup:'+task
        self.place(child,2,start='10:00')
        with self.main.connect() as db:
            record=db.execute("""SELECT r.*,t.animal_id,t.label,a.is_active FROM weekly_reports r
                JOIN weekly_tasks t ON t.task_id=r.task_id JOIN animals a ON a.id=t.animal_id
                WHERE r.task_id=?""",(task,)).fetchone()
            before=list(db.iterdump())
            day=record['reported_at'][:10]
            completion=reversal.build_withdrawal_plan(db,record,record['staff_id'],day,'completion')
            correction=reversal.build_withdrawal_plan(db,record,record['staff_id'],day,'correction')
            self.assertEqual(before,list(db.iterdump()))
            self.assertEqual(completion['clinical_changes'],{})
            self.assertEqual(next(t for t in completion['children'] if t['task_id']==child)['action'],'retain')
            self.assertEqual(correction['clinical_changes']['health_status']['after'],'healthy')
            self.assertEqual(next(t for t in correction['children'] if t['task_id']==child)['action'],'remove')
        self.amendment(task,self.staff,'healthy')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'cancelled')
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'healthy')

    def test_shared_dependency_is_not_cancelled_by_one_amendment(self):
        one=self.add('健康狀態待確認')
        two=self.add('術後健康追蹤')
        self.place(one,1,start='10:00')
        self.place(two,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{one}/report',{'result':'sick'},self.staff)
        self.request('POST',f'/api/schedule/tasks/{two}/report',{'result':'abnormal'},self.other)
        child='followup:'+one
        self.amendment(one,self.staff,'healthy')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'pending')
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'sick')
            self.assertIsNotNone(db.execute('SELECT 1 FROM weekly_report_dependencies WHERE parent_id=? AND child_id=?',(two,child)).fetchone())
        self.amendment(two,self.other,'recovered')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'cancelled')
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'healthy')
    def test_graph_gold_support_types_and_explicit_boolean_groups(self):
        import dependency_policy
        one=self.add('健康狀態待確認')
        two=self.add('術後健康追蹤')
        self.place(one,1,start='10:00')
        self.place(two,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{one}/report',{'result':'sick'},self.staff)
        self.request('POST',f'/api/schedule/tasks/{two}/report',{'result':'abnormal'},self.other)
        child='followup:'+one
        # Identify opaque fixture IDs directly, then declare expected edge types
        # from the two distinct clinical actions, never from graph output.
        with self.main.connect() as db:
            reports={t:db.execute("SELECT report_id FROM weekly_report_instances WHERE task_id=? AND status='active'",(t,)).fetchone()[0]
                     for t in (one,two)}
            instance=db.execute('SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(child,)).fetchone()[0]
            before=list(db.iterdump())
        expected={('report:'+reports[one],'task_instance:'+instance,'causal'),
                  ('report:'+reports[two],'task_instance:'+instance,'existence_support')}
        url='/api/schedule/animals/1/dependency-graph'
        graph=self.request('GET',url).json()
        actual={(e['from'],e['to'],e['edge_type']) for e in graph['edges'] if e['edge_type'] in ('causal','existence_support')}
        self.assertEqual(actual,expected)
        groups=graph['support_groups'][child]
        self.assertTrue(groups['known'])
        self.assertEqual(groups['groups'],[[x] for x in sorted(reports.values())])
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)
            self.assertEqual(dependency_policy.set_groups(db,child,reports[one],[list(reports.values())]),1)
            before=list(db.iterdump())
        graph=self.request('GET',url).json()
        self.assertEqual(graph['support_groups'][child]['groups'],[sorted(reports.values())])
        self.assertTrue(graph['support_groups'][child]['explicit'])
        self.assertEqual(graph['support_groups'][child]['revision'],1)
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)
        print('CORE_GRAPH_DEV typed_edges_tp=2 fp=0 fn=0 groups_or=1 groups_and=1')


    def test_graph_missing_identity_bindings_are_unknown_not_silent(self):
        from task_instance_graph import current_edges
        from urllib.parse import urlencode
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'sick'},self.staff)
        child='followup:'+task
        url='/api/schedule/animals/1/dependency-graph'
        with self.main.connect() as db:
            report=db.execute("SELECT report_id FROM weekly_report_instances WHERE task_id=? AND status='active'",(task,)).fetchone()[0]
            child_instance=db.execute('SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(child,)).fetchone()[0]
        def snapshot():
            with self.main.connect() as db:
                return list(db.iterdump())
        def typed(g):
            return {(e['from'],e['to'],e['edge_type']) for e in g['edges']
                    if e['edge_type'] in ('causal','existence_support')}
        baseline=self.request('GET',url).json()
        self.assertEqual(typed(baseline),{('report:'+report,'task_instance:'+child_instance,'causal')})
        cases=('weekly_report_dependency_instances','weekly_report_task_instances','weekly_recovery_report_stays')
        for table in cases:
            with self.subTest(missing=table):
                # Imported incomplete evidence in disposable SQLite only.
                with self.main.connect() as db:
                    saved=[tuple(r) for r in db.execute('SELECT * FROM '+table+' WHERE report_id=?',(report,))]
                    self.assertTrue(saved)
                    db.execute('DELETE FROM '+table+' WHERE report_id=?',(report,))
                before=snapshot()
                graph=self.request('GET',url).json()
                self.assertEqual(typed(graph),set())
                self.assertEqual(graph['unknown']['support'],baseline['unknown']['support']+1)
                self.assertNotIn(child,graph['support_groups'])
                with self.main.connect() as db:
                    self.assertEqual(current_edges(db,1),[])
                    self.assertEqual(list(db.iterdump()),before)
                    db.executemany('INSERT INTO '+table+' VALUES ('+','.join('?' for _ in saved[0])+')',saved)
                self.assertEqual(typed(self.request('GET',url).json()),typed(baseline))
        # A known prior stay is excluded, not relabeled as an unknown current edge.
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_recovery_stays(stay_id,animal_id,intake_date,observed_at,closed_at,provenance)
                VALUES ('graph-old-stay',1,'2020-01-01','2020-01-01','2020-02-01','observed_intake')""")
            db.execute("UPDATE weekly_recovery_report_stays SET stay_id='graph-old-stay' WHERE report_id=?",(report,))
        before=snapshot()
        old=self.request('GET',url).json()
        self.assertEqual(typed(old),set())
        self.assertEqual(old['unknown']['support'],baseline['unknown']['support'])
        self.assertEqual(snapshot(),before)
        print('CORE_GRAPH_MISSING_BINDING_DEV missing_binding_cases=3 unknown_support=3 false_edges=0 known_prior_excluded=1')

    def test_graph_legacy_only_support_is_unknown_without_inferred_edge(self):
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'sick'},self.staff)
        child='followup:'+task
        url='/api/schedule/animals/1/dependency-graph'
        def typed(g):
            return { (e['from'],e['to'],e['edge_type']) for e in g['edges']
                    if e['edge_type'] in ('causal','existence_support') }
        baseline=self.request('GET',url).json()
        self.assertEqual(len(typed(baseline)),1)
        with self.main.connect() as db:
            report=db.execute("SELECT report_id FROM weekly_report_instances WHERE task_id=? AND status='active'",(task,)).fetchone()[0]
            saved=[tuple(row) for row in db.execute('SELECT * FROM weekly_report_instance_dependencies WHERE report_id=?',(report,))]
            self.assertEqual(len(saved),1)
            self.assertTrue(db.execute('SELECT 1 FROM weekly_report_dependencies WHERE parent_id=? AND child_id=?',(task,child)).fetchone())
            # Model a legacy import in the isolated test database. Preserve
            # the coarse projection; remove only exact source evidence.
            db.execute('DELETE FROM weekly_report_instance_dependencies WHERE report_id=?',(report,))
            before=list(db.iterdump())
        graph=self.request('GET',url).json()
        self.assertEqual(typed(graph),set())
        self.assertEqual(graph['unknown']['support'],baseline['unknown']['support']+1)
        self.assertNotIn(child,graph['support_groups'])
        self.request('GET',url,headers=self.staff,expected=403)
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)
            db.executemany('INSERT INTO weekly_report_instance_dependencies VALUES (?,?,?,?)',saved)
            restored=list(db.iterdump())
        repaired=self.request('GET',url).json()
        self.assertEqual(typed(repaired),typed(baseline))
        self.assertEqual(repaired['unknown']['support'],baseline['unknown']['support'])
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),restored)
        print('CORE_GRAPH_LEGACY_ONLY_DEV unresolved_links=1 inferred_edges=0 restored=1 read_only=1')

    def test_graph_cross_resource_conflict_rejects_contradictory_incarnation_animal(self):
        first=self.add('確認驅蟲紀錄')
        foreign=self.request('POST','/api/animals',{'name':'Synthetic graph conflict','species':'dog','sex':'unknown',
            'health_status':'unknown','vaccinated':'yes','sterilized':'yes','dewormed':'yes','intake_date':'2026-11-01'}).json()['id']
        second=self.add('確認驅蟲紀錄',animal=foreign)
        self.place(first,1,locked=False)
        with self.main.connect() as db:
            db.execute("""UPDATE weekly_tasks SET staff_id=1,day=?,start=(
                SELECT start FROM weekly_tasks WHERE task_id=?) WHERE task_id=?""",(MONDAY,first,second))
        url='/api/schedule/animals/1/dependency-graph'
        baseline=self.request('GET',url).json()
        foreign_node=next(n for n in baseline['nodes'] if n.get('task_id')==second)
        self.assertTrue(any(e['edge_type']=='resource_conflict' and e['to']==foreign_node['id'] for e in baseline['edges']))
        with self.main.connect() as db:
            db.execute("""UPDATE weekly_task_instances SET animal_id=1,stay_id=(
                SELECT stay_id FROM weekly_recovery_stays WHERE animal_id=1 AND closed_at IS NULL)
                WHERE task_id=? AND ended_at IS NULL""",(second,))
            before=list(db.iterdump())
        graph=self.request('GET',url).json()
        self.assertNotIn(foreign_node['id'],{n['id'] for n in graph['nodes']})
        self.assertEqual(graph['unknown']['resource_conflict'],baseline['unknown']['resource_conflict']+1)
        foreign_graph=self.request('GET',f'/api/schedule/animals/{foreign}/dependency-graph').json()
        self.assertGreaterEqual(foreign_graph['unknown']['task_scope'],1)
        self.assertNotIn(foreign_node['id'],{n['id'] for n in foreign_graph['nodes']})
        self.request('GET',url,headers=self.staff,expected=403)
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)
        print('CORE_GRAPH_RESOURCE_IDENTITY_DEV verified_cross_animal_conflict=1 contradictory_incarnation_omitted=1 unknown_conflict=1 read_only=1')

    def test_graph_clinical_origin_and_conflicting_report_state(self):
        """Literal report/clinical node oracle on the real HTTP transaction."""
        from urllib.parse import urlencode
        task='isolated-graph-clinical'
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start)
                VALUES (?,1,'更新疫苗紀錄','admin:records',3,1,?,?,?,1,40)""",(task,MONDAY,MONDAY,MONDAY))
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/report',{'result':'done','administered_date':'2026-11-20'},self.staff)
        fact=next(f for f in self.request('GET','/api/schedule/care-facts').json() if f['task_id']==task)
        fact_url='/api/schedule/care-facts/'+fact['fact_id']
        url='/api/schedule/animals/1/dependency-graph'
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        with self.main.connect() as db:
            report=db.execute("SELECT report_id FROM weekly_report_instances WHERE task_id=? AND status='active'",(task,)).fetchone()[0]
            instance=db.execute("SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL",(task,)).fetchone()[0]
            vaccine=dict(db.execute("SELECT * FROM vaccination_records WHERE animal_id=1").fetchone())
            self.assertEqual(vaccine['administered_date'],'2026-11-20')
        report_node='report:'+report
        task_node='task_instance:'+instance
        record_node='clinical_record:'+json.dumps(['vaccination_records',{'id':vaccine['id']}],sort_keys=True,separators=(',',':'),ensure_ascii=False)
        expected={(task_node,report_node,'weekly_report_task_instances'),
                  (report_node,record_node,'weekly_clinical_record_origins')}
        def actual(g):
            return {(e['from'],e['to'],e['source']) for e in g['edges']
                    if e['edge_type']=='data_projection' and e['source'] in
                    ('weekly_report_task_instances','weekly_clinical_record_origins')}
        before=snapshot()
        attested=self.request('GET',url).json()
        self.assertEqual(actual(attested),expected)
        self.assertFalse(next(n for n in attested['nodes'] if n['id']==record_node)['verified'])
        self.assertEqual(snapshot(),before)
        proof=self.request('GET',fact_url+'/preview').json()
        self.request('POST',fact_url+'/review',{'decision':'verified_performed','reason':'核對實際日期',
            'evidence_reference':'isolated graph fixture','fingerprint':proof['fingerprint'],'idempotency_key':'graph-clinical-fact'})
        before=snapshot()
        baseline=self.request('GET',url).json()
        self.assertEqual(actual(baseline),expected)
        self.assertTrue(next(n for n in baseline['nodes'] if n['id']==record_node)['verified'])
        self.assertEqual(snapshot(),before)
        # A contradictory imported task state must not project a verified report.
        # Preserve the report row and exact instance binding in this disposable DB.
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET state='pending' WHERE task_id=?",(task,))
        before=snapshot()
        disputed=self.request('GET',url).json()
        self.assertEqual(actual(disputed),set())
        self.assertNotIn(report_node,{n['id'] for n in disputed['nodes']})
        self.assertNotIn(record_node,{n['id'] for n in disputed['nodes']})
        self.assertEqual(disputed['unknown']['report_scope'],baseline['unknown']['report_scope']+1)
        self.assertEqual(snapshot(),before)
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id=?",(task,))
        self.assertEqual(actual(self.request('GET',url).json()),expected)
        # Equal clinical values are insufficient after deleting/reinserting
        # an isolated row: the immutable insertion sequence is different.
        with self.main.connect() as db:
            db.execute('DELETE FROM vaccination_records WHERE id=?',(vaccine['id'],))
            db.execute('INSERT INTO vaccination_records ('+','.join(vaccine)+') VALUES ('+
                       ','.join('?' for _ in vaccine)+')',tuple(vaccine.values()))
            self.assertEqual(dict(db.execute('SELECT * FROM vaccination_records WHERE id=?',(vaccine['id'],)).fetchone()),vaccine)
        before=snapshot()
        replaced=self.request('GET',url).json()
        self.assertEqual(actual(replaced),{(task_node,report_node,'weekly_report_task_instances')})
        self.assertNotIn(record_node,{n['id'] for n in replaced['nodes']})
        self.assertEqual(replaced['unknown']['clinical_origin'],baseline['unknown']['clinical_origin']+1)
        walk=self.request('GET',url+'?'+urlencode({'node_id':report_node,'edge_type':'data_projection','direction':'downstream'})).json()
        self.assertNotIn(record_node,{n['id'] for n in walk['nodes']})
        self.assertFalse(walk['traversal']['is_cancellation_plan'])
        self.request('GET',url,headers=self.staff,expected=403)
        self.assertEqual(snapshot(),before)
        print('CORE_GRAPH_CLINICAL_SCOPE_DEV observed_attestation=1 verified_fact=1 contradictory_report_omitted=1 identical_reinsert_unknown=1 false_edges=0 read_only=1')

    def test_graph_root_incarnation_scope_and_latest_report_version(self):
        """Only the matching current root is a verified projected dependency."""
        from urllib.parse import urlencode
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'sick','note':'first'},self.staff)
        child='followup:'+task
        foreign=self.request('POST','/api/animals',{'name':'Graph scope fixture','species':'dog','sex':'unknown',
            'health_status':'unknown','vaccinated':'yes','sterilized':'yes','dewormed':'yes','intake_date':'2026-11-01'}).json()['id']
        foreign_task=self.add('確認驅蟲紀錄',animal=foreign)
        self.amendment(task,self.staff,'sick',note='second',cancel=False)
        self.amendment(task,self.staff,'sick',note='third',cancel=False)
        url='/api/schedule/animals/1/dependency-graph'
        def snap():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        with self.main.connect() as db:
            report=db.execute("SELECT report_id FROM weekly_report_instances WHERE task_id=? AND status='active'",(task,)).fetchone()[0]
            root=db.execute('SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(child,)).fetchone()[0]
            unrelated=db.execute('SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(task,)).fetchone()[0]
            foreign_root=db.execute('SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(foreign_task,)).fetchone()[0]
            versions=[x[0] for x in db.execute('SELECT version_id FROM weekly_report_amendment_versions WHERE report_id=? ORDER BY sequence',(report,))]
            self.assertEqual(len(versions),2)
            self.assertEqual(db.execute('SELECT root_instance_id FROM weekly_report_dependency_instances WHERE report_id=? AND child_task_id=?',(report,child)).fetchone()[0],root)
            # Explicitly model an ended incarnation, not another current task.
            db.execute("""INSERT INTO weekly_task_instances(instance_id,task_id,animal_id,stay_id,provenance,observed_at,ended_at,disposition)
                SELECT 'synthetic-ended-root',task_id,animal_id,stay_id,provenance,observed_at,observed_at,'removed_unverified'
                FROM weekly_task_instances WHERE instance_id=?""",(root,))
        baseline=snap()
        graph=self.request('GET',url).json()
        self.assertEqual(snap(),baseline)
        report_node='report:'+report
        expected=(report_node,'task_instance:'+root,'causal')
        def typed(g):
            return {(e['from'],e['to'],e['edge_type']) for e in g['edges'] if e['edge_type'] in ('causal','existence_support')}
        self.assertEqual(typed(graph),{expected})
        self.assertEqual({n['id'] for n in graph['nodes'] if n['type']=='report_version'},
                         {'report_version:'+versions[-1]})
        self.assertIn((report_node,'report_version:'+versions[-1]),
                      {(e['from'],e['to']) for e in graph['edges'] if e['edge_type']=='data_projection'})
        self.assertTrue(graph['support_groups'][child]['known'])
        self.request('GET',url,headers=self.staff,expected=403)
        for invalid in (unrelated,foreign_root,'synthetic-ended-root'):
            with self.subTest(root=invalid):
                # These inconsistent imports exist only in this disposable DB.
                with self.main.connect() as db:
                    db.execute('UPDATE weekly_report_dependency_instances SET root_instance_id=? WHERE report_id=? AND child_task_id=?',
                               (invalid,report,child))
                before=snap()
                observed=self.request('GET',url).json()
                self.assertEqual(snap(),before)
                self.assertEqual(typed(observed),set())
                from task_instance_graph import current_edges
                import care_recovery
                with self.main.connect() as db:
                    self.assertFalse(any(e['report_id']==report for e in current_edges(db,1)))
                    self.assertTrue(care_recovery.downstream(db,report)['uncertain'])
                self.assertEqual(observed['unknown']['support'],graph['unknown']['support']+1)
                self.assertNotIn(child,observed['support_groups'])
                walk=self.request('GET',url+'?'+urlencode({'node_id':report_node,'edge_type':'causal','direction':'downstream'})).json()
                self.assertEqual(walk['edges'],[])
                self.assertFalse(walk['traversal']['is_cancellation_plan'])
                self.assertEqual(snap(),before)
        with self.main.connect() as db:
            db.execute('UPDATE weekly_report_dependency_instances SET root_instance_id=? WHERE report_id=? AND child_task_id=?',
                       (root,report,child))
        self.assertEqual(snap(),baseline)
        self.assertEqual(typed(self.request('GET',url).json()),{expected})
        self.assertEqual(snap(),baseline)
        print('CORE_GRAPH_ROOT_DEV valid_edges=1 invalid_roots_rejected=3 latest_report_versions=1 unauthorized_reads_rejected=1')

    def test_started_child_requires_manager_and_is_reused(self):
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        path=f'/api/schedule/tasks/{task}'
        self.request('POST',path+'/report',{'result':'injured'},self.staff)
        child='followup:'+task
        self.place(child,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{child}/event',{'event':'start'})
        self.amendment(task,self.staff,'healthy')
        self.amendment(task,self.staff,'injured')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'in_progress')
            self.assertEqual(db.execute("SELECT count(*) FROM weekly_tasks WHERE animal_id=1 AND label='優先確認健康狀況' AND state IN ('pending','in_progress')").fetchone()[0],1)

    def test_completed_child_replay_preserves_recovery_and_closed_issue(self):
        task=self.add('健康狀態待確認')
        path=f'/api/schedule/tasks/{task}'
        self.place(task,1,start='10:00')
        self.request('POST',path+'/report',{'result':'injured'},self.staff)
        child='followup:'+task
        self.place(child,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{child}/report',{'result':'recovered'},self.other)
        self.request('POST',path+'/resolve')
        self.amendment(task,self.staff,'sick')
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'healthy')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'done')
            self.assertIsNotNone(db.execute('SELECT resolved_at FROM weekly_issues WHERE task_id=?',(task,)).fetchone()[0])
            self.assertEqual(db.execute("SELECT count(*) FROM weekly_tasks WHERE animal_id=1 AND label='優先確認健康狀況'").fetchone()[0],1)
        self.assertFalse(any(t['label']=='優先確認健康狀況' and t['state']=='pending' for t in self.week()['tasks']))

    def test_cross_day_closed_issue_amendment_preserves_original_assignment(self):
        task=self.add('健康狀態待確認')
        path=f'/api/schedule/tasks/{task}'
        self.place(task,1,start='10:00')
        self.request('POST',path+'/report',{'result':'injured'},self.staff)
        self.request('POST',path+'/resolve')
        # Advance the clock rather than mutate a submitted report outside the journal.
        import weekly_schedule
        class Tuesday(Monday):
            @classmethod
            def now(cls,tz=None): return cls(2026,11,24,8,tzinfo=tz)
        self.enterContext(patch.object(weekly_schedule,'datetime',Tuesday))
        staff_item=next(t for t in self.week(self.staff)['tasks'] if t['task_id']==task)
        self.assertFalse(staff_item['withdrawal']['allowed'])
        self.request('POST',path+'/withdraw-report',{'mode':'correction'},self.staff,expected=409)
        self.request('POST',path+'/withdraw-report',{'mode':'correction'},expected=409)
        self.amendment(task,self.staff,'healthy')
        with self.main.connect() as db:
            row=db.execute('SELECT state,staff_id,day,start,locked FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()
            self.assertEqual(tuple(row),('done',1,MONDAY,40,1))
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'healthy')
            self.assertIsNotNone(db.execute('SELECT resolved_at FROM weekly_issues WHERE task_id=?',(task,)).fetchone()[0])
            self.assertIsNotNone(db.execute('SELECT 1 FROM weekly_report_amendments WHERE task_id=? AND status=\'amended\'',(task,)).fetchone())

    def test_all_care_outcomes_support_note_amendment_without_reopening(self):
        import care_workflow as care
        for i,(label,result) in enumerate(((label,result) for label in care.RULES for result in care.allowed(label)),start=100):
            with self.subTest(label=label,result=result):
                task=f'inverse-{i}'
                with self.main.connect() as db:
                    db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                        VALUES (?,?,'dog','healthy','no','no','no','2026-11-01')""",(i,task))
                    _,skill,hours,_=self.main.TASK_CATALOG[label]
                    db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start)
                        VALUES (?,?,?,?,3,?,?,?,?,1,40)""",(task,i,label,skill,int(hours*4),MONDAY,MONDAY,MONDAY))
                path=f'/api/schedule/tasks/{task}'
                payload={'result':result}
                if label=='更新疫苗紀錄':payload['administered_date']=MONDAY
                self.request('POST',path+'/report',payload,self.staff)
                def snapshot():
                    with self.main.connect() as db:
                        return {table:[tuple(r) for r in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                                for table in ('animals','weekly_tasks','weekly_report_instances','weekly_report_dependencies',
                                              'vaccination_records','deworming_events','weekly_issues')}
                before=snapshot()
                self.amendment(task,self.staff,result,note='corrected note')
                self.assertEqual(snapshot(),before)
                self.request('POST',path+'/withdraw-report',{},self.staff,expected=409)
                with self.main.connect() as db:
                    self.assertEqual(tuple(db.execute('SELECT result,note FROM weekly_reports WHERE task_id=?',(task,)).fetchone()),(result,'corrected note'))
                    self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')


    def test_seeded_cross_stay_lifecycle_model(self):
        # Deterministically generated branch choices; expected outcomes are
        # deliberately literal and not derived from care_workflow or graph code.
        from random import Random
        rng=Random(20261203)
        rows=[]
        with self.main.connect() as db:
            db.execute("UPDATE staff SET available_hours=7,weekly_hours=35,shift_start='09:00',shift_end='17:00',break_start='12:00',break_end='13:00' WHERE id=1")
        for i in range(6):
            outcome=('healthy','sick','injured')[i%3]
            start_first=bool(rng.randrange(2))
            correct=outcome!='healthy' and i<3
            with self.subTest(case=i,outcome=outcome,start=start_first,correct=correct):
                aid=self.request('POST','/api/animals',{'name':'Lifecycle '+str(i),'species':'dog','sex':'unknown',
                    'health_status':'unknown','vaccinated':'yes','sterilized':'yes','dewormed':'yes','intake_date':'2026-11-01'}).json()['id']
                graph_url=f'/api/schedule/animals/{aid}/dependency-graph'
                first_scope=self.request('GET',graph_url).json()['stay_id']
                tid=self.add('健康狀態待確認',animal=aid)
                path=f'/api/schedule/tasks/{tid}'
                # Non-overlapping 30-minute appointments, including the
                # shelter-wide lunch boundary (not just the employee break).
                self.place(tid,1,start=('09:00','09:30','10:00','10:30','11:00','13:30')[i])
                if start_first:
                    self.request('POST',path+'/event',{'event':'start'})
                with self.main.connect() as db:
                    expected_state='in_progress' if start_first else 'pending'
                    self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],expected_state)
                    self.assertIsNone(db.execute('SELECT 1 FROM weekly_reports WHERE task_id=?',(tid,)).fetchone())
                self.request('POST',path+'/report',{'result':outcome},self.other,403)
                self.request('POST',path+'/report',{'result':'not_a_valid_result'},self.staff,422)
                self.request('POST',path+'/report',{'result':outcome},self.staff)
                self.request('POST',path+'/report',{'result':outcome},self.staff)
                child='followup:'+tid
                with self.main.connect() as db:
                    self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
                    self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()[0],1)
                    self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=?',(aid,)).fetchone()[0],outcome)
                    downstream=db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()
                    self.assertEqual(downstream[0] if downstream else None,None if outcome=='healthy' else 'pending')
                if correct:
                    self.amendment(tid,self.staff,'healthy')
                    with self.main.connect() as db:
                        self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=?',(aid,)).fetchone()[0],'healthy')
                        self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'cancelled')
                graph=self.request('GET',graph_url).json()
                old_nodes={n['id'] for n in graph['nodes'] if n['type'] in ('report','task_instance','stay')}
                self.request('POST',f'/api/animals/{aid}/exit',{'exit_date':MONDAY,'exit_reason':'adoption'})
                self.assertEqual(self.request('GET',graph_url).json()['scope_status'],'no_current_stay')
                self.request('POST',f'/api/animals/{aid}/readmit',{'intake_date':MONDAY})
                new_graph=self.request('GET',graph_url).json()
                self.assertNotEqual(new_graph['stay_id'],first_scope)
                self.assertFalse(old_nodes & {n['id'] for n in new_graph['nodes']})
                with self.main.connect() as db:
                    self.assertEqual(db.execute('SELECT is_active,intake_date FROM animals WHERE id=?',(aid,)).fetchone()[:],(1,MONDAY))
                    self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()[0],1)
                    self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0],'done')
                    if outcome!='healthy':
                        self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()[0],'cancelled')
                rows.append({'case':i,'outcome':outcome,'started':start_first,'corrected':correct,
                             'invalid_attempts_rejected':2,'duplicate_report_count':1,'old_scope_visible':False})
        print('CORE_LIFECYCLE_DEV '+json.dumps(rows))

    def test_report_preview_reassignment_and_stay_sequence(self):
        """Role/receipt isolation across real HTTP assignment and stay transitions."""
        with self.main.connect() as db:
            db.execute("UPDATE staff SET skills=?,available_hours=2,weekly_hours=5 WHERE id=2",
                       (json.dumps(['health:veterinary','health:observation','admin:records']),))
        task=self.add('健康狀態待確認')
        path='/api/schedule/tasks/'+task
        body={'result':'healthy'}
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        def state(tid):
            with self.main.connect() as db:
                return tuple(db.execute('SELECT state,staff_id FROM weekly_tasks WHERE task_id=?',
                                        (tid,)).fetchone())
        def unchanged(method,url,payload,headers,expected):
            before=snapshot()
            response=self.request(method,url,payload,headers,expected)
            self.assertEqual(snapshot(),before)
            return response

        self.place(task,1)
        self.assertEqual(state(task),('pending',1))
        original=unchanged('POST',path+'/report-preview',body,self.staff,200).json()
        old={**body,'expected_preview':original['preview_version']}
        self.place(task,2,start='10:00')
        self.assertEqual(state(task),('pending',2))
        unchanged('POST',path+'/report-preview',body,self.staff,403)
        unchanged('POST',path+'/report',old,self.staff,403)
        unchanged('POST',path+'/report',old,self.other,409)
        fresh=unchanged('POST',path+'/report-preview',body,self.other,200).json()
        self.assertNotEqual(original['preview_version'],fresh['preview_version'])
        confirmed={**body,'expected_preview':fresh['preview_version']}
        unchanged('POST',path+'/report',{**confirmed,'result':'sick'},self.other,409)
        self.request('POST',path+'/report',confirmed,self.other)
        self.assertEqual(state(task),('done',2))
        unchanged('POST',path+'/report',body,self.other,200)
        with self.main.connect() as db:
            report=tuple(db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(task,)).fetchone())
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_instances WHERE task_id=? AND status=?',
                                        (task,'active')).fetchone()[0],1)
        graph_url='/api/schedule/animals/1/dependency-graph'
        prior=self.request('GET',graph_url).json()
        self.request('POST','/api/animals/1/exit',{'exit_date':MONDAY,'exit_reason':'adoption'})
        self.request('POST','/api/animals/1/readmit',{'intake_date':MONDAY})
        current=self.request('GET',graph_url).json()
        self.assertNotEqual(current['stay_id'],prior['stay_id'])
        new_task=self.add('健康狀態待確認')
        self.assertNotEqual(new_task,task)
        self.place(new_task,2,start='09:00')
        self.assertEqual(state(new_task),('pending',2))
        new_path='/api/schedule/tasks/'+new_task
        unchanged('POST',new_path+'/report',confirmed,self.other,409)
        next_preview=unchanged('POST',new_path+'/report-preview',body,self.other,200).json()
        self.request('POST',new_path+'/report',{**body,'expected_preview':next_preview['preview_version']},self.other)
        self.assertEqual(state(new_task),('done',2))
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(task,)).fetchone()),report)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id IN (?,?)',
                                        (task,new_task)).fetchone()[0],2)
        print('CORE_REPORT_REASSIGN_STAY_DEV rejected=5 read_only_previews=3 idempotent_replays=1 committed_reports=2 stay_transitions=1')


    def test_seeded_concurrent_report_reassignment_linearizes_and_rolls_back(self):
        """Actual HTTP races and an independent finite outcome oracle."""
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from random import Random
        with self.main.connect() as db:
            db.execute("UPDATE staff SET skills=?,available_hours=6,weekly_hours=30,shift_start='09:00',shift_end='17:00',break_start='12:00',break_end='13:00' WHERE id IN (1,2)",
                       (json.dumps(['health:observation','health:veterinary','admin:records']),))
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        observed=[]
        for index,seed in enumerate((17,29,43,71)):
            rng=Random(seed)
            outcome='sick' if index%2 else 'healthy'
            aid=self.request('POST','/api/animals',{'name':'Race fixture '+str(seed),'species':'dog','sex':'unknown',
                'health_status':'unknown','vaccinated':'yes','sterilized':'yes','dewormed':'yes','intake_date':'2026-11-01'}).json()['id']
            tid=self.add('健康狀態待確認',animal=aid)
            path='/api/schedule/tasks/'+tid
            start=('09:00','09:30','10:00','10:30')[index]
            old_staff,new_staff=(1,2) if rng.randrange(2) else (2,1)
            headers={1:self.staff,2:self.other}
            self.place(tid,old_staff,start=start)
            self.request('GET','/api/ai-tools/quality?scope=health')
            body={'result':outcome}
            before=snapshot()
            preview=self.request('POST',path+'/report-preview',body,headers[old_staff]).json()
            self.assertEqual(snapshot(),before)
            report={**body,'expected_preview':preview['preview_version']}
            with self.main.connect() as db:
                db.execute("""CREATE TRIGGER isolated_race_report_fault BEFORE INSERT ON weekly_events
                    WHEN NEW.event='task_report' BEGIN SELECT RAISE(ABORT,'isolated concurrent report fault'); END""")
            with_trigger=snapshot()
            try:
                with TestClient(self.main.app,raise_server_exceptions=False) as client:
                    rejected=client.post(path+'/report',json=report,headers=headers[old_staff])
                self.assertEqual(rejected.status_code,500)
                self.assertEqual(snapshot(),with_trigger)
            finally:
                with self.main.connect() as db:
                    db.execute('DROP TRIGGER isolated_race_report_fault')
            self.assertEqual(snapshot(),before)
            move={'staff_id':new_staff,'day':MONDAY,'start_time':start,'locked':True}
            placement=self.request('POST',path+'/placement-preview',move).json()
            self.assertTrue(placement['application_available'],placement)
            self.assertEqual(snapshot(),before)
            move['expected_preview']=placement['preview_version']
            gate=Barrier(2,timeout=15)
            def submit(kind):
                with TestClient(self.main.app) as client:
                    gate.wait()
                    if kind=='report':
                        return client.post(path+'/report',json=report,headers=headers[old_staff])
                    return client.patch(path+'/placement',json=move,headers=self.manager)
            order=['report','move']
            rng.shuffle(order)
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures={kind:pool.submit(submit,kind) for kind in order}
                results={kind:f.result(timeout=30) for kind,f in futures.items()}
            pair=(results['report'].status_code,results['move'].status_code)
            self.assertIn(pair,((200,409),(403,200)),{kind:res.text for kind,res in results.items()})
            winner='report' if pair[0]==200 else 'move'
            final_staff=old_staff if winner=='report' else new_staff
            with self.main.connect() as db:
                row=db.execute('SELECT state,staff_id FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()
                self.assertEqual(tuple(row),('done',old_staff) if winner=='report' else ('pending',new_staff))
                self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=?',(aid,)).fetchone()[0],
                                 outcome if winner=='report' else 'unknown')
                self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()[0],
                                 1 if winner=='report' else 0)
            if winner=='move':
                after=snapshot()
                self.request('POST',path+'/report',report,headers[old_staff],403)
                self.request('POST',path+'/report',report,headers[new_staff],409)
                self.assertEqual(snapshot(),after)
                fresh=self.request('POST',path+'/report-preview',body,headers[new_staff]).json()
                self.assertNotEqual(fresh['preview_version'],preview['preview_version'])
                self.assertEqual(snapshot(),after)
                self.request('POST',path+'/report',{**body,'expected_preview':fresh['preview_version']},headers[new_staff])
            committed=snapshot()
            self.request('POST',path+'/report',body,headers[final_staff])
            self.assertEqual(snapshot(),committed)
            with self.main.connect() as db:
                self.assertEqual(tuple(db.execute('SELECT state,staff_id FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()),('done',final_staff))
                self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=?',(aid,)).fetchone()[0],outcome)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()[0],1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_report_instances WHERE task_id=? AND status='active'",(tid,)).fetchone()[0],1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_events WHERE animal_id=? AND event='task_report'",(aid,)).fetchone()[0],1)
                child=db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',('followup:'+tid,)).fetchone()
                self.assertEqual(child[0] if child else None,'pending' if outcome=='sick' else None)
            observed.append({'seed':seed,'submitted_order':order,'outcome':outcome,'statuses':list(pair),
                             'winner':winner,'rollback_unchanged':True,'replay_unchanged':True})
        self.assertEqual(len(observed),4)
        print('CORE_HTTP_REPORT_RACE_DEV '+json.dumps({'cases':observed,'race_pairs':len(observed),
              'successful_reports':len(observed),'fault_rollbacks':len(observed),
              'no_unsafe_double_commit':True},sort_keys=True))

    def test_exit_releases_active_tasks_and_preserves_completed_report(self):
        complete=self.add('健康狀態待確認')
        pending=self.add('確認驅蟲紀錄')
        started=self.add('健康問題追蹤')
        self.place(complete,1,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{complete}/report',{'result':'healthy'},self.staff)
        self.place(pending,1,start='09:00')
        self.place(started,2,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{started}/event',{'event':'start'})
        self.request('POST','/api/animals/1/exit',{'exit_date':MONDAY,'exit_reason':'adoption'})
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(complete,)).fetchone()[0],'done')
            self.assertIsNotNone(db.execute('SELECT 1 FROM weekly_reports WHERE task_id=?',(complete,)).fetchone())
            for task in (pending,started):
                self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'cancelled')
                self.assertIsNotNone(db.execute("SELECT 1 FROM weekly_task_operation_history WHERE task_id=? AND operation='animal_exit'",(task,)).fetchone())

    def test_stay_previews_match_apply_and_reject_stale_scope(self):
        task=self.add('確認驅蟲紀錄')
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        before=snapshot()
        body={'exit_date':MONDAY,'exit_reason':'adoption'}
        preview=self.request('POST','/api/animals/1/exit-preview',body).json()
        self.assertEqual(snapshot(),before)
        self.assertEqual(preview['after']['is_active'],0)
        self.assertEqual(next(x for x in preview['task_changes'] if x['task_id']==task)['after']['state'],'cancelled')
        self.request('POST','/api/animals/1/exit-preview',body,self.staff,expected=403)
        self.place(task,1)
        self.request('POST','/api/animals/1/exit',{**body,'expected_preview':preview['preview_version']},expected=409)
        preview=self.request('POST','/api/animals/1/exit-preview',body).json()
        self.request('POST','/api/animals/1/exit',{**body,'expected_preview':preview['preview_version']})
        self.request('POST','/api/animals/1/exit',{**body,'expected_preview':preview['preview_version']},expected=409)
        readmit={'intake_date':MONDAY}
        before=snapshot()
        plan=self.request('POST','/api/animals/1/readmit-preview',readmit).json()
        self.assertEqual(snapshot(),before)
        self.assertEqual(plan['history_rows_added'],1)
        created=[x for x in plan['task_changes'] if x['before'] is None]
        self.assertEqual(len(created),1)
        self.request('POST','/api/animals/1/readmit',{**readmit,'expected_preview':plan['preview_version']})
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT is_active FROM animals WHERE id=1').fetchone()[0],1)
            actual=dict(db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(created[0]['task_id'],)).fetchone())
            self.assertEqual(actual,created[0]['after'])

    def test_manual_placement_rejects_date_before_task_earliest(self):
        task = self.request('POST','/api/schedule/tasks',{'label':'健康問題追蹤','animal_id':1,
            'earliest':TUESDAY,'due':TUESDAY,'priority':3}).json()['task_id']
        self.place(task,2,day=MONDAY,start='10:00',expected=422)
        self.place(task,2,day=TUESDAY,start='10:00')
        self.request('POST',f'/api/schedule/tasks/{task}/report',{'result':'recovered'},self.other,409)

    def test_manual_skill_break_overlap_cross_day_and_budgets(self):
        tid = self.add('健康問題追蹤')
        self.place(tid,1,expected=422)
        self.place(tid,2,start='09:15',expected=422)
        self.place(tid,2,start='10:00')
        other = self.add('優先確認健康狀況')
        self.place(other,2,start='10:00',expected=409)
        self.place(other,2,day=TUESDAY,start='10:00')
        with self.main.connect() as db:
            db.execute('UPDATE staff SET weekly_hours=1 WHERE id=2')
        self.place(other,2,day=TUESDAY,start='10:00')
        self.shift(attending=True,hours=.25)
        a = self.add('確認驅蟲紀錄')
        self.place(a,1)
        b = self.add('確認疫苗紀錄')
        self.place(b,1,start='09:15',expected=409)

    def test_leave_locked_infeasibility_and_stale_preview(self):
        task = self.add('確認驅蟲紀錄')
        self.place(task,1,locked=False)
        plan = self.request('POST',PREVIEW).json()
        self.shift()
        self.request('POST','/api/schedule/apply/'+plan['plan_id'],expected=409)
        revised = self.request('POST',PREVIEW).json()
        changed = next(x for x in revised['changes'] if x['task_id']==task)
        self.assertEqual(changed['before'][0],1)
        self.assertNotEqual(changed['after'][1],MONDAY)
        self.request('POST','/api/schedule/apply/'+revised['plan_id'])
        self.shift(attending=True)
        self.place(task,1)
        normal = self.request('POST',PREVIEW).json()
        self.assertNotIn(task,{c['task_id'] for c in normal['changes']})
        self.shift()
        self.request('POST',PREVIEW,expected=409)

    def test_intake_exit_emergency_and_priority(self):
        emergency = self.add('健康問題追蹤')
        with self.main.connect() as db:
            db.execute("""INSERT INTO animals(id,name,species,health_status,intake_date,routine_care_hours_per_day)
                          VALUES (2,'New','cat','healthy',?,.25)""",(TUESDAY,))
        new_task = next(t for t in self.week()['tasks'] if t['animal_id']==2)
        with self.main.connect() as db:
            db.execute('UPDATE animals SET is_active=0 WHERE id=2')
        self.place(new_task['task_id'],1,TUESDAY,expected=422)
        plan = self.request('POST',PREVIEW).json()
        move = next(c for c in plan['changes'] if c['task_id']==emergency)
        self.assertEqual(move['after'],[2,MONDAY,40])
        self.assertTrue(all(c['after'][0] is None for c in plan['changes'] if c['animal_name']=='New'))
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])

    def test_local_photo_compensation_on_report_and_amendment_sql_failure(self):
        import os
        import sqlite3
        upload=Path(os.environ['SHELTER_UPLOAD_DIR'])
        upload.mkdir()
        (upload/'synthetic-existing.txt').write_bytes(b'preserve')
        def files():
            return {p.name:p.read_bytes() for p in upload.iterdir() if p.is_file()}
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        images=[]
        for color in ('green','blue'):
            image=BytesIO()
            Image.new('RGB',(4,4),color).save(image,format='PNG')
            images.append(base64.b64encode(image.getvalue()).decode())
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        base='/api/schedule/tasks/'+task
        report={'result':'sick','note':'synthetic report','photos':images}
        def fault(url,body,table,condition):
            before_files=files()
            before_db=snapshot()
            marker='isolated local photo fault'
            with self.main.connect() as db:
                db.execute(f"""CREATE TRIGGER isolated_photo_fault BEFORE INSERT ON {table}
                    WHEN {condition} BEGIN SELECT RAISE(ABORT,'{marker}'); END""")
            before_trigger=snapshot()
            try:
                with self.assertRaisesRegex(sqlite3.IntegrityError,marker):
                    self.client.post(url,json=body,headers=self.staff)
                self.assertEqual(snapshot(),before_trigger)
                self.assertEqual(files(),before_files)
            finally:
                with self.main.connect() as db:
                    db.execute('DROP TRIGGER isolated_photo_fault')
            self.assertEqual(snapshot(),before_db)
        fault(base+'/report',report,'weekly_events',"NEW.event='task_report'")
        self.request('POST',base+'/report',report,self.staff)
        committed=files()
        self.assertEqual(len(committed),3)
        with self.main.connect() as db:
            photos=[tuple(x) for x in db.execute('SELECT photo_id,storage_key FROM task_photos WHERE task_id=?',(task,))]
        self.assertEqual(len(photos),2)
        for photo_id,key in photos:
            self.assertEqual(self.request('GET',base+'/photos/'+photo_id,headers=self.staff).content,committed[key])
        options=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        body={'report_id':options['report_id'],'proposed_result':'sick','proposed_note':'corrected',
              'reason':'synthetic amendment','photos':images}
        fault(base+'/amendments',body,'weekly_report_events',"NEW.event_type='AMENDMENT_REQUESTED'")
        self.assertEqual(files(),committed)
        result=self.request('POST',base+'/amendments',body,self.staff).json()
        self.assertEqual(len(result['photo_ids']),2)
        after=files()
        self.assertEqual(len(after),5)
        self.assertEqual({k:after[k] for k in committed},committed)
        state=snapshot()
        self.assertEqual(self.request('POST',base+'/amendments',body,self.staff).json(),result)
        self.assertEqual(files(),after)
        self.assertEqual(snapshot(),state)
        print('CORE_LOCAL_PHOTO_DEV rollback_paths=2 new_files_removed=4 committed_photos_preserved=2 existing_file_preservation_observations=4 duplicate_uploads=0')

    def test_remote_photo_ambiguous_put_and_sql_rollback_preserve_objects(self):
        """Actual HTTP/SQL writers with a synthetic versioned S3-like boundary."""
        import sqlite3
        import care_photos
        image=BytesIO()
        Image.new('RGB',(4,4),'green').save(image,format='PNG')
        photos=[base64.b64encode(image.getvalue()).decode()]
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        path='/api/schedule/tasks/'+task
        report={'result':'sick','note':'isolated remote fixture','photos':photos}
        # Synthetic provider only. The production writer does not persist
        # provider versions; a missing SQL reference cannot prove ownership.
        store=Mock(spec=['put_object','delete_object','delete_objects','head_object','list_object_versions'])
        objects={'preexisting.jpg':('version-existing',b'unrelated synthetic object')}
        modes=['before_put','lost_ack','ok','ok','ok','ok']
        attempts=[]
        def put(Bucket,Key,Body,ContentType):
            self.assertEqual(Bucket,'isolated-fake-bucket')
            self.assertEqual(ContentType,'image/jpeg')
            mode=modes.pop(0)
            attempts.append((Key,mode))
            self.assertNotIn(Key,objects)
            if mode=='before_put':
                raise OSError('synthetic rejected put')
            version='synthetic-version-'+str(len(attempts))
            objects[Key]=(version,bytes(Body))
            if mode=='lost_ack':
                raise OSError('synthetic lost put acknowledgement')
            return {'VersionId':version}
        store.put_object.side_effect=put
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        def refs():
            with self.main.connect() as db:
                return {row[0] for row in db.execute('SELECT storage_key FROM task_photos UNION ALL SELECT storage_key FROM weekly_amendment_photos')}
        def sql_failure(url,body,table,condition):
            before=snapshot()
            with self.main.connect() as db:
                db.execute(f"""CREATE TRIGGER isolated_remote_photo_fault BEFORE INSERT ON {table}
                    WHEN {condition} BEGIN SELECT RAISE(ABORT,'isolated remote photo fault'); END""")
            with_trigger=snapshot()
            try:
                with self.assertRaisesRegex(sqlite3.IntegrityError,'isolated remote photo fault'):
                    self.client.post(url,json=body,headers=self.staff)
                self.assertEqual(snapshot(),with_trigger)
            finally:
                with self.main.connect() as db:
                    db.execute('DROP TRIGGER isolated_remote_photo_fault')
            self.assertEqual(snapshot(),before)
        with patch.object(care_photos,'backend',return_value=(store,'isolated-fake-bucket')):
            before=snapshot()
            for expected in ('synthetic rejected put','synthetic lost put acknowledgement'):
                with self.assertRaisesRegex(OSError,expected):
                    self.client.post(path+'/report',json=report,headers=self.staff)
                self.assertEqual(snapshot(),before)
                self.assertEqual(refs(),set())
            self.assertNotIn(attempts[0][0],objects)
            self.assertIn(attempts[1][0],objects)
            sql_failure(path+'/report',report,'weekly_events',"NEW.event='task_report'")
            self.assertIn(attempts[2][0],objects)
            self.assertEqual(refs(),set())
            self.request('POST',path+'/report',report,self.staff)
            self.assertEqual(refs(),{attempts[3][0]})
            committed=snapshot()
            self.request('POST',path+'/report',report,self.staff)
            self.assertEqual(snapshot(),committed)
            self.assertEqual(len(attempts),4)
            opts=self.request('GET',path+'/amendment-options',headers=self.staff).json()
            amendment={'report_id':opts['report_id'],'proposed_result':'sick',
                       'proposed_note':'remote correction fixture','reason':'synthetic correction','photos':photos}
            sql_failure(path+'/amendments',amendment,'weekly_report_events',"NEW.event_type='AMENDMENT_REQUESTED'")
            self.assertIn(attempts[4][0],objects)
            self.assertEqual(refs(),{attempts[3][0]})
            result=self.request('POST',path+'/amendments',amendment,self.staff).json()
            self.assertEqual(refs(),{attempts[3][0],attempts[5][0]})
            committed=snapshot()
            self.assertEqual(self.request('POST',path+'/amendments',amendment,self.staff).json(),result)
            self.assertEqual(snapshot(),committed)
        self.assertEqual(modes,[])
        self.assertEqual(store.put_object.call_count,6)
        store.delete_object.assert_not_called()
        store.delete_objects.assert_not_called()
        store.head_object.assert_not_called()
        store.list_object_versions.assert_not_called()
        self.assertEqual(objects['preexisting.jpg'],('version-existing',b'unrelated synthetic object'))
        self.assertEqual(set(objects)-refs(),{'preexisting.jpg',attempts[1][0],attempts[2][0],attempts[4][0]})
        self.assertEqual(len({version for version,_ in objects.values()}),len(objects))
        print('CORE_REMOTE_PHOTO_BOUNDARY_DEV put_attempts=6 rejected_before_write=1 lost_ack=1 sql_rollbacks=2 committed_refs=2 unreferenced_new_objects=3 unrelated_preserved=1 duplicate_puts=0 delete_attempts=0 synthetic_provider=1')

    def test_local_photo_compensation_does_not_delete_unknown_or_replaced_file(self):
        import os
        import sqlite3
        from contextlib import closing
        from care_photos import new_local_photo_writes
        upload=Path(os.environ['SHELTER_UPLOAD_DIR'])
        with closing(sqlite3.connect(':memory:')) as db:
            db.execute('CREATE TABLE evidence (storage_key TEXT)')
            db.execute('BEGIN IMMEDIATE')
            with self.assertRaisesRegex(RuntimeError,'committed outcome'):
                with new_local_photo_writes(db) as write:
                    key=write(b'committed fixture')
                    db.execute('INSERT INTO evidence VALUES (?)',(key,))
                    db.commit()
                    raise RuntimeError('committed outcome')
            self.assertEqual((upload/key).read_bytes(),b'committed fixture')
            self.assertEqual(db.execute('SELECT storage_key FROM evidence').fetchone()[0],key)
            db.execute('BEGIN IMMEDIATE')
            with self.assertRaisesRegex(RuntimeError,'replaced file'):
                with new_local_photo_writes(db) as write:
                    replaced=write(b'new operation fixture')
                    db.execute('INSERT INTO evidence VALUES (?)',(replaced,))
                    alternate=upload/'synthetic-replacement'
                    alternate.write_bytes(b'other file identity')
                    os.replace(alternate,upload/replaced)
                    raise RuntimeError('replaced file')
            self.assertEqual((upload/replaced).read_bytes(),b'other file identity')
            self.assertEqual(db.execute('SELECT storage_key FROM evidence').fetchall(),[(key,)])
            self.assertEqual((upload/key).read_bytes(),b'committed fixture')


    def test_photo_commit_constraint_failure_rolls_back_and_compensates_both_routes(self):
        import os
        import sqlite3
        from contextlib import contextmanager
        upload=Path(os.environ['SHELTER_UPLOAD_DIR'])
        upload.mkdir()
        (upload/'existing-fixture.txt').write_bytes(b'preserved')
        def files():
            return {p.name:p.read_bytes() for p in upload.iterdir() if p.is_file()}
        def snapshot():
            with self.main.connect() as db:
                return list(db.iterdump())
        image=BytesIO()
        Image.new('RGB',(4,4),'blue').save(image,format='PNG')
        photos=[base64.b64encode(image.getvalue()).decode()]
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        base='/api/schedule/tasks/'+task
        report={'result':'sick','note':'commit fault fixture','photos':photos}
        # A real deferred FK failure is raised only at COMMIT, after the
        # writer has returned. No mocked SQL errors or production objects.
        with self.main.connect() as db:
            db.execute('CREATE TABLE isolated_commit_parent(id INTEGER PRIMARY KEY)')
            db.execute("""CREATE TABLE isolated_commit_child(parent_id INTEGER NOT NULL
                REFERENCES isolated_commit_parent(id) DEFERRABLE INITIALLY DEFERRED)""")
        original_connect=self.main.connect
        @contextmanager
        def fk_connection():
            with original_connect() as db:
                db.execute('PRAGMA foreign_keys=ON')
                self.assertEqual(db.execute('PRAGMA foreign_keys').fetchone()[0],1)
                yield db
        def fault(url,body,table,condition):
            before_db=snapshot()
            before_files=files()
            with self.main.connect() as db:
                db.execute(f"""CREATE TRIGGER isolated_commit_fault AFTER INSERT ON {table}
                    WHEN {condition} BEGIN INSERT INTO isolated_commit_child VALUES (999); END""")
            before_trigger=snapshot()
            try:
                with patch.object(self.main,'connect',new=fk_connection):
                    with self.assertRaisesRegex(sqlite3.IntegrityError,'FOREIGN KEY constraint failed'):
                        self.client.post(url,json=body,headers=self.staff)
                self.assertEqual(snapshot(),before_trigger)
                self.assertEqual(files(),before_files)
            finally:
                with self.main.connect() as db:
                    db.execute('DROP TRIGGER isolated_commit_fault')
            self.assertEqual(snapshot(),before_db)
        fault(base+'/report',report,'weekly_events',"NEW.event='task_report'")
        self.request('POST',base+'/report',report,self.staff)
        committed=files()
        self.assertEqual(len(committed),2)
        options=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        body={'report_id':options['report_id'],'proposed_result':'sick','proposed_note':'commit fault correction',
              'reason':'commit fault fixture','photos':photos}
        fault(base+'/amendments',body,'weekly_report_events',"NEW.event_type='AMENDMENT_REQUESTED'")
        result=self.request('POST',base+'/amendments',body,self.staff).json()
        after=files()
        self.assertEqual(len(after),3)
        self.assertEqual({key:after[key] for key in committed},committed)
        state=snapshot()
        self.assertEqual(self.request('POST',base+'/amendments',body,self.staff).json(),result)
        self.assertEqual(snapshot(),state)
        self.assertEqual(files(),after)
        print('CORE_LOCAL_PHOTO_COMMIT_DEV deferred_fk_failures=2 rollback_verified=2 new_files_removed=2 committed_preserved=1 duplicate_uploads=0')

    def test_photo_commit_exception_after_commit_preserves_committed_reference(self):
        import os
        import sqlite3
        from contextlib import closing
        from care_photos import new_local_photo_writes
        upload=Path(os.environ['SHELTER_UPLOAD_DIR'])
        class CommitThenError(sqlite3.Connection):
            def commit(self):
                super().commit()
                raise sqlite3.OperationalError('injected lost commit acknowledgement')
        with closing(sqlite3.connect(':memory:',factory=CommitThenError)) as db:
            db.execute('CREATE TABLE evidence(storage_key TEXT)')
            db.execute('BEGIN IMMEDIATE')
            with self.assertRaisesRegex(sqlite3.OperationalError,'lost commit acknowledgement'):
                with new_local_photo_writes(db,commit_on_success=True) as write:
                    key=write(b'committed fixture')
                    db.execute('INSERT INTO evidence VALUES (?)',(key,))
            self.assertFalse(db.in_transaction)
            self.assertEqual(db.execute('SELECT storage_key FROM evidence').fetchone()[0],key)
            self.assertEqual((upload/key).read_bytes(),b'committed fixture')
        print('CORE_LOCAL_PHOTO_COMMIT_AMBIGUITY_DEV committed_reference_preserved=1')

    def test_local_photo_process_exit_preserves_unresolved_and_committed_files(self):
        """Real child-process exit, local storage and disposable SQLite only."""
        import os
        import sqlite3
        import subprocess
        from contextlib import closing
        root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        image=BytesIO()
        Image.new('RGB',(4,4),'blue').save(image,format='JPEG')
        content=image.getvalue()
        child=r"""
import base64, os, sqlite3, sys
from care_photos import new_local_photo_writes
path, phase, encoded = sys.argv[1:]
db=sqlite3.connect(path)
db.execute('BEGIN IMMEDIATE')
with new_local_photo_writes(db,commit_on_success=True) as write:
    if phase=='before_save':
        os._exit(73)
    key=write(base64.b64decode(encoded))
    db.execute('INSERT INTO evidence VALUES (?)',(key,))
    if phase=='before_commit':
        os._exit(73)
os._exit(73)
"""
        for phase,expected in (
            ('before_save',(0,0,0)),('before_commit',(0,1,1)),
            ('after_commit',(1,1,0))):
            with self.subTest(phase=phase):
                folder=root/phase
                folder.mkdir()
                uploads=folder/'uploads'
                uploads.mkdir()
                # The unrelated file has no proven relationship to the writer.
                existing=uploads/'existing-fixture.txt'
                existing.write_bytes(b'preserved')
                path=folder/'evidence.sqlite3'
                with closing(sqlite3.connect(path)) as db:
                    db.execute('CREATE TABLE evidence(storage_key TEXT PRIMARY KEY)')
                    db.commit()
                env={**os.environ,'SHELTER_PHOTO_BUCKET':'','SHELTER_UPLOAD_DIR':str(uploads),
                     'SHELTER_REQUIRE_OBJECT_STORAGE':'0','VERCEL':''}
                run=subprocess.run([sys.executable,'-c',child,str(path),phase,
                                    base64.b64encode(content).decode('ascii')],
                                   cwd=BACKEND,env=env,capture_output=True,timeout=20)
                self.assertEqual(run.returncode,73,run.stderr.decode(errors='replace'))
                # Opening SQLite performs normal recovery of the interrupted
                # transaction. No reconciliation or deletion service is called.
                with closing(sqlite3.connect(path)) as db:
                    self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
                    refs={r[0] for r in db.execute('SELECT storage_key FROM evidence')}
                files={p.name:p.read_bytes() for p in uploads.glob('*.jpg')}
                self.assertTrue(refs<=set(files))
                self.assertEqual((len(refs),len(files),len(set(files)-refs)),expected)
                self.assertTrue(all(value==content for value in files.values()))
                self.assertEqual(existing.read_bytes(),b'preserved')
                # Unreferenced storage is unresolved ownership, not deletion
                # authorization. This test never performs orphan cleanup.
        print('CORE_LOCAL_PHOTO_CRASH_DEV phases=3 unreferenced_after_precommit_exit=1 committed_reference_preserved=1 integrity_ok=3 cleanup_attempts=0')

    def test_quick_report_photo_permissions_summary_and_sync(self):
        self.request('GET','/api/tasks',headers=self.staff,expected=403)
        self.request('GET','/api/staff/assignments',headers=self.staff,expected=403)
        tid = self.add('基礎驅蟲')
        self.place(tid,1,start='10:00')
        self.assertIn(tid,{t['task_id'] for t in self.week(self.staff)['tasks']})
        self.assertNotIn(tid,{t['task_id'] for t in self.week(self.other)['tasks']})
        url = f'/api/schedule/tasks/{tid}/report'
        self.request('POST',url,{'result':'done'},self.other,403)
        self.request('POST',url,{'result':'done'},self.staff)
        self.request('POST',url,{'result':'done'},self.staff)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM deworming_events').fetchone()[0],1)
        issue = self.add('健康問題追蹤')
        self.place(issue,2,start='10:00')
        photo = BytesIO()
        Image.new('RGB',(4,4),'green').save(photo,format='PNG')
        endpoint = f'/api/schedule/tasks/{issue}/report'
        self.request('POST',endpoint,{'result':'reported','note':'Observation','photos':['bad']},self.other,422)
        self.request('POST',endpoint,{'result':'reported','note':'Observation',
                     'photos':[base64.b64encode(photo.getvalue()).decode()]},self.other)
        entry = next(t for t in self.week()['tasks'] if t['task_id']==issue)
        self.assertEqual(entry['state'],'done')
        self.assertIsNone(entry['issue']['resolved_at'])
        url = f"/api/schedule/tasks/{issue}/photos/{entry['photos'][0]}"
        self.request('GET',url,headers={},expected=401)
        self.request('GET',url,headers=self.staff,expected=404)
        self.assertEqual(self.request('GET',url,headers=self.other).headers['content-type'],'image/jpeg')
        self.request('GET',url)
        entry = next(t for t in self.week(self.other)['tasks'] if t['task_id']==issue)
        self.assertEqual(entry['summary']['mode'],'rule_based')
        self.assertIsNone(entry['summary']['fallback_reason'])
        self.assertTrue(entry['summary']['source_record_ids'])
        self.request('POST',f'/api/schedule/tasks/{issue}/resolve')
        self.assertIsNotNone(next(t for t in self.week()['tasks'] if t['task_id']==issue)['issue']['resolved_at'])



    def test_start_respects_earliest_after_delay_and_imported_lock(self):
        from datetime import date
        import weekly_schedule
        task=self.add('健康問題追蹤')
        self.place(task,2,start='10:00',locked=False)
        path='/api/schedule/tasks/'+task
        self.request('POST',path+'/event',{'event':'delay','earliest':TUESDAY})
        def snap():
            with self.main.connect() as db:
                return list(db.iterdump())
        before=snap()
        refused=self.request('POST',path+'/event',{'event':'start'},expected=409).json()
        self.assertIn('最早可安排日期',refused['detail'])
        self.request('POST',path+'/report',{'result':'recovered'},self.other,409)
        self.assertEqual(snap(),before)
        # The old pending placement remains movable after rejecting start.
        plan=self.request('POST',PREVIEW).json()
        change=next(x for x in plan['changes'] if x['task_id']==task)
        self.assertEqual(change['before'],[2,MONDAY,40])
        self.assertGreaterEqual(change['after'][1],TUESDAY)
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        assigned_day=date.fromisoformat(change['after'][1])
        class AssignedDay(datetime):
            @classmethod
            def now(cls,tz=None):
                return cls(assigned_day.year,assigned_day.month,assigned_day.day,8,tzinfo=tz)
        with patch.object(weekly_schedule,'datetime',AssignedDay):
            self.request('POST',path+'/event',{'event':'start'})
            self.request('POST',path+'/report',{'result':'recovered'},self.other)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
        # A bad imported lock must also stay pending; an authorized repair
        # through ordinary placement is still possible.
        imported=self.add('確認驅蟲紀錄')
        self.place(imported,1,locked=True)
        with self.main.connect() as db:
            db.execute('UPDATE weekly_tasks SET earliest=?,due=? WHERE task_id=?',(TUESDAY,TUESDAY,imported))
        before=snap()
        self.request('POST','/api/schedule/tasks/'+imported+'/event',{'event':'start'},expected=409)
        self.assertEqual(snap(),before)
        self.place(imported,1,day=TUESDAY,locked=True)
        print('CORE_START_EARLIEST_DEV early_start_rejected=2 early_report_rejected=1 unchanged=2 legal_reschedule_complete=1 imported_repair=1')

    def test_delayed_work_retains_before_position_and_started_work_is_fixed(self):
        tid = self.add('健康問題追蹤')
        self.place(tid,2,start='10:00',locked=False)
        self.request('POST',f'/api/schedule/tasks/{tid}/event',{'event':'delay','earliest':TUESDAY})
        self.request('POST',f'/api/schedule/tasks/{tid}/report',{'result':'reported','note':'Too early'},self.other,409)
        started = self.add('確認驅蟲紀錄')
        self.place(started,1,locked=False)
        self.request('POST',f'/api/schedule/tasks/{started}/event',{'event':'start'})
        plan = self.request('POST',PREVIEW).json()
        self.assertNotIn(started,{c['task_id'] for c in plan['changes']})
        change = next(c for c in plan['changes'] if c['task_id']==tid)
        self.assertEqual(change['before'],[2,MONDAY,40])
        self.assertEqual(change['after'][0],2)
        self.assertGreaterEqual(change['after'][1],TUESDAY)
        self.assertEqual(change['after'][2],40)
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])

    def test_injury_event_and_urgent_task_precede_multiple_ordinary_tasks(self):
        initial = self.week()['event_id']
        with self.main.connect() as db:
            db.execute("UPDATE animals SET health_status='injured' WHERE id=1")
            db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,
                intake_date) VALUES (2,'Another','dog','healthy','yes','yes','yes','2026-11-01')""")
        week = self.week()
        self.assertGreater(week['event_id'],initial)
        emergency = next(t for t in week['tasks'] if t['label']=='優先確認健康狀況')
        self.assertTrue(emergency['is_derived'])
        for day in week['days'][1:]:
            self.shift(staff=2,day=day)
        a = self.add('疫苗施打',priority=3)
        b = self.add('疫苗施打',priority=3,animal=2)
        plan = self.request('POST',PREVIEW).json()
        placements = {change['task_id']:change['after'] for change in plan['changes']}
        self.assertEqual(placements[emergency['task_id']],[2,MONDAY,40])
        self.assertIsNone(placements[a][0])
        self.assertIsNone(placements[b][0])
        redirect = self.client.post('/api/resources/optimize?week='+MONDAY,
                                    headers=self.manager,follow_redirects=False)
        self.assertEqual(redirect.status_code,307)
        self.assertEqual(redirect.headers['location'],PREVIEW)

    def test_urgent_short_task_precedes_maximum_ordinary_hours(self):
        """Four-hour capacity: an urgent hour must not lose to two ordinary two-hour jobs."""
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,
                intake_date) VALUES (2,'Second','dog','healthy','yes','yes','yes','2026-11-01')""")
        for day in self.week()['days'][1:]:
            self.shift(staff=2,day=day)
        self.request('PUT',f'/api/schedule/shifts/2/{MONDAY}',{
            'attending':True,'shift_start':'07:00','shift_end':'11:00',
            'break_start':None,'break_end':None,'available_hours':4,'scheduled_hours':0,
        })
        a = self.add('疫苗施打',priority=3)
        b = self.add('疫苗施打',priority=3,animal=2)
        urgent = self.add('優先確認健康狀況',priority=0)
        with self.main.connect() as db:
            db.executemany("UPDATE weekly_tasks SET quarters=? WHERE task_id=?",
                           [(8,a),(8,b),(4,urgent)])
            db.execute("UPDATE staff SET weekly_hours=4 WHERE id=2")
        baseline = self.request('POST',PREVIEW).json()
        self.assertEqual(baseline['priority_policy'],'coverage_first')
        original = {c['task_id']:c['after'] for c in baseline['changes']}
        self.assertIsNone(original[urgent][0],baseline)
        self.assertEqual(sum(original[x][0]==2 for x in (a,b)),2,baseline)
        baseline_quality=baseline['rescheduling']['quality']
        self.assertIn(urgent,baseline_quality['unassigned_urgent_task_ids'])
        self.assertEqual(baseline_quality['priority_counts']['0']['assigned'],0)
        self.assertGreaterEqual(baseline_quality['assigned_quarters'],16)
        plan = self.request('POST',PREVIEW+'&priority_policy=urgent_first').json()
        self.assertEqual(plan['priority_policy'],'urgent_first')
        placements = {c['task_id']:c['after'] for c in plan['changes']}
        self.assertEqual(placements[urgent][:2],[2,MONDAY],plan)
        self.assertEqual(sum(placements[t][0]==2 for t in (a,b)),1,plan)
        quality=plan['rescheduling']['quality']
        self.assertEqual(quality['priority_counts']['0']['assigned'],1)
        self.assertNotIn(urgent,quality['unassigned_urgent_task_ids'])
        self.assertEqual(quality['observable_primary_vector'][0],-1)
        attempt=plan['rescheduling']['solver_attempts'][0]
        self.assertEqual(attempt['status'],plan['solver_status'])
        self.assertTrue(all(isinstance(p['objective_value'],int) for p in attempt['phases'] if p['accepted']))
        for candidate in (baseline,plan):
            diagnostic=candidate['rescheduling']['solver_attempts'][0]
            self.assertEqual(len(diagnostic['primary_components']),6)
            self.assertEqual(len(diagnostic['soft_components']),6)
            accepted=[p for p in diagnostic['phases'] if p['accepted']]
            self.assertTrue(accepted,diagnostic)
            incumbent=diagnostic['accepted_solver_incumbent']
            self.assertEqual(incumbent['phase_index'],accepted[-1]['index'])
            for field in ('primary_vector','soft_vector'):
                self.assertEqual(incumbent[field],accepted[-1][field])
                self.assertEqual(len(incumbent[field]),6)
                self.assertTrue(all(isinstance(value,int) for value in incumbent[field]))
            for phase in diagnostic['phases']:
                if phase['objective_name']=='mixed_radix_primary':
                    self.assertIsNone(phase['scalar_gap'])
                    if phase['primary_vector'] is not None:
                        self.assertEqual(phase['objective_value'],sum(
                            v*diagnostic['radix']**(5-i) for i,v in enumerate(phase['primary_vector'])))
        print('CORE_PAIRED_PRIORITY '+json.dumps({'baseline':baseline['rescheduling'],'urgent_first':plan['rescheduling']},ensure_ascii=False))
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        with self.main.connect() as db:
            assigned = list(db.execute(
                "SELECT task_id,start,quarters FROM weekly_tasks WHERE task_id IN (?,?,?) AND staff_id=2",
                (a,b,urgent)))
        self.assertEqual(len(assigned),2)
        self.assertEqual(sum(row['quarters'] for row in assigned),12)
        by_start = sorted(assigned,key=lambda row:row['start'])
        self.assertLessEqual(by_start[0]['start']+by_start[0]['quarters'],by_start[1]['start'])
        self.assertGreaterEqual(by_start[0]['start'],28)
        self.assertLessEqual(by_start[-1]['start']+by_start[-1]['quarters'],44)


    def test_report_transaction_faults_at_history_dependency_and_final_event(self):
        """Real SQL failures at three actual write boundaries; retry the same preview."""
        import sqlite3
        task=self.add('健康狀態待確認')
        self.place(task,1)
        url='/api/schedule/tasks/'+task+'/report'
        body={'result':'sick','note':'synthetic fault fixture'}
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        baseline=snapshot()
        preview=self.request('POST',url+'-preview',body,self.staff).json()
        self.assertEqual(snapshot(),baseline)
        self.assertEqual(preview['report_count_delta'],1)
        self.assertTrue(preview['new_tasks'])
        body['expected_preview']=preview['preview_version']
        faults=[
            ('weekly_report_events',"NEW.event_type='REPORT_SUBMITTED'"),
            ('weekly_report_instance_dependencies','1'),
            ('weekly_events',"NEW.event='task_report'"),
        ]
        for index,(table,condition) in enumerate(faults):
            marker='isolated report fault '+str(index)
            with self.subTest(table=table,condition=condition):
                with self.main.connect() as db:
                    db.execute(f"""CREATE TRIGGER isolated_report_fault BEFORE INSERT ON {table}
                        WHEN {condition} BEGIN SELECT RAISE(ABORT,'{marker}'); END""")
                before=snapshot()
                try:
                    # Assert the original SQLite exception, not just any HTTP 500.
                    with self.assertRaisesRegex(sqlite3.IntegrityError,marker):
                        self.client.post(url,json=body,headers=self.staff)
                    self.assertEqual(snapshot(),before)
                finally:
                    with self.main.connect() as db:
                        db.execute('DROP TRIGGER isolated_report_fault')
                self.assertEqual(snapshot(),baseline)
        self.request('POST',url,body,self.staff)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],'sick')
            self.assertEqual(db.execute('SELECT state FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()[0],'done')
            report=db.execute("SELECT report_id FROM weekly_report_instances WHERE task_id=? AND status='active'",(task,)).fetchall()
            self.assertEqual(len(report),1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_report_events WHERE report_id=? AND event_type='REPORT_SUBMITTED'",(report[0][0],)).fetchone()[0],1)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_instance_dependencies WHERE report_id=?',(report[0][0],)).fetchone()[0],1)
        committed=snapshot()
        self.request('POST',url,body,self.staff,expected=409)
        self.request('POST',url,{'result':'sick','note':'synthetic fault fixture'},self.staff)
        self.assertEqual(snapshot(),committed)

    def test_amendment_transaction_faults_at_outbox_and_final_journal(self):
        """Assigned child cancellation, outbox, report version and journal are atomic."""
        import sqlite3
        task=self.add('健康狀態待確認')
        self.place(task,1,start='10:00')
        base='/api/schedule/tasks/'+task
        self.request('POST',base+'/report',{'result':'injured'},self.staff)
        child='followup:'+task
        self.place(child,2,start='10:00')
        options=self.request('GET',base+'/amendment-options',headers=self.staff).json()
        req=self.request('POST',base+'/amendments',{'report_id':options['report_id'],
            'proposed_result':'healthy','reason':'synthetic correction'},self.staff).json()
        url='/api/schedule/amendments/'+req['request_id']
        preview=self.request('POST',url+'/preview').json()
        self.assertTrue(preview['impact']['application_available'],preview)
        decisions={t['task_id']:('cancel' if 'cancel' in t['allowed_decisions'] else 'retain')
                   for t in preview['impact']['tasks']}
        self.assertEqual(decisions[child],'cancel')
        self.assertIsNone(preview['impact']['target_plan'])
        body={'impact_version':preview['impact_version'],'decisions':decisions,
              'reason':'synthetic review','idempotency_key':req['request_id'],'confirm':True}
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        baseline=snapshot()
        for index,(table,condition) in enumerate((
            ('weekly_reversal_outbox',"NEW.kind='assignment_cancelled'"),
            ('weekly_report_events',"NEW.event_type='REPORT_AMENDED'"),
        )):
            marker='isolated amendment fault '+str(index)
            with self.subTest(table=table):
                with self.main.connect() as db:
                    db.execute(f"""CREATE TRIGGER isolated_amendment_fault BEFORE INSERT ON {table}
                        WHEN {condition} BEGIN SELECT RAISE(ABORT,'{marker}'); END""")
                before=snapshot()
                try:
                    with self.assertRaisesRegex(sqlite3.IntegrityError,marker):
                        self.client.post(url+'/apply',json=body,headers=self.manager)
                    self.assertEqual(snapshot(),before)
                finally:
                    with self.main.connect() as db:
                        db.execute('DROP TRIGGER isolated_amendment_fault')
                self.assertEqual(snapshot(),baseline)
        result=self.request('POST',url+'/apply',body).json()
        self.assertEqual(result['status'],'amended')
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute('SELECT state,staff_id,day,start FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()),('cancelled',None,None,None))
            self.assertEqual(db.execute('SELECT result FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],'healthy')
            self.assertEqual(db.execute('SELECT result FROM weekly_report_instances WHERE report_id=?',(options['report_id'],)).fetchone()[0],'injured')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_report_amendment_versions WHERE request_id=?',(req['request_id'],)).fetchone()[0],1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_reversal_outbox WHERE report_id=? AND task_id=? AND recipient_staff_id=2 AND kind='assignment_cancelled'",(options['report_id'],child)).fetchone()[0],1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_report_events WHERE report_id=? AND event_type='REPORT_AMENDED'",(options['report_id'],)).fetchone()[0],1)
        committed=snapshot()
        self.assertEqual(self.request('POST',url+'/apply',body).json(),result)
        self.assertEqual(snapshot(),committed)

    def test_report_preview_uses_original_transaction_without_side_effects(self):
        task=self.add('健康狀態待確認')
        self.place(task,1)
        path='/api/schedule/tasks/'+task+'/report'
        body={'result':'sick','note':'observed'}
        def snap():
            with self.main.connect() as db:
                return list(db.iterdump())
        before=snap()
        self.request('POST',path+'-preview',body,self.other,expected=403)
        self.request('POST',path+'-preview',body,self.manager,expected=403)
        self.request('POST',path+'-preview',{**body,'photos':['not-an-image']},self.staff,expected=422)
        self.request('POST',path+'-preview',{'result':'invalid'},self.staff,expected=422)
        preview=self.request('POST',path+'-preview',body,self.staff).json()
        self.assertEqual(snap(),before)
        self.assertEqual(preview['after_fields']['health_status'],'sick')
        self.assertEqual(preview['report_count_delta'],1)
        self.assertEqual(preview['state_changes'],[{'label':'健康狀態待確認','before':'pending','after':'done'}])
        self.request('POST',path,{**body,'result':'healthy','expected_preview':preview['preview_version']},self.staff,expected=409)
        self.assertEqual(snap(),before)
        self.request('POST',path,{**body,'expected_preview':preview['preview_version']},self.staff)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT health_status FROM animals WHERE id=1').fetchone()[0],preview['after_fields']['health_status'])
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],1)
            for planned in preview['new_tasks']:
                self.assertTrue(db.execute('SELECT 1 FROM weekly_tasks WHERE animal_id=1 AND label=? AND state=? AND earliest=? AND due=?',
                    (planned['label'],planned['state'],planned['earliest'],planned['due'])).fetchone())
        self.request('POST',path,{**body,'expected_preview':preview['preview_version']},self.staff,expected=409)
        self.request('POST',path,body,self.staff) # existing direct replay remains idempotent
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_reports WHERE task_id=?',(task,)).fetchone()[0],1)

    def test_dependency_projection_and_shift_preview_are_read_only(self):
        task=self.add('確認驅蟲紀錄')
        self.place(task,1,locked=False)
        url='/api/schedule/animals/1/dependency-graph'
        shift='/api/schedule/shifts/1/'+MONDAY
        body={'attending':False,'shift_start':'09:00','shift_end':'11:00','break_start':'09:30',
              'break_end':'10:00','available_hours':1.25,'scheduled_hours':0}
        def snap():
            with self.main.connect() as db:
                return list(db.iterdump())
        before=snap()
        self.request('GET',url,headers=self.staff,expected=403)
        graph=self.request('GET',url).json()
        self.assertTrue(graph['stay_id'])
        self.assertTrue(any(e['edge_type']=='assignment' for e in graph['edges']),graph)
        # Independent gold edge for this exact task assignment.
        from urllib.parse import urlencode
        tid=next(n['id'] for n in graph['nodes'] if n.get('task_id')==task)
        shift_node='shift:1:'+MONDAY
        direct=self.request('GET',url+'?'+urlencode({'node_id':tid,'edge_type':'assignment'})).json()
        self.assertEqual({(e['from'],e['to'],e['edge_type']) for e in direct['edges']},{(tid,shift_node,'assignment')})
        upstream=self.request('GET',url+'?'+urlencode({'node_id':shift_node,'direction':'upstream','edge_type':'assignment'})).json()
        self.assertEqual({e['from'] for e in upstream['edges']},{tid})
        self.assertFalse(upstream['traversal']['is_cancellation_plan'])
        self.request('GET',url+'?node_id=unknown',expected=404)
        self.request('GET',url+'?depth=9',expected=422)
        self.assertTrue(all(e['edge_type']=='assignment' for e in self.request('GET',url+'?edge_type=assignment').json()['edges']))
        self.request('POST',shift+'/impact-preview',body,self.staff,expected=403)
        preview=self.request('POST',shift+'/impact-preview',body).json()
        self.assertTrue(any(x['task_id']==task for x in preview['affected_tasks']),preview)
        self.assertEqual(preview['after_capacity_quarters'],0)
        self.assertEqual(snap(),before)
        self.place(task,1,locked=True)
        self.request('PUT',shift,{**body,'expected_preview':preview['preview_version']},expected=409)
        fresh=self.request('POST',shift+'/impact-preview',body).json()
        self.request('PUT',shift,{**body,'expected_preview':fresh['preview_version']})
        self.request('PUT',shift,{**body,'expected_preview':fresh['preview_version']},expected=409)

    def test_resource_conflicts_match_independent_occupied_quarters(self):
        from itertools import product
        from task_instance_graph import assignment_conflicts
        options=product((1,2),('2026-11-23','2026-11-24'),(36,37,38,None),(0,1,2),('pending','cancelled'))
        rows=[dict(task_id=str(i),staff_id=sid,day=day,start=start,quarters=length,state=state)
              for i,(sid,day,start,length,state) in enumerate(options)]
        for start,length in product((35,36,37,38,None),(0,1,2,4)):
            occupied=set(range(start,start+length)) if start is not None else set()
            expected={r['task_id'] for r in rows if r['staff_id']==1 and r['day']=='2026-11-23'
                      and r['state']=='pending' and r['start'] is not None
                      and occupied.intersection(range(r['start'],r['start']+r['quarters']))}
            edges=assignment_conflicts('probe',1,'2026-11-23',start,length,rows)
            self.assertEqual({e['to_task_id'] for e in edges},expected,(start,length))
            self.assertEqual(len(edges),len(expected))
            self.assertTrue(all(e['edge_type']=='resource_conflict' for e in edges))

    def test_graph_resource_overlap_preserves_full_nodes_and_scope(self):
        # Deliberate inconsistent imported placement in disposable SQLite:
        # the normal placement API must not be used to create a conflict.
        first=self.add('確認驅蟲紀錄')
        second=self.add('健康狀態待確認')
        self.place(first,1,locked=False)
        with self.main.connect() as db:
            db.execute("""UPDATE weekly_tasks SET staff_id=1,day=?,start=(
                SELECT start FROM weekly_tasks WHERE task_id=?)
                WHERE task_id=?""",(MONDAY,first,second))
            before=list(db.iterdump())
        url='/api/schedule/animals/1/dependency-graph'
        self.request('GET',url,headers=self.staff,expected=403)
        graph=self.request('GET',url).json()
        nodes={n.get('task_id'):n for n in graph['nodes'] if n['type']=='task_instance'}
        for task in (first,second):
            self.assertEqual(nodes[task]['state'],'pending')
            self.assertTrue(nodes[task]['label'])
            self.assertEqual(nodes[task]['stay_id'],graph['stay_id'])
        expected={(nodes[first]['id'],nodes[second]['id']),
                  (nodes[second]['id'],nodes[first]['id'])}
        actual={(e['from'],e['to']) for e in graph['edges']
                if e['edge_type']=='resource_conflict'}
        self.assertEqual(actual,expected)
        self.assertFalse(any(e['edge_type'] in ('causal','precedence')
                             for e in graph['edges']
                             if (e['from'],e['to']) in expected))
        from urllib.parse import urlencode
        walk=self.request('GET',url+'?'+urlencode({
            'node_id':nodes[first]['id'],'edge_type':'resource_conflict',
            'direction':'downstream','depth':1})).json()
        self.assertEqual({(e['from'],e['to']) for e in walk['edges']},
                         {(nodes[first]['id'],nodes[second]['id'])})
        self.assertFalse(walk['traversal']['is_cancellation_plan'])
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)


    def test_solver_unknown_keeps_valid_seed_and_never_claims_optimal(self):
        """Deterministic UNKNOWN injection at CP-SAT boundary, not wall-clock benchmark."""
        from ortools.sat.python import cp_model
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (1,'general','2026-11-01','2027-11-01')""")
        days=self.week()['days']
        for day in days:
            self.shift(staff=2,day=day,attending=False)
            if day!=TUESDAY:
                self.shift(staff=1,day=day,attending=False)
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES (?,1,?,?,?,?,?,?,?,?,?,?)""",[
                ('timeout-fixed','確認驅蟲紀錄','admin:records',3,1,MONDAY,MONDAY,1,TUESDAY,36,1),
                ('timeout-late','確認驅蟲紀錄','admin:records',0,1,MONDAY,MONDAY,None,None,None,0),
                ('timeout-no-skill','疫苗施打','health:veterinary',1,1,MONDAY,MONDAY,None,None,None,0)])
        def business():
            with self.main.connect() as db:
                return [line for line in db.iterdump() if not line.startswith('INSERT INTO "weekly_plans"')]
        before=business()
        with patch.object(cp_model.CpSolver,'solve',return_value=cp_model.UNKNOWN) as solve, \
             patch.object(cp_model.CpSolver,'value',side_effect=AssertionError('UNKNOWN has no incumbent')), \
             patch.object(cp_model.CpSolver,'boolean_value',side_effect=AssertionError('UNKNOWN has no incumbent')):
            plan=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        self.assertEqual(solve.call_count,1)
        self.assertEqual(business(),before)
        self.assertEqual(plan['solver_status'],'FEASIBLE')
        diag=plan['rescheduling']['solver_attempts'][0]
        self.assertEqual(diag['incumbent_source'],'greedy_seed')
        self.assertIsNone(diag['accepted_solver_incumbent'])
        self.assertFalse(diag['all_phases_proved'])
        self.assertEqual(len(diag['phases']),1)
        phase=diag['phases'][0]
        self.assertEqual(phase['status'],'UNKNOWN')
        self.assertFalse(phase['accepted'])
        for key in ('objective_value','best_bound','primary_vector','soft_vector','scalar_gap'):
            self.assertIsNone(phase[key])
        changes={c['task_id']:c for c in plan['changes']}
        self.assertNotIn('timeout-fixed',changes)
        sid,day,start=changes['timeout-late']['after']
        self.assertEqual((sid,day),(1,TUESDAY))
        self.assertIn(start,(37,40,41,42,43))
        self.assertEqual(changes['timeout-no-skill']['after'],[None,None,None])
        self.assertEqual(changes['timeout-no-skill']['reason'],'無符合技能、班表與日期的員工')
        quality=plan['rescheduling']['quality']
        self.assertEqual((quality['assigned_count'],quality['pending_count'],quality['late_assigned_count']),(2,3,2))
        self.assertEqual(quality['priority_counts']['0']['assigned'],1)
        # The genuine solver supplies the first incumbent; force only a subsequent
        # UNKNOWN to exercise preserving an accepted solver plan.
        actual_solve=cp_model.CpSolver.solve
        calls=[]
        def interrupted(solver,model,*args,**kwargs):
            if calls:
                calls.append('injected_unknown')
                return cp_model.UNKNOWN
            status=actual_solve(solver,model,*args,**kwargs)
            calls.append('actual_solver')
            return status
        with patch.object(cp_model.CpSolver,'solve',new=interrupted):
            later=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        self.assertEqual(calls,['actual_solver','injected_unknown'])
        self.assertEqual(business(),before)
        detail=later['rescheduling']['solver_attempts'][0]
        self.assertEqual(later['solver_status'],'FEASIBLE')
        self.assertEqual(detail['incumbent_source'],'solver')
        self.assertEqual(detail['accepted_solver_incumbent']['phase_index'],1)
        self.assertEqual(detail['phases'][-1]['status'],'UNKNOWN')
        self.assertFalse(detail['phases'][-1]['accepted'])
        self.assertFalse(detail['all_phases_proved'])
        self.assertEqual(later['rescheduling']['quality']['observable_primary_vector'],
                         quality['observable_primary_vector'])
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        with self.main.connect() as db:
            rows={r[0]:tuple(r)[1:] for r in db.execute(
                "SELECT task_id,staff_id,day,start,locked FROM weekly_tasks WHERE task_id LIKE 'timeout-%'")}
        self.assertEqual(rows['timeout-fixed'],(1,TUESDAY,36,1))
        self.assertEqual(rows['timeout-late'],(1,TUESDAY,start,0))
        self.assertEqual(rows['timeout-no-skill'],(None,None,None,0))
        print('CORE_SOLVER_UNKNOWN_DEV first_unknown=1 later_unknown=1 fixed_preserved=1 late_assigned=2 no_skill_unassigned=1')

    def test_real_solver_budget_policy_pairs(self):
        """Actual bounded CP-SAT calls, not injected UNKNOWN or a timeout guarantee."""
        from collections import Counter
        from time import perf_counter
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (1,'general','2026-11-01','2027-11-01')""")
            db.execute("UPDATE staff SET available_hours=7,weekly_hours=7,shift_start='09:00',shift_end='17:00',break_start='12:00',break_end='13:00' WHERE id=1")
            db.execute("UPDATE staff SET available_hours=0,weekly_hours=0 WHERE id=2")
        for day in self.week()['days'][1:]:
            self.shift(staff=1,day=day,attending=False)
        fixed='budget-pair-fixed'
        specs={f'budget-pair-{i:02d}':(i%4+1,0 if i%5==0 else 1 if i%3==0 else 3)
               for i in range(18)}
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES (?,1,'健康狀態待確認','health:observation',3,1,?,?,1,?,36,1)""",
                (fixed,MONDAY,MONDAY,MONDAY))
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,1,'健康狀態待確認','health:observation',?,?,?,?)""",
                [(tid,priority,length,MONDAY,MONDAY) for tid,(length,priority) in specs.items()])
        def business():
            with self.main.connect() as db:
                return tuple(line for line in db.iterdump() if not line.startswith('INSERT INTO "weekly_plans"'))
        before=business()
        rows=[]
        for budget in (0.1,0.5,1.0):
            for policy in ('coverage_first','urgent_first'):
                with self.subTest(budget=budget,policy=policy):
                    started=perf_counter()
                    plan=self.request('POST',PREVIEW+f'&priority_policy={policy}&solver_budget_seconds={budget}').json()
                    wall_ms=round((perf_counter()-started)*1000,2)
                    self.assertEqual(business(),before)
                    self.assertIn(plan['solver_status'],('OPTIMAL','FEASIBLE'))
                    detail=plan['rescheduling']['solver_attempts'][0]
                    self.assertEqual(plan['rescheduling']['requested_solver_budget_seconds'],budget)
                    self.assertEqual(detail['status'],plan['solver_status'])
                    phases=detail['phases']
                    if plan['solver_status']=='OPTIMAL':
                        self.assertTrue(detail['all_phases_proved'])
                    for phase in phases:
                        self.assertIn(phase['status'],('OPTIMAL','FEASIBLE','UNKNOWN'))
                        if phase['status']=='UNKNOWN':
                            self.assertFalse(phase['accepted'])
                            for key in ('objective_value','best_bound','primary_vector','soft_vector','scalar_gap'):
                                self.assertIsNone(phase[key])
                    placements={c['task_id']:c['after'] for c in plan['changes']}
                    self.assertNotIn(fixed,placements)
                    occupied={36}
                    counts=Counter()
                    assigned_quarters=1
                    for tid,(length,priority) in specs.items():
                        sid,day,start=placements.get(tid,[None,None,None])
                        if sid is None:
                            self.assertEqual((day,start),(None,None))
                            continue
                        self.assertEqual((sid,day),(1,MONDAY))
                        self.assertTrue(36<=start and start+length<=48 or 52<=start and start+length<=68)
                        ticks=set(range(start,start+length))
                        self.assertTrue(occupied.isdisjoint(ticks))
                        occupied.update(ticks)
                        assigned_quarters+=length
                        counts[priority]+=1
                    self.assertLessEqual(assigned_quarters,28)
                    self.assertEqual(len(occupied),assigned_quarters)
                    quality=plan['rescheduling']['quality']
                    self.assertGreaterEqual(quality['assigned_quarters'],assigned_quarters)
                    rows.append({'budget_seconds':budget,'policy':policy,'fixture_movable':len(specs),
                        'fixture_assigned':sum(counts.values()),'fixture_unassigned':len(specs)-sum(counts.values()),
                        'fixture_urgent_assigned':counts[0],'fixture_reserved_quarters_including_fixed':assigned_quarters,
                        'http_elapsed_ms':wall_ms,'solver_elapsed_ms':detail['elapsed_ms'],
                        'solver_status':plan['solver_status'],'incumbent_source':detail['incumbent_source'],
                        'all_phases_proved':detail['all_phases_proved'],
                        'observable_primary_vector':quality['observable_primary_vector'],
                        'late_assigned_count':quality['late_assigned_count'],'phases':phases})
        self.assertEqual(len(rows),6)
        self.assertTrue(any(row['phases'] for row in rows),'no genuine solver phase observed')
        print('CORE_REAL_SOLVER_BUDGET_PAIRS_DEV '+json.dumps(rows,ensure_ascii=False))

    def test_solver_rejects_conflicting_fixed_import_without_plan_or_mutation(self):
        # Deliberately invalid import in disposable SQLite; never create this via a writer.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (1,'general','2026-11-01','2027-11-01')""")
        self.week()
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,36,1)""",
                [(tid,MONDAY,MONDAY,MONDAY) for tid in ('fixed-conflict-a','fixed-conflict-b')])
            before=list(db.iterdump())
        response=self.request('POST',PREVIEW,expected=409).json()
        self.assertIn('固定任務已不可行',response['detail'])
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)
        print('CORE_SOLVER_FIXED_CONFLICT_DEV rejected=1 unchanged=1')

    def test_p17_resource_impact_global_skill_change_cas_and_persistent_projection(self):
        # Scope includes future existing work beyond the seven-day window.
        # The real weekly staff trigger must emit exactly one update event.
        future='2026-12-07'
        self.week()
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state,locked)
                VALUES (?,1,?,'admin:records',3,1,?,?,?,1,36,?,?)""",[
                ('p17-now','確認驅蟲紀錄',MONDAY,MONDAY,MONDAY,'pending',0),
                ('p17-future','確認疫苗紀錄',future,future,future,'pending',1),
            ])
        def snapshot():
            with self.main.connect() as db:return list(db.iterdump())
        def assignments():
            with self.main.connect() as db:return [tuple(r) for r in db.execute("SELECT * FROM weekly_tasks ORDER BY task_id")]
        def events():
            with self.main.connect() as db:return [tuple(r) for r in db.execute("SELECT id,staff_id,event FROM weekly_events ORDER BY id")]
        staff=self.request('GET','/api/resources/staff').json()[0]
        self.assertEqual(staff['id'],1)
        proposed={**staff,'skills':[]}
        endpoint='/api/schedule/staff/1/impact-preview'
        current='/api/schedule/resource-impact'
        self.request('GET',current,headers=self.staff,expected=403)
        self.request('POST',endpoint,proposed,self.staff,403)
        before=snapshot()
        with patch('ortools.sat.python.cp_model.CpSolver.solve',side_effect=AssertionError('impact invoked solver')):
            preview=self.request('POST',endpoint,proposed).json()
            self.assertEqual(snapshot(),before)
            self.assertIsNone(preview['write_blocker'])
            self.assertEqual(preview['skills_removed'],sorted(staff['skills']))
            impact=preview['impact']
            self.assertEqual(impact['analysis_end'],future)
            affected={x['task_id']:x for x in impact['affected_tasks']}
            self.assertEqual(set(affected),{'p17-now','p17-future'})
            self.assertEqual(affected['p17-now']['rule_ids'],['SCHEDULE.SKILL'])
            self.assertTrue(affected['p17-future']['fixed'])
            self.assertEqual(impact['solver_calls'],0)
            self.shift(attending=True)
            stale_before=snapshot()
            self.request('PUT','/api/resources/staff/1?expected_preview='+preview['preview_version'],proposed,expected=409)
            self.assertEqual(snapshot(),stale_before)
            fresh=self.request('POST',endpoint,proposed).json()
            old_assignments=assignments()
            old_events=events()
            self.request('PUT','/api/resources/staff/1?expected_preview='+fresh['preview_version'],proposed)
            self.assertEqual(assignments(),old_assignments)
            new_events=events()
            self.assertEqual(new_events[:-1],old_events)
            self.assertEqual(new_events[-1][1:],(1,'staff_change'))
            after_save=snapshot()
            self.request('PUT','/api/resources/staff/1?expected_preview='+fresh['preview_version'],proposed,expected=409)
            self.assertEqual(snapshot(),after_save)
            full=self.request('GET',current).json()
            scoped=self.request('GET',current+'?staff_id=1').json()
            self.assertEqual(scoped['affected_tasks'],fresh['impact']['affected_tasks'])
            self.assertEqual(scoped['affected_tasks'],[x for x in full['affected_tasks'] if x['staff_id']==1])
            self.assertEqual(scoped['daily'],[x for x in full['daily'] if x['staff_id']==1 and x['day'] in scoped['analysis_days']])
            self.assertEqual(snapshot(),after_save)
            self.request('POST','/api/schedule/tasks/p17-now/event',{'event':'start'},expected=409)
            self.assertEqual(snapshot(),after_save)
            self.place('p17-now',1,expected=422)
            self.assertEqual(snapshot(),after_save)
            restore=self.request('POST',endpoint,staff).json()
            self.request('PUT','/api/resources/staff/1?expected_preview='+restore['preview_version'],staff)
            remaining=self.request('GET',current).json()
            self.assertFalse({'p17-now','p17-future'} & {x['task_id'] for x in remaining['affected_tasks']})
            self.assertEqual(assignments(),old_assignments)
        print('P17_IMPACT_SKILL_DEV future_scope=1 readonly=1 scoped_full_equal=1 stale=1 start_denied=1 duplicate_events=0 solver_calls=0')

    def test_v8_leave_disposition_atomic_deadline_alternation_and_retry(self):
        self.week()
        with self.main.connect() as db:
            db.execute("""UPDATE staff SET skills='["admin:records"]', shift_end='17:00',
                break_start='12:00',break_end='13:00',available_hours=8,weekly_hours=40 WHERE id=2""")
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,due,day,staff_id,start,state,locked)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,?,1,?,'pending',0)""",
                [('v8-a',MONDAY,MONDAY,MONDAY,36),
                 ('v8-b',MONDAY,MONDAY,MONDAY,37),
                 ('v8-c',MONDAY,TUESDAY,MONDAY,40),
                 ('v8-unaffected',TUESDAY,TUESDAY,TUESDAY,36)])
        url='/api/schedule/leave/1/'+MONDAY
        body={'full_day':True,'intervals':[]}
        def version():
            return self.request('POST',url+'/impact-preview',body).json()['preview_version']
        def state():
            with self.main.connect() as db:
                return {r[0]:tuple(r[1:]) for r in db.execute("""SELECT task_id,staff_id,day,start
                        FROM weekly_tasks WHERE task_id LIKE 'v8-%'""")}
        before=state()
        stale=version()
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET due='2026-11-22' WHERE task_id='v8-b'")
        self.request('PUT',url,{**body,'expected_preview':stale,'disposition':'auto'},expected=409)
        current=version()
        self.request('PUT',url,{**body,'expected_preview':current,'disposition':'auto'},self.staff,expected=403)
        self.request('PUT',url,{**body,'expected_preview':current,'disposition':'auto'},expected=409)
        self.assertEqual(before,state())
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM staff_leave_history').fetchone()[0],0)
            db.execute('UPDATE weekly_tasks SET due=? WHERE task_id=?',(MONDAY,'v8-b'))
        request={**body,'expected_preview':version(),'disposition':'auto'}
        self.assertTrue(self.request('PUT',url,request).json()['changed'])
        after=state()
        self.assertEqual(after['v8-a'],(2,MONDAY,36))
        self.assertEqual(after['v8-b'],(2,MONDAY,54))
        self.assertEqual(after['v8-c'][1],TUESDAY)
        self.assertEqual(after['v8-unaffected'],before['v8-unaffected'])
        self.assertFalse(self.request('PUT',url,request).json()['changed'])
        self.assertEqual(after,state())

    def test_v8_leave_solver_recovers_when_first_slot_blocks_other_task(self):
        self.week()
        with self.main.connect() as db:
            db.execute("""UPDATE staff SET skills='["admin:records","health:veterinary"]',
                        shift_end='09:15',break_start=NULL,break_end=NULL WHERE id=2""")
            db.execute("""INSERT INTO staff(id,profile_id,name,skills,available_hours,weekly_hours,
                shift_start,shift_end) VALUES (3,1,'records','["admin:records"]',0.25,2,'09:00','09:15')""")
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,due,day,staff_id,start) VALUES (?,1,?,?,0,1,?,?,?,1,?)""",
                [('v8-flex','確認驅蟲紀錄','admin:records',MONDAY,MONDAY,MONDAY,36),
                 ('v8-specialist','健康問題追蹤','health:veterinary',MONDAY,MONDAY,MONDAY,37)])
        url='/api/schedule/leave/1/'+MONDAY
        body={'full_day':True,'intervals':[]}
        version=self.request('POST',url+'/impact-preview',body).json()['preview_version']
        self.request('PUT',url,{**body,'expected_preview':version,'disposition':'auto'})
        with self.main.connect() as db:
            self.assertEqual([tuple(r) for r in db.execute("""SELECT task_id,staff_id,day,start
                FROM weekly_tasks WHERE task_id IN ('v8-flex','v8-specialist') ORDER BY task_id""")],
                [('v8-flex',3,MONDAY,36),('v8-specialist',2,MONDAY,36)])

    def test_v8_leave_fallback_soft_preferences(self):
        from collections import defaultdict
        from ortools.sat.python import cp_model
        from weekly_schedule import _configure_leave_fallback_preference

        def check(options, expected):
            model=cp_model.CpModel()
            choices={}
            fixed_slots=defaultdict(list)
            workers=set()
            for tid, candidates in options.items():
                choices[tid]=[]
                for i,(sid,day,lo,latest,hi) in enumerate(candidates):
                    use=model.new_bool_var(f'use_{tid}_{i}')
                    start=model.new_int_var(lo,latest,f'start_{tid}_{i}')
                    choices[tid].append((use,sid,day,start,lo,hi))
                    workers.add(sid)
                    if lo==latest:
                        fixed_slots[sid,day,lo].append(use)
                model.add(sum(option[0] for option in choices[tid])==1)
            for uses in fixed_slots.values():
                model.add(sum(uses)<=1)
            _configure_leave_fallback_preference(model,choices,[MONDAY,TUESDAY],workers)
            solver=cp_model.CpSolver()
            solver.parameters.num_search_workers=1
            self.assertEqual(solver.solve(model),cp_model.OPTIMAL)
            actual={tid:(sid,day,solver.value(start)) for tid,options in choices.items()
                    for use,sid,day,start,_,_ in options if solver.boolean_value(use)}
            self.assertEqual(actual,expected)

        am=[(2,MONDAY,40,40,48),(2,MONDAY,41,41,48)]
        for label,options,expected in (
            ('afternoon',am+[(2,MONDAY,52,52,68)],(2,MONDAY,52)),
            ('next day',am+[(2,TUESDAY,36,36,48)],(2,TUESDAY,36)),
            ('required reuse',am,(2,MONDAY,41)),
        ):
            with self.subTest(label=label):
                check({'first':options,'second':options},
                      {'first':(2,MONDAY,40),'second':expected})
        with self.subTest(label='noon-crossing window'):
            check({'first':[(2,MONDAY,40,40,48)],'second':[(2,MONDAY,44,54,60)]},
                  {'first':(2,MONDAY,40),'second':(2,MONDAY,48)})
        with self.subTest(label='two employees can both use morning'):
            check({'first':[(2,MONDAY,40,40,48)],
                   'second':[(3,MONDAY,41,41,48),(3,MONDAY,52,52,68)]},
                  {'first':(2,MONDAY,40),'second':(3,MONDAY,41)})

    def test_v8_leave_cross_week_concurrent_same_request(self):
        from concurrent.futures import ThreadPoolExecutor
        friday, next_monday = '2026-11-27','2026-11-30'
        class Friday(datetime):
            @classmethod
            def now(cls,tz=None):
                return cls(2026,11,27,14,tzinfo=tz)
        import weekly_schedule
        self.week()
        with self.main.connect() as db:
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,due,day,staff_id,start) VALUES
                ('week-bridge',1,'確認驅蟲紀錄','admin:records',3,1,?,?,?,1,36)""",
                (friday,next_monday,friday))
            db.executemany("""INSERT INTO staff_daily_shifts VALUES
                (1,?,0,'09:00','11:00','09:30','10:00',0,1.25)""",
                [('2026-11-28',),('2026-11-29',)])
        url='/api/schedule/leave/1/'+friday
        body={'full_day':True,'intervals':[]}
        with patch.object(weekly_schedule,'datetime',Friday):
            version=self.request('POST',url+'/impact-preview',body).json()['preview_version']
            request={**body,'expected_preview':version,'disposition':'auto'}
            with ThreadPoolExecutor(max_workers=2) as pool:
                outcome=list(pool.map(lambda _:self.request('PUT',url,request).json()['changed'],range(2)))
        self.assertCountEqual(outcome,[True,False])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute("""SELECT staff_id,day,start FROM weekly_tasks
                                                WHERE task_id='week-bridge'""").fetchone()),(1,next_monday,36))
            self.assertEqual(db.execute('SELECT count(*) FROM staff_leave_history').fetchone()[0],1)

    def test_v8_leave_pool_preserves_task_and_unaffected_assignment(self):
        self.week()
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,day,staff_id,start,note)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,'保留照護資訊')""",
                [('v8-pool',MONDAY,MONDAY,36),('v8-keep',MONDAY,MONDAY,37)])
        url='/api/schedule/leave/1/'+MONDAY
        body={'full_day':False,'intervals':[['09:00','09:15']]}
        preview=self.request('POST',url+'/impact-preview',body).json()
        self.request('PUT',url,{**body,'expected_preview':preview['preview_version'],'disposition':'pool'})
        with self.main.connect() as db:
            actual=[tuple(r) for r in db.execute("""SELECT task_id,staff_id,day,start,note FROM weekly_tasks
                WHERE task_id IN ('v8-pool','v8-keep') ORDER BY task_id""")]
        self.assertEqual(actual,[('v8-keep',1,MONDAY,37,'保留照護資訊'),
                                 ('v8-pool',None,None,None,'保留照護資訊')])

    def test_preview_multiperiod_leave_transaction_and_conflict(self):
        self.week()
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state,locked)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,?,1,?,'pending',?)""",[
                ('leave-first',MONDAY,MONDAY,MONDAY,36,1),
                ('leave-boundary',MONDAY,MONDAY,MONDAY,37,0),
                ('leave-second',MONDAY,MONDAY,MONDAY,40,0),
                ('leave-other-date',TUESDAY,TUESDAY,TUESDAY,36,0),
            ])
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES ('leave-probe',1,'確認驅蟲紀錄','admin:records',3,1,?,?)""",(MONDAY,MONDAY))
        def snap():
            with self.main.connect() as db:return tuple(db.iterdump())
        def select(sql):
            with self.main.connect() as db:return [tuple(r) for r in db.execute(sql)]
        endpoint='/api/schedule/leave/1/'+MONDAY
        body={'full_day':False,'intervals':[['10:00','10:15'],['09:00','09:15']]}
        before=snap()
        # Read-only validation, boundaries, non-overlapping intervals and RBAC.
        for invalid in (
            {'full_day':True,'intervals':[['09:00','09:15']]},
            {'intervals':[['09:00','09:30'],['09:15','09:45']]},
            {'intervals':[['09:30','09:15']]},
            {'intervals':[['08:45','09:00']]},
            {'intervals':[['09:01','09:15']]},
            {'intervals':[['','09:15']]},
            {'intervals':[['10:45','11:15']]},
        ):
            with self.subTest(invalid=invalid):
                self.request('POST',endpoint+'/impact-preview',invalid,expected=422)
        self.request('POST',endpoint+'/impact-preview',body,headers=self.staff,expected=403)
        self.request('PUT',endpoint,body,headers=self.staff,expected=403)
        self.request('PUT',endpoint,body,expected=409)
        p=self.request('POST',endpoint+'/impact-preview',body).json()
        self.assertEqual(snap(),before)
        self.assertEqual(p['before_capacity_quarters'],5)
        self.assertEqual(p['after_capacity_quarters'],4)
        affected={t['task_id']:t for t in p['impact']['affected_tasks']}
        self.assertIn('SCHEDULE.LEAVE',affected['leave-first']['rule_ids'])
        self.assertIn('SCHEDULE.LEAVE',affected['leave-second']['rule_ids'])
        self.assertTrue(affected['leave-first']['fixed'])
        self.assertNotIn('leave-boundary',affected)
        self.assertNotIn('leave-other-date',affected)
        # A different intervening write invalidates the earlier preview.
        alt={'full_day':True,'intervals':[]}
        p_alt=self.request('POST',endpoint+'/impact-preview',alt).json()
        self.request('PUT',endpoint,{**alt,'expected_preview':p_alt['preview_version']})
        self.request('PUT',endpoint,{**body,'expected_preview':p['preview_version']},expected=409)
        p=self.request('POST',endpoint+'/impact-preview',body).json()
        tasks=select('SELECT task_id,staff_id,day,start,state,locked FROM weekly_tasks ORDER BY task_id')
        defaults=select('SELECT * FROM staff ORDER BY id')
        shifts=select('SELECT * FROM staff_daily_shifts')
        self.request('PUT',endpoint,{**body,'expected_preview':p['preview_version']})
        self.assertEqual(select('SELECT * FROM staff ORDER BY id'),defaults)
        self.assertEqual(select('SELECT * FROM staff_daily_shifts'),shifts)
        self.assertEqual(select('SELECT task_id,staff_id,day,start,state,locked FROM weekly_tasks ORDER BY task_id'),tasks)
        unchanged=snap()
        self.assertFalse(self.request('PUT',endpoint,{**body,'expected_preview':p['preview_version']}).json()['changed'])
        self.assertEqual(snap(),unchanged)
        week=self.request('GET',WEEK).json()
        by_day={(r['id'],r['day']):r for r in week['shifts']}
        self.assertEqual(by_day[1,MONDAY]['leave']['intervals'],[['09:00','09:15'],['10:00','10:15']])
        self.assertEqual(by_day[1,TUESDAY]['leave']['intervals'],[])
        self.assertEqual(by_day[1,MONDAY]['daily_capacity_hours'],1)
        impact=self.request('GET','/api/schedule/resource-impact').json()
        self.assertTrue({'leave-first','leave-second'}<={t['task_id'] for t in impact['affected_tasks']})
        place='/api/schedule/tasks/leave-probe/placement'
        proposed={'staff_id':1,'day':MONDAY,'start_time':'10:00','locked':True}
        p=self.request('POST',place+'-preview',proposed).json()
        self.assertIn('SCHEDULE.LEAVE',{b['rule_id'] for b in p['blockers']})
        self.request('PATCH',place,{**proposed,'expected_preview':p['preview_version']},expected=422)
        proposed['start_time']='10:15'
        p=self.request('POST',place+'-preview',proposed).json()
        self.assertTrue(p['application_available'],p)
        self.request('PATCH',place,{**proposed,'expected_preview':p['preview_version']})
        cancelled={'full_day':False,'intervals':[]}
        p=self.request('POST',endpoint+'/impact-preview',cancelled).json()
        self.request('PUT',endpoint,{**cancelled,'expected_preview':p['preview_version']})
        self.assertEqual(len(select('SELECT * FROM staff_leave_history')),3)
        current=self.request('GET','/api/schedule/resource-impact').json()
        self.assertFalse({'leave-first','leave-second'}&{t['task_id'] for t in current['affected_tasks']})

    def test_direct_multiperiod_leave_cas_idempotency_and_rollback(self):
        import sqlite3
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        endpoint='/api/schedule/leave/1/'+MONDAY
        def read_revision():
            return self.request('GET',WEEK).json()['leave_revision']
        def business():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        def counts():
            with self.main.connect() as db:
                return tuple(db.execute('SELECT COUNT(*) FROM '+t).fetchone()[0]
                             for t in ('staff_leave_history','weekly_events','weekly_plans'))
        def assignments():
            with self.main.connect() as db:
                return tuple(tuple(row) for row in db.execute('SELECT * FROM weekly_tasks ORDER BY task_id'))
        token=read_revision()
        before=business()
        tasks=assignments()
        start=counts()
        partial={'full_day':False,'intervals':[['09:00','09:15'],['10:00','10:15']]}
        other={'full_day':True,'intervals':[]}
        self.request('PUT',endpoint,{**partial,'expected_revision':token},headers=self.staff,expected=403)
        self.request('PUT',endpoint,{**partial,'intervals':[['09:00','09:30'],['09:15','09:45']],
                                     'expected_revision':token},expected=422)
        self.assertEqual(business(),before)
        barrier=Barrier(2)
        def send(body):
            barrier.wait(timeout=10)
            return self.client.put(endpoint,json={**body,'expected_revision':token},headers=self.manager)
        with ThreadPoolExecutor(max_workers=2) as pool:
            first,second=pool.submit(send,partial),pool.submit(send,other)
            a,b=first.result(timeout=30),second.result(timeout=30)
        self.assertEqual(sorted([a.status_code,b.status_code]),[200,409])
        winner=partial if a.status_code==200 else other
        loser=other if a.status_code==200 else partial
        self.assertEqual(counts(),(start[0]+1,start[1]+1,start[2]))
        self.assertEqual(assignments(),tasks)
        unchanged=business()
        self.assertFalse(self.request('PUT',endpoint,{**winner,'expected_revision':token}).json()['changed'])
        self.assertEqual(business(),unchanged)
        self.request('PUT',endpoint,{**loser,'expected_revision':token},expected=409)
        self.assertEqual(business(),unchanged)
        new_token=read_revision()
        # Inject a real SQLite statement failure after the leave and history
        # writes. The enclosing transaction must roll back all three writes.
        with self.main.connect() as db:
            db.execute("""CREATE TRIGGER reject_leave_event BEFORE INSERT ON weekly_events
                WHEN NEW.event='leave' BEGIN SELECT RAISE(ABORT,'injected event failure'); END""")
        before=business()
        with self.assertRaises(sqlite3.IntegrityError):
            self.client.put(endpoint,json={**loser,'expected_revision':new_token},headers=self.manager)
        self.assertEqual(business(),before)
        with self.main.connect() as db:
            db.execute('DROP TRIGGER reject_leave_event')
        self.request('PUT',endpoint,{**loser,'expected_revision':new_token})
        self.assertEqual(counts(),(start[0]+2,start[1]+2,start[2]))
        current=self.request('GET',WEEK).json()
        row=next(r for r in current['shifts'] if r['id']==1 and r['day']==MONDAY)
        self.assertEqual(row['leave'],loser)
        self.request('PUT',endpoint,{'full_day':False,'intervals':[],
                                     'expected_revision':current['leave_revision']})
        self.assertEqual(counts(),(start[0]+3,start[1]+3,start[2]))
        self.assertEqual(assignments(),tasks)

    def test_p17_resource_impact_shift_capacity_and_candidate_scope(self):
        self.week()
        # Two unfinished work items and a completed item occupy three quarters.
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state,locked)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,?,1,?,?,?)""",[
                ('p17-pending',MONDAY,MONDAY,MONDAY,36,'pending',0),
                ('p17-started',MONDAY,MONDAY,MONDAY,37,'in_progress',1),
                ('p17-done',MONDAY,MONDAY,MONDAY,40,'done',1),
            ])
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES ('p17-urgent',1,'優先確認健康狀況','health:veterinary',0,4,?,?)""",(MONDAY,MONDAY))
        def snap():
            with self.main.connect() as db:return list(db.iterdump())
        shift='/api/schedule/shifts/1/'+MONDAY
        leave={'attending':False,'shift_start':'09:00','shift_end':'11:00','break_start':'09:30','break_end':'10:00',
               'available_hours':1.25,'scheduled_hours':0}
        before=snap()
        p=self.request('POST',shift+'/impact-preview',leave).json()
        self.assertEqual(snap(),before)
        self.assertEqual(p['before_daily'][0]['capacity_quarters'],5)
        row=p['impact']['daily'][0]
        self.assertEqual((row['capacity_quarters'],row['occupied_quarters'],row['remaining_quarters'],row['over_capacity_quarters'],row['completed_quarters']),(0,3,0,3,1))
        impacted={t['task_id']:t for t in p['impact']['affected_tasks']}
        self.assertEqual(set(impacted),{'p17-pending','p17-started'})
        self.assertEqual(set(impacted['p17-pending']['rule_ids']),{'SCHEDULE.ATTENDANCE','SCHEDULE.DAILY_CAPACITY'})
        self.assertTrue(impacted['p17-started']['fixed'])
        self.request('PUT',shift,{**leave,'expected_preview':p['preview_version']})
        current=self.request('GET','/api/schedule/resource-impact').json()
        self.assertTrue({'p17-pending','p17-started'}<={t['task_id'] for t in current['affected_tasks']})
        candidate=next(t for t in current['candidates'] if t['task_id']=='p17-urgent')
        opts={w['staff_id']:w for w in candidate['workers']}
        self.assertFalse(opts[1]['skill_qualified'])
        self.assertEqual(opts[1]['compatible_days'],[])
        self.assertTrue(opts[2]['skill_qualified'])
        self.assertIn(MONDAY,opts[2]['compatible_days'])
        restored=self.request('POST',shift+'/impact-preview',{**leave,'attending':True}).json()
        self.request('PUT',shift,{**leave,'attending':True,'expected_preview':restored['preview_version']})
        current=self.request('GET','/api/schedule/resource-impact').json()
        self.assertFalse({'p17-pending','p17-started'}&{t['task_id'] for t in current['affected_tasks']})
        print('P17_IMPACT_SHIFT_DEV capacity_quarters=5 occupied=3 deficit=3 completed_preserved=1 solver_calls=0')

    def test_p17_new_staff_impact_preview_and_create_are_version_bound(self):
        self.week()
        urgent=self.add('健康問題追蹤')
        body={'profile_id':1,'name':'P17 New Worker','skills':['health:veterinary'],'available_hours':4,
              'scheduled_hours':0,'attending':True,'weekly_hours':20,'shift_start':'09:00','shift_end':'11:00',
              'break_start':None,'break_end':None}
        def snap():
            with self.main.connect() as db:return list(db.iterdump())
        before=snap()
        self.request('POST','/api/schedule/staff/impact-preview',body,self.staff,403)
        p=self.request('POST','/api/schedule/staff/impact-preview',body).json()
        self.assertEqual(snap(),before)
        self.assertEqual(p['operation'],'add_staff')
        self.assertEqual(p['skills_added'],['health:veterinary'])
        self.assertEqual(p['before_daily'],[])
        candidate=next(t for t in p['impact']['candidates'] if t['task_id']==urgent)
        self.assertEqual(candidate['workers'][0]['compatible_days'],[MONDAY])
        url='/api/resources/staff?expected_preview='+p['preview_version']
        result=self.request('POST',url,body).json()
        after=snap()
        self.request('POST',url,body,expected=409)
        self.assertEqual(snap(),after)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT staff_id,event FROM weekly_events ORDER BY id DESC LIMIT 1').fetchone()[:],(result['id'],'staff_change'))
            self.assertIsNone(db.execute('SELECT staff_id FROM weekly_tasks WHERE task_id=?',(urgent,)).fetchone()[0])
        print('P17_IMPACT_NEW_STAFF_DEV readonly=1 candidate=1 duplicate_create_denied=1 unassigned_preserved=1')

    def test_p17_candidate_fragmentation_unknown_time_and_manual_repair(self):
        self.week()
        with self.main.connect() as db:
            # Worker 1 has windows [36,38), [40,44), capacity five
            # quarters. A one-quarter placement at 41 fragments the
            # second window; four remaining quarters do not fit length 3.
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state)
                VALUES ('p17-fragment',1,'確認驅蟲紀錄','admin:records',3,1,?,?,?,1,41,'pending')""",(MONDAY,MONDAY,MONDAY))
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES ('p17-fragment-probe',1,'確認疫苗紀錄','admin:records',0,3,?,?)""",(MONDAY,MONDAY))
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state)
                VALUES ('p17-other-conflict',1,'確認疫苗紀錄','admin:records',3,1,?,?,?,2,40,'pending')""",(TUESDAY,TUESDAY,TUESDAY))
        def snapshot():
            with self.main.connect() as db:return list(db.iterdump())
        def projection():
            before=snapshot()
            result=self.request('GET','/api/schedule/resource-impact').json()
            self.assertEqual(snapshot(),before)
            self.assertEqual(result['solver_calls'],0)
            candidate=next(t for t in result['candidates'] if t['task_id']=='p17-fragment-probe')
            return result,{w['staff_id']:w for w in candidate['workers']}
        with patch('ortools.sat.python.cp_model.CpSolver.solve',side_effect=AssertionError('impact invoked solver')):
            _,options=projection()
            self.assertEqual(options[1]['max_remaining_quarters'],4)
            self.assertTrue(options[1]['skill_qualified'])
            self.assertEqual(options[1]['compatible_days'],[])
            self.assertEqual(options[1]['unknown_time_days'],[])
            self.assertFalse(options[2]['skill_qualified'])
            self.assertEqual(options[2]['compatible_days'],[])
            # Imported/incomplete occupied interval is not a certified free slot.
            with self.main.connect() as db:
                db.execute("UPDATE weekly_tasks SET start=NULL WHERE task_id='p17-fragment'")
            unknown,options=projection()
            self.assertEqual(options[1]['max_remaining_quarters'],4)
            self.assertEqual(options[1]['compatible_days'],[])
            self.assertEqual(options[1]['unknown_time_days'],[MONDAY])
            self.assertEqual({t['task_id'] for t in unknown['affected_tasks']},{'p17-fragment','p17-other-conflict'})
            # Repair through existing authorized manual placement; only
            # the repaired conflict disappears, including after a fresh GET.
            self.place('p17-fragment',1,start='09:00',locked=False)
            repaired,options=projection()
            self.assertEqual({t['task_id'] for t in repaired['affected_tasks']},{'p17-other-conflict'})
            self.assertEqual(options[1]['compatible_days'],[MONDAY])
            self.assertEqual(options[1]['unknown_time_days'],[])
            scoped=self.request('GET','/api/schedule/resource-impact?staff_id=2&day='+TUESDAY).json()
            self.assertEqual(scoped['affected_tasks'],[t for t in repaired['affected_tasks'] if t['staff_id']==2 and t['day']==TUESDAY])
        print('P17_IMPACT_CANDIDATE_DEV fragmented_rejected=1 unknown_not_certified=1 manual_repair=1 unrelated_conflict_retained=1 solver_calls=0')

    def test_p17_staff_preview_preserves_daily_override_and_legacy_rejection(self):
        self.week()
        staff=self.request('GET','/api/resources/staff').json()[0]
        self.shift(staff=1,day=TUESDAY,attending=True,hours=1.25)
        proposed={**staff,'available_hours':0}
        url='/api/schedule/staff/1/impact-preview'
        p=self.request('POST',url,proposed).json()
        daily={d['day']:d for d in p['impact']['daily']}
        self.assertEqual(daily[MONDAY]['capacity_quarters'],0)
        self.assertEqual(daily[TUESDAY]['capacity_quarters'],5)
        self.assertEqual(next(d for d in p['before_daily'] if d['day']==MONDAY)['capacity_quarters'],5)
        # Existing legacy hard protection is still evaluated and is not
        # bypassed just because the new impact projection is read-only.
        with self.main.connect() as db:
            db.execute("""INSERT INTO assignment_snapshot(task_id,animal_id,staff_id,label,date,hours)
                VALUES ('p17-legacy',1,1,'確認驅蟲紀錄',?,.25)""",(self.main.WORK_DATE.isoformat(),))
        def snap():
            with self.main.connect() as db:return list(db.iterdump())
        before=snap()
        blocked=self.request('POST',url,{**proposed,'skills':[]}).json()
        self.assertIn('請先重新指派',blocked['write_blocker'])
        self.assertEqual(snap(),before)
        self.request('PUT','/api/resources/staff/1?expected_preview='+blocked['preview_version'],
                     {**proposed,'skills':[]},expected=409)
        self.assertEqual(snap(),before)
        print('P17_IMPACT_OVERRIDE_DEV default_zero=1 override_preserved=1 legacy_rejection=1 readonly=1')

    def test_p17_concurrent_staff_confirmations_are_atomic(self):
        from concurrent.futures import ThreadPoolExecutor
        self.week()
        workers=self.request('GET','/api/resources/staff').json()
        proposals=[{**w,'available_hours':0} for w in workers]
        previews=[self.request('POST',f"/api/schedule/staff/{w['id']}/impact-preview",w).json() for w in proposals]
        with self.main.connect() as db:
            before_tasks=[tuple(r) for r in db.execute('SELECT * FROM weekly_tasks ORDER BY task_id')]
            before_events=[tuple(r) for r in db.execute('SELECT id,staff_id,event FROM weekly_events ORDER BY id')]
        def write(pair):
            w,p=pair
            return self.client.put(f"/api/resources/staff/{w['id']}?expected_preview="+p['preview_version'],json=w,headers=self.manager).status_code
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(write,zip(proposals,previews)))
        self.assertEqual(sorted(results),[200,409])
        winner=proposals[results.index(200)]['id']
        loser=proposals[results.index(409)]['id']
        with self.main.connect() as db:
            self.assertEqual([tuple(r) for r in db.execute('SELECT * FROM weekly_tasks ORDER BY task_id')],before_tasks)
            events=[tuple(r) for r in db.execute('SELECT id,staff_id,event FROM weekly_events ORDER BY id')]
            self.assertEqual(events[:-1],before_events)
            self.assertEqual(events[-1][1:],(winner,'staff_change'))
            self.assertEqual(db.execute('SELECT available_hours FROM staff WHERE id=?',(winner,)).fetchone()[0],0)
            self.assertGreater(db.execute('SELECT available_hours FROM staff WHERE id=?',(loser,)).fetchone()[0],0)
        print('P17_IMPACT_CONCURRENT_DEV one_commit=1 one_stale=1 event_once=1 assignments_preserved=1')

    def test_p17_composite_multistaff_multiday_projection_equivalence(self):
        # Compare real HTTP projections on identical committed resource states.
        # Source-informed development fixture, not independent workload certification.
        self.week()
        future='2026-12-07'
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state,locked)
                VALUES (?,1,?,?,3,1,?,?,?,?,?,?,?)""",[
                ('x04-admin-now','確認驅蟲紀錄','admin:records',MONDAY,MONDAY,MONDAY,1,36,'pending',0),
                ('x04-admin-fixed','確認疫苗紀錄','admin:records',future,future,future,1,36,'pending',1),
                ('x04-admin-done','確認疫苗紀錄','admin:records',MONDAY,MONDAY,MONDAY,1,40,'done',1),
                ('x04-vet-next','優先確認健康狀況','health:veterinary',TUESDAY,TUESDAY,TUESDAY,2,36,'in_progress',1),
            ])
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,1,?,?,0,1,?,?)""",[
                ('x04-candidate-admin','確認疫苗紀錄','admin:records',MONDAY,TUESDAY),
                ('x04-candidate-vet','優先確認健康狀況','health:veterinary',MONDAY,TUESDAY),
            ])
        def snapshot():
            with self.main.connect() as db:return list(db.iterdump())
        def assignments():
            with self.main.connect() as db:return [tuple(r) for r in db.execute('SELECT * FROM weekly_tasks ORDER BY task_id')]
        endpoint='/api/schedule/resource-impact'
        original=assignments()
        measurements=[]
        def compare(stage):
            before=snapshot()
            full=self.request('GET',endpoint).json()
            self.assertIn(future,full['analysis_days'])
            self.assertEqual(full['solver_calls'],0)
            scoped=[]
            for staff in (1,2):
                part=self.request('GET',endpoint+f'?staff_id={staff}').json()
                scoped.append(part)
                self.assertEqual(part['solver_calls'],0)
                for field in ('daily','affected_tasks'):
                    self.assertEqual(part[field],[row for row in full[field] if row['staff_id']==staff and row['day'] in part['analysis_days']],(stage,staff,field))
                full_urgent={row['task_id']:row for row in full['candidates']}
                part_urgent={row['task_id']:row for row in part['candidates'] if row['priority']==0}
                self.assertEqual(set(part_urgent),set(full_urgent))
                for tid,row in full_urgent.items():
                    self.assertEqual(part_urgent[tid],{**row,'workers':[w for w in row['workers'] if w['staff_id']==staff]})
                for day in (MONDAY,TUESDAY,future):
                    exact=self.request('GET',endpoint+f'?staff_id={staff}&day={day}').json()
                    self.assertEqual(exact['solver_calls'],0)
                    for field in ('daily','affected_tasks'):
                        self.assertEqual(exact[field],[row for row in full[field] if row['staff_id']==staff and row['day']==day],(stage,staff,day,field))
            self.assertEqual(sum(p['checked_assignment_count'] for p in scoped),full['checked_assignment_count'])
            self.assertEqual(snapshot(),before)
            measurements.append({'stage':stage,'full_ms':full['elapsed_ms'],
                'scoped_ms':[p['elapsed_ms'] for p in scoped],
                'full_assignment_checks':full['checked_assignment_count'],
                'scoped_assignment_checks':[p['checked_assignment_count'] for p in scoped],
                'full_urgent_candidate_checks':full['candidate_checks'],
                'scoped_all_candidate_checks':[p['candidate_checks'] for p in scoped]})
            return {row['task_id']:row for row in full['affected_tasks']}
        with patch('ortools.sat.python.cp_model.CpSolver.solve',side_effect=AssertionError('impact invoked solver')):
            baseline=compare('baseline')
            self.assertFalse({'x04-admin-now','x04-admin-fixed','x04-vet-next'} & set(baseline))
            worker=next(w for w in self.request('GET','/api/resources/staff').json() if w['id']==1)
            proposed={**worker,'skills':['health:observation'],'available_hours':0}
            before=snapshot()
            preview=self.request('POST','/api/schedule/staff/1/impact-preview',proposed).json()
            self.assertEqual(snapshot(),before)
            self.assertIsNone(preview['write_blocker'])
            self.request('PUT','/api/resources/staff/1?expected_preview='+preview['preview_version'],proposed)
            leave={'attending':False,'shift_start':'09:00','shift_end':'11:00','break_start':'09:30',
                   'break_end':'10:00','available_hours':1,'scheduled_hours':0}
            shift='/api/schedule/shifts/2/'+TUESDAY
            before=snapshot()
            preview=self.request('POST',shift+'/impact-preview',leave).json()
            self.assertEqual(snapshot(),before)
            self.request('PUT',shift,{**leave,'expected_preview':preview['preview_version']})
            changed=compare('composite')
            for tid in ('x04-admin-now','x04-admin-fixed'):
                self.assertTrue({'SCHEDULE.SKILL','SCHEDULE.DAILY_CAPACITY'}<=set(changed[tid]['rule_ids']))
            self.assertTrue({'SCHEDULE.ATTENDANCE','SCHEDULE.DAILY_CAPACITY'}<=set(changed['x04-vet-next']['rule_ids']))
            self.assertTrue(changed['x04-admin-fixed']['fixed'])
            self.assertTrue(changed['x04-vet-next']['fixed'])
            self.assertNotIn('x04-admin-done',changed)
            self.assertEqual(assignments(),original)
            restore=self.request('POST','/api/schedule/staff/1/impact-preview',worker).json()
            self.request('PUT','/api/resources/staff/1?expected_preview='+restore['preview_version'],worker)
            restored={**leave,'attending':True}
            restore=self.request('POST',shift+'/impact-preview',restored).json()
            self.request('PUT',shift,{**restored,'expected_preview':restore['preview_version']})
            self.assertEqual(compare('restored'),baseline)
            self.assertEqual(assignments(),original)
        print('P17_X04_COMPOSITE_DEV '+json.dumps({'staff':2,'exact_dates':3,'states':3,'solver_calls':0,'measurements':measurements},sort_keys=True))

    def test_paused_local_scheduling_rejects_preview_and_chat_without_writes(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        from chat_extensions import schedule_options
        # The fixture swaps main.DB after the application router was mounted.
        # Initialize the same schema mount() creates, before the read-only snapshot.
        with self.main.connect() as db:
            chat_agent.migrate(db)
        with self.main.connect() as db:
            before=list(db.iterdump())
        with patch.dict('os.environ', {'SHELTER_ENABLE_LOCAL_SCHEDULING':'0'}), patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            self.request('POST',PREVIEW+'&strategy=local',expected=409)
            result=self.request('POST','/api/agent/chat',{'session_id':uuid4().hex,'question':'預覽重新排程 今天 局部'}).json()
            self.assertNotIn('schedule_preview',result['turns'][0])
            self.assertEqual(result['turns'][0]['clarification']['code'],'SCHEDULE_OPTIONS_REQUIRED')
            self.assertEqual(schedule_options('預覽重新排程 今天',date.fromisoformat(MONDAY),allow_local=False)['strategy'],'global')
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)

    def test_local_no_plan_http_contract(self):
        # Real HTTP and SQLite, no solver substitution. A known empty schedule
        # fixture uses a seeded watermark; this does not test global apply.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET is_active=0 WHERE id=1")
        def snapshot():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        self.week()
        before=snapshot()
        missing=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(missing['solver_status'],'UNKNOWN')
        self.assertEqual(missing['rescheduling']['fallback_reason'],'missing_applied_baseline')
        self.assertEqual(missing['rescheduling']['solver_attempts'],[])
        self.assertIsNone(missing['plan_id'])
        self.assertEqual(missing['changes'],[])
        self.assertEqual(snapshot(),before)
        with self.main.connect() as db:
            event=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',
                       (MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
        endpoint='/api/schedule/leave/1/'+MONDAY
        body={'full_day':False,'intervals':[['10:00','10:15']]}
        rev=self.week()['leave_revision']
        self.request('PUT',endpoint,{**body,'expected_revision':rev})
        before=snapshot()
        noop=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(noop['solver_status'],'NO_CHANGE',noop)
        self.assertTrue(noop['rescheduling']['no_change'])
        self.assertEqual(noop['rescheduling']['solver_attempts'],[])
        self.assertIsNone(noop['plan_id'])
        self.assertEqual(noop['changes'],[])
        self.assertEqual(snapshot(),before)

        # Cancellation also releases capacity without invoking a solver or
        # changing placements, and a repeated preview stays read-only.
        rev=self.week()['leave_revision']
        self.request('PUT',endpoint,{'full_day':False,'intervals':[],'expected_revision':rev})
        before=snapshot()
        for _ in range(2):
            cancelled=self.request('POST',PREVIEW+'&strategy=local').json()
            self.assertEqual(cancelled['solver_status'],'NO_CHANGE',cancelled)
            self.assertIsNone(cancelled['plan_id'])
            self.assertEqual(cancelled['rescheduling']['solver_attempts'],[])
            self.assertEqual(snapshot(),before)

    def test_local_does_not_requeue_unrelated_historical_followup(self):
        # The historical task belongs to an active animal. The local leave
        # request has no new conflict; only explicit global optimization may
        # use the legacy overdue carry-forward behavior.
        self.week()
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,day,staff_id,start)
                VALUES ('followup:past',1,'健康問題追蹤','health:veterinary',0,4,'2026-11-22','2026-11-22',2,40)""")
            event=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',
                       (MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
        rev=self.week()['leave_revision']
        self.request('PUT','/api/schedule/leave/1/'+MONDAY,{
            'full_day':False,'intervals':[['10:00','10:15']],'expected_revision':rev})
        with self.main.connect() as db:
            before=tuple(db.iterdump())
        plan=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(plan['solver_status'],'NO_CHANGE',plan)
        self.assertEqual(plan['rescheduling']['solver_attempts'],[])
        self.assertIsNone(plan['plan_id'])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.iterdump()),before)
            self.assertIsNone(db.execute("SELECT 1 FROM weekly_tasks WHERE task_id='carry:followup:past'").fetchone())

    def test_local_preview_rejects_concurrent_baseline_and_revision_change(self):
        # Real HTTP/SQLite with a controlled interleaving at the actual
        # read-only conflict checker, not a substitute for a CP-SAT test.
        import weekly_schedule
        with self.main.connect() as db:
            db.execute('UPDATE animals SET is_active=0 WHERE id=1')
            db.execute("INSERT INTO weekly_events(staff_id,event,shift_day) VALUES (1,'leave',?)",(MONDAY,))
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',
                       (MONDAY,0,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
        self.week()
        actual=weekly_schedule.current_conflicts
        for kind in ('watermark','revision','baseline_body'):
            with self.subTest(kind=kind):
                def interleave(*args,**kwargs):
                    result=actual(*args,**kwargs)
                    with self.main.connect() as db:
                        if kind=='watermark':
                            db.execute('UPDATE weekly_applied SET event_id=(SELECT MAX(id) FROM weekly_events) WHERE week=?',(MONDAY,))
                        elif kind=='baseline_body':
                            db.execute("UPDATE weekly_applied SET body=? WHERE week=?",(json.dumps({'changes':[]}),MONDAY))
                        else:
                            db.execute("INSERT INTO weekly_events(staff_id,event,shift_day) VALUES (1,'leave',?)",(MONDAY,))
                    return result
                with patch.object(weekly_schedule,'current_conflicts',side_effect=interleave) as check:
                    self.request('POST',PREVIEW+'&strategy=local',expected=409)
                self.assertEqual(check.call_count,1)
                with self.main.connect() as db:
                    self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_plans').fetchone()[0],0)

    def test_local_apply_rejects_stale_or_legacy_watermark(self):
        # Seed a proposal solely to exercise the real HTTP apply transaction.
        # This is not evidence of a solver-generated feasible proposal.
        self.week()
        with self.main.connect() as db:
            db.execute("INSERT INTO weekly_events(staff_id,event,shift_day) VALUES (1,'leave',?)",(MONDAY,))
            event=db.execute('SELECT MAX(id) FROM weekly_events').fetchone()[0]
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',
                       (MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
        revision=self.week()['leave_revision']
        proposal={'strategy':'local','status':'FEASIBLE','changes':[], 'days':self.week()['days']}
        import hashlib
        with self.main.connect() as db:
            baseline=dict(db.execute('SELECT * FROM weekly_applied WHERE week=?',(MONDAY,)).fetchone())
        digest=hashlib.sha256(json.dumps(baseline,sort_keys=True).encode()).hexdigest()
        for plan_id, body in (('legacy-local',proposal),
                ('stale-local',dict(proposal,local_event_baseline=0,local_baseline_digest=digest)),
                ('legacy-digest',dict(proposal,local_event_baseline=event)),
                ('stale-body',dict(proposal,local_event_baseline=event,local_baseline_digest='0'*64))):
            with self.subTest(plan_id=plan_id):
                with self.main.connect() as db:
                    db.execute('INSERT INTO weekly_plans VALUES (?,?,?,?)',(plan_id,MONDAY,revision,json.dumps(body)))
                    before=tuple(db.iterdump())
                self.request('POST','/api/schedule/apply/'+plan_id,headers=self.staff,expected=403)
                self.request('POST','/api/schedule/apply/'+plan_id,expected=409)
                with self.main.connect() as db:
                    self.assertEqual(tuple(db.iterdump()),before)

    def test_local_task_event_provenance_and_additive_rollback(self):
        import sqlite3
        from weekly_schema import ensure_task_event_id
        with sqlite3.connect(':memory:') as db:
            db.execute('CREATE TABLE weekly_events(id INTEGER PRIMARY KEY, animal_id INTEGER, event TEXT)')
            db.execute("INSERT INTO weekly_events VALUES (1,1,'task_created')")
            db.commit()
            db.execute('BEGIN')
            ensure_task_event_id(db)
            db.rollback()
            self.assertNotIn('task_id',{r[1] for r in db.execute('PRAGMA table_info(weekly_events)')})
            for _ in range(2):
                ensure_task_event_id(db)
            self.assertEqual(db.execute('SELECT * FROM weekly_events').fetchone(),(1,1,'task_created',None))
        tid=self.add('確認驅蟲紀錄',priority=3)
        self.assertEqual(self.add('確認驅蟲紀錄',priority=1),tid)
        self.place(tid,1,locked=False)
        self.request('PATCH',f'/api/schedule/tasks/{tid}/placement',
                     {'staff_id':None,'day':None,'start_time':None,'locked':False})
        with self.main.connect() as db:
            events=[tuple(r) for r in db.execute('SELECT animal_id,event,task_id FROM weekly_events WHERE task_id=? ORDER BY id',(tid,))]
            self.assertIn(events[0][1],('task_created','task_updated'))
            self.assertEqual(events[-2:],[(1,'task_updated',tid),(1,'task_unassigned',tid)])
            self.assertTrue(all(aid==1 and key==tid for aid,_,key in events))

    def test_local_task_state_events_provenance_and_no_unrelated_start_repair(self):
        self.week()
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date) VALUES (1,'general','2026-11-01','2027-11-01')")
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,?,0)""",
                [(tid,MONDAY,TUESDAY,MONDAY,start) for tid,start in [('state-a',36),('state-b',40)]])
            event=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',(MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
        url='/api/schedule/tasks/state-a'
        self.request('POST',url+'/event',{'event':'start'})
        with self.main.connect() as db:
            snapshot=tuple(db.iterdump())
        result=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(result['solver_status'],'NO_CHANGE',result)
        self.assertEqual(result['rescheduling']['exact_event_task_ids'],['state-a'])
        self.assertEqual(result['rescheduling']['solver_attempts'],[])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.iterdump()),snapshot)
        self.request('POST',url+'/event',{'event':'reset_start'})
        self.request('POST',url+'/event',{'event':'delay','earliest':TUESDAY})
        self.request('PATCH',url+'/placement',{'staff_id':None,'day':None,'start_time':None,'locked':False})
        with self.main.connect() as db:
            events=[tuple(r) for r in db.execute('SELECT event,task_id FROM weekly_events WHERE id>? ORDER BY id',(event,))]
            self.assertEqual(events,[('start','state-a'),('task_start_reset','state-a'),('delay','state-a'),('task_unassigned','state-a')])
            self.assertEqual(tuple(db.execute("SELECT state,staff_id,day,start FROM weekly_tasks WHERE task_id='state-b'").fetchone()),('pending',1,MONDAY,40))

    def test_local_applied_backlog_snapshot_and_no_change(self):
        # Seed a plan to exercise actual apply/SQLite and a no-solver L0 path.
        # This is NOT a CP-SAT-generated proposal or a solver acceptance test.
        self.week()
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES ('old-backlog',1,'確認驅蟲紀錄','admin:records',3,1,?,?)""",(MONDAY,MONDAY))
        week=self.week()
        proposal={'strategy':'global','status':'FEASIBLE','changes':[], 'days':week['days']}
        with self.main.connect() as db:
            db.execute('INSERT INTO weekly_plans VALUES (?,?,?,?)',('seed-backlog',MONDAY,week['leave_revision'],json.dumps(proposal)))
        self.request('POST','/api/schedule/apply/seed-backlog')
        with self.main.connect() as db:
            saved=json.loads(db.execute('SELECT body FROM weekly_applied WHERE week=?',(MONDAY,)).fetchone()[0])
            self.assertEqual(set(saved['backlog_snapshot']),{'old-backlog'})
            self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_plans WHERE plan_id='seed-backlog'").fetchone()[0],0)
        self.request('POST','/api/schedule/apply/seed-backlog',expected=409)
        rev=self.week()['leave_revision']
        self.request('PUT','/api/schedule/leave/1/'+MONDAY,{
            'full_day':False,'intervals':[['10:00','10:15']],'expected_revision':rev})
        with self.main.connect() as db:
            before=tuple(db.iterdump())
        result=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(result['solver_status'],'NO_CHANGE',result)
        self.assertEqual(result['rescheduling']['preserved_backlog_task_ids'],['old-backlog'])
        self.assertEqual(result['rescheduling']['quality']['pending_count'],1)
        self.assertEqual(result['rescheduling']['quality']['assigned_count'],0)
        self.assertIsNone(result['plan_id'])
        self.assertEqual(result['rescheduling']['solver_attempts'],[])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.iterdump()),before)

    def test_local_cross_window_watermark_isolation(self):
        # Two overlapping rolling windows. A leave in B but outside A must
        # not be acknowledged for B when A is independently applied.
        self.week()
        outside='2026-11-30'
        b_days=self.request('GET','/api/schedule/week?week='+TUESDAY+'&rolling=true').json()['days']
        self.assertIn(outside,b_days)
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date) VALUES (1,'general','2026-11-01','2027-11-01')")
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES ('cross-window',1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,36,1)""",(outside,outside,outside))
            event=db.execute('SELECT MAX(id) FROM weekly_events').fetchone()[0]
            for start in (MONDAY,TUESDAY):
                db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',(start,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
        revision=self.week()['leave_revision']
        self.request('PUT','/api/schedule/leave/1/'+outside,
                     {'full_day':True,'intervals':[],'expected_revision':revision})
        week=self.week()
        before_a=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(before_a['solver_status'],'NO_CHANGE',before_a)
        proposal={'strategy':'global','status':'FEASIBLE','changes':[],'days':week['days']}
        with self.main.connect() as db:
            db.execute('INSERT INTO weekly_plans VALUES (?,?,?,?)',('cross-a',MONDAY,week['leave_revision'],json.dumps(proposal)))
        self.request('POST','/api/schedule/apply/cross-a')
        with self.main.connect() as db:
            marks={r['week']:r['event_id'] for r in db.execute('SELECT week,event_id FROM weekly_applied')}
            self.assertGreater(marks[MONDAY],event)
            self.assertEqual(marks[TUESDAY],event)
            before=tuple(db.iterdump())
        result=self.request('POST','/api/schedule/preview?week='+TUESDAY+'&rolling=true&strategy=local').json()
        self.assertEqual(result['solver_status'],'UNKNOWN',result)
        self.assertIsNone(result['plan_id'])
        self.assertEqual(result['rescheduling']['fallback_reason'],'fixed_or_nonmovable_conflict')
        self.assertIn('cross-window',result['rescheduling']['unresolved_task_ids'])
        self.assertEqual(result['rescheduling']['solver_attempts'],[])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.iterdump()),before)

    def test_schedule_apply_validates_full_window_and_rejects_forged_unlock(self):
        self.week()
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date) VALUES (1,'general','2026-11-01','2027-11-01')")
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES ('locked-boundary',1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,36,1)""",(MONDAY,MONDAY,MONDAY))
        week=self.week()
        proposal={'strategy':'global','status':'FEASIBLE','changes':[],'days':week['days']}
        change={'task_id':'locked-boundary','before':[1,MONDAY,36],'after':[1,MONDAY,37],'reason':None,'unlock_lunch':True}
        for key,body in [('fake-unlock',dict(proposal,changes=[change])),
                         ('wrong-window',dict(proposal,days=[TUESDAY]))]:
            with self.subTest(key=key):
                with self.main.connect() as db:
                    db.execute('INSERT INTO weekly_plans VALUES (?,?,?,?)',(key,MONDAY,week['leave_revision'],json.dumps(body)))
                    before=tuple(db.iterdump())
                self.request('POST','/api/schedule/apply/'+key,expected=409)
                with self.main.connect() as db:
                    self.assertEqual(tuple(db.iterdump()),before)
        self.request('PUT','/api/schedule/leave/1/'+MONDAY,
                     {'full_day':True,'intervals':[],'expected_revision':week['leave_revision']})
        revision=self.week()['leave_revision']
        with self.main.connect() as db:
            db.execute('INSERT INTO weekly_plans VALUES (?,?,?,?)',('invalid-empty',MONDAY,revision,json.dumps(proposal)))
            before=tuple(db.iterdump())
        self.request('POST','/api/schedule/apply/invalid-empty',expected=409)
        with self.main.connect() as db:
            self.assertEqual(tuple(db.iterdump()),before)

    def test_local_seeded_apply_rollback_competing_plans_and_replay(self):
        """Actual HTTP/SQLite apply; seeded feasible swap, not a solver proof."""
        import hashlib
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        self.week()
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date) VALUES (1,'general','2026-11-01','2027-11-01')")
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,?,0)""",
                [(tid,MONDAY,MONDAY,MONDAY,start) for tid,start in [('swap-a',36),('swap-b',40)]])
            event=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',
                       (MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
            baseline=dict(db.execute('SELECT * FROM weekly_applied WHERE week=?',(MONDAY,)).fetchone())
        week=self.week()
        digest=hashlib.sha256(json.dumps(baseline,sort_keys=True).encode()).hexdigest()
        changes=[{'task_id':tid,'before':[1,MONDAY,before],'after':[1,MONDAY,after],'reason':None}
                 for tid,before,after in [('swap-a',36,40),('swap-b',40,36)]]
        proposal={'strategy':'local','status':'FEASIBLE','changes':changes,'days':week['days'],
                  'local_event_baseline':event,'local_baseline_digest':digest}
        with self.main.connect() as db:
            db.executemany('INSERT INTO weekly_plans VALUES (?,?,?,?)',
                           [(key,MONDAY,week['leave_revision'],json.dumps(proposal)) for key in ('swap-first','swap-other')])
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(r) for r in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_reports','weekly_plans','weekly_applied')}
        before=snapshot()
        self.request('POST','/api/schedule/apply/swap-first',headers=self.staff,expected=403)
        self.assertEqual(snapshot(),before)
        # Abort at final business write, after both simultaneous placements.
        with self.main.connect() as db:
            db.execute("""CREATE TRIGGER fixture_round6_apply_failure BEFORE INSERT ON weekly_applied
                          BEGIN SELECT RAISE(ABORT,'fixture rollback'); END""")
        try:
            with TestClient(self.main.app,raise_server_exceptions=False) as client:
                response=client.post('/api/schedule/apply/swap-first',headers=self.manager)
            self.assertEqual(response.status_code,500,response.text)
            self.assertEqual(snapshot(),before)
        finally:
            with self.main.connect() as db:
                db.execute('DROP TRIGGER fixture_round6_apply_failure')
        barrier=Barrier(2,timeout=10)
        def submit(key):
            barrier.wait()
            return key,self.client.post('/api/schedule/apply/'+key,headers=self.manager).status_code
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(submit,key) for key in ('swap-first','swap-other')]
            outcomes=dict(f.result(timeout=15) for f in futures)
        self.assertEqual(sorted(outcomes.values()),[200,409],outcomes)
        with self.main.connect() as db:
            placements={r[0]:tuple(r)[1:] for r in db.execute("SELECT task_id,staff_id,day,start,locked FROM weekly_tasks WHERE task_id LIKE 'swap-%'")}
            self.assertEqual(placements,{'swap-a':(1,MONDAY,40,0),'swap-b':(1,MONDAY,36,0)})
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_plans').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT event_id FROM weekly_applied WHERE week=?',(MONDAY,)).fetchone()[0],event)
        after=snapshot()
        for key in outcomes:
            self.request('POST','/api/schedule/apply/'+key,expected=409)
            self.assertEqual(snapshot(),after)

    def test_local_fixed_earliest_no_solver_no_plan(self):
        self.week()
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date) VALUES (1,'general','2026-11-01','2027-11-01')")
            db.execute("UPDATE weekly_tasks SET state='cancelled'")
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,staff_id,day,start,locked)
                VALUES ('fixed-too-early',1,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,36,1)""",(TUESDAY,TUESDAY,MONDAY))
            event=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
            db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',(MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
            before=tuple(db.iterdump())
        result=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(result['solver_status'],'UNKNOWN',result)
        self.assertIsNone(result['plan_id'])
        self.assertEqual(result['changes'],[])
        self.assertEqual(result['rescheduling']['solver_attempts'],[])
        self.assertEqual(result['rescheduling']['fallback_reason'],'fixed_or_nonmovable_conflict')
        self.assertIn('fixed-too-early',result['rescheduling']['unresolved_task_ids'])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.iterdump()),before)
        self.place('fixed-too-early',1,day=TUESDAY,locked=True)
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute("SELECT day,earliest,locked FROM weekly_tasks WHERE task_id='fixed-too-early'").fetchone()),(TUESDAY,TUESDAY,1))

    def test_local_preview_requires_baseline_and_preserves_revision_contract(self):
        task=self.add('確認驅蟲紀錄')
        self.place(task,1,locked=False)
        first=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(first['rescheduling']['scope'],'local',first)
        self.assertEqual(first['rescheduling']['fallback_reason'],'missing_applied_baseline')
        self.assertEqual(first['solver_status'],'UNKNOWN')
        self.assertIsNone(first['plan_id'])
        self.assertEqual(first['rescheduling']['solver_attempts'],[])
        explicit=self.request('POST',PREVIEW+'&strategy=global').json()
        self.assertEqual(explicit['rescheduling']['scope'],'global')
        self.assertIn(explicit['solver_status'],('OPTIMAL','FEASIBLE'))
        self.request('POST','/api/schedule/apply/'+explicit['plan_id'])
        self.shift()
        plan=self.request('POST',PREVIEW+'&strategy=local').json()
        self.assertEqual(plan['rescheduling']['scope'],'local')
        self.assertFalse(any(a['scope']=='global' for a in plan['rescheduling']['solver_attempts']))
        if plan['solver_status']=='FEASIBLE':
            self.assertIsNotNone(plan['plan_id'])
        else:
            self.assertIn(plan['solver_status'],('UNKNOWN','NO_CHANGE'))
            self.assertIsNone(plan['plan_id'])
            plan=self.request('POST',PREVIEW+'&strategy=global').json()
            self.assertEqual(plan['rescheduling']['scope'],'global')
            self.assertIn(plan['solver_status'],('OPTIMAL','FEASIBLE'))
        self.shift(attending=True)
        self.request('POST','/api/schedule/apply/'+plan['plan_id'],expected=409)

    def test_local_and_global_share_fixture_and_report_actual_quality(self):
        task=self.add('確認驅蟲紀錄')
        self.place(task,1,locked=False)
        first=self.request('POST',PREVIEW).json()
        self.request('POST','/api/schedule/apply/'+first['plan_id'])
        self.shift(attending=False)
        baseline=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        local=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=6').json()
        for p in (baseline,local):
            self.assertEqual(p['rescheduling']['requested_solver_budget_seconds'],6)
            q=p['rescheduling']['quality']
            self.assertEqual(sum(x['total'] for x in q['priority_counts'].values()),q['pending_count'])
            self.assertEqual(sum(x['assigned'] for x in q['priority_counts'].values()),q['assigned_count'])
            self.assertLessEqual(q['changed_placement_count'],q['original_placement_count'])
            self.assertGreaterEqual(p['rescheduling']['elapsed_ms'],0)
            if p['plan_id']:
                self.assertTrue(p['rescheduling']['solver_attempts'])
        self.assertEqual(baseline['rescheduling']['quality']['pending_count'],local['rescheduling']['quality']['pending_count'])
        self.assertEqual(local['rescheduling']['scope'],'local')
        self.assertFalse(any(a['scope']=='global' for a in local['rescheduling']['solver_attempts']))
        if local['plan_id']:
            self.assertEqual(local['rescheduling']['quality']['late_assigned_count'],0)
            self.assertEqual(local['rescheduling']['quality']['pending_count'],local['rescheduling']['quality']['assigned_count'])
        else:
            self.assertIn(local['solver_status'],('UNKNOWN','NO_CHANGE'))
            self.assertEqual(local['changes'],[])
        print('CORE_PAIRED_LOCAL '+json.dumps({'global':baseline['rescheduling'],'local':local['rescheduling']},ensure_ascii=False))
        self.request('POST',PREVIEW+'&solver_budget_seconds=0',expected=422)

    def test_local_success_freezes_unaffected_animal_placement(self):
        # Two active animals; future vaccine due dates exclude generated work
        # from the test week. No mocked solver or placement validator.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                VALUES (2,'Second local fixture','dog','healthy','yes','yes','yes','2026-11-01')""")
            db.executemany("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (?,'general','2026-11-01','2027-11-01')""",[(1,),(2,)])
        affected=self.add('確認驅蟲紀錄',priority=3,animal=1)
        preserved=self.add('確認驅蟲紀錄',priority=3,animal=2)
        first=self.request('POST',PREVIEW).json()
        self.request('POST','/api/schedule/apply/'+first['plan_id'])
        with self.main.connect() as db:
            old={r['task_id']:tuple(r)[1:] for r in db.execute(
                'SELECT task_id,staff_id,day,start FROM weekly_tasks WHERE task_id IN (?,?)',(affected,preserved))}
        self.assertEqual(len(old),2)
        self.assertTrue(all(a[0] is not None and a[1]==MONDAY for a in old.values()),old)
        self.assertEqual(self.add('確認驅蟲紀錄',priority=1,animal=1),affected)
        baseline=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        local=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=6').json()
        diag=local['rescheduling']
        self.assertEqual(diag['scope'],'local',diag)
        self.assertEqual(diag['affected_count'],1)
        self.assertEqual(diag['movable_count'],2)
        self.assertEqual(local['solver_status'],'FEASIBLE')
        self.assertTrue(all(c['task_id']!=preserved for c in local['changes']),local)
        q=diag['quality']
        self.assertEqual((q['assigned_count'],q['pending_count'],q['late_assigned_count']),(2,2,0))
        self.assertEqual(q['observable_primary_vector'],baseline['rescheduling']['quality']['observable_primary_vector'])
        self.request('POST','/api/schedule/apply/'+local['plan_id'])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',(preserved,)).fetchone()),old[preserved])
        print('CORE_PAIRED_LOCAL_SUCCESS '+json.dumps({'global':baseline['rescheduling'],'local':diag},ensure_ascii=False))

    def test_dated_leave_repairs_only_affected_day_with_old_unrelated_lateness(self):
        # Actual HTTP, CP-SAT and isolated DB. The Tuesday placement is already
        # late before Monday leave; the repair must not move or reject it.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                VALUES (2,'Unrelated date fixture','dog','healthy','yes','yes','yes','2026-11-01')""")
            db.executemany("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (?,'general','2026-11-01','2027-11-01')""",[(1,),(2,)])
            db.execute("UPDATE staff SET skills=?,available_hours=1.25 WHERE id=2",
                       ('["health:observation","admin:records"]',))
        self.shift(staff=1,day=MONDAY,attending=True)
        self.shift(staff=1,day=TUESDAY,attending=True)
        self.shift(staff=2,day=MONDAY,attending=True)
        repair=self.add('確認驅蟲紀錄',priority=3,animal=1)
        preserved=self.add('確認驅蟲紀錄',priority=3,animal=2)
        self.place(repair,1,day=MONDAY,locked=True)
        self.place(preserved,1,day=TUESDAY,locked=True)
        first=self.request('POST',PREVIEW).json()
        self.request('POST','/api/schedule/apply/'+first['plan_id'])
        # Fixture-only: make both existing placements movable without injecting
        # an unrelated animal event after the recorded applied baseline.
        with self.main.connect() as db:
            db.execute('UPDATE weekly_tasks SET locked=0 WHERE task_id IN (?,?)',(repair,preserved))
            old=tuple(db.execute('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',(preserved,)).fetchone())
        self.shift(staff=1,day=MONDAY,attending=False)
        plan=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=6').json()
        diag=plan['rescheduling']
        self.assertEqual(diag['scope'],'local',diag)
        self.assertEqual(diag['initial_affected_count'],1,diag)
        self.assertIsNone(diag['fallback_reason'])
        self.assertEqual(diag['quality']['late_assigned_count'],1,diag)
        self.assertTrue(all(c['task_id']!=preserved for c in plan['changes']),plan)
        self.assertTrue(any(c['task_id']==repair and c['after'][0]==2 and c['after'][1]==MONDAY
                            for c in plan['changes']),plan)
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',(preserved,)).fetchone()),old)

    def test_local_global_paired_multi_scale_development_workloads(self):
        # Three increasing, paired development fixtures. No runtime speed threshold:
        # actual solver timing varies with runner, and local is not a global optimum.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("UPDATE staff SET available_hours=7,weekly_hours=35,shift_start='09:00',shift_end='17:00',break_start='12:00',break_end='13:00' WHERE id=1")
        task_ids=[]
        rows=[]
        for size in (4,8,12):
            with self.main.connect() as db:
                for animal in range(len(task_ids)+1,size+1):
                    if animal!=1:
                        db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                            VALUES (?,?,'dog','healthy','yes','yes','yes','2026-11-01')""",(animal,'fixture '+str(animal)))
                    db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                        VALUES (?,'general','2026-11-01','2027-11-01')""",(animal,))
            for animal in range(len(task_ids)+1,size+1):
                task_ids.append(self.add('確認驅蟲紀錄',priority=3,animal=animal))
            initial=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
            self.request('POST','/api/schedule/apply/'+initial['plan_id'])
            with self.main.connect() as db:
                old={r[0]:tuple(r)[1:] for r in db.execute("SELECT task_id,staff_id,day,start FROM weekly_tasks WHERE state='pending' AND earliest<='2026-11-29'")}
                future=[tuple(r) for r in db.execute("SELECT * FROM weekly_tasks WHERE earliest>'2026-11-29' ORDER BY task_id")]
            self.assertEqual(set(old),set(task_ids))
            self.assertEqual(len(future),size)
            self.assertTrue(all(v[0]==1 and v[1]==MONDAY for v in old.values()))
            self.assertEqual(self.add('確認驅蟲紀錄',priority=1,animal=size),task_ids[-1])
            baseline=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
            local=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=6').json()
            g,l=(p['rescheduling'] for p in (baseline,local))
            for d in (g,l):
                q=d['quality']
                self.assertEqual((q['assigned_count'],q['pending_count'],q['late_assigned_count']),(size,size,0))
            self.assertEqual(l['scope'],'local',l)
            self.assertEqual((l['affected_count'],l['movable_count']),(1,size))
            self.assertEqual(g['quality']['observable_primary_vector'],l['quality']['observable_primary_vector'])
            self.request('POST','/api/schedule/apply/'+local['plan_id'])
            with self.main.connect() as db:
                current={r[0]:tuple(r)[1:] for r in db.execute("SELECT task_id,staff_id,day,start FROM weekly_tasks WHERE state='pending' AND earliest<='2026-11-29'")}
                self.assertEqual([tuple(r) for r in db.execute("SELECT * FROM weekly_tasks WHERE earliest>'2026-11-29' ORDER BY task_id")],future)
            self.assertEqual({t:v for t,v in current.items() if t!=task_ids[-1]},
                             {t:v for t,v in old.items() if t!=task_ids[-1]})
            rows.append({'tasks':size,'affected':l['affected_count'],'assigned':l['quality']['assigned_count'],
                         'global_ms':g['elapsed_ms'],'local_ms':l['elapsed_ms'],
                         'global_changes':g['quality']['changed_placement_count'],
                         'local_changes':l['quality']['changed_placement_count']})
        print('CORE_LOCAL_MULTI_SCALE '+json.dumps(rows))


    def test_multi_event_local_boundary_and_conservative_global_fallback(self):
        # Real task update/unassign and shift events, not a fabricated event list.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("UPDATE staff SET available_hours=7,weekly_hours=35,shift_start='09:00',shift_end='17:00',break_start='12:00',break_end='13:00' WHERE id=1")
            for animal in range(1,5):
                if animal!=1:
                    db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                        VALUES (?,?,'dog','healthy','yes','yes','yes','2026-11-01')""",
                        (animal,'multi-event fixture '+str(animal)))
                db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                    VALUES (?,'general','2026-11-01','2027-11-01')""",(animal,))
        ids=[self.add('確認驅蟲紀錄',priority=3,animal=animal) for animal in range(1,5)]
        a,b,c,fixed=ids
        self.place(fixed,1,locked=True)
        def positions():
            with self.main.connect() as db:
                return {r[0]:tuple(r)[1:] for r in db.execute(
                    "SELECT task_id,staff_id,day,start,locked FROM weekly_tasks WHERE earliest<='2026-11-29'")}
        def events():
            with self.main.connect() as db:
                return [tuple(r) for r in db.execute("""SELECT animal_id,staff_id,event FROM weekly_events
                    WHERE id>(SELECT event_id FROM weekly_applied WHERE week=?) ORDER BY id""",(MONDAY,))]
        def business():
            with self.main.connect() as db:
                return [line for line in db.iterdump() if not line.startswith('INSERT INTO "weekly_plans"')]
        initial=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        self.request('POST','/api/schedule/apply/'+initial['plan_id'])
        original=positions()
        self.assertEqual(set(original),set(ids))
        self.assertTrue(all(v[:2]==(1,MONDAY) for v in original.values()),original)
        self.assertEqual(original[fixed],(1,MONDAY,36,1))
        self.request('PATCH','/api/schedule/tasks/'+a+'/placement',
                     {'staff_id':None,'day':None,'start_time':None,'locked':False})
        self.assertEqual(self.add('確認驅蟲紀錄',priority=1,animal=2),b)
        self.assertEqual(events(),[(1,None,'task_unassigned'),(2,None,'task_updated')])
        before=business()
        global_plan=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        local=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=6').json()
        self.assertEqual(business(),before)
        g,l=(p['rescheduling'] for p in (global_plan,local))
        self.assertEqual((l['scope'],l['affected_count'],l['movable_count']),('local',2,3),l)
        self.assertEqual(local['solver_status'],'FEASIBLE')
        self.assertFalse({c,fixed}.intersection(x['task_id'] for x in local['changes']))
        for d in (g,l):
            q=d['quality']
            self.assertEqual((q['assigned_count'],q['pending_count'],q['late_assigned_count']),(4,4,0))
            self.assertEqual(q['original_placement_count'],3)
            self.assertEqual(d['requested_solver_budget_seconds'],6)
        self.assertEqual(g['quality']['observable_primary_vector'],l['quality']['observable_primary_vector'])
        self.request('POST','/api/schedule/apply/'+local['plan_id'])
        current=positions()
        for tid in (c,fixed):
            self.assertEqual(current[tid],original[tid])
        self.assertEqual(current[a][:2],(1,MONDAY))
        # A dated Tuesday leave must not broaden a Monday task update.
        self.shift(staff=1,day=TUESDAY,attending=False)
        self.assertEqual(self.add('確認驅蟲紀錄',priority=0,animal=1),a)
        self.assertEqual(events(),[(None,1,'leave'),(1,None,'task_updated')])
        before=business()
        global2=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        fallback=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=6').json()
        self.assertEqual(business(),before)
        g2,f=(p['rescheduling'] for p in (global2,fallback))
        self.assertEqual((f['scope'],f['affected_count'],f['movable_count']),('local',1,3),f)
        self.assertEqual(fallback['solver_status'],'FEASIBLE')
        self.assertIsNotNone(fallback['plan_id'])
        self.assertFalse(any(x['scope']=='global' for x in f['solver_attempts']))
        for d in (g2,f):
            q=d['quality']
            self.assertEqual((q['assigned_count'],q['pending_count'],q['late_assigned_count']),(4,4,0))
            self.assertEqual(q['original_placement_count'],4)
            self.assertEqual(d['requested_solver_budget_seconds'],6)
        self.assertEqual(g2['quality']['observable_primary_vector'],f['quality']['observable_primary_vector'])
        self.assertFalse({b,c,fixed}.intersection(x['task_id'] for x in fallback['changes']))
        self.request('POST','/api/schedule/apply/'+fallback['plan_id'])
        for tid in (b,c,fixed):
            self.assertEqual(positions()[tid],current[tid])
        print('CORE_LOCAL_MULTI_EVENT_DEV '+json.dumps({
            'local':{'affected':2,'movable':3,'global':g,'candidate':l},
            'dated_local':{'affected':1,'movable':3,'global':g2,'candidate':f},
            'locked_preserved':1,'unchanged_boundary':1},ensure_ascii=False))


    def _local_expansion_fixture(self, other_quarters=2):
        # B occupies the only observation worker's full shift. C is on a
        # different eligible resource and must remain the frozen boundary.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("UPDATE staff SET skills=? WHERE id=2",
                       (json.dumps(['health:veterinary','admin:records']),))
            for animal in range(1,4):
                if animal!=1:
                    db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                        VALUES (?,?,'dog','healthy','yes','yes','yes','2026-11-01')""",
                        (animal,'expansion fixture '+str(animal)))
                db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                    VALUES (?,'general','2026-11-01','2027-11-01')""",(animal,))
        for day in self.week()['days'][1:]:
            for staff in (1,2):
                self.shift(staff=staff,day=day,attending=False)
        for staff,start,end,hours in ((1,'09:00','09:30',.5),(2,'10:00','11:00',1)):
            self.request('PUT',f'/api/schedule/shifts/{staff}/{MONDAY}',{
                'attending':True,'shift_start':start,'shift_end':end,
                'break_start':None,'break_end':None,'available_hours':hours,'scheduled_hours':0})
        b=self.add('確認驅蟲紀錄',priority=3,animal=2)
        c=self.add('優先確認健康狀況',priority=3,animal=3)
        with self.main.connect() as db:
            db.executemany('UPDATE weekly_tasks SET quarters=? WHERE task_id=?',[(2,b),(other_quarters,c)])
        self.place(b,1,start='09:00',locked=True)
        self.place(c,2,start='10:00',locked=True)
        initial=self.request('POST',PREVIEW+'&solver_budget_seconds=6').json()
        self.request('POST','/api/schedule/apply/'+initial['plan_id'])
        self.place(b,1,start='09:00',locked=False)
        self.place(c,2,start='10:00',locked=False)
        a=self.add('健康狀態待確認',priority=0,animal=1)
        with self.main.connect() as db:
            events=[tuple(r) for r in db.execute("""SELECT animal_id,staff_id,event FROM weekly_events
                WHERE id>(SELECT event_id FROM weekly_applied WHERE week=?) ORDER BY id""",(MONDAY,))]
        self.assertEqual(events,[(1,None,'urgent_task')])
        return a,b,c

    def test_local_expands_candidate_resource_boundary_before_global_fallback(self):
        a,b,c=self._local_expansion_fixture()
        global_plan=self.request('POST',PREVIEW+'&strategy=global&solver_budget_seconds=9').json()
        local=self.request('POST',PREVIEW+'&strategy=local&solver_budget_seconds=9').json()
        diag=local['rescheduling']
        self.assertEqual((diag['scope'],diag['initial_affected_count'],diag['affected_count'],
                          diag['expanded_count'],diag['movable_count']),('local',1,2,1,3),diag)
        self.assertEqual([(d['scope'],d['affected_count']) for d in diag['solver_attempts']],
                         [('local',1),('local_expanded',2)])
        self.assertEqual(local['solver_status'],'FEASIBLE')
        self.assertEqual(diag['candidate_boundary_count'],1)
        self.assertIsNone(diag['expansion_skip_reason'])
        self.assertNotIn(c,{x['task_id'] for x in local['changes']})
        changes={x['task_id']:x['after'] for x in local['changes']}
        self.assertEqual(changes[a],[1,MONDAY,36])
        self.assertEqual(changes[b],[2,MONDAY,42])
        self.assertEqual(diag['quality']['observable_primary_vector'],
                         global_plan['rescheduling']['quality']['observable_primary_vector'])
        self.assertEqual((diag['quality']['assigned_count'],diag['quality']['pending_count'],
                          diag['quality']['late_assigned_count']),(3,3,0))
        self.request('POST','/api/schedule/apply/'+local['plan_id'])
        with self.main.connect() as db:
            result={r[0]:tuple(r)[1:] for r in db.execute(
                "SELECT task_id,staff_id,day,start,locked FROM weekly_tasks WHERE task_id IN (?,?,?)",(a,b,c))}
        self.assertEqual(result,{a:(1,MONDAY,36,0),b:(2,MONDAY,42,0),c:(2,MONDAY,40,0)})
        print('CORE_LOCAL_EXPANSION_DEV '+json.dumps({
            'candidate':diag,'global':global_plan['rescheduling'],'boundary_preserved':1},ensure_ascii=False))


    def test_local_expansion_failure_falls_back_without_publishing_partial_candidate(self):
        # Same genuine event/shift fixture, but the other worker is full.
        # An expanded local solution still cannot place all work on time.
        a,b,c=self._local_expansion_fixture(other_quarters=4)
        def business():
            with self.main.connect() as db:
                return [line for line in db.iterdump() if not line.startswith('INSERT INTO "weekly_plans"')]
        before=business()
        opts='&priority_policy=urgent_first&solver_budget_seconds=9'
        baseline=self.request('POST',PREVIEW+opts).json()
        plan=self.request('POST',PREVIEW+opts+'&strategy=local').json()
        self.assertEqual(business(),before)
        d=plan['rescheduling']
        self.assertEqual((d['scope'],d['initial_affected_count'],d['expanded_count'],d['affected_count'],d['movable_count']),
                         ('local',1,1,2,3),d)
        self.assertEqual(plan['solver_status'],'UNKNOWN')
        self.assertIsNone(plan['plan_id'])
        self.assertEqual(plan['changes'],[])
        self.assertEqual([x['scope'] for x in d['solver_attempts']],['local','local_expanded'])
        self.assertEqual(d['expansion_skip_reason'],'would_cover_all_movable')
        self.assertEqual(d['candidate_boundary_count'],1)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_plans').fetchone()[0],1)
        g=baseline['rescheduling']
        self.assertEqual(g['quality']['observable_primary_vector'],[-1,-6,0,0])
        self.assertEqual((g['quality']['assigned_count'],g['quality']['pending_count']), (2,3))
        self.assertEqual(g['quality']['unassigned_urgent_task_ids'],[])
        changes={x['task_id']:x['after'] for x in baseline['changes']}
        self.assertEqual(changes[a],[1,MONDAY,36])
        self.assertEqual(changes[b],[None,None,None])
        self.assertNotIn(c,changes)
        stale=self.request('POST',PREVIEW+opts+'&strategy=global').json()
        self.request('POST','/api/schedule/apply/'+baseline['plan_id'])
        with self.main.connect() as db:
            rows={r[0]:tuple(r)[1:] for r in db.execute(
                "SELECT task_id,staff_id,day,start FROM weekly_tasks WHERE task_id IN (?,?,?)",(a,b,c))}
        self.assertEqual(rows,{a:(1,MONDAY,36),b:(None,None,None),c:(2,MONDAY,40)})
        after=business()
        self.request('POST','/api/schedule/apply/'+stale['plan_id'],expected=409)
        self.assertEqual(business(),after)
        print('CORE_LOCAL_EXPANSION_REJECTED_DEV '+json.dumps({
            'candidate':d,'global':g,'stale_rejected':1},ensure_ascii=False))

    def test_local_expansion_guard_boundaries(self):
        from weekly_schedule import local_expansion_skip_reason as reason
        cases=[
            ((0,1,40,1.0),'no_candidate_boundary'),
            ((32,1,34,0.01),None),
            ((33,1,40,1.0),'boundary_cap_exceeded'),
            ((32,1,33,1.0),'would_cover_all_movable'),
            ((1,1,3,0.009),'expansion_budget_exhausted'),
            ((1,1,3,0.01),None),
            ((1,1,3,-1.0),'expansion_budget_exhausted'),
        ]
        for arguments,expected in cases:
            with self.subTest(arguments=arguments):
                self.assertEqual(reason(*arguments),expected)
        print('CORE_LOCAL_EXPANSION_GUARD_DEV cases=7 deterministic_policy_only=1')

    def test_local_expansion_skips_full_movable_scope_and_preserves_lock(self):
        a,b,c=self._local_expansion_fixture()
        # C remains a real locked task, so expansion to B would cover the
        # entire movable scope. A separate global fallback is required.
        self.place(c,2,start='10:00',locked=True)
        def business():
            with self.main.connect() as db:
                return [line for line in db.iterdump() if not line.startswith('INSERT INTO "weekly_plans"')]
        before=business()
        opts='&solver_budget_seconds=9'
        baseline=self.request('POST',PREVIEW+opts).json()
        plan=self.request('POST',PREVIEW+opts+'&strategy=local').json()
        self.assertEqual(business(),before)
        d=plan['rescheduling']
        self.assertEqual((d['scope'],d['initial_affected_count'],d['affected_count'],
                          d['expanded_count'],d['movable_count'],d['candidate_boundary_count']),
                         ('local',1,1,0,2,1),d)
        self.assertEqual(d['expansion_skip_reason'],'would_cover_all_movable')
        self.assertEqual([x['scope'] for x in d['solver_attempts']],['local'])
        self.assertEqual(plan['solver_status'],'UNKNOWN')
        self.assertIsNone(plan['plan_id'])
        self.assertEqual(plan['changes'],[])
        self.assertNotIn(c,{x['task_id'] for x in baseline['changes']})
        self.request('POST','/api/schedule/apply/'+baseline['plan_id'])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute('SELECT staff_id,day,start,locked FROM weekly_tasks WHERE task_id=?',
                                              (c,)).fetchone()),(2,MONDAY,40,1))
        print('CORE_LOCAL_EXPANSION_SKIP_DEV full_movable_scope=1 locked_preserved=1 preview_read_only=1')

    def _assert_real_local_boundary_cap(self, size):
        """Real HTTP previews with 32/33 occupied movable resource boundaries."""
        from collections import defaultdict
        from time import perf_counter
        loads=[8]*4 if size==32 else [7,7,7,6,6]
        capacity=8 if size==32 else 7
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("UPDATE staff SET weekly_hours=40 WHERE id=1")
            db.execute("UPDATE staff SET weekly_hours=10 WHERE id=2")
            for animal in (2,3):
                db.execute("""INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date)
                    VALUES (?,?,'dog','healthy','yes','yes','yes','2026-11-01')""",
                    (animal,'boundary fixture '+str(animal)))
            db.executemany("""INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (?,'general','2026-11-01','2027-11-01')""",[(1,),(2,),(3,)])
        # Populate only after the synthetic animals' vaccine/deworm evidence
        # is set; otherwise the initial week read generates unrelated tasks.
        days=self.week()['days']
        for i,day in enumerate(days):
            self.request('PUT',f'/api/schedule/shifts/1/{day}',{
                'attending':i<len(loads),'shift_start':'09:00',
                'shift_end':'11:00' if capacity==8 else '10:45',
                'break_start':None,'break_end':None,'available_hours':capacity/4,'scheduled_hours':0})
        ids=[]
        with self.main.connect() as db:
            for day,load in zip(days,loads):
                for tick in range(36,36+load):
                    tid=f'cap-boundary-{len(ids):02d}'
                    ids.append(tid)
                    db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                        earliest,due,staff_id,day,start,locked)
                        VALUES (?,2,'確認驅蟲紀錄','admin:records',3,1,?,?,1,?,?,1)""",
                        (tid,MONDAY,days[len(loads)-1],day,tick))
            for tid,tick,day in [('cap-other',40,MONDAY),('cap-fixed',41,MONDAY),
                                 ('cap-outside',40,'2026-12-07')]:
                db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                    earliest,due,staff_id,day,start,locked)
                    VALUES (?,3,'優先確認健康狀況','health:veterinary',3,1,?,?,2,?,?,1)""",
                    (tid,day,day,day,tick))
        self.assertEqual(len(ids),size)
        baseline=self.request('POST',PREVIEW+'&solver_budget_seconds=9').json()
        self.request('POST','/api/schedule/apply/'+baseline['plan_id'])
        # Synthetic fixture unlock, as in the smaller expansion fixture. The
        # urgent task below is the real post-watermark scheduling event.
        with self.main.connect() as db:
            db.execute("UPDATE weekly_tasks SET locked=0 WHERE task_id LIKE 'cap-boundary-%' OR task_id='cap-other'")
        urgent=self.request('POST','/api/schedule/tasks',{'label':'健康狀態待確認',
            'animal_id':1,'earliest':MONDAY,'due':days[len(loads)-1],'priority':0}).json()['task_id']
        with self.main.connect() as db:
            db.execute('UPDATE weekly_tasks SET quarters=3 WHERE task_id=?',(urgent,))
            events=[tuple(row) for row in db.execute("""SELECT animal_id,staff_id,event FROM weekly_events
                WHERE id>(SELECT event_id FROM weekly_applied WHERE week=?) ORDER BY id""",(MONDAY,))]
            self.assertEqual(events,[(1,None,'urgent_task')])
            preserved={row['task_id']:tuple(row) for row in db.execute(
                "SELECT * FROM weekly_tasks WHERE task_id IN ('cap-fixed','cap-outside')")}
        def business():
            with self.main.connect() as db:
                return tuple(line for line in db.iterdump() if not line.startswith('INSERT INTO "weekly_plans"'))
        before=business()
        plans={}
        for strategy in ('global','local'):
            started=perf_counter()
            plan=self.request('POST',PREVIEW+f'&strategy={strategy}&priority_policy=urgent_first&solver_budget_seconds=9').json()
            plans[strategy]=(plan,round((perf_counter()-started)*1000,2))
            self.assertEqual(business(),before)
        g,l=(plans[k][0]['rescheduling'] for k in ('global','local'))
        self.assertEqual(l['scope'],'local',l)
        self.assertEqual((l['initial_affected_count'],l['movable_count']),(1,size+2),l)
        self.assertEqual(plans['local'][0]['solver_status'],'UNKNOWN')
        self.assertIsNone(plans['local'][0]['plan_id'])
        self.assertEqual(plans['local'][0]['changes'],[])
        self.assertLessEqual(l['expanded_count'],9)
        self.assertLessEqual(len(l['solver_attempts']),3)
        self.assertTrue(all(a['scope'] in ('local','local_expanded') and a['affected_count']<l['movable_count']
                            for a in l['solver_attempts']))
        self.assertGreaterEqual(len(l['solver_attempts']),2,l)
        self.assertEqual(l['solver_attempts'][1]['candidate_boundary_count'],size)
        self.assertEqual(len(l['solver_attempts'][1]['added_task_ids']),1)
        self.assertEqual(g['quality']['pending_count'],l['quality']['pending_count'])
        self.assertEqual(l['quality']['pending_count'],size+3)
        for plan,_ in plans.values():
            self.assertFalse(set(preserved).intersection(c['task_id'] for c in plan['changes']))
        stale=self.request('POST',PREVIEW+'&strategy=global&priority_policy=urgent_first&solver_budget_seconds=9').json()
        self.request('POST','/api/schedule/apply/'+plans['global'][0]['plan_id'])
        # Independent occupied-quarter and capacity check of the committed
        # selected-window placements, not an assumption of global optimality.
        occupied=defaultdict(set)
        assigned=0
        with self.main.connect() as db:
            for row in db.execute("""SELECT task_id,staff_id,day,start,quarters FROM weekly_tasks
                WHERE task_id LIKE 'cap-boundary-%' OR task_id IN ('cap-other','cap-fixed',?)""",(urgent,)):
                tid,sid,day,start,length=tuple(row)
                if sid is None:
                    self.assertIsNone(day)
                    self.assertIsNone(start)
                    continue
                if tid in ids or tid==urgent:
                    self.assertEqual(sid,1)
                    self.assertIn(day,days[:len(loads)])
                    self.assertTrue(36<=start and start+length<=36+capacity)
                else:
                    self.assertEqual(sid,2)
                ticks=set(range(start,start+length))
                self.assertTrue(occupied[sid,day].isdisjoint(ticks))
                occupied[sid,day].update(ticks)
                assigned+=1
            self.assertEqual({row['task_id']:tuple(row) for row in db.execute(
                "SELECT * FROM weekly_tasks WHERE task_id IN ('cap-fixed','cap-outside')")},preserved)
        self.assertEqual(assigned,g['quality']['assigned_count'])
        committed=business()
        self.request('POST','/api/schedule/apply/'+stale['plan_id'],expected=409)
        self.assertEqual(business(),committed)
        print('CORE_LOCAL_REAL_BOUNDARY_DEV '+json.dumps({'boundary':size,
            'initial':l['initial_affected_count'],'expanded':l['expanded_count'],
            'skip':l['expansion_skip_reason'],'attempts':[a['scope'] for a in l['solver_attempts']],
            'global_vector':g['quality']['observable_primary_vector'],
            'local_vector':l['quality']['observable_primary_vector'],
            'global_status':plans['global'][0]['solver_status'],'local_status':plans['local'][0]['solver_status'],
            'global_http_ms':plans['global'][1],'local_http_ms':plans['local'][1],
            'global_solver_ms':g['elapsed_ms'],'local_solver_ms':l['elapsed_ms'],
            'global_changes':g['quality']['changed_placement_count'],
            'local_changes':l['quality']['changed_placement_count'],
            'assigned':assigned,'fixed_preserved':1,'outside_preserved':1,'stale_rejected':1}))

    def test_local_real_boundary_32(self):
        self._assert_real_local_boundary_cap(32)

    def test_local_real_boundary_33(self):
        self._assert_real_local_boundary_cap(33)

    def test_solver_rejects_locked_pending_before_earliest_without_mutation(self):
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (1,'general','2026-11-01','2027-11-01')""")
        tid=self.add('確認驅蟲紀錄')
        self.place(tid,1,locked=True)
        # Simulate an inconsistent imported/migrated pending lock. Normal
        # placement already rejects a date before earliest.
        with self.main.connect() as db:
            db.execute('UPDATE weekly_tasks SET earliest=?,due=? WHERE task_id=?',(TUESDAY,TUESDAY,tid))
            before=list(db.iterdump())
        res=self.request('POST',PREVIEW+'&strategy=global',expected=409).json()
        self.assertIn('固定任務已不可行',res['detail'])
        self.assertIn(tid,res['detail'])
        with self.main.connect() as db:
            self.assertEqual(list(db.iterdump()),before)
        # The local UNKNOWN/no-plan contract is independently exercised by
        # test_local_fixed_earliest_no_solver_no_plan using an applied baseline.
        # Authorized repair through existing placement route, not optimizer
        # silently unlocking or rewriting the pending task.
        self.place(tid,1,day=TUESDAY,locked=True)
        plan=self.request('POST',PREVIEW).json()
        self.assertNotIn(tid,{x['task_id'] for x in plan['changes']})
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        with self.main.connect() as db:
            self.assertEqual(tuple(db.execute(
                'SELECT day,earliest,locked FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()),
                (TUESDAY,TUESDAY,1))
        print('CORE_FIXED_EARLIEST_DEV global_rejected=1 unchanged=1 legal_repair=1')

    def test_chat_local_no_plan_does_not_claim_solver_or_draft(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        with self.main.connect() as db:
            db.execute("UPDATE animals SET is_active=0 WHERE id=1")
            chat_agent.migrate(db)
        self.week()
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_applied','weekly_reports','weekly_plans')}
        body={'session_id':uuid4().hex,'question':'預覽重新排程 今天 局部'}
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            before=snapshot()
            self.request('POST','/api/agent/chat',body,self.staff,expected=403)
            for status in ('UNKNOWN','NO_CHANGE'):
                result=self.request('POST','/api/agent/chat',body).json()
                item=result['turns'][0]
                plan=item['schedule_preview']['plan']
                trace=result['decision_trace']['steps'][0]
                self.assertEqual(plan['solver_status'],status)
                self.assertIsNone(plan['plan_id'])
                self.assertEqual(plan['rescheduling']['solver_attempts'],[])
                self.assertIn('未求解',item['answer']['answer'])
                self.assertFalse(any('CP-SAT' in source for source in item['answer']['sources']))
                self.assertEqual(trace['outcome'],'cancelled_or_noop')
                self.assertEqual(trace['transaction_result'],'no_business_write')
                self.assertIsNone(trace['receipt_ref'])
                self.assertEqual(result['semantic_usage']['model_calls'],0)
                self.assertEqual(snapshot(),before)
                if status=='UNKNOWN':
                    with self.main.connect() as db:
                        event=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
                        db.execute('INSERT INTO weekly_applied VALUES (?,?,?,?,?)',
                                   (MONDAY,event,'FEASIBLE','{}',MONDAY+'T08:00:00+08:00'))
                    before=snapshot()

    def test_natural_language_schedule_preview_reuses_solver_and_apply_revision(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        tid=self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        body={'session_id':uuid4().hex,'question':'預覽重新排程 今天 局部'}
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_applied','weekly_reports','weekly_plans')}
        before=snapshot()
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            self.request('POST','/api/agent/chat',body,self.staff,expected=403)
            for q in ('預覽重新排程 2026-02-30','預覽重新排程 今天 並自動套用','預覽重新排程 昨天'):
                result=self.request('POST','/api/agent/chat',{**body,'question':q}).json()
                self.assertNotIn('schedule_preview',result['turns'][0])
            self.request('POST','/api/agent/chat',{**body,'expected_session_version':1},expected=409)
            self.assertEqual(snapshot(),before)
            result=self.request('POST','/api/agent/chat',{**body,'question':'預覽重新排程 今天 全域'}).json()
            item=result['turns'][0]
            self.assertEqual(item['schedule_preview']['day'],MONDAY)
            self.assertEqual(result['semantic_usage']['model_calls'],0)
            self.assertEqual(result['decision_trace']['steps'][0]['function'],'preview_dynamic_schedule')
            self.assertEqual(result['decision_trace']['steps'][0]['outcome'],'draft_only')
            self.assertEqual(result['decision_trace']['steps'][0]['transaction_result'],'plan_metadata_only')
            plan=item['schedule_preview']['plan']
            self.assertIn(plan['solver_status'],('OPTIMAL','FEASIBLE'))
            self.assertEqual(plan['priority_policy'],'coverage_first')
            self.assertEqual(plan['origin'],'chat')
            self.assertEqual(plan['rescheduling']['scope'],'global')
            after=snapshot()
            self.assertEqual({k:v for k,v in after.items() if k!='weekly_plans'},
                             {k:v for k,v in before.items() if k!='weekly_plans'})
            self.assertEqual(len(after['weekly_plans']),len(before['weekly_plans'])+1)
            url='/api/schedule/apply/'+plan['plan_id']
            ref=result['decision_trace']['steps'][0]['receipt_ref']
            self.assertEqual(len(ref),64)
            self.assertNotIn(plan['plan_id'],json.dumps(result['decision_trace']))
            self.request('POST',url,headers=self.staff,expected=403)
            with self.main.connect() as db:
                origin=json.loads(db.execute('SELECT body FROM weekly_plans WHERE plan_id=?',(plan['plan_id'],)).fetchone()[0])['chat_origin']
                self.assertNotEqual(origin['auth_context'],self.manager['Authorization'])
            applied=self.request('POST',url).json()
            self.assertEqual(applied['decision_trace']['receipt_ref'],ref)
            self.assertEqual(applied['decision_trace']['transaction_result'],'committed')
            rejected=self.request('POST',url,expected=409)
            self.assertNotIn('receipt_ref',json.loads(rejected.headers['X-Decision-Trace']))
            with self.main.connect() as db:
                self.assertNotIn('chat_origin',json.loads(db.execute('SELECT body FROM weekly_applied WHERE week=?',(MONDAY,)).fetchone()[0]))


    def test_chat_schedule_verified_multi_event_conditions_require_actual_baseline_and_events(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        session=uuid4().hex
        question='依照上次套用後已登錄的請假與班表更新及新緊急任務重新排程 今天 局部 緊急優先'
        body={'session_id':session,'question':question,'expected_session_version':0}
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','staff','staff_daily_shifts','weekly_tasks','weekly_events',
                                      'weekly_applied','weekly_reports','weekly_plans','ai_chat_sessions')}
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            before=snapshot()
            self.request('POST','/api/agent/chat',body,self.staff,expected=403)
            self.request('POST','/api/agent/chat',body,expected=409)
            self.assertEqual(snapshot(),before)
            for invalid in ('依照上次套用後已登錄的請假與請假重新排程 今天',
                            '依照上次套用後已登錄的未知事件重新排程 今天',
                            question+' 自動套用'):
                refused=self.request('POST','/api/agent/chat',{**body,'question':invalid}).json()
                self.assertNotIn('schedule_preview',refused['turns'][0])
                self.assertEqual(refused['turns'][0]['clarification']['code'],'SCHEDULE_OPTIONS_REQUIRED')
                self.assertEqual(refused['semantic_usage']['model_calls'],0)
            self.assertEqual(snapshot(),before)
            base=self.request('POST',PREVIEW).json()
            self.request('POST','/api/schedule/apply/'+base['plan_id'])
            self.shift(staff=2,day=TUESDAY,attending=False)
            before=snapshot()
            self.request('POST','/api/agent/chat',body,expected=409)
            self.assertEqual(snapshot(),before)
            self.shift(staff=1,day=TUESDAY,attending=True)
            urgent=self.add('優先確認健康狀況',priority=0)
            before=snapshot()
            plan_result=self.request('POST','/api/agent/chat',body).json()
            item=plan_result['turns'][0]
            plan=item['schedule_preview']['plan']
            self.assertEqual(plan['priority_policy'],'urgent_first')
            self.assertEqual(item['schedule_preview']['day'],MONDAY)
            self.assertEqual(plan_result['semantic_usage']['model_calls'],0)
            self.assertEqual(plan['rescheduling']['required_event_counts'],{'leave':1,'shift':1,'urgent_task':1})
            self.assertEqual(plan['rescheduling']['event_evidence_scope'],'after_selected_applied_event_id_not_shift_date')
            self.assertIn('weekly_events / selected weekly_applied event_id',item['answer']['sources'])
            self.assertIn('事件紀錄不代表特定班表日期',item['answer']['answer'])
            self.assertNotIn(urgent,plan['rescheduling']['quality']['unassigned_urgent_task_ids'])
            after=snapshot()
            self.assertEqual({k:v for k,v in before.items() if k not in ('weekly_plans','ai_chat_sessions')},
                             {k:v for k,v in after.items() if k not in ('weekly_plans','ai_chat_sessions')})
            self.assertEqual(len(after['weekly_plans']),len(before['weekly_plans'])+1)
            global_result=self.request('POST','/api/agent/chat',{**body,'question':question.replace('局部','全域')}).json()
            alternate=global_result['turns'][0]['schedule_preview']['plan']
            self.assertEqual(alternate['rescheduling']['scope'],'global')
            self.assertEqual(alternate['rescheduling']['required_event_counts'],plan['rescheduling']['required_event_counts'])
            self.assertEqual(alternate['rescheduling']['quality']['observable_primary_vector'],
                             plan['rescheduling']['quality']['observable_primary_vector'])
            self.request('POST','/api/schedule/apply/'+plan['plan_id'])
            after=snapshot()
            self.request('POST','/api/schedule/apply/'+alternate['plan_id'],expected=409)
            self.request('POST','/api/agent/chat',body,expected=409)
            self.assertEqual(snapshot(),after)
        print('CORE_CHAT_EVENT_CONSTRAINTS_DEV missing_baseline=1 missing_event=1 invalid_grammar=3 verified_event_types=3 stale_apply_rejected=1 consumed_event_assertion_rejected=1 model_calls=0')


    def test_shift_event_dates_migrate_and_preserve_authoritative_scope(self):
        from datetime import date
        from uuid import uuid4
        import sqlite3
        import chat_agent
        from weekly_schema import ensure_shift_event_day

        # Actual additive migration on a disposable legacy table. Never
        # derive a historical shift date from created_at or current shift.
        with sqlite3.connect(':memory:') as legacy:
            legacy.execute("CREATE TABLE weekly_events(id INTEGER PRIMARY KEY,staff_id INTEGER,event TEXT,created_at TEXT)")
            legacy.execute("INSERT INTO weekly_events VALUES (1,2,'leave','2026-11-23 00:00:00')")
            for _ in range(2):
                ensure_shift_event_day(legacy)
            self.assertEqual(legacy.execute('SELECT * FROM weekly_events').fetchone(),
                             (1,2,'leave','2026-11-23 00:00:00',None))
            self.assertEqual(sum(row[1]=='shift_day' for row in legacy.execute('PRAGMA table_info(weekly_events)')),1)

        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        base=self.request('POST',PREVIEW).json()
        self.request('POST','/api/schedule/apply/'+base['plan_id'])
        self.shift(staff=2,day=TUESDAY,attending=False)
        self.shift(staff=2,day='2026-12-01',attending=False)
        self.shift(staff=1,day=TUESDAY,attending=True)
        with self.main.connect() as db:
            db.execute("INSERT INTO weekly_events(staff_id,event) VALUES (2,'leave')")
            saved=[tuple(row) for row in db.execute("""SELECT staff_id,event,shift_day FROM weekly_events
                WHERE event IN ('leave','shift') ORDER BY id""")]
        self.assertEqual(saved,[(2,'leave',TUESDAY),(2,'leave','2026-12-01'),
                                (1,'shift',TUESDAY),(2,'leave',None)])
        def snapshot():
            with self.main.connect() as db:
                return tuple(line for line in db.iterdump() if not any(
                    line.startswith('INSERT INTO "'+table+'"')
                    for table in ('weekly_plans','ai_chat_sessions')))
        before=snapshot()
        body={'session_id':uuid4().hex,
              'question':'依照上次套用後已登錄的請假與班表更新重新排程 今天 全域'}
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            self.request('POST','/api/agent/chat',body,self.staff,expected=403)
            result=self.request('POST','/api/agent/chat',body).json()
        self.assertEqual(snapshot(),before)
        turn=result['turns'][0]
        info=turn['schedule_preview']['plan']['rescheduling']
        self.assertEqual(info['required_event_counts'],{'leave':3,'shift':1})
        self.assertEqual(info['required_shift_date_counts'],
            {'leave':{'in_window':1,'outside_window':1,'unknown':1},
             'shift':{'in_window':1,'outside_window':0,'unknown':0}})
        self.assertIn('weekly_events.shift_day / daily shift writer',turn['answer']['sources'])
        self.assertIn('範圍外 1 筆、未知 1 筆',turn['answer']['answer'])
        self.assertEqual(result['semantic_usage']['model_calls'],0)
        # Fault at the event insert must roll back the corresponding shift.
        with self.main.connect() as db:
            db.execute("""CREATE TRIGGER isolated_shift_event_fault BEFORE INSERT ON weekly_events
                WHEN NEW.event='leave' BEGIN SELECT RAISE(ABORT,'isolated shift event fault'); END""")
        before=snapshot()
        try:
            with self.assertRaisesRegex(sqlite3.IntegrityError,'isolated shift event fault'):
                self.shift(staff=1,day='2026-11-25',attending=False)
            self.assertEqual(snapshot(),before)
        finally:
            with self.main.connect() as db:
                db.execute('DROP TRIGGER isolated_shift_event_fault')
        print('CORE_SHIFT_DATE_PROVENANCE_DEV legacy_unknown=1 inside=2 outside=1 missing=1 migration_repeats=2 rollback=1 model_calls=0')


    def test_chat_schedule_explicit_shift_date_is_not_schedule_start(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        from chat_extensions import schedule_options
        current=date.fromisoformat(MONDAY)
        prefix='依照上次套用後已登錄的'
        question=prefix+'請假與班表更新 班表日期：明天 重新排程 今天 全域'
        parsed=schedule_options(question,current)
        self.assertEqual((parsed['week'],parsed['required_shift_day']), (current,date.fromisoformat(TUESDAY)))
        self.assertEqual(parsed['required_events'],('leave','shift'))
        self.assertEqual(schedule_options(question.replace('明天',TUESDAY),current),parsed)
        self.assertNotIn('required_shift_day',schedule_options(prefix+'請假重新排程 明天',current))
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','staff','staff_daily_shifts','weekly_tasks','weekly_events',
                                      'weekly_applied','weekly_reports','weekly_plans','ai_chat_sessions')}
        body={'session_id':uuid4().hex,'question':question,'expected_session_version':0}
        with patch.object(chat_agent,'today',return_value=current):
            before=snapshot()
            self.request('POST','/api/agent/chat',body,self.staff,expected=403)
            self.request('POST','/api/agent/chat',body,expected=409)
            self.assertEqual(snapshot(),before)
            invalid_questions=(question.replace('明天','2026-12-01'),
                question.replace('明天','2026-11-31'),question.replace('班表更新','新緊急任務'),
                question+' 自動套用')
            for invalid in invalid_questions:
                response=self.request('POST','/api/agent/chat',{**body,'question':invalid}).json()
                self.assertEqual(response['turns'][0]['clarification']['code'],'SCHEDULE_OPTIONS_REQUIRED')
                self.assertNotIn('schedule_preview',response['turns'][0])
                self.assertEqual(response['semantic_usage']['model_calls'],0)
            self.assertEqual(snapshot(),before)
            baseline=self.request('POST',PREVIEW).json()
            self.request('POST','/api/schedule/apply/'+baseline['plan_id'])
            self.shift(staff=2,day='2026-11-25',attending=False)
            self.shift(staff=1,day=TUESDAY,attending=True)
            with self.main.connect() as db:
                db.execute("INSERT INTO weekly_events(staff_id,event) VALUES (2,'leave')")
            before=snapshot()
            refused=self.request('POST','/api/agent/chat',body,expected=409).json()
            self.assertIn('日期未知的紀錄不計入',refused['detail'])
            self.assertEqual(snapshot(),before)
            self.shift(staff=2,day=TUESDAY,attending=False)
            before=snapshot()
            response=self.request('POST','/api/agent/chat',body).json()
            turn=response['turns'][0]
            plan=turn['schedule_preview']['plan']
            info=plan['rescheduling']
            self.assertEqual(turn['schedule_preview']['day'],MONDAY)
            self.assertEqual(info['required_shift_day'],TUESDAY)
            self.assertEqual(info['required_event_counts'],{'leave':3,'shift':1})
            self.assertEqual(info['required_exact_shift_event_counts'],{'leave':1,'shift':1})
            self.assertEqual(info['event_evidence_scope'],'after_selected_applied_event_id_and_exact_shift_date')
            self.assertIn('日期未知不計入',turn['answer']['answer'])
            self.assertIn('全部現行七天約束',turn['answer']['answer'])
            self.assertEqual(response['semantic_usage']['model_calls'],0)
            after=snapshot()
            self.assertEqual({k:v for k,v in before.items() if k not in ('weekly_plans','ai_chat_sessions')},
                             {k:v for k,v in after.items() if k not in ('weekly_plans','ai_chat_sessions')})
            self.assertEqual(len(after['weekly_plans']),len(before['weekly_plans'])+1)
            # A subsequent actual shift writer changes event/revision evidence.
            self.shift(staff=2,day=TUESDAY,attending=True)
            changed=snapshot()
            self.request('POST','/api/schedule/apply/'+plan['plan_id'],expected=409)
            self.assertEqual(snapshot(),changed)
            fresh=self.request('POST','/api/agent/chat',body).json()['turns'][0]['schedule_preview']['plan']
            self.assertEqual(fresh['rescheduling']['required_exact_shift_event_counts'],{'leave':1,'shift':2})
            self.request('POST','/api/schedule/apply/'+fresh['plan_id'])
            committed=snapshot()
            self.request('POST','/api/agent/chat',body,expected=409)
            self.assertEqual(snapshot(),committed)
        print('CORE_EXACT_SHIFT_DATE_DEV parser_equivalence=1 invalid_grammar=4 missing_baseline=1 wrong_or_unknown_date_rejected=1 role_denied=1 exact_event_types=2 stale_apply_rejected=1 consumed_baseline_rejected=1 model_calls=0')

    def test_chat_schedule_event_assertion_rejects_metadata_only_baseline_advance(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        with self.main.connect() as db:
            chat_agent.migrate(db)
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (1,'general','2026-11-01','2027-11-01')""")
        task=self.add('確認驅蟲紀錄')
        self.place(task,1,locked=True)
        baseline=self.request('POST',PREVIEW).json()
        self.request('POST','/api/schedule/apply/'+baseline['plan_id'])
        self.shift(staff=2,day=TUESDAY,attending=False)
        def business():
            with self.main.connect() as db:
                return [line for line in db.iterdump() if not any(
                    line.startswith('INSERT INTO "'+table+'"')
                    for table in ('weekly_plans','weekly_applied','ai_chat_sessions'))]
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            result=self.request('POST','/api/agent/chat',{'session_id':uuid4().hex,
                'question':'依照上次套用後已登錄的請假重新排程 今天 全域 工時優先'}).json()
        plan=result['turns'][0]['schedule_preview']['plan']
        self.assertEqual(plan['rescheduling']['required_event_counts'],{'leave':1})
        self.assertEqual(plan['changes'],[])
        plain=self.request('POST',PREVIEW).json()
        self.assertEqual(plain['changes'],[])
        before=business()
        self.request('POST','/api/schedule/apply/'+plain['plan_id'])
        self.assertEqual(business(),before)
        rejected=self.request('POST','/api/schedule/apply/'+plan['plan_id'],expected=409).json()
        self.assertIn('排程事件基準已更新',rejected['detail'])
        self.assertEqual(business(),before)
        print('CORE_CHAT_EVENT_BASELINE_DEV metadata_only_advance=1 stale_event_plan_rejected=1 business_unchanged=1')

    def test_chat_schedule_preview_cancellation_and_session_version(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        session=uuid4().hex
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_applied','weekly_reports')}
        def preview():
            return self.request('POST','/api/agent/chat',{'session_id':session,'question':'預覽重新排程 今天 全域'}).json()['turns'][0]['schedule_preview']['plan']['plan_id']
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            before=snapshot()
            pid=preview()
            self.request('POST','/api/schedule/cancel-preview/'+pid,headers=self.staff,expected=403)
            cancelled=self.request('POST','/api/schedule/cancel-preview/'+pid).json()
            self.assertEqual(cancelled['decision_trace']['outcome'],'cancelled')
            import hashlib
            self.assertEqual(cancelled['decision_trace']['transaction_result'],'no_new_business_write')
            self.assertEqual(cancelled['decision_trace']['receipt_ref'],hashlib.sha256(pid.encode()).hexdigest())
            noop=self.request('POST','/api/schedule/cancel-preview/'+pid).json()
            self.assertEqual(noop['decision_trace']['outcome'],'no_op')
            self.assertEqual(noop['decision_trace']['transaction_result'],'no_new_business_write')
            self.assertIsNone(noop['decision_trace']['receipt_ref'])
            self.assertNotEqual(cancelled['decision_trace']['trace_id'],noop['decision_trace']['trace_id'])
            self.assertEqual(snapshot(),before)
            self.request('POST','/api/schedule/apply/'+pid,expected=409)
            pid=preview()
            other=preview()
            ordinary=self.request('POST',PREVIEW).json()['plan_id']
            self.request('POST','/api/agent/schedule-previews/cancel',{'session_id':uuid4().hex})
            self.assertEqual(self.request('POST','/api/agent/schedule-previews/cancel',{'session_id':session}).json()['cancelled_count'],2)
            for old in (pid,other):
                self.request('POST','/api/schedule/apply/'+old,expected=409)
            with self.main.connect() as db:
                self.assertIsNotNone(db.execute('SELECT 1 FROM weekly_plans WHERE plan_id=?',(ordinary,)).fetchone())
            pid=preview()
            with self.main.connect() as db:
                db.execute('UPDATE ai_chat_sessions SET session_version=session_version+1 WHERE user_id=1 AND session_id=?',(session,))
            self.request('POST','/api/schedule/apply/'+pid,expected=409)
            self.assertEqual(snapshot(),before)

    def test_chat_schedule_preview_rejects_new_login_and_exact_expiry(self):
        from datetime import date, timedelta
        from uuid import uuid4
        import chat_agent
        import weekly_schedule
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_reports',
                                      'weekly_applied','weekly_plans')}
        class Expired(Monday):
            @classmethod
            def now(cls, tz=None):
                return Monday.now(tz)+timedelta(minutes=15)
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            result=self.request('POST','/api/agent/chat',{'session_id':uuid4().hex,
                'question':'預覽重新排程 今天 全域 緊急優先'}).json()
            plan=result['turns'][0]['schedule_preview']['plan']
            self.assertEqual(plan['priority_policy'],'urgent_first')
            self.assertEqual(result['semantic_usage']['model_calls'],0)
            self.assertTrue(plan['plan_id'])
            apply_url='/api/schedule/apply/'+plan['plan_id']
            cancel_url='/api/schedule/cancel-preview/'+plan['plan_id']
            other=self.login('01')
            self.assertNotEqual(other,self.manager)
            before=snapshot()
            self.request('POST',apply_url,headers=other,expected=403)
            self.request('POST',cancel_url,headers=other,expected=403)
            self.assertEqual(snapshot(),before)
            with patch.object(weekly_schedule,'datetime',Expired):
                self.request('POST',apply_url,expected=409)
                self.assertEqual(snapshot(),before)
                self.assertEqual(self.request('POST',cancel_url).json()['status'],'cancelled')
            after=snapshot()
            self.assertEqual({k:v for k,v in before.items() if k!='weekly_plans'},
                             {k:v for k,v in after.items() if k!='weekly_plans'})
            self.assertEqual(len(after['weekly_plans']),len(before['weekly_plans'])-1)
            self.request('POST',apply_url,expected=409)
            self.assertEqual(snapshot(),after)

    def test_chat_schedule_cancel_and_apply_race_is_linearizable(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from datetime import date
        from uuid import uuid4
        import chat_agent
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_reports',
                                      'weekly_applied','weekly_plans')}
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            plan=self.request('POST','/api/agent/chat',{'session_id':uuid4().hex,
                'question':'預覽重新排程 今天 全域'}).json()['turns'][0]['schedule_preview']['plan']
            self.assertTrue(plan['plan_id'])
            self.assertTrue(plan['changes'])
            before=snapshot()
            barrier=Barrier(2,timeout=15)
            def send(operation):
                with TestClient(self.main.app) as client:
                    barrier.wait()
                    return client.post('/api/schedule/'+operation+'/'+plan['plan_id'],headers=self.manager)
            with ThreadPoolExecutor(max_workers=2) as pool:
                apply_future=pool.submit(send,'apply')
                cancel_future=pool.submit(send,'cancel-preview')
                applied=apply_future.result(timeout=30)
                cancelled=cancel_future.result(timeout=30)
            self.assertEqual(cancelled.status_code,200,cancelled.text)
            outcome=(applied.status_code,cancelled.json()['status'])
            self.assertIn(outcome,((200,'no_op'),(409,'cancelled')))
            after=snapshot()
            self.assertEqual(len(after['weekly_plans']),len(before['weekly_plans'])-1)
            for table in ('animals','weekly_reports','weekly_events'):
                self.assertEqual(after[table],before[table],table)
            if outcome==(409,'cancelled'):
                for table in ('weekly_tasks','weekly_applied'):
                    self.assertEqual(after[table],before[table],table)
            else:
                self.assertEqual(len(after['weekly_applied']),len(before['weekly_applied'])+1)
                with self.main.connect() as db:
                    for change in plan['changes']:
                        row=db.execute('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',
                                       (change['task_id'],)).fetchone()
                        self.assertEqual(list(row),change['after'])
            self.request('POST','/api/schedule/apply/'+plan['plan_id'],expected=409)
            self.assertEqual(snapshot(),after)

    def test_chat_schedule_session_clear_is_login_scoped_and_session_expiry_rechecked(self):
        from datetime import date
        from uuid import uuid4
        from zoneinfo import ZoneInfo
        import chat_agent
        from report_reversal import authorization_context
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        other=self.login('01')
        self.assertNotEqual(other,self.manager)
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('ai_chat_sessions','animals','weekly_tasks','weekly_events',
                                      'weekly_reports','weekly_applied','weekly_plans')}
        def preview(session):
            return self.request('POST','/api/agent/chat',{'session_id':session,
                'question':'預覽重新排程 今天 全域'}).json()['turns'][0]['schedule_preview']['plan']['plan_id']
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            session=uuid4().hex
            pid=preview(session)
            self.assertTrue(pid)
            with self.main.connect() as db:
                row=db.execute('SELECT session_version,auth_context FROM ai_chat_sessions WHERE user_id=1 AND session_id=?',(session,)).fetchone()
                self.assertIsNotNone(row)
                self.assertEqual(tuple(row),(0,authorization_context(self.manager['Authorization'])))
            before=snapshot()
            result=self.request('POST','/api/agent/schedule-previews/cancel',
                                {'session_id':session},headers=other).json()
            self.assertEqual(result['cancelled_count'],0)
            self.assertEqual(snapshot(),before)
            self.assertTrue(self.request('POST','/api/schedule/apply/'+pid).json()['ok'])
            expired_session=uuid4().hex
            expired_plan=preview(expired_session)
            self.assertTrue(expired_plan)
            with self.main.connect() as db:
                db.execute('UPDATE ai_chat_sessions SET expires_at=? WHERE user_id=1 AND session_id=?',
                           (Monday.now(ZoneInfo('Asia/Taipei')).isoformat(),expired_session))
            before=snapshot()
            response=self.request('POST','/api/schedule/apply/'+expired_plan,expected=409)
            self.assertIn('聊天對話已過期',response.json()['detail'])
            trace=json.loads(response.headers['X-Decision-Trace'])
            self.assertEqual(trace['outcome'],'rejected')
            self.assertEqual(trace['http_status'],409)
            self.assertEqual(trace['transaction_result'],'unknown')
            self.assertNotIn('receipt_ref',trace)
            self.assertNotIn(expired_plan,json.dumps(trace))
            self.assertEqual(snapshot(),before)
            self.assertEqual(self.request('POST','/api/schedule/cancel-preview/'+expired_plan).json()['status'],'cancelled')

    def test_chat_schedule_clear_during_solve_prevents_late_publication(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        from datetime import date
        from uuid import uuid4
        import chat_agent
        import weekly_schedule
        self.add('確認驅蟲紀錄')
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
        session=uuid4().hex
        other=self.login('01')
        from report_reversal import authorization_context
        reached,release=Event(),Event()
        def delayed_plan_id():
            reached.set()
            if not release.wait(20):
                raise RuntimeError('test barrier timed out')
            return uuid4()
        def preview():
            with TestClient(self.main.app) as client:
                return client.post('/api/agent/chat',json={'session_id':session,'question':'預覽重新排程 今天'},headers=self.manager)
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)), patch.object(weekly_schedule,'uuid4',side_effect=delayed_plan_id):
            with ThreadPoolExecutor(max_workers=1) as executor:
                pending=executor.submit(preview)
                try:
                    self.assertTrue(reached.wait(20),'solver never reached publication')
                    foreign=self.request('POST','/api/agent/schedule-previews/cancel',
                                         {'session_id':session},headers=other).json()
                    self.assertEqual(foreign['cancelled_count'],0)
                    with self.main.connect() as db:
                        bound=db.execute('SELECT session_version,auth_context FROM ai_chat_sessions WHERE user_id=1 AND session_id=?',(session,)).fetchone()
                        self.assertIsNotNone(bound)
                        self.assertEqual(tuple(bound),(0,authorization_context(self.manager['Authorization'])))
                    self.request('POST','/api/agent/schedule-previews/cancel',{'session_id':session})
                finally:
                    release.set()
                self.assertEqual(pending.result(timeout=20).status_code,409)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_plans').fetchone()[0],0)

    def test_chat_schedule_accepts_exact_resource_population_only(self):
        from datetime import date
        from uuid import uuid4
        import chat_agent
        self.week()
        with self.main.connect() as db:
            chat_agent.migrate(db)
            db.execute("INSERT INTO animals(id,name,species,health_status,vaccinated,dewormed,sterilized,intake_date) VALUES (2,'New','dog','healthy','no','no','no','2026-11-01')")
        def preview():
            return self.request('POST','/api/agent/chat',{'session_id':uuid4().hex,'question':'預覽重新排程 今天 全域'}).json()['turns'][0]['schedule_preview']['plan']['plan_id']
        with patch.object(chat_agent,'today',return_value=date.fromisoformat(MONDAY)):
            pid=preview()
            with self.main.connect() as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM weekly_tasks WHERE animal_id=2').fetchone()[0],0)
            self.assertTrue(any(t['animal_id']==2 for t in self.week()['tasks']))
            self.request('POST','/api/schedule/apply/'+pid)
            stale=preview()
            with self.main.connect() as db:
                db.execute("UPDATE animals SET name='Changed' WHERE id=2")
            self.request('POST','/api/schedule/apply/'+stale,expected=409)

    def test_natural_language_schedule_literal_parser_boundaries(self):
        from chat_extensions import schedule_options
        from datetime import date,timedelta
        now=date(2026,11,23)
        p=schedule_options('請幫我從明天開始重新排程 全域 緊急優先',now)
        self.assertEqual((p['week'],p['strategy'],p['priority_policy']),
                         (now+timedelta(days=1),'global','urgent_first'))
        self.assertEqual(schedule_options('依照已登錄的班表變動重新排程 今天',now)['strategy'],'local')
        self.assertEqual(schedule_options('幫我從明天開始重新排程，緊急任務優先',now)['priority_policy'],'urgent_first')
        self.assertEqual(schedule_options('幫我從後天開始重新排程 局部 工時優先',date(2026,12,31))['week'],date(2027,1,2))
        self.assertIsNone(schedule_options('員工請假後如何調整排程？',now))
        for q in ('預覽重新排程 2026-11-22','預覽重新排程 2026-12-24',
                  '預覽重新排程 明天 自動確認','預覽重新排程 今天 全域 局部',
                  '預覽重新排程 2026-02-30','預覽重新排程 今天；回報完成'):
            with self.subTest(q=q),self.assertRaises(ValueError):
                schedule_options(q,now)


    def test_duration_inventory_counts_observations_without_promoting_to_labor(self):
        import subprocess
        from tools.inspect_duration_evidence import diagnose
        first=self.add('健康狀態待確認')
        self.place(first,1,start='09:00')
        root='/api/schedule/tasks/'+first
        self.request('POST',root+'/event',{'event':'start'})
        self.request('POST',root+'/report',{'result':'healthy'},self.staff)
        direct=self.add('確認驅蟲紀錄')
        self.place(direct,1,start='10:00')
        self.request('POST','/api/schedule/tasks/'+direct+'/report',{'result':'yes'},self.staff)
        reset=self.add('健康問題追蹤')
        self.place(reset,2,start='10:00')
        root='/api/schedule/tasks/'+reset
        self.request('POST',root+'/event',{'event':'start'})
        self.request('POST',root+'/event',{'event':'reset_start'})
        self.request('POST',root+'/event',{'event':'start'})
        self.request('POST',root+'/report',{'result':'recovered'},self.other)
        path=Path(self.main.DB)
        before=path.read_bytes()
        result=diagnose(path)
        self.assertEqual(result['status'],'inventory_only')
        self.assertEqual(result['eligible_real_labor_samples'],0)
        self.assertFalse(result['solver_input_authorized'])
        self.assertEqual(result['missing_labor_fraction'],1.0)
        self.assertEqual(sum(result['counts'].values()),result['instances'])
        observed=result['by_task_type']['健康狀態待確認']
        self.assertEqual(observed.get('ordered_observation_only',0)+observed.get('same_tick_observation_only',0),1)
        self.assertEqual(result['by_task_type']['確認驅蟲紀錄']['no_start_observation'],1)
        self.assertEqual(result['by_task_type']['健康問題追蹤']['interrupted_or_reopened'],1)
        output=json.dumps(result,ensure_ascii=False)
        for tid in (first,direct,reset):
            self.assertNotIn(tid,output)
        self.assertEqual(path.read_bytes(),before)
        cli=subprocess.run([sys.executable,str(BACKEND/'tools'/'inspect_duration_evidence.py'),str(path)],
                           check=True,capture_output=True,text=True,encoding='utf-8')
        self.assertEqual(json.loads(cli.stdout),result)
        self.assertEqual(path.read_bytes(),before)
        import sqlite3
        old=path.parent/'old-duration.sqlite3'
        with closing(sqlite3.connect(old)) as db, db:
            db.execute('CREATE TABLE legacy_fixture(id INTEGER)')
        before_old=old.read_bytes()
        missing=diagnose(old)
        self.assertEqual(missing['status'],'schema_unavailable')
        self.assertIsNone(missing['instances'])
        self.assertIsNone(missing['missing_labor_fraction'])
        self.assertEqual(old.read_bytes(),before_old)
        print('CORE_DURATION_EVIDENCE_DEV observed_pair=1 no_start=1 reset_start=1 eligible_real_labor=0 read_only=1 missing_schema=1')

    def test_duration_inventory_fail_closed_schema_and_synthetic_evidence(self):
        import copy
        import sqlite3
        from tools.inspect_duration_evidence import classify, inventory, TABLES
        with sqlite3.connect(':memory:') as partial:
            for table in TABLES:
                partial.execute(f'CREATE TABLE {table}(id INTEGER)')
            before=list(partial.iterdump())
            result=inventory(partial)
            self.assertEqual(result['status'],'schema_unavailable')
            self.assertEqual(result['missing_tables'],[])
            self.assertEqual(set(result['missing_columns']),set(TABLES))
            self.assertIsNone(result['instances'])
            self.assertIsNone(result['missing_labor_fraction'])
            self.assertEqual(list(partial.iterdump()),before)
        base='2026-11-23T01:00:00+00:00'
        mid='2026-11-23T01:10:00+00:00'
        end='2026-11-23T01:30:00+00:00'
        instance={'task_id':'synthetic-task','animal_id':1,'ended_at':None,'disposition':'live',
                  'provenance':'observed_insert','stay_id':'synthetic-stay','stay_animal':1,
                  'stay_observed_at':base,'observed_at':base,'stay_closed_at':None}
        pending={'task_id':instance['task_id'],'animal_id':1,'label':'健康狀態待確認',
                 'state':'pending','staff_id':1,'day':MONDAY,'start':36}
        started=dict(pending,state='in_progress')
        done=dict(pending,state='done')
        def event(sequence,kind,when,payload):
            return {'sequence':sequence,'event_type':kind,'observed_at':when,
                    'payload':json.dumps(payload),'schema_version':1}
        events=[event(1,'TASK_CREATED',base,pending),
                event(2,'TASK_STARTED',mid,{'before':pending,'after':started}),
                event(3,'TASK_COMPLETED',end,{'before':started,'after':done})]
        reports=[{'staff_id':1}]
        def outcome(i,e,r):
            return classify(i,e,r)[1]
        self.assertEqual(outcome(instance,events,reports),'ordered_observation_only')
        variants=[
            ('same_tick_observation_only',{}, {2:{'observed_at':mid}},reports),
            ('unknown_event_schema',{}, {1:{'schema_version':2}},reports),
            ('invalid_observation_time',{'observed_at':mid},{},reports),
            ('invalid_observation_time',{}, {0:{'observed_at':end}},reports),
            ('invalid_observation_time',{'stay_closed_at':mid},{},reports),
            ('invalid_event_evidence',{}, {1:{'observed_at':'2026-11-23T01:10:00'}},reports),
            ('invalid_event_evidence',{}, {1:{'payload':'not-json'}},reports),
            ('ambiguous_state_sequence',{}, {2:{'sequence':2}},reports),
            ('unverified_completion_report',{}, {},[]),
            ('unverified_completion_report',{}, {},[{'staff_id':2}]),
            ('unknown_instance_or_stay',{'stay_animal':2},{},reports),
            ('retired_instance',{'ended_at':end},{},reports),
        ]
        for expected,changes,patches,bindings in variants:
            with self.subTest(expected=expected,changes=changes,patches=patches):
                altered=copy.deepcopy(events)
                for index,patch_values in patches.items():
                    altered[index].update(patch_values)
                self.assertEqual(outcome(dict(instance,**changes),altered,bindings),expected)
        altered=copy.deepcopy(events)
        altered.insert(2,event(3,'TASK_ASSIGNED',mid,{'before':started,'after':dict(started,staff_id=2)}))
        altered[-1]['sequence']=4
        self.assertEqual(outcome(instance,altered,reports),'assignment_changed_during_observation')
        print('CORE_DURATION_EVIDENCE_BOUNDARY_DEV synthetic_cases=14 partial_schema=1 no_labor_inference=1')

    def test_duration_policy_rejects_non_numeric_quantiles_and_fractional_sample_counts(self):
        from weekly_schedule import duration_estimate
        for quantile,minimum in [(True,10),('0.9',10),(float('nan'),10),(.9,True),(.9,1.5)]:
            with self.subTest(quantile=quantile,minimum=minimum),self.assertRaises(ValueError):
                duration_estimate(2,[1,3,4],quantile,minimum)

    def test_synthetic_duration_estimation_and_paired_solver_reservations(self):
        import random
        from weekly_schedule import duration_estimate
        rng=random.Random(20261203)
        training=[2+rng.choice([0,0,0,1,2]) for _ in range(100)]
        evaluation=[2+rng.choice([0,0,0,1,2]) for _ in range(100)]
        estimate=duration_estimate(2,training)
        self.assertGreaterEqual(estimate['quarters'],2)
        self.assertEqual(estimate['sample_count'],100)
        self.assertEqual(duration_estimate(2,[1,None,0])['quarters'],2)
        self.assertEqual(duration_estimate(2,[1,None,0])['missing_or_invalid'],2)
        self.assertLessEqual(sum(x>estimate['quarters'] for x in evaluation),sum(x>2 for x in evaluation))
        # Actual existing solver, isolated synthetic duration input; no production
        # duration data or default buffer policy is changed.
        task=self.add('確認驅蟲紀錄')
        for duration in (2,estimate['quarters']):
            with self.main.connect() as db:
                db.execute('UPDATE weekly_tasks SET quarters=? WHERE task_id=?',(duration,task))
            preview=self.request('POST',PREVIEW).json()
            self.assertIn(preview['solver_status'],('OPTIMAL','FEASIBLE'))
            self.request('POST','/api/schedule/apply/'+preview['plan_id'])
            with self.main.connect() as db:
                row=db.execute('SELECT quarters FROM weekly_tasks WHERE task_id=?',(task,)).fetchone()
                self.assertEqual(row['quarters'],duration)

    def test_paired_duration_distributions_with_real_solver_and_replay(self):
        """Synthetic workload only: train/test streams separate, fixed trace per policy."""
        from weekly_schedule import duration_estimate
        from collections import defaultdict
        from random import Random
        from itertools import combinations
        from time import perf_counter
        self.week()
        count=12
        ids=[f'uncertainty-{i:02d}' for i in range(count)]
        # All synthetic tasks are observation-qualified; one worker has a 7-hour
        # Monday with a noon break and 7-hour weekly capacity, other days unavailable.
        with self.main.connect() as db:
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date)
                VALUES (1,'general','2026-11-01','2027-11-01')""")
            db.execute("UPDATE staff SET available_hours=7,weekly_hours=7,shift_start='09:00',shift_end='17:00',break_start='12:00',break_end='13:00' WHERE id=1")
            db.execute("UPDATE staff SET available_hours=0,weekly_hours=0 WHERE id=2")
        for day in self.week()['days'][1:]:
            self.shift(staff=1,day=day,attending=False)
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,1,'健康狀態待確認','health:observation',?,2,?,?)""",
                [(tid,0 if i<2 else 3,MONDAY,MONDAY) for i,tid in enumerate(ids)])
        # Actual replay never pretends unassigned work is completed. Overlap is
        # measured on the planned starts using actual durations; sequential replay
        # separately measures delayed starts and overtime under no extra staffing.
        def replay(plan,actual,reservation):
            groups=defaultdict(list)
            for c in plan['changes']:
                if c['task_id'] in actual and c['after'][0] is not None:
                    sid,day,start=c['after']
                    self.assertEqual(sid,1)
                    self.assertEqual(day,MONDAY)
                    self.assertTrue((36<=start and start+reservation<=48) or
                                    (52<=start and start+reservation<=68))
                    groups[(sid,day)].append((start,c['task_id']))
            assigned=sum(map(len,groups.values()))
            planned_overlap=delayed=late_finish=urgent_delayed=overtime=actual_busy=0
            for schedule in groups.values():
                for (s1,id1),(s2,id2) in combinations(schedule,2):
                    self.assertTrue(s1+reservation<=s2 or s2+reservation<=s1)
                    planned_overlap+=int(s1<s2+actual[id2] and s2<s1+actual[id1])
                finish=36
                for start,tid in sorted(schedule):
                    begin=max(start,finish)
                    # Preserve lunch in the execution model; work is uninterrupted.
                    if begin<52 and begin+actual[tid]>48:
                        begin=52
                    delayed+=int(begin>start)
                    urgent_delayed+=int(tid in ids[:2] and begin>start)
                    finish=begin+actual[tid]
                    late_finish+=int(finish>68)
                    actual_busy+=actual[tid]
                overtime+=max(0,finish-68)
            return {'assigned':assigned,'unassigned':count-assigned,
                    'planned_conflict_pairs':planned_overlap,'delayed_starts':delayed,
                    'urgent_delayed':urgent_delayed,'urgent_unassigned':2-sum(tid in ids[:2] for group in groups.values() for _,tid in group),
                    'end_of_shift_misses':late_finish,'overtime_quarters':overtime,
                    'reserved_quarters':assigned*reservation,'actual_work_quarters':actual_busy,
                    'unused_reserved_capacity_quarters':max(0,28-assigned*reservation)}
        def run_workload(base_seed,separate_streams=False):
            rows=[]
            for name,offsets in [('normal',[0,0,0,1]),('long_tail',[0,0,0,1,2,6]),
                                 ('burst',[0,0,1,3,4,4])]:
                seed=base_seed+len(rows)
                rng=Random(seed)
                training=[2+rng.choice(offsets) for _ in range(120)]
                evaluation_rng=Random(seed+100000) if separate_streams else rng
                actual={tid:2+evaluation_rng.choice(offsets) for tid in ids}
                if name=='burst':
                    for tid in ids[4:8]:actual[tid]=6
                for policy,q in [('nominal',None),('median',.5),('p90',.9)]:
                    reservation=2 if q is None else duration_estimate(2,training,quantile=q)['quarters']
                    with self.main.connect() as db:
                        db.executemany('UPDATE weekly_tasks SET quarters=? WHERE task_id=?',[(reservation,tid) for tid in ids])
                    started=perf_counter()
                    plan=self.request('POST',PREVIEW+'&priority_policy=urgent_first&solver_budget_seconds=2').json()
                    elapsed=round((perf_counter()-started)*1000,2)
                    self.assertIn(plan['solver_status'],('OPTIMAL','FEASIBLE'))
                    self.assertTrue(plan['plan_id'])
                    stats=replay(plan,actual,reservation)
                    self.assertLessEqual(stats['reserved_quarters'],28)
                    self.assertEqual(stats['assigned']+stats['unassigned'],count)
                    rows.append({'distribution':name,'policy':policy,'seed':seed,'evaluation_seed':seed+100000 if separate_streams else None,
                        'load':count,
                        'training_n':len(training),'evaluation_n':count,'reservation':reservation,
                        'training_missing':0,'overshoots_all_tasks':sum(x>reservation for x in actual.values()),
                        'actual_trace':list(actual.values()),'solver_status':plan['solver_status'],
                        'http_elapsed_ms':elapsed,'solver_elapsed_ms':plan['rescheduling']['elapsed_ms'],
                        'assigned_rate':stats['assigned']/count,
                        'planned_utilization':stats['reserved_quarters']/28,
                        'actual_workload_ratio':stats['actual_work_quarters']/28,**stats})
                group=rows[-3:]
                self.assertEqual(group[0]['actual_trace'],group[1]['actual_trace'])
                self.assertEqual(group[0]['actual_trace'],group[2]['actual_trace'])
                self.assertLessEqual(group[2]['overshoots_all_tasks'],group[0]['overshoots_all_tasks'])
            return rows

        rows=run_workload(20261203)
        print('CORE_DURATION_PAIRED '+json.dumps(rows,ensure_ascii=False))
        # Preserve the original nine development cases and replay the same three
        # policies on two additional loads with separate training/evaluation streams.
        extra=[]
        for count,seed in ((6,20261213),(18,20261223)):
            all_ids=[f'uncertainty-{i:02d}' for i in range(18)]
            ids=all_ids[:count]
            with self.main.connect() as db:
                db.executemany("""INSERT OR IGNORE INTO weekly_tasks
                    (task_id,animal_id,label,skill,priority,quarters,earliest,due)
                    VALUES (?,1,'健康狀態待確認','health:observation',?,2,?,?)""",
                    [(tid,0 if i<2 else 3,'2027-11-01','2027-11-01') for i,tid in enumerate(all_ids)])
                db.executemany('UPDATE weekly_tasks SET earliest=?,due=? WHERE task_id=?',
                    [(MONDAY,MONDAY,tid) if tid in ids else ('2027-11-01','2027-11-01',tid) for tid in all_ids])
            workload=run_workload(seed,separate_streams=True)
            self.assertEqual(len(workload),9)
            self.assertTrue(all(row['load']==count for row in workload))
            self.assertTrue(all(row['training_n']==120 and row['evaluation_n']==count for row in workload))
            extra.extend(workload)
        self.assertEqual(len(rows)+len(extra),27)
        print('CORE_DURATION_MULTI_LOAD_DEV '+json.dumps(extra,ensure_ascii=False))

    def test_schedule_apply_final_write_failure_preserves_plan_and_business_data(self):
        import hashlib
        self.add('確認驅蟲紀錄')
        self.week()
        p=self.request('POST',PREVIEW).json()
        self.assertTrue(p['changes'])
        url='/api/schedule/apply/'+p['plan_id']
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_events','weekly_reports','weekly_plans',
                                      'weekly_applied','ai_task_versions','consistency_dirty')}
        before=snapshot()
        with self.main.connect() as db:
            db.execute("""CREATE TRIGGER isolated_schedule_rollback BEFORE INSERT ON weekly_applied
                BEGIN SELECT RAISE(ABORT,'isolated schedule rollback'); END""")
        try:
            with TestClient(self.main.app,raise_server_exceptions=False) as client:
                failure=client.post(url,headers=self.manager)
            self.assertEqual(failure.status_code,500)
            trace=json.loads(failure.headers['X-Decision-Trace'])
            self.assertEqual({k:v for k,v in trace.items() if k!='trace_id'},
                {'function':'apply_schedule_preview','transaction_result':'unknown','outcome':'error','http_status':500})
            self.assertRegex(trace['trace_id'],r'^[a-f0-9]{32}$')
            for private in (p['plan_id'],self.manager['Authorization'],'isolated schedule rollback'):
                self.assertNotIn(private,failure.text+failure.headers['X-Decision-Trace'])
            self.assertEqual(snapshot(),before)
        finally:
            with self.main.connect() as db:
                db.execute('DROP TRIGGER isolated_schedule_rollback')
        applied=self.request('POST',url).json()
        self.assertTrue(applied['ok'])
        receipt=applied['decision_trace']
        self.assertEqual(receipt['transaction_result'],'committed')
        self.assertEqual(receipt['outcome'],'applied')
        self.assertEqual(receipt['receipt_ref'],hashlib.sha256(p['plan_id'].encode()).hexdigest())
        self.assertNotEqual(receipt['trace_id'],trace['trace_id'])
        after=snapshot()
        rejection=self.request('POST',url,expected=409)
        rejected=json.loads(rejection.headers['X-Decision-Trace'])
        self.assertEqual(rejected['transaction_result'],'unknown')
        self.assertEqual(rejected['outcome'],'rejected')
        self.assertEqual(rejected['http_status'],409)
        self.assertNotIn('receipt_ref',rejected)
        self.assertEqual(snapshot(),after)

    def test_placement_rule_oracle_and_shift_review_policy(self):
        """Independent finite fixture expectations, not calls to the validator as oracle."""
        from time import perf_counter
        from math import ceil

        self.week()
        fixed, probe = 'rule-oracle-fixed', 'rule-oracle-probe'
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,1,?,'admin:records',3,1,?,?)""",
                [(fixed,'確認疫苗紀錄',TUESDAY,TUESDAY),
                 (probe,'確認驅蟲紀錄',TUESDAY,TUESDAY)])
        self.place(fixed,1,day=TUESDAY)
        endpoint='/api/schedule/tasks/'+probe+'/placement'
        def snap():
            with self.main.connect() as db:
                return tuple(db.iterdump())
        def rows(table):
            with self.main.connect() as db:
                return [tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
        # Expected IDs derive from this known 15-minute fixture: one fixed
        # 09:00 slot, 09:30 break, skill sets, earliest Tuesday, and capacity.
        cases=[
            ('early',1,MONDAY,'09:00',{'SCHEDULE.EARLIEST'},422),
            ('skill',2,TUESDAY,'10:00',{'SCHEDULE.ELIGIBILITY'},422),
            ('break',1,TUESDAY,'09:30',{'SCHEDULE.BREAK','SCHEDULE.ELIGIBILITY'},422),
            ('overlap',1,TUESDAY,'09:00',{'SCHEDULE.OVERLAP'},409),
            ('capacity',1,TUESDAY,'10:00',{'SCHEDULE.DAILY_CAPACITY'},409),
            ('adjacent',1,TUESDAY,'09:15',set(),200),
        ]
        ids=set()
        timings=[]
        rejected=0
        for name,staff,day,start,expected,status in cases:
            with self.subTest(case=name):
                if name=='capacity':
                    self.shift(staff=1,day=TUESDAY,attending=True,hours=0.25)
                elif name=='adjacent':
                    self.shift(staff=1,day=TUESDAY,attending=True,hours=1.25)
                body={'staff_id':staff,'day':day,'start_time':start,'locked':True}
                before=snap()
                t0=perf_counter()
                p=self.request('POST',endpoint+'-preview',body).json()
                timings.append((perf_counter()-t0)*1000)
                self.assertEqual(snap(),before)
                actual={item['rule_id'] for item in p['blockers']}
                self.assertEqual(actual,expected)
                self.assertEqual(len(p['blockers']),len(expected))
                self.assertEqual(p['application_available'],not expected)
                for finding in p['blockers']:
                    self.assertEqual((finding['severity'],finding['entity_type'],finding['entity_id']),
                                     ('hard','task',probe))
                    self.assertEqual(finding['http_status'],status)
                ids.update(actual)
                self.request('PATCH',endpoint,{**body,'expected_preview':p['preview_version']},expected=status)
                if expected:
                    self.assertEqual(snap(),before)
                    rejected+=1
                else:
                    with self.main.connect() as db:
                        row=db.execute('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',(probe,)).fetchone()
                        self.assertEqual(tuple(row),(1,TUESDAY,37))
        self.assertEqual(len(ids),5)
        self.assertEqual(rejected,5)
        # A valid leave update is review-required rather than a hard rejection.
        # It must not silently unassign either locked pending task.
        shift_url='/api/schedule/shifts/1/'+TUESDAY
        leave={'attending':False,'shift_start':'09:00','shift_end':'11:00',
               'break_start':'09:30','break_end':'10:00','available_hours':1.25,'scheduled_hours':0}
        before=snap()
        p=self.request('POST',shift_url+'/impact-preview',leave).json()
        self.assertEqual(snap(),before)
        self.assertTrue(p['requires_rescheduling_review'])
        self.assertEqual((p['assigned_quarters'],p['after_capacity_quarters']),(2,0))
        affected={item['task_id']:item for item in p['affected_tasks']}
        self.assertEqual(set(affected),{fixed,probe})
        for item in affected.values():
            self.assertTrue(item['fixed'])
            self.assertEqual(set(item['rule_ids']),
                             {'SCHEDULE.ATTENDANCE','SCHEDULE.ELIGIBILITY','SCHEDULE.DAILY_CAPACITY'})
        preserved={table:rows(table) for table in
                   ('weekly_tasks','weekly_reports','animals','vaccination_records','deworming_events')}
        events=rows('weekly_events')
        self.request('PUT',shift_url,{**leave,'expected_preview':p['preview_version']})
        self.assertEqual({table:rows(table) for table in preserved},preserved)
        self.assertEqual(rows('weekly_events')[:-1],events)
        with self.main.connect() as db:
            self.assertEqual(db.execute('SELECT attending FROM staff_daily_shifts WHERE staff_id=1 AND day=?',
                                       (TUESDAY,)).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT staff_id,event FROM weekly_events ORDER BY id DESC LIMIT 1').fetchone()[:],
                             (1,'leave'))
        times=sorted(timings)
        print('CORE_SCHEDULE_RULE_DEV '+json.dumps({
            'placement_cases':len(cases),'hard_rule_ids':sorted(ids),
            'rejected_unchanged':rejected,'legal_placement':1,
            'review_affected_tasks':len(affected),'review_rule_ids':3,
            'preview_http_p50_ms':round(times[ceil(len(times)*.5)-1],3),
            'preview_http_p95_ms':round(times[ceil(len(times)*.95)-1],3),
            'scope':'synthetic development fixture; not cross-service full acceptance'
        },sort_keys=True))

    def test_placement_preflight_is_scoped_versioned_and_atomic(self):
        tid=self.add('確認驅蟲紀錄')
        other=self.add('確認疫苗紀錄')
        endpoint='/api/schedule/tasks/'+tid+'/placement'
        body={'staff_id':1,'day':MONDAY,'start_time':'09:00','locked':True}
        def snap():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_reports','weekly_events',
                                      'weekly_task_operation_history','weekly_task_lifecycle_events')}
        before=snap()
        self.request('POST',endpoint+'-preview',body,self.staff,expected=403)
        p=self.request('POST',endpoint+'-preview',body).json()
        self.assertTrue(p['application_available'],p)
        self.assertEqual(snap(),before)
        self.request('PATCH',endpoint,{**body,'start_time':'09:15','expected_preview':p['preview_version']},expected=409)
        self.assertEqual(snap(),before)
        self.place(other,1)
        self.request('PATCH',endpoint,{**body,'expected_preview':p['preview_version']},expected=409)
        blocked=self.request('POST',endpoint+'-preview',body).json()
        self.assertFalse(blocked['application_available'])
        overlap=next(x for x in blocked['blockers'] if x['rule_id']=='SCHEDULE.OVERLAP')
        self.assertEqual(overlap['severity'],'hard')
        self.assertEqual(overlap['actual'][0]['edge_type'],'resource_conflict')
        self.assertEqual(overlap['actual'][0]['to_task_id'],other)
        self.request('PATCH',endpoint,{**body,'expected_preview':blocked['preview_version']},expected=409)
        self.request('PATCH','/api/schedule/tasks/'+other+'/placement',{'staff_id':None})
        p=self.request('POST',endpoint+'-preview',body).json()
        self.request('PATCH',endpoint,{**body,'expected_preview':p['preview_version']})
        self.assertEqual(next(x for x in self.week()['tasks'] if x['task_id']==tid)['staff_id'],1)
        self.request('PATCH',endpoint,{**body,'expected_preview':p['preview_version']},expected=409)

    def test_schedule_preview_and_concurrent_apply_are_atomic(self):
        """Real HTTP requests, isolated SQLite, same revision; only one apply may commit."""
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        self.add('確認驅蟲紀錄')
        self.week()
        def snapshot():
            with self.main.connect() as db:
                return {table:[tuple(row) for row in db.execute('SELECT * FROM '+table+' ORDER BY rowid')]
                        for table in ('animals','weekly_tasks','weekly_reports','weekly_events',
                                      'weekly_report_instances','weekly_report_instance_dependencies',
                                      'vaccination_records','deworming_events','weekly_applied')}
        before = snapshot()
        plan = self.request('POST',PREVIEW).json()
        self.assertEqual(snapshot(),before)
        self.assertTrue(plan['plan_id'])
        self.assertTrue(plan['changes'])
        barrier = Barrier(2,timeout=15)
        def submit():
            barrier.wait()
            return self.client.post('/api/schedule/apply/'+plan['plan_id'],
                                    headers=self.manager).status_code
        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = [pool.submit(submit) for _ in range(2)]
            self.assertEqual(sorted([first.result(),second.result()]),[200,409])
        after = snapshot()
        for table in ('animals','weekly_reports','weekly_report_instances',
                      'weekly_report_instance_dependencies','vaccination_records','deworming_events'):
            self.assertEqual(after[table],before[table],table)
        with self.main.connect() as db:
            self.assertIsNone(db.execute('SELECT 1 FROM weekly_plans WHERE plan_id=?',
                                         (plan['plan_id'],)).fetchone())
            for change in plan['changes']:
                row = db.execute('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',
                                 (change['task_id'],)).fetchone()
                self.assertEqual(list(row),change['after'])
        self.request('POST','/api/schedule/apply/'+plan['plan_id'],expected=409)
        self.assertEqual(snapshot(),after)

    def test_single_plan_commits_assignments_for_all_seven_days(self):
        with self.main.connect() as db:
            db.execute("UPDATE staff SET weekly_hours=0 WHERE id=1")
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            db.execute("""INSERT INTO vaccination_records (animal_id,administered_date,next_due_date)
                VALUES (1,'2026-11-01','2027-11-01')""")
        self.week()
        with self.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,1,'確認驅蟲紀錄','admin:records',3,1,?,'2026-11-29')""",
                [(f'balance-{i}',MONDAY) for i in range(7)])
        plan = self.request('POST',PREVIEW).json()
        self.assertIn(plan['solver_status'],('OPTIMAL','FEASIBLE'))
        self.request('POST','/api/schedule/apply/'+plan['plan_id'])
        week = self.week()
        scheduled = [t for t in week['tasks'] if t['task_id'].startswith('balance-') and t['staff_id']]
        self.assertEqual(sorted(t['day'] for t in scheduled),week['days'])
        self.assertEqual(week['schedule_status'],'applied')
        self.request('POST','/api/schedule/preview?week=2026-11-16',expected=409)

    def test_chat_live_queries_scopes_and_session_context(self):
        self.week()
        def ask(question, headers=None, context=None):
            return self.request('POST','/api/chat',{'question':question,'context':context},headers).json()
        self.assertEqual(ask('目前還能容納多少動物？')['source'],'db')
        self.assertIn('1 隻',ask('目前收容多少動物？')['answer'])
        self.assertIn('剩餘',ask('哪些員工還有剩餘工時？')['answer'])
        self.assertIn('共',ask('本週有哪些任務尚未安排？')['answer'])
        self.assertIn('共',ask('今天有哪些緊急任務？')['answer'])
        self.assertIn('observer',ask('observer 還有多少工時？')['answer'])
        self.assertIn('班表',ask('哪些員工還有剩餘工時？')['sources'][0])
        tid = self.add('確認驅蟲紀錄')
        self.place(tid,1)
        self.assertIn('Test',ask('我今天有哪些任務？',self.staff)['answer'])
        self.assertIn('Test',ask('本週我還有哪些工作未完成？',self.staff)['answer'])
        self.assertNotIn('Test',ask('我今天有哪些任務？',self.other)['answer'])
        self.assertIn('沒有可查看',ask('動物 #1 有驅蟲嗎？',self.other)['answer'])
        health = ask('Test 最近的健康狀況？',self.staff)
        self.assertEqual(health['source'],'db')
        self.assertIsNone(health['fallback_reason']) # factual read does not invoke AI
        summary=ask('整理 Test 健康狀況',self.staff)
        self.assertEqual(summary['source'],'db')
        self.assertEqual(summary['fallback_reason'],'missing_key')
        self.assertIsNotNone(health['context'])
        self.assertIn('沒有具日期',ask('牠有驅蟲嗎？',self.staff,health['context'])['answer'])
        self.assertIn('沒有可查看',ask('牠有驅蟲嗎？',self.login('02'),health['context'])['answer'])
        with self.main.connect() as db:
            db.execute("INSERT INTO deworming_events(animal_id,intake_date,completed_date) VALUES (1,'2026-11-01','2026-11-23')")
            db.execute("INSERT INTO animals(name,species) VALUES ('Second','cat')")
        self.assertIn(MONDAY,ask('牠有驅蟲嗎？',self.staff,health['context'])['answer'])
        self.assertIn('2 隻',ask('目前收容多少動物？')['answer'])
        self.assertEqual(ask('DELETE FROM animals')['source'],'rules')
        self.request('POST','/api/chat',{'question':'動物 #1','sql':'DELETE FROM animals'},expected=422)
        self.request('GET','/api/llm/usage',headers=self.staff,expected=403)
        self.assertEqual(self.request('GET','/api/llm/usage').json()['used'],0)

    def test_chat_structured_dates_synonyms_and_signed_followup(self):
        self.week()
        task=self.add('確認驅蟲紀錄')
        self.place(task,1,day=TUESDAY)
        def ask(q,context=None,headers=None):
            return self.request('POST','/api/chat',{'question':q,'context':context},headers).json()
        workload=ask('今天誰最忙？')
        self.assertEqual(workload['intent'],'staff_workload')
        self.assertEqual(workload['query']['start'],MONDAY)
        tomorrow=ask('observer 明天有哪些工作？')
        self.assertEqual(tomorrow['intent'],'staff_schedule')
        self.assertEqual(tomorrow['query']['start'],TUESDAY)
        self.assertIn('Test',tomorrow['answer'])
        afternoon=ask('下午呢？',tomorrow['context'])
        self.assertEqual(afternoon['query']['start'],TUESDAY)
        self.assertEqual(afternoon['query']['period'],'afternoon')
        self.assertNotIn('Test',afternoon['answer'])
        morning=ask('明天上午誰比較有空？')
        self.assertEqual(morning['intent'],'staff_availability')
        self.assertEqual(morning['query']['period'],'morning')
        self.assertEqual(morning['query']['start'],TUESDAY)
        invalid=ask('2026-02-30 有哪些工作？')
        self.assertEqual(invalid['source'],'rules')
        self.assertIn('有效日期',invalid['answer'])
        denied=ask('observer 明天有哪些工作？',headers=self.other)
        self.assertIn('沒有可查看',denied['answer'])
        self.assertNotIn('Test',denied['answer'])
        stolen=ask('下午呢？',tomorrow['context'],headers=self.other)
        self.assertNotIn('Test',stolen['answer'])
        self.assertEqual(ask('delete from animals')['source'],'rules')

    def test_chat_native_tool_call_validated_read_only_dispatch(self):
        import httpx
        import llm_service
        self.week()
        config={'GEMINI_API_KEY':'fake-key','LLM_DATA_APPROVED':'1',
                'LLM_MAX_REQUESTS_PER_DAY':'10','LLM_MAX_REQUESTS_PER_MINUTE':'10',
                'LLM_MAX_INPUT_TOKENS_PER_MINUTE':'30000'}
        url=httpx.Request('POST','https://generativelanguage.googleapis.com')
        ok=httpx.Response(200,request=url,json={'candidates':[{'finishReason':'STOP','content':{
            'role':'model','parts':[{'functionCall':{'name':'query_shelter','args':{
                'intent':'staff_availability','period':'all_day','sort':'most','count_only':False}}}]}}]})
        mocked=Mock(return_value=ok)
        # Test-only SDK serialization with an explicit fake key and MockTransport.
        self.assertTrue(llm_service.REAL_GEMINI_TRANSPORT_APPROVED)
        with patch.dict('os.environ',config), patch.object(llm_service,'http_client',side_effect=lambda:
            httpx.Client(transport=httpx.MockTransport(mocked),follow_redirects=False)), \
                patch.object(llm_service, 'REAL_GEMINI_TRANSPORT_APPROVED', True):
            result=self.request('POST','/api/chat',{'question':'今天哪位能抽身支援？'}).json()
            self.assertEqual(result['intent_source'],'gemini_function')
            self.assertEqual(result['intent'],'staff_availability')
            self.assertIn('剩餘',result['answer'])
            self.assertEqual(mocked.call_count,1)
            sent=mocked.call_args.args[0].content.decode()
            self.assertIn('query_shelter',sent)
            self.assertNotIn('observer',sent)
            self.assertNotIn('Test',sent)
        self.assertTrue(llm_service.REAL_GEMINI_TRANSPORT_APPROVED)

    def test_chat_mocked_gemini_is_deidentified_and_degrades(self):
        import httpx
        import llm_service
        tid = self.add('確認驅蟲紀錄')
        self.place(tid,1)
        config = {'GEMINI_API_KEY':'fake-key','LLM_DATA_APPROVED':'1','LLM_MAX_REQUESTS_PER_DAY':'10',
                  'LLM_MAX_REQUESTS_PER_MINUTE':'10','LLM_MAX_INPUT_TOKENS_PER_MINUTE':'10000'}
        url = httpx.Request('POST','https://generativelanguage.googleapis.com')
        ok = httpx.Response(200,request=url,json={'candidates':[{'finishReason':'STOP',
            'content':{'parts':[{'text':'{"order":[1,0]}'}]}}]})
        mocked = Mock(side_effect=[ok,httpx.Response(503,request=url)])
        # Operational transport is approved; the test uses only a fake HTTP transport.
        self.assertTrue(llm_service.REAL_GEMINI_TRANSPORT_APPROVED)
        with patch.dict('os.environ',config), patch.object(llm_service,'http_client',side_effect=lambda:
            httpx.Client(transport=httpx.MockTransport(mocked), follow_redirects=False)), \
                patch.object(llm_service, 'REAL_GEMINI_TRANSPORT_APPROVED', True):
            def ask():
                return self.request('POST','/api/chat',{'question':'整理 Test 健康狀況'},self.staff).json()
            # Ordinary factual reads must not use the transport or quota.
            direct=self.request('POST','/api/chat',{'question':'Test 健康狀況？'},self.staff).json()
            self.assertEqual(direct['source'],'db')
            self.assertIsNone(direct['fallback_reason'])
            self.assertEqual(mocked.call_count,0)
            first = ask()
            self.assertEqual(first['source'],'gemini')
            sent = mocked.call_args.args[0].content.decode()
            self.assertNotIn('Test',sent)
            self.assertNotIn('observer',sent)
            second = ask()
            self.assertEqual(second['source'],'db')
            self.assertEqual(second['fallback_reason'],'upstream_error')
            self.assertEqual(ask()['source'],'db')
            self.assertEqual(mocked.call_count,2)
        self.assertTrue(llm_service.REAL_GEMINI_TRANSPORT_APPROVED)
