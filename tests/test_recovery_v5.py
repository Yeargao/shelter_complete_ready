"""V5 clinical void and annual reschedule contracts. No external API, production DB or deploy."""
import json
import sqlite3
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import care_recovery as service
import report_history as history
import clinical_void as void
import clinical_record_correction as clinical
import annual_vaccine_schedule as annual
import recovery_projection as projection
import task_journal
import test_recovery_v4 as v4

class VoidTests(unittest.TestCase):
    def setUp(self):
        self.fixture=v4.V4Tests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups);self.db=self.fixture.db
    def dispute(self,fid):
        p=service.fact_review_preview(self.db,fid,True)
        service.review_fact(self.db,fid,1,True,'disputed','未實際施作','核對紀錄',p['fingerprint'],'dispute:'+fid)
    def attested(self,table='vaccination_records'):
        rid,fid,key=self.fixture.attested(table);self.dispute(fid);return rid,fid,key
    def apply(self,fid,p,key='void',manager=True):
        return void.apply(self.db,fid,manager,1,'誤報未施作','核對編號 A',p['fingerprint'],key,service)
    def preview(self,fid):return void.preview(self.db,fid,True,service)
    def child(self,label='更新疫苗紀錄',state='pending',created=True):
        self.fixture.new_task('child',label,state=state)
        history.record_dependency(self.db,'d','child','child',created)
    def test_void_vaccine_archives_and_replays(self):
        with self.db:
            rid,fid,key=self.attested();p=self.preview(fid);self.assertEqual(p['blockers'],[])
            self.assertEqual(p['clinical_changes'],{'vaccinated':'unknown'})
            result=self.apply(fid,p);self.assertEqual(result,self.apply(fid,p));self.assertIsNone(clinical.get_row(self.db,'vaccination_records',key))
            row=self.db.execute('SELECT * FROM weekly_clinical_voids').fetchone();self.assertEqual(json.loads(row['archived_row'])['id'],11)
            self.assertEqual(service.fact(self.db,rid)['status'],'verified_not_performed')
            self.assertEqual(service.field_snapshot(self.db,1)['fields']['vaccinated'],'unknown')
            self.assertEqual(self.fixture.task('d')['state'],'done');self.assertTrue(projection.verify(self.db,1,True)['matches'])
            self.assertFalse(service.fact_review_preview(self.db,fid,True)['allowed'])
            with self.assertRaises(sqlite3.IntegrityError):self.db.execute('DELETE FROM weekly_clinical_voids')
    def test_void_deworm(self):
        with self.db:
            rid,fid,key=self.attested('deworming_events');p=self.preview(fid);self.assertEqual(p['blockers'],[]);self.apply(fid,p)
            self.assertIsNone(clinical.get_row(self.db,'deworming_events',key));self.assertEqual(service.field_snapshot(self.db,1)['fields']['dewormed'],'unknown')
    def test_manager_and_dispute_required(self):
        with self.db:
            _,fid,key=self.fixture.attested()
            with self.assertRaises(ValueError):self.preview(fid)
            self.dispute(fid);p=self.preview(fid)
            with self.assertRaises(PermissionError):void.preview(self.db,fid,False,service)
            with self.assertRaises(PermissionError):self.apply(fid,p,manager=False)
    def test_void_exact_unstarted_child_releases_assignment(self):
        with self.db:
            rid,fid,key=self.attested();self.child();p=self.preview(fid);self.assertEqual(p['blockers'],[]);self.assertEqual(len(p['cancellations']),1)
            self.apply(fid,p);self.assertEqual(self.db.execute("SELECT state FROM weekly_tasks WHERE task_id='child'").fetchone()[0],'cancelled')
            self.assertEqual(len(service.notifications(self.db,8)),1)
            self.assertFalse(service.downstream(self.db,rid)['uncertain']);self.assertFalse(service.protection(self.db,{'task_id':'d'})['blocked'])
            self.assertIsNone(self.fixture.task('child')['staff_id'])
            self.assertIsNone(self.fixture.task('child')['day'])
            with self.assertRaises(sqlite3.IntegrityError):
                self.fixture.new_task('child','更新疫苗紀錄')
            self.fixture.new_task('new-child','更新疫苗紀錄')
            self.assertEqual(service.downstream(self.db,rid)['tasks'],[])
    def test_started_child_and_shared_child_block(self):
        with self.db:
            _,fid,key=self.attested();self.child(state='in_progress');p=self.preview(fid);self.assertTrue(p['blockers'])
            with self.assertRaises(ValueError):self.apply(fid,p)
            self.assertIsNotNone(clinical.get_row(self.db,'vaccination_records',key));self.assertEqual(self.fixture.task('child')['state'],'in_progress')
    def test_shared_child_blocks_void(self):
        with self.db:
            rid,fid,key=self.attested();self.child()
            before=self.fixture.snap();self.fixture.new_task('other','健康狀態待確認')
            self.db.execute("INSERT INTO weekly_reports VALUES ('other',8,'healthy','','2026-11-29')")
            history.record_submission(self.db,'other',1,before['intake_date'],43)
            self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id='other'")
            history.record_dependency(self.db,'other','child','child',False)
            self.assertTrue(self.preview(fid)['blockers'])
    def test_legacy_dose_link_blocks_void(self):
        with self.db:
            rid,fid,key=self.attested();self.db.execute('CREATE TABLE task_vaccination_link(animal_id INTEGER,label TEXT,record_id INTEGER)')
            self.db.execute("INSERT INTO task_vaccination_link VALUES(1,'疫苗施打',11)")
            self.assertIn('legacy_vaccination_record_link',self.preview(fid)['blockers'])
    def test_existing_unowned_child_blocks(self):
        with self.db:
            _,fid,key=self.attested();self.child(created=False);p=self.preview(fid);self.assertTrue(p['blockers'])
    def test_preview_stale_and_other_dose_blocks(self):
        with self.db:
            _,fid,key=self.attested();p=self.preview(fid)
            self.db.execute("INSERT INTO vaccination_records VALUES(12,1,'general','2026-11-21','2027-11-21','legacy')")
            self.assertTrue(self.preview(fid)['blockers'])
            with self.assertRaises(ValueError):self.apply(fid,p)
    def test_recreated_row_blocks(self):
        with self.db:
            _,fid,key=self.attested();self.db.execute('DELETE FROM vaccination_records WHERE id=11');self.db.execute("INSERT INTO vaccination_records VALUES(11,1,'general','2026-11-29','2027-11-29','staff_report')")
            with self.assertRaises(ValueError):self.preview(fid)
    def test_void_savepoint_on_failure(self):
        with self.db:
            _,fid,key=self.attested();self.child();p=self.preview(fid)
            self.db.execute("CREATE TRIGGER fail_cancel BEFORE UPDATE OF state ON weekly_tasks WHEN OLD.task_id='child' AND NEW.state='cancelled' BEGIN SELECT RAISE(ABORT,'failure'); END")
            before=list(self.db.iterdump())
            with self.assertRaises(sqlite3.IntegrityError):self.apply(fid,p)
            self.assertEqual(before,list(self.db.iterdump()))
    def test_void_field_replay_excludes_active_invalid_fact(self):
        with self.db:
            rid,fid,key=self.attested();self.apply(fid,self.preview(fid))
            # Another same-field assertion comes after a void; withdrawing it
            # must not resurrect the voided active report's value.
            before=self.fixture.snap();self.fixture.new_task('later','確認疫苗紀錄')
            self.db.execute("INSERT INTO weekly_reports VALUES ('later',8,'yes','','2026-11-29')")
            later=history.record_submission(self.db,'later',1,before['intake_date'],43)
            self.db.execute("UPDATE animals SET vaccinated='yes' WHERE id=1");self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id='later'")
            service.capture_effects(self.db,'later','確認疫苗紀錄',before,self.fixture.snap(),43)
            service.apply_replay(self.db,later,self.fixture.snap())
            self.assertEqual(service.field_snapshot(self.db,1)['fields']['vaccinated'],'unknown')

class AnnualTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.db.row_factory=sqlite3.Row;self.addCleanup(self.db.close)
        self.db.executescript('''PRAGMA foreign_keys=ON;
        CREATE TABLE animals(id INTEGER PRIMARY KEY,intake_date TEXT,is_active INTEGER,health_status TEXT,vaccinated TEXT,dewormed TEXT,sterilized TEXT);
        INSERT INTO animals VALUES(1,'2026-11-20',1,'healthy','unknown','unknown','unknown');
        CREATE TABLE weekly_tasks (task_id TEXT PRIMARY KEY, animal_id INTEGER NOT NULL, label TEXT NOT NULL, skill TEXT NOT NULL, priority INTEGER NOT NULL, quarters INTEGER NOT NULL, earliest TEXT NOT NULL, due TEXT, recurring INTEGER NOT NULL DEFAULT 0, day TEXT, staff_id INTEGER, start INTEGER, state TEXT NOT NULL DEFAULT 'pending', locked INTEGER NOT NULL DEFAULT 0, reason TEXT, note TEXT);
        CREATE TABLE weekly_reports(task_id TEXT PRIMARY KEY,staff_id INTEGER NOT NULL,result TEXT NOT NULL,note TEXT NOT NULL,reported_at TEXT NOT NULL);
        CREATE TABLE weekly_report_dependencies(parent_id TEXT,child_id TEXT,PRIMARY KEY(parent_id,child_id));
        CREATE TABLE weekly_report_owned_tasks(task_id TEXT PRIMARY KEY);
        CREATE TABLE weekly_clinical_versions(animal_id INTEGER,field TEXT,version INTEGER,PRIMARY KEY(animal_id,field));
        ''')
        self.db.executescript(v4.SCHEMA)
        for f in service.FIELDS:self.db.execute(f'''CREATE TRIGGER version_{f} AFTER UPDATE OF {f} ON animals BEGIN INSERT INTO weekly_clinical_versions VALUES(NEW.id,'{f}',1) ON CONFLICT(animal_id,field) DO UPDATE SET version=version+1;END''')
        with self.db:history.migrate(self.db);service.migrate(self.db)
    def task(self,tid):return dict(self.db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone())
    def new(self,tid,label,day='2026-11-29',staff=7,due=None):
        self.db.execute('INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,locked) VALUES(?,1,?,\'health\',3,2,?,?,?,?,40,1)',(tid,label,due or day,due,day,staff))
    def snap(self):return {**service.field_snapshot(self.db,1),**{t:[dict(r) for r in self.db.execute('SELECT * FROM '+t)] for t in clinical.TABLES}}
    def submit(self,tid):
        self.db.execute('INSERT INTO weekly_reports VALUES (?,7,\'done\',\'\',\'2026-11-29\')',(tid,));rid=history.record_submission(self.db,tid,1,'2026-11-20',42);self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id=?",(tid,));return rid
    def setup_annual(self,bind=True):
        self.new('dose','疫苗施打');b=self.snap();rid=self.submit('dose')
        self.db.execute("INSERT INTO vaccination_records VALUES(11,1,'general','2026-11-29','2027-11-29','staff_report')");self.db.execute("UPDATE animals SET vaccinated='yes' WHERE id=1");service.capture_effects(self.db,'dose','疫苗施打',b,self.snap(),42)
        fid=service.fact(self.db,rid)['fact_id'];p=service.fact_review_preview(self.db,fid,True);service.review_fact(self.db,fid,1,True,'verified_performed','核對','記錄',p['fingerprint'],'verify')
        self.new('update','更新疫苗紀錄');self.submit('update');self.new('annual','疫苗施打','2027-11-29',8,'2027-11-29')
        history.record_dependency(self.db,'update','annual','annual',True);self.db.execute("INSERT INTO weekly_report_dependencies VALUES('update','annual')");self.db.execute("INSERT INTO weekly_report_owned_tasks VALUES('annual')")
        if bind:annual.bind(self.db,'update','annual',clinical.get_row(self.db,'vaccination_records',{'id':11}))
        return fid
    def preview(self,fid,day='2026-11-27'):return clinical.preview(self.db,fid,True,'vaccination_records',{'id':11},day)
    def amend(self,fid,p,key='date'):return clinical.amend(self.db,fid,True,1,'vaccination_records',{'id':11},p['new_date'],'更正','核對',p['fingerprint'],key,service)
    def test_bound_annual_releases_and_replans(self):
        with self.db:
            fid=self.setup_annual();p=self.preview(fid);self.assertEqual(p['blockers'],[]);self.assertEqual(len(p['schedule_changes']),1);iid=task_journal.current(self.db,'annual')
            r=self.amend(fid,p);self.assertEqual(r,self.amend(fid,p));t=self.task('annual');self.assertEqual(t['due'],'2027-11-27');self.assertIsNone(t['staff_id']);self.assertIsNone(t['day']);self.assertIsNone(t['start']);self.assertEqual(t['locked'],0);self.assertEqual(task_journal.current(self.db,'annual'),iid)
            self.assertEqual(len(service.notifications(self.db,8)),1);self.assertTrue(projection.verify(self.db,1,True)['matches'])
            p2=self.preview(fid,'2026-11-26');self.assertEqual(p2['blockers'],[]);self.amend(fid,p2,'date2');self.assertEqual(self.task('annual')['due'],'2027-11-26')
    def test_unbound_annual_blocked(self):
        with self.db:
            fid=self.setup_annual(False);self.assertIn('annual',self.preview(fid)['blockers'])
    def test_started_annual_blocked(self):
        with self.db:
            fid=self.setup_annual();self.db.execute("UPDATE weekly_tasks SET state='in_progress' WHERE task_id='annual'");self.assertIn('annual',self.preview(fid)['blockers'])
    def test_date_collision_or_changed_assignment(self):
        with self.db:
            fid=self.setup_annual();p=self.preview(fid);self.db.execute("UPDATE weekly_tasks SET staff_id=9 WHERE task_id='annual'")
            with self.assertRaises(ValueError):self.amend(fid,p)
            self.new('duplicate','疫苗施打','2027-11-27',9,'2027-11-27');self.assertTrue(self.preview(fid)['blockers'])
    def test_unbound_second_source_blocks(self):
        with self.db:
            fid=self.setup_annual();self.new('other','確認疫苗紀錄');self.submit('other');history.record_dependency(self.db,'other','annual','annual',False);self.db.execute("INSERT INTO weekly_report_dependencies VALUES('other','annual')");self.assertIn('annual',self.preview(fid)['blockers'])
    def test_amend_savepoint_even_if_error_caught(self):
        with self.db:
            fid=self.setup_annual();p=self.preview(fid)
            self.db.execute("CREATE TRIGGER fail_annual BEFORE UPDATE ON weekly_tasks WHEN OLD.task_id='annual' BEGIN SELECT RAISE(ABORT,'failure'); END")
            before=list(self.db.iterdump())
            with self.assertRaises(sqlite3.IntegrityError):self.amend(fid,p)
            self.assertEqual(before,list(self.db.iterdump()))
    def test_legacy_dose_link_blocks_date(self):
        with self.db:
            fid=self.setup_annual();self.db.execute('CREATE TABLE task_vaccination_link(animal_id INTEGER,label TEXT,record_id INTEGER)')
            self.db.execute("INSERT INTO task_vaccination_link VALUES(1,'疫苗施打',11)")
            self.assertIn('legacy_vaccination_record_link',self.preview(fid)['blockers'])
    def test_rollback_amend_and_reschedule(self):
        with self.db:fid=self.setup_annual();p=self.preview(fid)
        before=list(self.db.iterdump())
        with self.assertRaises(RuntimeError):
            with self.db:
                self.db.execute('BEGIN IMMEDIATE');self.amend(fid,p);raise RuntimeError('failure')
        self.assertEqual(before,list(self.db.iterdump()))

class VoidHTTPTests(unittest.TestCase):
    def setUp(self):
        self.fixture=v4.V4HTTPTests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups);self.request=self.fixture.request;self.fid=self.fixture.fid
        self.path='/care-facts/'+self.fid+'/clinical-void'
    def test_http_permissions_and_idempotency(self):
        p=self.request('GET','/care-facts/'+self.fid+'/preview',1).json()
        review=self.request('POST','/care-facts/'+self.fid+'/review',1,json={'decision':'disputed','reason':'核對','evidence_reference':'記錄','fingerprint':p['fingerprint'],'idempotency_key':'dispute-v5'});self.assertEqual(review.status_code,200,review.text)
        self.assertEqual(self.request('GET',self.path+'/preview',42).status_code,403)
        p=self.request('GET',self.path+'/preview',1);self.assertEqual(p.status_code,200,p.text);self.assertEqual(p.json()['blockers'],[])
        b={'reason':'誤報','evidence_reference':'核對','fingerprint':p.json()['fingerprint'],'idempotency_key':'void-v5'}
        self.assertEqual(self.request('POST',self.path,42,json=b).status_code,403)
        r=self.request('POST',self.path,1,json=b);self.assertEqual(r.status_code,200,r.text);self.assertEqual(self.request('POST',self.path,1,json=b).json(),r.json())

if __name__=='__main__':unittest.main()
