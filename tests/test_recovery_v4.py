"""V4 candidate tests using production-shaped records and shared compensation writer."""
from itertools import product
from pathlib import Path
import json
import random
import sqlite3
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import care_recovery as service
import report_history as history
import clinical_record_correction as clinical
import recovery_projection as projection
import cascade_compensation as cascade
import task_journal
import test_care_recovery as previous
import test_recovery_v3 as v3

SCHEMA='''CREATE TABLE vaccination_records (id INTEGER PRIMARY KEY, animal_id INTEGER NOT NULL, vaccine_type TEXT NOT NULL DEFAULT 'general', administered_date TEXT NOT NULL, next_due_date TEXT NOT NULL, source TEXT NOT NULL DEFAULT 'staff_report', UNIQUE(animal_id,vaccine_type,administered_date));
CREATE TABLE deworming_events (animal_id INTEGER NOT NULL, intake_date TEXT NOT NULL, completed_date TEXT NOT NULL, source TEXT NOT NULL DEFAULT 'staff_report', PRIMARY KEY(animal_id,intake_date));
CREATE TABLE weekly_issues (task_id TEXT PRIMARY KEY, animal_id INTEGER NOT NULL, note TEXT NOT NULL, resolved_at TEXT);
CREATE TABLE weekly_events (id INTEGER PRIMARY KEY, animal_id INTEGER, staff_id INTEGER, event TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE care_summary_cache (task_id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, payload TEXT NOT NULL);'''


class V4Tests(unittest.TestCase):
    def setUp(self):
        self.fixture=previous.RecoveryTests(); self.fixture.setUp(); self.addCleanup(self.fixture.doCleanups)
        self.db=self.fixture.db
        self.db.executescript(SCHEMA)
        with self.db: service.migrate(self.db)

    def task(self,tid): return dict(self.db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone())
    def new_task(self,tid,label='照護測試',aid=1,state='pending',staff=8):
        self.db.execute('INSERT INTO weekly_tasks VALUES (?,?,?,?,?,?,?)',(tid,aid,label,state,staff,3,'2026-11-29'))
        return self.task(tid)
    def snap(self,aid=1):
        return {**service.field_snapshot(self.db,aid),**{t:[dict(r) for r in self.db.execute('SELECT * FROM '+t+' WHERE animal_id=?',(aid,))] for t in clinical.TABLES}}
    def attested(self,table='vaccination_records'):
        self.db.execute("UPDATE weekly_tasks SET state='cancelled' WHERE task_id='e'")
        tid='d' if table=='vaccination_records' else 'dw'
        if tid=='dw':self.new_task(tid,'基礎驅蟲')
        before=self.snap()
        self.db.execute('INSERT INTO weekly_reports VALUES (?,?,?,?,?)',(tid,7,'done','','2026-11-29T10:00:00+08:00'))
        rid=history.record_submission(self.db,tid,1,before['intake_date'],42)
        if table=='vaccination_records':
            self.db.execute("INSERT INTO vaccination_records VALUES(11,1,'general','2026-11-29','2027-11-29','staff_report')")
            self.db.execute("UPDATE animals SET vaccinated='yes' WHERE id=1")
            key={'id':11}
        else:
            self.db.execute("INSERT INTO deworming_events VALUES(1,'2026-11-20','2026-11-29','staff_report')")
            self.db.execute("UPDATE animals SET dewormed='yes' WHERE id=1")
            key={'animal_id':1,'intake_date':'2026-11-20'}
        self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id=?",(tid,))
        service.capture_effects(self.db,tid,self.task(tid)['label'],before,self.snap(),42)
        fid=service.fact(self.db,rid)['fact_id'];p=service.fact_review_preview(self.db,fid,True)
        service.review_fact(self.db,fid,1,True,'verified_performed','醫療核對','醫療紀錄 #A',p['fingerprint'],'fact:'+fid)
        return rid,fid,key
    def amend(self,fid,table,key,p,keyid='A',manager=True):
        return clinical.amend(self.db,fid,manager,1,table,key,p['new_date'],'更正日期','紀錄 A',p['fingerprint'],keyid,service)
    def test_vaccine_date_exact_amendment_and_idempotency(self):
        with self.db:
            rid,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
            self.assertEqual(p['blockers'],[]);self.assertEqual(p['after']['next_due_date'],'2027-11-27')
            out=self.amend(fid,'vaccination_records',key,p);self.assertEqual(out,self.amend(fid,'vaccination_records',key,p))
            self.assertEqual(clinical.get_row(self.db,'vaccination_records',key)['administered_date'],'2026-11-27')
            self.assertEqual(self.db.execute('SELECT count(*) FROM vaccination_records').fetchone()[0],1)
            self.assertEqual(service.fact(self.db,rid)['status'],'verified_performed')
            self.assertEqual(self.task('d')['state'],'done')
            row=self.db.execute('SELECT * FROM weekly_clinical_record_amendments').fetchone()
            self.assertEqual(json.loads(row['before_row'])['administered_date'],'2026-11-29')
            self.assertEqual(row['actor_id'],1)
            self.assertTrue(clinical.records(self.db,fid,True)[0]['matches'])
            self.assertTrue(projection.verify(self.db,1,True)['matches'])
    def test_second_date_amendment_uses_last_version(self):
        with self.db:
            _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27');self.amend(fid,'vaccination_records',key,p)
            p2=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-26');self.amend(fid,'vaccination_records',key,p2,'B')
            self.assertEqual(p2['before']['administered_date'],'2026-11-27')
            self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_clinical_record_amendments').fetchone()[0],2)
    def test_deworm_date_preserves_intake_and_others(self):
        with self.db:
            _,fid,key=self.attested('deworming_events');self.db.execute("INSERT INTO deworming_events VALUES(2,'2026-11-20','2026-11-29','staff_report')")
            p=clinical.preview(self.db,fid,True,'deworming_events',key,'2026-11-25');self.amend(fid,'deworming_events',key,p)
            self.assertEqual(clinical.get_row(self.db,'deworming_events',key)['completed_date'],'2026-11-25')
            self.assertEqual(self.db.execute('SELECT completed_date FROM deworming_events WHERE animal_id=2').fetchone()[0],'2026-11-29')
    def test_no_clinical_date_outside_stay_or_report(self):
        with self.db:
            _,fid,key=self.attested()
            for day in ('2026-11-19','2026-11-30','2026-02-30','20261127'):
                with self.assertRaises(ValueError):clinical.preview(self.db,fid,True,'vaccination_records',key,day)
            with self.assertRaises(ValueError):clinical.preview(self.db,fid,True,'vaccination_records',{'id':12},'2026-11-27')
    def test_identical_record_reinsertion_not_same_incarnation(self):
        with self.db:
            _,fid,key=self.attested()
            row=clinical.get_row(self.db,'vaccination_records',key)
            self.db.execute('DELETE FROM vaccination_records WHERE id=11')
            self.db.execute('INSERT INTO vaccination_records(id,animal_id,vaccine_type,administered_date,next_due_date,source) VALUES(?,?,?,?,?,?)',tuple(row[k] for k in ('id','animal_id','vaccine_type','administered_date','next_due_date','source')))
            self.assertFalse(clinical.records(self.db,fid,True)[0]['matches'])
            with self.assertRaises(ValueError):clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
    def test_other_dose_added_after_preview_is_stale(self):
        with self.db:
            _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
            self.db.execute("INSERT INTO vaccination_records VALUES(12,1,'other','2026-11-25','2027-11-25','staff_report')")
            with self.assertRaises(ValueError):self.amend(fid,'vaccination_records',key,p)
    def test_date_collision(self):
        with self.db:
            _,fid,key=self.attested();self.db.execute("INSERT INTO vaccination_records VALUES(12,1,'general','2026-11-27','2027-11-27','staff_report')")
            with self.assertRaises(ValueError):clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
    def test_stale_plan_or_external_change(self):
        with self.db:
            _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
            self.db.execute("UPDATE vaccination_records SET next_due_date='2027-12-01' WHERE id=11")
            with self.assertRaises(ValueError):self.amend(fid,'vaccination_records',key,p)
            self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_clinical_record_amendments').fetchone()[0],0)
    def test_annual_work_blocks_date_amendment(self):
        with self.db:
            _,fid,key=self.attested();self.new_task('1:疫苗施打@2027-11-29','疫苗施打')
            p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
            self.assertIn('1:疫苗施打@2027-11-29',p['blockers'])
            with self.assertRaises(ValueError):self.amend(fid,'vaccination_records',key,p)
    def test_new_dependent_task_invalidates_preview(self):
        with self.db:
            _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
            self.new_task('annual','疫苗施打')
            with self.assertRaises(ValueError):self.amend(fid,'vaccination_records',key,p)
    def test_role_and_cross_stay(self):
        with self.db:
            _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
            with self.assertRaises(PermissionError):self.amend(fid,'vaccination_records',key,p,manager=False)
            with self.assertRaises(PermissionError):clinical.records(self.db,fid,False)
            self.db.execute("UPDATE animals SET intake_date='2026-11-30' WHERE id=1")
            with self.assertRaises(ValueError):clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
    def test_clinical_atomic_rollback(self):
        with self.db: _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27')
        baseline=projection.version(self.db,1)
        with self.assertRaises(RuntimeError):
            with self.db:
                self.db.execute('BEGIN IMMEDIATE');self.amend(fid,'vaccination_records',key,p);raise RuntimeError('simulated failure')
        self.assertEqual(clinical.get_row(self.db,'vaccination_records',key)['administered_date'],'2026-11-29')
        self.assertEqual(projection.version(self.db,1),baseline)
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_clinical_record_amendments').fetchone()[0],0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM weekly_reversal_idempotency WHERE op_key='A'").fetchone()[0],0)
    def test_clinical_audit_is_immutable(self):
        with self.db:
            _,fid,key=self.attested();p=clinical.preview(self.db,fid,True,'vaccination_records',key,'2026-11-27');self.amend(fid,'vaccination_records',key,p)
            with self.assertRaises(sqlite3.IntegrityError):self.db.execute('DELETE FROM weekly_clinical_record_amendments')
    def test_projection_replay_workload_and_issue(self):
        with self.db:
            self.new_task('w');initial=projection.version(self.db,1)
            self.db.execute("INSERT INTO weekly_issues VALUES ('w',1,'test',NULL)")
            before=projection.replay(self.db,1,initial)
            self.assertEqual(projection.metrics(before['rows'])['unresolved_issues'],0)
            now=projection.verify(self.db,1,True);self.assertTrue(now['matches']);self.assertEqual(now['metrics']['unresolved_issues'],1)
            self.db.execute("UPDATE weekly_tasks SET staff_id=NULL WHERE task_id='w'")
            self.db.execute("UPDATE weekly_issues SET resolved_at='2026-11-29' WHERE task_id='w'")
            after=projection.verify(self.db,1,True);self.assertTrue(after['matches']);self.assertEqual(after['metrics']['unresolved_issues'],0)
            self.assertEqual(sum(x['quarters'] for x in now['metrics']['assigned_quarters'])-sum(x['quarters'] for x in after['metrics']['assigned_quarters']),3)
    def test_projection_replacement_and_primary_key_change(self):
        with self.db:
            self.new_task('w');self.db.execute("INSERT OR REPLACE INTO weekly_tasks VALUES('w',1,'new','pending',8,4,'2026-11-29')")
            self.db.execute("UPDATE weekly_tasks SET task_id='w-new' WHERE task_id='w'")
            self.assertTrue(projection.verify(self.db,1,True)['matches'])
    def test_projection_detects_uncaptured_drift(self):
        with self.db:
            self.db.execute('DROP TRIGGER weekly_projection_weekly_tasks_update')
            self.db.execute("UPDATE weekly_tasks SET quarters=99 WHERE task_id='a'")
            result=projection.verify(self.db,1,True);self.assertFalse(result['matches']);self.assertIn('weekly_tasks',result['differences'])
            with self.assertRaises(PermissionError):projection.verify(self.db,1,False)
    def test_projection_no_changes_on_verify_and_migration(self):
        with self.db:
            before=projection.version(self.db,1);service.migrate(self.db);self.assertEqual(projection.version(self.db,1),before)
        data=list(self.db.iterdump());projection.verify(self.db,1,True);self.assertEqual(list(self.db.iterdump()),data)
    def test_projection_actor_and_immutability(self):
        with self.db:
            projection.audit(self.db,self.task('a'),42,'employee','test')
            row=self.db.execute("SELECT * FROM weekly_recovery_projection_events WHERE operation='audit'").fetchone()
            self.assertEqual(row['actor_id'],42)
            with self.assertRaises(sqlite3.IntegrityError):self.db.execute('UPDATE weekly_recovery_projection_events SET actor_id=99')
    def chain(self):
        rid=self.fixture.submit('a','injured')
        for t in ('seed','middle','tail','alt'):self.new_task(t)
        cascade.register(self.db,'middle',[['seed']],'test_rule')
        cascade.register(self.db,'tail',[['middle']],'test_rule')
        return rid
    def plan(self,*seeds):return cascade.expand(self.db,1,[self.task(t) for t in seeds],lambda t:False)
    def test_cascade_multilevel_and_atomic_writer(self):
        with self.db:
            rid=self.chain();plan=self.plan('seed')
            self.assertEqual([g['root'] for g,d,r in plan],['middle','tail'])
            self.assertTrue(all(d=='remove_pending' for g,d,r in plan))
            before=projection.verify(self.db,1,True)['metrics'];instances=[task_journal.current(self.db,t) for t in ('seed','middle','tail')]
            for t in [self.task('seed')]+[g['tasks'][0] for g,d,r in plan]:
                service.cancel_pending_task(self.db,rid,t,1,'admin','test',lambda db,t,u,op:projection.audit(db,t,u,'admin',op))
            after=projection.verify(self.db,1,True)
            self.assertTrue(after['matches']);self.assertEqual(sum(x['quarters'] for x in before['assigned_quarters'])-sum(x['quarters'] for x in after['metrics']['assigned_quarters']),9)
            self.assertEqual(len(service.notifications(self.db,8)),3)
            self.assertEqual([self.db.execute('SELECT disposition FROM weekly_task_instances WHERE instance_id=?',(x,)).fetchone()[0] for x in instances],['cancelled']*3)
    def test_cascade_preserves_started_and_its_children(self):
        with self.db:
            self.chain();self.db.execute("UPDATE weekly_tasks SET state='in_progress' WHERE task_id='middle'")
            result=self.plan('seed');self.assertEqual([(g['root'],d,g['started']) for g,d,r in result],[('middle','retain',True)])
    def test_cascade_keeps_other_or_source(self):
        with self.db:
            self.new_task('s');self.new_task('alt');self.new_task('t');cascade.register(self.db,'t',[['s'],['alt']],'rule')
            self.assertEqual(self.plan('s'),[])
            self.assertEqual([g['root'] for g,d,r in self.plan('s','alt')],['t'])
    def test_cascade_and_requires_every_source(self):
        with self.db:
            for t in ('s','alt','t'):self.new_task(t)
            cascade.register(self.db,'t',[['s','alt']],'rule')
            self.assertEqual([g['root'] for g,d,r in self.plan('s')],['t'])
    def test_cascade_cycle_rejected(self):
        with self.db:
            self.new_task('s');self.new_task('t');cascade.register(self.db,'t',[['s']],'rule')
            with self.assertRaises(ValueError):cascade.register(self.db,'s',[['t']],'rule')
    def test_cascade_cross_animal_rejected(self):
        with self.db:
            self.new_task('s',aid=2);self.new_task('t')
            with self.assertRaises(ValueError):cascade.register(self.db,'t',[['s']],'rule')
    def test_cascade_stale_instance_fails_closed(self):
        with self.db:
            self.chain();self.db.execute("DELETE FROM weekly_tasks WHERE task_id='middle'");self.new_task('middle')
            with self.assertRaises(ValueError):self.plan('seed')
    def test_cascade_new_manual_source_retained(self):
        with self.db:
            self.chain();self.db.execute('CREATE TABLE weekly_new_tasks(task_id TEXT PRIMARY KEY)');self.db.execute("INSERT INTO weekly_new_tasks VALUES ('middle')")
            result=self.plan('seed');self.assertEqual([(g['root'],d) for g,d,r in result],[('middle','retain')])
    def test_cascade_independent_clinical_source_retained(self):
        with self.db:
            self.chain();result=cascade.expand(self.db,1,[self.task('seed')],lambda t:t['task_id']=='middle')
            self.assertEqual([(g['root'],d) for g,d,r in result],[('middle','retain')])
    def test_cascade_rollback_all_rows_notifications_and_journal(self):
        with self.db:rid=self.chain()
        before=list(self.db.iterdump())
        with self.assertRaises(RuntimeError):
            with self.db:
                self.db.execute('BEGIN IMMEDIATE'); plan=self.plan('seed')
                for t in [self.task('seed')]+[g['tasks'][0] for g,d,r in plan]:service.cancel_pending_task(self.db,rid,t,1,'admin','test',lambda *a:None)
                raise RuntimeError('failure')
        self.assertEqual(list(self.db.iterdump()),before)
    def test_exhaustive_three_valued_support(self):
        cases=0
        for vals in product((True,False,None),repeat=3):
            a,b,c=vals;actual=cascade._supported([['a','b'],['c']],dict(zip('abc',vals)))
            possibilities={((x and y) or z) for x,y,z in product(*[(True,False) if v is None else (v,) for v in vals])}
            expected=next(iter(possibilities)) if len(possibilities)==1 else None
            self.assertEqual(actual,expected);cases+=1
        self.assertEqual(cases,27)
    def test_random_projection_matches_independent_model(self):
        rng=random.Random(20261130);model={}
        with self.db:
            for _ in range(250):
                tid='random:'+str(rng.randrange(20));action=rng.randrange(3)
                if tid not in model:
                    self.new_task(tid,staff=8);model[tid]=self.task(tid)
                elif action==0:
                    self.db.execute('DELETE FROM weekly_tasks WHERE task_id=?',(tid,));del model[tid]
                else:
                    state=rng.choice(['pending','done','in_progress','cancelled']);self.db.execute('UPDATE weekly_tasks SET state=? WHERE task_id=?',(state,tid));model[tid]['state']=state
                replayed={t['task_id']:t for t in projection.replay(self.db,1)['rows']['weekly_tasks'] if t['task_id'].startswith('random:')}
                self.assertEqual(replayed,model)


class V4HTTPTests(unittest.TestCase):
    def setUp(self):
        self.fixture=v3.V3HTTPTests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.request=self.fixture.request
        with self.fixture.fixture.legacy.connect() as db:
            db.executescript(SCHEMA)
            self.fixture.fixture.migrate(db)
            # New report with an actual production-shaped vaccine record. The
            # V3 HTTP fixture has a second active vaccine fact on animal 2; use a new animal.
            db.execute("INSERT INTO animals VALUES(3,'2026-11-20',1,'healthy','unknown','unknown','unknown')")
            db.execute("INSERT INTO weekly_tasks VALUES('v4',3,'疫苗施打','done',7,2,'2026-11-29')")
            before={**service.field_snapshot(db,3),'vaccination_records':[],'deworming_events':[]}
            db.execute("INSERT INTO weekly_reports VALUES('v4',7,'done','','2026-11-29')")
            rid=history.record_submission(db,'v4',3,'2026-11-20',42)
            db.execute("INSERT INTO vaccination_records VALUES(20,3,'general','2026-11-29','2027-11-29','staff_report')")
            after={**before,'vaccination_records':[dict(db.execute('SELECT * FROM vaccination_records WHERE id=20').fetchone())]}
            service.capture_effects(db,'v4','疫苗施打',before,after,42)
            self.fid=service.fact(db,rid)['fact_id'];p=service.fact_review_preview(db,self.fid,True)
            service.review_fact(db,self.fid,1,True,'verified_performed','reason','evidence',p['fingerprint'],'fact-v4')
        self.path='/care-facts/'+self.fid+'/clinical-records'
    def test_clinical_http_full_round_trip(self):
        self.assertEqual(self.request('GET',self.path,42).status_code,403)
        self.assertEqual(self.request('GET',self.path,1).status_code,200)
        body={'table':'vaccination_records','key':{'id':20},'new_date':'2026-11-27'}
        self.assertEqual(self.request('POST',self.path+'/preview',42,json=body).status_code,403)
        p=self.request('POST',self.path+'/preview',1,json=body);self.assertEqual(p.status_code,200,p.text)
        payload={**body,'reason':'核對','evidence_reference':'紀錄','fingerprint':p.json()['fingerprint'],'idempotency_key':'http-amend'}
        self.assertEqual(self.request('POST',self.path+'/amend',42,json=payload).status_code,403)
        r=self.request('POST',self.path+'/amend',1,json=payload);self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self.request('POST',self.path+'/amend',1,json=payload).json(),r.json())
        self.assertEqual(r.json()['record']['administered_date'],'2026-11-27')
    def test_projection_http_permissions(self):
        self.assertEqual(self.request('GET','/animals/3/recovery-projection',42).status_code,403)
        r=self.request('GET','/animals/3/recovery-projection',1);self.assertEqual(r.status_code,200,r.text);self.assertTrue(r.json()['matches'])
        self.assertEqual(self.request('GET','/animals/99/recovery-projection',1).status_code,409)

if __name__=='__main__':unittest.main()
