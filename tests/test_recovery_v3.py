"""V3 isolated recovery tests. Original V2 tests unchanged."""
import json
import sqlite3
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import care_recovery as service
import report_history as history
import stay_scope
import dependency_policy as policy
import task_journal
from task_instance_graph import reachable
import test_care_recovery as previous
import test_recovery_routes as routes


class V3Tests(unittest.TestCase):
    def setUp(self):
        self.fixture=previous.RecoveryTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.db=self.fixture.db
        self.submit=self.fixture.submit
        self.snapshot=self.fixture.snapshot
        self.withdraw=self.fixture.withdraw

    def test_same_date_stay_rotation_and_replay_isolation(self):
        # The baseline fixture lacks is_active; recreate only the observer trigger
        # after adding that real production column, not the original test schema.
        with self.db:
            self.db.execute('ALTER TABLE animals ADD COLUMN is_active INTEGER DEFAULT 1')
            self.db.execute('DROP TRIGGER weekly_recovery_stay_change')
            self.db.execute('DROP TRIGGER weekly_recovery_stay_insert')
            stay_scope.migrate(self.db)
            a=self.submit('a','injured')
            old=stay_scope.for_report(self.db,a)
            self.db.execute('UPDATE animals SET is_active=0 WHERE id=1')
            self.assertIsNone(stay_scope.current(self.db,1))
            self.db.execute("UPDATE animals SET is_active=1,health_status='healthy' WHERE id=1")
            b=self.submit('b','sick')
            self.assertNotEqual(old,stay_scope.for_report(self.db,b))
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['stay_or_report'])
            self.withdraw('b',b)
            self.assertEqual(self.snapshot()['fields']['health_status'],'healthy')
            self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_recovery_stays WHERE animal_id=1').fetchone()[0],2)

    def test_stay_migration_idempotent_and_rollback(self):
        old=stay_scope.current(self.db,1)
        with self.db: stay_scope.migrate(self.db); stay_scope.migrate(self.db)
        self.assertEqual(old,stay_scope.current(self.db,1))
        try:
            with self.db:
                self.db.execute("UPDATE animals SET intake_date='2026-11-30' WHERE id=1")
                self.assertNotEqual(old,stay_scope.current(self.db,1))
                raise RuntimeError('rollback')
        except RuntimeError: pass
        self.assertEqual(old,stay_scope.current(self.db,1))

    def sources(self):
        a=self.submit('a','injured'); b=self.submit('b','sick')
        history.record_dependency(self.db,'a','c','c',True)
        history.record_dependency(self.db,'b','c','c',False)
        return a,b

    def test_typed_report_edges_use_exact_instances_and_do_not_invent_precedence(self):
        from task_instance_graph import current_edges
        with self.db:
            a,b=self.sources()
            before=list(self.db.iterdump())
            edges=[dict(e) for e in current_edges(self.db,1)]
            self.assertEqual({(e['parent_id'],e['child_id'],e['edge_type']) for e in edges},
                             {('a','c','causal'),('b','c','existence_support')})
            by_parent={e['parent_id']:e for e in edges}
            for tid,rid,kind in [('a',a,'created'),('b',b,'supports_existing')]:
                edge=by_parent[tid]
                self.assertEqual(edge['report_id'],rid)
                self.assertEqual(edge['edge_kind'],kind)
                self.assertEqual(edge['parent_instance_id'],task_journal.current(self.db,tid))
                self.assertEqual(edge['child_instance_id'],task_journal.current(self.db,'c'))
                self.assertEqual(edge['root_instance_id'],task_journal.current(self.db,'c'))
                self.assertEqual(edge['stay_id'],stay_scope.current(self.db,1))
                self.assertEqual(edge['provenance'],'verified_submission')
            self.assertEqual(list(self.db.iterdump()),before)
            self.assertEqual(current_edges(self.db,2),[])
            self.db.execute("UPDATE animals SET intake_date='2026-11-30' WHERE id=1")
            self.assertEqual(current_edges(self.db,1),[])

    def test_default_or_keeps_other_source(self):
        with self.db:
            a,b=self.sources()
            p=policy.evaluate(self.db,a,'c')
            self.assertTrue(p['known'] and p['supported'] and p['before_supported'])
            self.assertEqual(p['remaining'],[b])

    def test_explicit_and_requires_both(self):
        with self.db:
            a,b=self.sources()
            self.assertEqual(policy.set_groups(self.db,'c',a,[[a,b]]),1)
            p=policy.evaluate(self.db,a,'c')
            self.assertTrue(p['known'] and p['before_supported'])
            self.assertFalse(p['supported'])
            self.assertFalse(policy.evaluate(self.db,b,'c')['supported'])
            with self.assertRaises(ValueError): policy.set_groups(self.db,'c',a,[[a],[b]])
            policy.set_groups(self.db,'c',a,[[a],[b]],expected_revision=1)
            self.assertTrue(policy.evaluate(self.db,b,'c')['supported'])

    def test_or_of_and_groups(self):
        with self.db:
            a,b=self.sources(); e=self.submit('e','yes',field=None)
            history.record_dependency(self.db,'e','c','c',False)
            policy.set_groups(self.db,'c',a,[[a,b],[e]])
            self.assertTrue(policy.evaluate(self.db,a,'c')['supported'])
            self.assertTrue(policy.evaluate(self.db,e,'c')['supported'])
            self.assertFalse(policy.evaluate(self.db,a,'c',excluded=[a,e])['supported'])

    def test_mixed_invalid_source_blocks_group_writes_and_evaluation(self):
        from task_instance_graph import current_edges
        with self.db:
            a,b=self.sources()
            root=task_journal.current(self.db,'c')
            foreign=task_journal.current(self.db,'x')
            wrong=task_journal.current(self.db,'a')
            for column,invalid in (('root_instance_id',wrong),('root_instance_id',foreign),
                                   ('child_instance_id',foreign)):
                with self.subTest(column=column,invalid=invalid):
                    self.db.execute(f'UPDATE weekly_report_dependency_instances SET {column}=? WHERE report_id=?',(invalid,b))
                    before=list(self.db.iterdump())
                    self.assertEqual({e['report_id'] for e in current_edges(self.db,1)},{a})
                    self.assertFalse(policy.evaluate(self.db,a,'c')['known'])
                    self.assertTrue(service.downstream(self.db,a)['uncertain'])
                    for groups in ([[a]],[[a,b]]):
                        with self.assertRaises(ValueError):
                            policy.set_groups(self.db,'c',a,groups)
                    self.assertEqual(list(self.db.iterdump()),before)
                    self.db.execute(f'UPDATE weekly_report_dependency_instances SET {column}=? WHERE report_id=?',(root,b))
            self.assertEqual(policy.set_groups(self.db,'c',a,[[a,b]]),1)
            self.assertTrue(policy.evaluate(self.db,a,'c')['known'])
            self.assertFalse(policy.evaluate(self.db,a,'c')['supported'])
        print('CORE_SUPPORT_SCOPE_DEV mixed_invalid_sources=3 rejected_rule_writes=6 valid_rule_revision=1')

    def test_indirect_invalid_root_is_uncertain_not_a_reachable_edge(self):
        with self.db:
            a=self.submit('a','injured')
            history.record_dependency(self.db,'a','c','c',True)
            c=self.submit('c','improving',field=None)
            history.record_dependency(self.db,'c','d','d',True)
            self.assertEqual([e['child_id'] for e in reachable(self.db,{'task_id':'a','animal_id':1})[1]],['c','d'])
            self.assertFalse(service.downstream(self.db,a)['uncertain'])
            self.db.execute('UPDATE weekly_report_dependency_instances SET root_instance_id=? WHERE report_id=?',
                            (task_journal.current(self.db,'x'),c))
            before=list(self.db.iterdump())
            self.assertEqual([e['child_id'] for e in reachable(self.db,{'task_id':'a','animal_id':1})[1]],['c'])
            impact=service.downstream(self.db,a)
            self.assertTrue(impact['uncertain'])
            self.assertNotIn('d',{t['task_id'] for t in impact['tasks']})
            self.assertEqual(list(self.db.iterdump()),before)

    def test_unknown_new_support_not_silently_ignored(self):
        with self.db:
            a,b=self.sources();policy.set_groups(self.db,'c',a,[[a,b]])
            self.submit('e','yes',field=None);history.record_dependency(self.db,'e','c','c',False)
            self.assertFalse(policy.evaluate(self.db,a,'c')['known'])

    def test_unknown_legacy_edge_retained(self):
        with self.db:
            a,b=self.sources()
            self.db.execute('CREATE TABLE weekly_report_dependencies(parent_id TEXT,child_id TEXT)')
            self.db.execute("INSERT INTO weekly_report_dependencies VALUES ('a','c'),('b','c')")
            self.assertTrue(policy.evaluate(self.db,a,'c')['known'])
            self.db.execute("INSERT INTO weekly_reports VALUES('e',7,'yes','','2026-11-29')")
            self.db.execute("INSERT INTO weekly_report_dependencies VALUES ('e','c')")
            self.assertFalse(policy.evaluate(self.db,a,'c')['known'])

    def test_stale_scope_dependencies(self):
        with self.db:
            a,b=self.sources()
            self.db.execute("UPDATE animals SET intake_date='2026-11-30' WHERE id=1")
            self.assertFalse(policy.evaluate(self.db,a,'c')['known'])

    def review(self,rid,decision,uid=1,manager=True,key='test-key'):
        fid=service.fact(self.db,rid)['fact_id']; p=service.fact_review_preview(self.db,fid,True)
        return service.review_fact(self.db,fid,uid,manager,decision,'核對原因','紀錄 #ABC',p['fingerprint'],key)

    def test_verified_not_performed_unlocks_manager_only(self):
        with self.db:
            r=self.submit('d','failed',field=None)
            self.assertTrue(service.protection(self.db,{'task_id':'d'})['blocked'])
            self.review(r,'verified_not_performed')
            guard=service.protection(self.db,{'task_id':'d'})
            self.assertIsNone(guard['blocked']);self.assertTrue(guard['requires_fact_review'])
            self.assertEqual(service.active_report(self.db,'d')['status'],'active')
            self.assertEqual(self.db.execute("SELECT state FROM weekly_tasks WHERE task_id='d'").fetchone()[0],'done')
            self.withdraw('d',r)
            self.assertEqual(service.fact(self.db,r)['status'],'verified_not_performed')

    def test_actual_rows_disputed_not_erased(self):
        with self.db:
            r=self.submit('d','done','vaccinated','yes',medical={'id':1})
            fid=service.fact(self.db,r)['fact_id'];p=service.fact_review_preview(self.db,fid,True)
            self.assertNotIn('verified_not_performed',p['allowed'])
            with self.assertRaises(ValueError): self.review(r,'verified_not_performed')
            self.review(r,'disputed')
            self.assertTrue(service.protection(self.db,{'task_id':'d'})['blocked'])
            self.assertEqual(json.loads(service.fact(self.db,r)['payload'])['records']['vaccination_records'],[{'id':1}])
            self.assertEqual(self.snapshot()['fields']['vaccinated'],'yes')

    def test_confirmed_performed_keeps_fact_protected(self):
        with self.db:
            r=self.submit('d','done','vaccinated','yes')
            self.review(r,'verified_performed')
            self.assertTrue(service.protection(self.db,{'task_id':'d'})['blocked'])

    def test_employee_fact_review_denied(self):
        with self.db:
            r=self.submit('d','failed',field=None);f=service.fact(self.db,r)
            with self.assertRaises(PermissionError): service.fact_review_preview(self.db,f['fact_id'],False)
            with self.assertRaises(PermissionError): self.review(r,'verified_not_performed',42,False)
            self.assertEqual(service.fact(self.db,r)['status'],'attested_needs_verification')

    def test_fact_stale_preview_idempotency_and_key_collision(self):
        with self.db:
            r=self.submit('d','failed',field=None);f=service.fact(self.db,r);fid=f['fact_id']
            p=service.fact_review_preview(self.db,fid,True)
            args=(self.db,fid,1,True,'verified_not_performed','reason','evidence',p['fingerprint'],'K')
            self.assertEqual(service.review_fact(*args),service.review_fact(*args))
            self.assertEqual(self.db.execute("SELECT count(*) FROM weekly_report_events WHERE event_type='CARE_FACT_CORRECTED'").fetchone()[0],1)
            with self.assertRaises(ValueError): service.review_fact(self.db,fid,1,True,'disputed','reason','evidence',p['fingerprint'],'K')
            with self.assertRaises(ValueError): service.review_fact(self.db,fid,1,True,'disputed','reason','evidence',p['fingerprint'],'K2')

    def test_fact_review_transaction_rollback(self):
        with self.db: r=self.submit('d','failed',field=None)
        try:
            with self.db:
                self.review(r,'verified_not_performed')
                raise RuntimeError('injected failure')
        except RuntimeError: pass
        self.assertEqual(service.fact(self.db,r)['status'],'attested_needs_verification')
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_reversal_idempotency').fetchone()[0],0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM weekly_report_events WHERE event_type='CARE_FACT_CORRECTED'").fetchone()[0],0)

    def test_started_downstream_blocks_fact_negation(self):
        with self.db:
            r=self.submit('d','failed',field=None);history.record_dependency(self.db,'d','c','c',True)
            self.db.execute("UPDATE weekly_tasks SET state='in_progress' WHERE task_id='c'")
            p=service.fact_review_preview(self.db,service.fact(self.db,r)['fact_id'],True)
            self.assertNotIn('verified_not_performed',p['allowed'])

    def test_task_lifecycle_and_distinct_incarnations(self):
        with self.db:
            first=task_journal.current(self.db,'c')
            self.db.execute("UPDATE weekly_tasks SET staff_id=NULL WHERE task_id='c'")
            self.db.execute("UPDATE weekly_tasks SET staff_id=8 WHERE task_id='c'")
            self.db.execute("UPDATE weekly_tasks SET state='in_progress' WHERE task_id='c'")
            self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id='c'")
            self.db.execute("UPDATE weekly_tasks SET state='pending' WHERE task_id='c'")
            row=self.db.execute("SELECT * FROM weekly_tasks WHERE task_id='c'").fetchone()
            task_journal.mark_cancel(self.db,row,1,'admin','核對','example')
            self.db.execute("DELETE FROM weekly_tasks WHERE task_id='c'")
            self.db.execute("INSERT INTO weekly_tasks VALUES('c',1,'健康問題追蹤','pending',7,2,'2026-11-29')")
            second=task_journal.current(self.db,'c')
            self.assertNotEqual(first,second)
            events=[x[0] for x in self.db.execute('SELECT event_type FROM weekly_task_lifecycle_events WHERE instance_id=? ORDER BY sequence',(first,))]
            self.assertEqual(events,['TASK_OBSERVED','TASK_UNASSIGNED','TASK_ASSIGNED','TASK_STARTED','TASK_COMPLETED','TASK_REOPENED','TASK_CANCELLED'])
            self.assertEqual(self.db.execute('SELECT disposition FROM weekly_task_instances WHERE instance_id=?',(first,)).fetchone()[0],'cancelled')
            self.assertEqual(self.db.execute('SELECT event_type FROM weekly_task_lifecycle_events WHERE instance_id=?',(second,)).fetchone()[0],'TASK_CREATED')
            with self.assertRaises(sqlite3.IntegrityError): self.db.execute('DELETE FROM weekly_task_lifecycle_events')

    def test_task_cancel_journal_atomic(self):
        first=task_journal.current(self.db,'c')
        try:
            with self.db:
                row=self.db.execute("SELECT * FROM weekly_tasks WHERE task_id='c'").fetchone()
                task_journal.mark_cancel(self.db,row,1,'admin','reason','report')
                self.db.execute("DELETE FROM weekly_tasks WHERE task_id='c'")
                raise RuntimeError('fail')
        except RuntimeError: pass
        self.assertEqual(task_journal.current(self.db,'c'),first)
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_task_lifecycle_events WHERE instance_id=?',(first,)).fetchone()[0],1)

    def test_reused_child_id_does_not_resurrect_old_edge(self):
        with self.db:
            a=self.submit('a','injured')
            history.record_dependency(self.db,'a','c','c',True)
            self.assertEqual(len(reachable(self.db,{'task_id':'a','animal_id':1})[1]),1)
            self.db.execute("DELETE FROM weekly_tasks WHERE task_id='c'")
            self.db.execute("INSERT INTO weekly_tasks VALUES('c',1,'健康問題追蹤','pending',7,2,'2026-11-29')")
            self.assertFalse(policy.evaluate(self.db,a,'c')['known'])
            self.assertTrue(service.downstream(self.db,a)['uncertain'])
            self.assertEqual(reachable(self.db,{'task_id':'a','animal_id':1})[1],[])
            with self.assertRaises(ValueError): history.record_dependency(self.db,'a','c','c',True)

    def test_multilevel_impact_preserves_executed_source(self):
        with self.db:
            a,b=self.sources()
            c=self.submit('c','improving',field=None)
            history.record_dependency(self.db,'c','d','d',True)
            items={x['task_id']:x for x in service.downstream(self.db,a)['tasks']}
            self.assertEqual(items['c']['impact_action'],'retain_sufficient_sources')
            self.assertEqual(items['d']['impact_action'],'retain_indirect_source')
            policy.set_groups(self.db,'c',a,[[a,b]])
            items={x['task_id']:x for x in service.downstream(self.db,a)['tasks']}
            self.assertEqual(items['c']['impact_action'],'retain_executed_review')
            self.assertEqual(items['d']['impact_action'],'retain_indirect_source')
            self.assertEqual([x['child_id'] for x in reachable(self.db,{'task_id':'a','animal_id':1})[1]],['c','d'])

    def test_current_report_cannot_be_used_after_task_replacement(self):
        with self.db:
            a=self.submit('a','injured')
            self.db.execute("INSERT OR REPLACE INTO weekly_tasks VALUES('a',1,'健康狀態待確認','done',7,2,'2026-11-29')")
            self.assertEqual(service.replay_plan(self.db,a,self.snapshot())['unverified'],['stay_or_report'])
            self.assertTrue(service.downstream(self.db,a)['uncertain'])

    def test_local_preview_read_only_and_projected_policy(self):
        with self.db:
            self.db.execute('ALTER TABLE animals ADD COLUMN is_active INTEGER DEFAULT 1')
            a=self.submit('a','injured')
            history.record_dependency(self.db,'a','c','c',True)
        before=list(self.db.iterdump())
        calls=[]
        def decide(db, record, groups, animal_override=None):
            calls.append(animal_override)
            self.assertEqual(animal_override['health_status'],'healthy')
            return [(groups[0],'remove_pending','test')]
        result=service.build_preview(self.db,{'task_id':'a'},7,'2026-11-29','correction',
            status=lambda *a:{'allowed':True,'can_correct':True},
            dependencies=lambda db,r:[{'tasks':[dict(db.execute("SELECT * FROM weekly_tasks WHERE task_id='c'").fetchone())]}],
            snapshot=lambda db,aid:self.snapshot(aid),child_decisions=decide,
            fingerprint=lambda *a:'example',display_label=lambda x:x,medical_tables=('vaccination_records','deworming_events'))
        self.assertEqual(result['clinical_changes']['health_status']['after'],'healthy')
        self.assertEqual(result['children'][0]['action'],'remove')
        self.assertEqual(result['children'][0]['released_quarters'],2)
        self.assertEqual(list(self.db.iterdump()),before)
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(len(calls),1)

    def test_local_preview_rejects_caller_write_transaction(self):
        with self.db:
            self.submit('a','injured')
            with self.assertRaises(ValueError): service.build_preview(self.db,{'task_id':'a'},7,'2026-11-29','completion',
                status=None,dependencies=None,snapshot=None,child_decisions=None,fingerprint=None,display_label=None,medical_tables=())
            self.assertTrue(self.db.in_transaction)
        self.assertIsNotNone(service.active_report(self.db,'a'))

    def test_new_task_from_previous_stay_cannot_be_reported(self):
        with self.db:
            self.db.execute("INSERT INTO weekly_tasks VALUES('old',1,'健康問題追蹤','pending',7,2,'2026-11-29')")
            self.db.execute("UPDATE animals SET intake_date='2026-11-30' WHERE id=1")
        with self.assertRaises(ValueError):
            with self.db:
                self.submit('old','improving',field=None)
        self.assertIsNone(service.active_report(self.db,'old'))

    def test_fact_preview_invalidated_by_independent_clinical_write(self):
        with self.db:
            r=self.submit('d','failed',field=None); fid=service.fact(self.db,r)['fact_id']
            p=service.fact_review_preview(self.db,fid,True)
            self.db.execute("UPDATE animals SET health_status='sick' WHERE id=1")
            with self.assertRaises(ValueError):
                service.review_fact(self.db,fid,1,True,'verified_not_performed','reason','evidence',p['fingerprint'],'K')
            self.assertEqual(service.fact(self.db,r)['status'],'attested_needs_verification')

    def test_v2_date_only_chain_archived_not_reused(self):
        with self.db:
            self.db.execute('DROP TABLE weekly_recovery_field_heads')
            self.db.execute('DROP TABLE weekly_recovery_field_events')
            self.db.execute('CREATE TABLE weekly_recovery_field_heads(animal_id INTEGER,intake_date TEXT,field TEXT)')
            self.db.execute("INSERT INTO weekly_recovery_field_heads VALUES (1,'2026-11-20','health_status')")
            self.db.execute('CREATE TABLE weekly_recovery_field_events(animal_id INTEGER,intake_date TEXT,field TEXT,sequence INTEGER)')
            self.db.execute('CREATE INDEX weekly_recovery_field_scope ON weekly_recovery_field_events(animal_id,intake_date,field,sequence)')
            service.migrate(self.db);service.migrate(self.db)
            self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_recovery_field_heads_v2_unverified').fetchone()[0],1)
            self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_recovery_field_heads').fetchone()[0],0)


class V3HTTPTests(unittest.TestCase):
    def setUp(self):
        self.fixture=routes.RouteTests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.request=self.fixture.request
        # Add clinical projection to isolated HTTP fixture, then create a new
        # authenticated report after the observer is installed.
        with self.fixture.legacy.connect() as db:
            db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY,intake_date TEXT, is_active INTEGER,health_status TEXT,vaccinated TEXT,dewormed TEXT,sterilized TEXT)')
            db.execute("INSERT INTO animals VALUES (1,'2026-11-20',1,'healthy','unknown','unknown','unknown'),(2,'2026-11-20',1,'healthy','unknown','unknown','unknown')")
            db.execute('CREATE TABLE weekly_clinical_versions(animal_id INTEGER,field TEXT,version INTEGER)')
            self.fixture.migrate(db)
            db.execute("INSERT INTO weekly_tasks VALUES('f',2,'疫苗施打','done',7,2,'2026-11-29')")
            db.execute("INSERT INTO weekly_reports VALUES('f',7,'failed','','2026-11-29')")
            rid=history.record_submission(db,'f',2,'2026-11-20',42)
            snap=service.field_snapshot(db,2);service.capture_effects(db,'f','疫苗施打',snap,snap,42)
            self.fid=service.fact(db,rid)['fact_id']

    def test_http_fact_role_and_idempotency(self):
        path='/care-facts/'+self.fid
        self.assertEqual(self.request('GET','/care-facts',42).status_code,403)
        self.assertEqual(self.request('GET',path+'/preview',42).status_code,403)
        p=self.request('GET',path+'/preview',1);self.assertEqual(p.status_code,200)
        body={'decision':'verified_not_performed','reason':'核對','evidence_reference':'ref','fingerprint':p.json()['fingerprint'],'idempotency_key':'same'}
        self.assertEqual(self.request('POST',path+'/review',42,json=body).status_code,403)
        result=self.request('POST',path+'/review',1,json=body);self.assertEqual(result.status_code,200)
        self.assertEqual(self.request('POST',path+'/review',1,json=body).json(),result.json())
        body['idempotency_key']='new'
        self.assertEqual(self.request('POST',path+'/review',1,json=body).status_code,409)

if __name__=='__main__': unittest.main()
