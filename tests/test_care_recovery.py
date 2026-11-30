"""SQLite contracts for the candidate recovery service (not full Shelter HTTP tests)."""
import json
import random
import sqlite3
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import care_recovery as service
import report_history as history

DAY='2026-11-20'

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.row_factory=sqlite3.Row
        self.addCleanup(self.db.close)
        self.db.executescript('''PRAGMA foreign_keys=ON;
        CREATE TABLE weekly_tasks(task_id TEXT PRIMARY KEY,animal_id INTEGER NOT NULL,label TEXT NOT NULL,state TEXT NOT NULL,
          staff_id INTEGER,quarters INTEGER,day TEXT);
        CREATE TABLE weekly_reports(task_id TEXT PRIMARY KEY,staff_id INTEGER NOT NULL,result TEXT NOT NULL,note TEXT NOT NULL,reported_at TEXT NOT NULL);
        CREATE TABLE animals(id INTEGER PRIMARY KEY,intake_date TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT,sterilized TEXT);
        CREATE TABLE weekly_clinical_versions(animal_id INTEGER,field TEXT,version INTEGER,PRIMARY KEY(animal_id,field));
        INSERT INTO animals VALUES(1,'2026-11-20','healthy','unknown','unknown','unknown');
        INSERT INTO animals VALUES(2,'2026-11-20','healthy','unknown','unknown','unknown');
        ''')
        for field in service.FIELDS:
            self.db.execute(f'''CREATE TRIGGER version_{field} AFTER UPDATE OF {field} ON animals BEGIN
              INSERT INTO weekly_clinical_versions VALUES(NEW.id,'{field}',1)
              ON CONFLICT(animal_id,field) DO UPDATE SET version=version+1; END''')
        self.db.executemany('INSERT INTO weekly_tasks VALUES (?,?,?,?,?,?,?)',[(t,a,l,'pending',7,2,'2026-11-29') for t,a,l in [
            ('a',1,'健康狀態待確認'),('b',1,'健康狀態待確認'),('c',1,'健康問題追蹤'),('d',1,'疫苗施打'),('e',1,'確認疫苗紀錄'),('x',2,'健康狀態待確認')]])
        with self.db: history.migrate(self.db); service.migrate(self.db)

    def snapshot(self,aid=1):
        return {**service.field_snapshot(self.db,aid),'vaccination_records':[],'deworming_events':[]}

    def submit(self,tid,result='healthy',field='health_status',value=None,aid=1,medical=None):
        before=self.snapshot(aid)
        self.db.execute('INSERT INTO weekly_reports VALUES (?,?,?,?,?)',(tid,7,result,'','2026-11-29T10:00:00+08:00'))
        rid=history.record_submission(self.db,tid,aid,before['intake_date'],42)
        if field is not None: self.db.execute(f'UPDATE animals SET {field}=? WHERE id=?',(value if value is not None else result,aid))
        self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id=?",(tid,))
        after=self.snapshot(aid)
        if medical: after['vaccination_records']=[medical]
        label=self.db.execute('SELECT label FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()[0]
        service.capture_effects(self.db,tid,label,before,after,42)
        return rid

    def withdraw(self,tid,rid,aid=1):
        service.apply_replay(self.db,rid,self.snapshot(aid))
        self.assertEqual(history.record_withdrawal(self.db,tid,42,'employee','reason','correction'),rid)
        service.invalidate_requests(self.db,rid)
        self.db.execute('DELETE FROM weekly_reports WHERE task_id=?',(tid,))
        self.db.execute("UPDATE weekly_tasks SET state='pending' WHERE task_id=?",(tid,))

    def test_later_valid_report_survives(self):
        with self.db:
            a=self.submit('a','injured'); b=self.submit('b','sick')
            self.withdraw('a',a)
            self.assertEqual(self.snapshot()['fields']['health_status'],'sick')
            self.withdraw('b',b)
            self.assertEqual(self.snapshot()['fields']['health_status'],'healthy')

    def test_completion_retains_observation_as_later_replay_source(self):
        with self.db:
            a=self.submit('a','injured')
            self.assertEqual(service.withdrawal_replay(self.db,a,self.snapshot(),'completion')['changes'],{})
            service.apply_withdrawal_replay(self.db,a,self.snapshot(),'completion',42,'employee')
            history.record_withdrawal(self.db,'a',42,'employee','retain observation','completion')
            self.db.execute("DELETE FROM weekly_reports WHERE task_id='a'")
            self.db.execute("UPDATE weekly_tasks SET state='pending' WHERE task_id='a'")
            self.assertEqual(self.snapshot()['fields']['health_status'],'injured')
            b=self.submit('b','sick')
            self.withdraw('b',b)
            self.assertEqual(self.snapshot()['fields']['health_status'],'injured')
            self.assertEqual(self.db.execute("SELECT COUNT(*) FROM weekly_report_events WHERE report_id=? AND event_type='COMPLETION_OBSERVATION_RETAINED'",(a,)).fetchone()[0],1)

    def test_reverse_order_then_replay(self):
        with self.db:
            a=self.submit('a','injured'); b=self.submit('b','sick')
            self.withdraw('b',b)
            self.assertEqual(self.snapshot()['fields']['health_status'],'injured')
            self.withdraw('a',a)
            self.assertEqual(self.snapshot()['fields']['health_status'],'healthy')

    def test_same_value_affirmation_preserved(self):
        with self.db:
            a=self.submit('a','injured'); b=self.submit('b','injured')
            self.withdraw('a',a)
            self.assertEqual(self.snapshot()['fields']['health_status'],'injured')
            self.withdraw('b',b)
            self.assertEqual(self.snapshot()['fields']['health_status'],'healthy')

    def test_external_write_fails_closed(self):
        with self.db:
            a=self.submit('a','injured')
            self.db.execute("UPDATE animals SET health_status='sick' WHERE id=1")
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['health_status'])
            with self.assertRaises(ValueError): service.apply_replay(self.db,a,self.snapshot())

    def test_external_same_value_write_detected(self):
        with self.db:
            a=self.submit('a','injured')
            self.db.execute("UPDATE animals SET health_status='injured' WHERE id=1")
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['health_status'])

    def test_cross_stay_fails_closed(self):
        with self.db:
            a=self.submit('a','injured')
            self.db.execute("UPDATE animals SET intake_date='2026-11-29' WHERE id=1")
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['stay_or_report'])

    def test_cross_animal_preserved(self):
        with self.db:
            a=self.submit('a','injured'); self.submit('x','sick',aid=2)
            self.withdraw('a',a)
            self.assertEqual(self.snapshot(2)['fields']['health_status'],'sick')

    def test_physical_attestation_is_not_normal_withdrawal(self):
        with self.db:
            rid=self.submit('d','done','vaccinated','yes',medical={'id':4})
            f=service.fact(self.db,rid)
            self.assertEqual(f['status'],'attested_needs_verification')
            self.assertTrue(service.protection(self.db,{'task_id':'d'})['blocked'])
            self.assertEqual(service.replay_plan(self.db,rid,self.snapshot())['changes'],{})

    def test_failed_physical_attempt_still_protected(self):
        with self.db:
            rid=self.submit('d','failed',field=None)
            self.assertEqual(json.loads(service.fact(self.db,rid)['payload'])['result'],'failed')
            self.assertTrue(service.protection(self.db,{'task_id':'d'})['blocked'])

    def test_confirmation_with_medical_record_protected(self):
        with self.db:
            rid=self.submit('e','yes','vaccinated','yes',medical={'id':5})
            self.assertIsNotNone(service.fact(self.db,rid))
            self.assertTrue(service.protection(self.db,{'task_id':'e'})['blocked'])

    def test_replay_does_not_duplicate_fact(self):
        with self.db:
            first=self.submit('e','yes','vaccinated','yes')
            second=self.submit('d','done','vaccinated','yes',medical={'id':1})
            self.withdraw('e',first)
            self.assertEqual(self.snapshot()['fields']['vaccinated'],'yes')
            self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_care_facts').fetchone()[0],1)
            self.assertEqual(service.fact(self.db,second)['report_id'],second)

    def test_graph_multi_level_and_shared(self):
        with self.db:
            a=self.submit('a','injured'); b=self.submit('b','sick')
            history.record_dependency(self.db,'a','c','c',True)
            history.record_dependency(self.db,'b','c','c',False)
            c=self.submit('c','improving',field=None)
            history.record_dependency(self.db,'c','d','d',True)
            d=self.submit('d','done','vaccinated','yes')
            impact=service.downstream(self.db,a)
            self.assertFalse(impact['cycle'])
            self.assertEqual([t['task_id'] for t in impact['tasks']],['c','d'])
            self.assertEqual(impact['tasks'][0]['other_sources'],1)
            self.assertTrue(impact['tasks'][1]['protected'])

    def test_cycle_flag_and_no_infinite_loop(self):
        with self.db:
            a=self.submit('a','injured'); self.submit('b','sick')
            history.record_dependency(self.db,'a','b','b',False)
            history.record_dependency(self.db,'b','a','a',False)
            self.assertTrue(service.downstream(self.db,a)['cycle'])
            self.assertTrue(service.protection(self.db,{'task_id':'a'})['blocked'])

    def test_changed_rereport_cannot_schedule_duplicate_physical_care(self):
        with self.db:
            a=self.submit('e','no',field=None)
            history.record_dependency(self.db,'e','d','d',True)
            self.submit('d','done','vaccinated','yes')
            self.withdraw('e',a)
            with self.assertRaises(ValueError): service.check_rereport(self.db,'e',DAY,'changed','疫苗施打')

    def test_legacy_scope_not_invented(self):
        with self.db:
            self.db.execute("INSERT INTO weekly_reports VALUES('a',7,'injured','','2026-11-29')")
            r=service.active_report(self.db,'a')
            self.assertTrue(service.downstream(self.db,r['report_id'])['uncertain'])
            b=self.submit('b','sick')
            self.assertEqual(service.replay_plan(self.db,b,self.snapshot())['unverified'],['unverified_report_history'])

    def test_request_owner_and_duplicate(self):
        with self.db:
            a=self.submit('a','injured')
            with self.assertRaises(PermissionError): service.request_correction(self.db,'a',43,8,'correction','reason')
            q=service.request_correction(self.db,'a',42,7,'correction','reason')
            self.assertEqual(service.request_correction(self.db,'a',42,7,'correction','reason')['request_id'],q['request_id'])
            with self.assertRaises(ValueError): service.request_correction(self.db,'a',42,7,'completion','different')
            self.assertEqual(service.requests(self.db,43,False),[])
            self.assertEqual(len(service.requests(self.db,1,True)),1)

    def test_correction_reject_and_withdraw(self):
        with self.db:
            self.submit('a','injured')
            q=service.request_correction(self.db,'a',42,7,'correction','reason')
            with self.assertRaises(PermissionError): service.decide(self.db,q['request_id'],43,False,'withdrawn','')
            with self.assertRaises(PermissionError): service.decide(self.db,q['request_id'],42,False,'rejected','reason')
            service.decide(self.db,q['request_id'],42,False,'withdrawn','')
            q=service.request_correction(self.db,'a',42,7,'correction','reason')
            service.decide(self.db,q['request_id'],1,True,'rejected','reason')
            self.assertEqual({x['status'] for x in service.requests(self.db,42,False)},{'withdrawn','rejected'})

    def test_approval_tied_to_compensation(self):
        with self.db:
            rid=self.submit('a','injured')
            q=service.request_correction(self.db,'a',42,7,'correction','reason')
            with self.assertRaises(PermissionError): service.check_approval(self.db,q['request_id'],'a','correction',False)
            with self.assertRaises(ValueError): service.decide(self.db,q['request_id'],1,True,'approved','reason')
            service.check_approval(self.db,q['request_id'],'a','correction',True)
            service.apply_replay(self.db,rid,self.snapshot())
            history.record_withdrawal(self.db,'a',1,'admin','reason','correction')
            service.decide(self.db,q['request_id'],1,True,'approved','reason',rid)
            self.db.execute("DELETE FROM weekly_reports WHERE task_id='a'")
            self.assertEqual(service.requests(self.db,42,False)[0]['status'],'approved')

    def test_obsolete_cannot_approve_new_report(self):
        with self.db:
            rid=self.submit('a','injured')
            q=service.request_correction(self.db,'a',42,7,'correction','reason')
            self.withdraw('a',rid); new=self.submit('a','sick')
            self.assertNotEqual(new,rid)
            with self.assertRaises(ValueError): service.check_approval(self.db,q['request_id'],'a','correction',True)
            self.assertEqual(service.requests(self.db,42,False)[0]['status'],'obsolete')

    def test_idempotency_key_content_and_actor(self):
        with self.db:
            h=service.operation_hash('a',{'mode':'completion'})
            self.assertIsNone(service.prior_operation(self.db,42,'key',h))
            service.save_operation(self.db,42,'key',h,{'ok':True})
            self.assertEqual(service.prior_operation(self.db,42,'key',h),{'ok':True})
            self.assertIsNone(service.prior_operation(self.db,43,'key',h))
            with self.assertRaises(ValueError): service.prior_operation(self.db,42,'key',service.operation_hash('b',{}))

    def test_outbox_dedup_and_access(self):
        with self.db:
            rid=self.submit('a','injured'); child=self.db.execute("SELECT * FROM weekly_tasks WHERE task_id='c'").fetchone()
            service.notify_cancel(self.db,rid,child);service.notify_cancel(self.db,rid,child)
            ns=service.notifications(self.db,7)
            self.assertEqual(len(ns),1);self.assertEqual(service.notifications(self.db,8),[])
            with self.assertRaises(PermissionError): service.acknowledge(self.db,8,ns[0]['notification_id'])
            service.acknowledge(self.db,7,ns[0]['notification_id']); service.acknowledge(self.db,7,ns[0]['notification_id'])
            self.assertEqual(service.notifications(self.db,7),[])

    def test_atomic_rollback_correction_and_outbox(self):
        with self.db:
            rid=self.submit('a','injured'); q=service.request_correction(self.db,'a',42,7,'correction','reason')
        with self.assertRaises(RuntimeError):
            with self.db:
                service.apply_replay(self.db,rid,self.snapshot())
                history.record_withdrawal(self.db,'a',1,'admin','reason','correction')
                service.decide(self.db,q['request_id'],1,True,'approved','reason',rid)
                service.notify_cancel(self.db,rid,self.db.execute("SELECT * FROM weekly_tasks WHERE task_id='c'").fetchone())
                service.save_operation(self.db,1,'k','h',{'ok':True})
                raise RuntimeError('injected')
        self.assertEqual(self.snapshot()['fields']['health_status'],'injured')
        self.assertEqual(service.requests(self.db,42,False)[0]['status'],'pending')
        self.assertEqual(service.notifications(self.db,7),[])
        self.assertIsNone(service.prior_operation(self.db,1,'k','h'))
        self.assertEqual(service.active_report(self.db,'a')['report_id'],rid)

    def test_legacy_update_invalidates_replay_chain(self):
        with self.db:
            a=self.submit('a','injured'); self.submit('b','sick')
            self.db.execute("UPDATE weekly_reports SET note='modified outside service' WHERE task_id='b'")
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['unverified_report_history'])

    def test_unverified_remove_invalidates_replay_chain(self):
        with self.db:
            a=self.submit('a','injured'); self.submit('b','sick')
            self.db.execute("DELETE FROM weekly_reports WHERE task_id='b'")
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['unverified_report_history'])

    def test_journal_is_append_only(self):
        with self.db:
            self.submit('a','injured')
            with self.assertRaises(sqlite3.IntegrityError): self.db.execute("UPDATE weekly_report_events SET event_type='FAKE'")
            with self.assertRaises(sqlite3.IntegrityError): self.db.execute('DELETE FROM weekly_report_events')

    def test_random_model_replay(self):
        rng=random.Random(872); model={}; sequence=0
        for _ in range(350):
            tid=rng.choice(['a','b','c'])
            with self.db:
                if tid in model:
                    self.withdraw(tid,model.pop(tid)[0])
                else:
                    value=rng.choice(['healthy','injured','sick']); sequence+=1
                    rid=self.submit(tid,value);model[tid]=(rid,sequence,value)
            expected=max(model.values(),key=lambda v:v[1])[2] if model else 'healthy'
            self.assertEqual(self.snapshot()['fields']['health_status'],expected)

if __name__=='__main__': unittest.main()
