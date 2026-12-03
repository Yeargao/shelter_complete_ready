"""Isolated SQLite contract tests for the report identity/journal increment."""
import json
import random
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
import report_history as history


def setup(db):
    db.execute('PRAGMA foreign_keys=ON')
    # Exact relevant columns and original primary key from weekly_schema.py.
    db.execute("""CREATE TABLE weekly_tasks(task_id TEXT PRIMARY KEY,animal_id INTEGER NOT NULL)""")
    db.execute("""CREATE TABLE weekly_reports(task_id TEXT PRIMARY KEY,staff_id INTEGER NOT NULL,
        result TEXT NOT NULL,note TEXT NOT NULL,reported_at TEXT NOT NULL)""")
    db.executemany('INSERT INTO weekly_tasks VALUES (?,?)', [('t',1),('c',1),('d',1),('x',2)])
    db.commit()


def insert(db, task='t', result='healthy'):
    db.execute('INSERT INTO weekly_reports VALUES (?,?,?,?,?)',
               (task,7,result,'note','2026-11-29T10:00:00+08:00'))


def submit(db, task='t', result='healthy', animal=1):
    insert(db,task,result)
    return history.record_submission(db,task,animal,'2026-11-20',42)


def withdraw(db, task='t'):
    rid=history.record_withdrawal(db,task,42,'employee','test','completion')
    db.execute('DELETE FROM weekly_reports WHERE task_id=?',(task,))
    return rid


def events(db, rid):
    return [x[0] for x in db.execute('SELECT event_type FROM weekly_report_events WHERE report_id=? ORDER BY sequence_number',(rid,))]


class ReportHistoryTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        setup(self.db)
        self.addCleanup(self.db.close)

    def migrate(self):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            history.migrate(self.db)

    def test_legacy_migration_no_fabricated_stay_or_actor(self):
        with self.db: insert(self.db)
        self.migrate(); self.migrate()
        row=self.db.execute('SELECT report_id,provenance,intake_date FROM weekly_report_instances').fetchone()
        self.assertEqual(row[1:],('legacy_unverified',None))
        self.assertEqual(events(self.db,row[0]),['REPORT_OBSERVED'])
        self.assertIsNone(self.db.execute('SELECT actor_id FROM weekly_report_events').fetchone()[0])

    def test_new_reports_distinct_even_identical_payload_and_timestamp(self):
        self.migrate()
        with self.db:
            first=submit(self.db)
            self.assertEqual(withdraw(self.db),first)
            second=submit(self.db)
        self.assertNotEqual(first,second)
        self.assertEqual(events(self.db,first),['REPORT_OBSERVED','REPORT_SUBMITTED','REPORT_WITHDRAWN'])
        self.assertEqual(events(self.db,second),['REPORT_OBSERVED','REPORT_SUBMITTED'])
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM weekly_report_instances WHERE status=\'active\'').fetchone()[0],1)

    def test_existing_projection_shape(self):
        self.migrate()
        with self.db: submit(self.db)
        self.assertEqual(len(self.db.execute('SELECT * FROM weekly_reports').fetchone()),5)

    def test_withdrawal_rolls_back_with_projection(self):
        self.migrate()
        with self.db: rid=submit(self.db)
        with self.assertRaises(RuntimeError):
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                withdraw(self.db)
                raise RuntimeError('failure injection')
        self.assertEqual(events(self.db,rid),['REPORT_OBSERVED','REPORT_SUBMITTED'])
        self.assertEqual(self.db.execute('SELECT status FROM weekly_report_instances').fetchone()[0],'active')
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_reports').fetchone()[0],1)

    def test_submit_rolls_back(self):
        self.migrate()
        with self.assertRaises(RuntimeError):
            with self.db:
                submit(self.db)
                raise RuntimeError()
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_report_instances').fetchone()[0],0)
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_report_events').fetchone()[0],0)

    def test_migration_rollback(self):
        with self.assertRaises(RuntimeError):
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                history.migrate(self.db)
                raise RuntimeError()
        self.assertIsNone(self.db.execute("SELECT name FROM sqlite_master WHERE name='weekly_report_instances'").fetchone())
        self.migrate()

    def test_unverified_delete_not_authenticated_withdrawal(self):
        self.migrate()
        with self.db:
            rid=submit(self.db)
            self.db.execute('DELETE FROM weekly_reports')
        self.assertEqual(events(self.db,rid)[-1],'REPORT_REMOVED_UNVERIFIED')
        self.assertEqual(self.db.execute('SELECT status FROM weekly_report_instances').fetchone()[0],'invalidated_unverified')

    def test_duplicate_withdrawal_no_additional_event(self):
        self.migrate()
        with self.db: rid=submit(self.db); withdraw(self.db)
        with self.assertRaises(ValueError):
            with self.db: withdraw(self.db)
        self.assertEqual(events(self.db,rid).count('REPORT_WITHDRAWN'),1)

    def test_unverified_update_preserves_original_payload(self):
        self.migrate()
        with self.db:
            rid=submit(self.db)
            self.db.execute("UPDATE weekly_reports SET result='injured' WHERE task_id='t'")
        self.assertEqual(events(self.db,rid)[-1],'REPORT_CHANGED_UNVERIFIED')
        self.assertEqual(self.db.execute('SELECT result,provenance,intake_date FROM weekly_report_instances').fetchone(),('healthy','legacy_unverified',None))

    def test_dependency_provenance_distinguishes_creation_and_reuse(self):
        self.migrate()
        with self.db:
            a=submit(self.db)
            history.record_dependency(self.db,'t','c','c',True)
            history.record_dependency(self.db,'t','d','d',False)
            history.record_dependency(self.db,'t','c','c',True)
            withdraw(self.db)
            b=submit(self.db,result='injured')
            history.record_dependency(self.db,'t','c','c',False)
        self.assertEqual(self.db.execute('SELECT edge_kind FROM weekly_report_instance_dependencies WHERE report_id=? ORDER BY child_task_id',(a,)).fetchall(),[('created',),('supports_existing',)])
        self.assertEqual(self.db.execute('SELECT edge_kind FROM weekly_report_instance_dependencies WHERE report_id=?',(b,)).fetchone(),('supports_existing',))
        self.assertEqual(events(self.db,a).count('REPORT_DEPENDENCY_LINKED'),2)

    def test_dependency_cross_animal_rejected_and_rollback(self):
        self.migrate()
        with self.assertRaises(ValueError):
            with self.db:
                submit(self.db)
                history.record_dependency(self.db,'t','x','x',True)
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_report_instances').fetchone()[0],0)

    def test_legacy_dependency_not_inferred(self):
        with self.db: insert(self.db)
        self.migrate()
        with self.db: self.assertIsNone(history.record_dependency(self.db,'t','c','c',True))
        self.assertEqual(self.db.execute('SELECT count(*) FROM weekly_report_instance_dependencies').fetchone()[0],0)

    def test_other_report_remains_active(self):
        self.migrate()
        with self.db:
            a=submit(self.db); b=submit(self.db,'x',animal=2); withdraw(self.db)
        self.assertEqual(self.db.execute('SELECT report_id FROM weekly_report_instances WHERE status=\'active\'').fetchall(),[(b,)])
        self.assertEqual(events(self.db,b),['REPORT_OBSERVED','REPORT_SUBMITTED'])

    def test_model_random_sequences(self):
        self.migrate()
        rng=random.Random(1261)
        model={}; retired=set()
        for _ in range(400):
            task=rng.choice(['t','c','d','x']); animal=2 if task=='x' else 1
            with self.db:
                if task in model:
                    rid=withdraw(self.db,task)
                    self.assertEqual(rid,model.pop(task)); retired.add(rid)
                else:
                    rid=submit(self.db,task,rng.choice(['healthy','injured','done']),animal)
                    self.assertNotIn(rid,retired); model[task]=rid
            active=dict(self.db.execute("SELECT task_id,report_id FROM weekly_report_instances WHERE status='active'"))
            self.assertEqual(active,model)
            self.assertEqual(set(x[0] for x in self.db.execute('SELECT task_id FROM weekly_reports')),set(model))
            self.assertEqual(self.db.execute("SELECT count(*) FROM weekly_report_events WHERE event_type='REPORT_WITHDRAWN'").fetchone()[0],len(retired))


    def test_mixed_valid_invalid_fault_sequences_against_independent_model(self):
        from collections import Counter
        from contextlib import closing

        class InjectedFault(RuntimeError):
            pass

        def replay(sequence):
            """Fresh disposable DB per replay; independent report state oracle."""
            counts=Counter()
            with closing(sqlite3.connect(':memory:')) as db:
                setup(db)
                with db:
                    history.migrate(db)
                active={}
                retired=set()
                submitted=0
                for index,(op,task) in enumerate(sequence):
                    action=op.removeprefix('fault_')
                    fault=op.startswith('fault_')
                    valid=(task not in active if action=='submit' else task in active)
                    before=list(db.iterdump())
                    error=None
                    result=None
                    try:
                        with db:
                            db.execute('BEGIN IMMEDIATE')
                            result=(submit(db,task,'healthy',2 if task=='x' else 1)
                                    if action=='submit' else withdraw(db,task))
                            if fault:
                                raise InjectedFault('after actual journal mutation')
                    except (sqlite3.IntegrityError,ValueError,InjectedFault) as exc:
                        error=type(exc)
                    expected=(sqlite3.IntegrityError if action=='submit' else ValueError) if not valid else (InjectedFault if fault else None)
                    self.assertEqual(error,expected,('outcome',op,index))
                    if error is not None:
                        self.assertEqual(list(db.iterdump()),before,('rollback',op,index))
                        counts['injected_rollback' if valid and fault else 'rejected']+=1
                    elif action=='submit':
                        self.assertNotIn(result,retired,('identity_reuse',op,index))
                        self.assertNotIn(result,active.values(),('duplicate_identity',op,index))
                        active[task]=result
                        submitted+=1
                        counts['submitted']+=1
                    else:
                        self.assertEqual(result,active.pop(task),('withdrawal_identity',op,index))
                        retired.add(result)
                        counts['withdrawn']+=1
                    self.assertEqual(dict(db.execute("SELECT task_id,report_id FROM weekly_report_instances WHERE status='active'")),
                                     active,('active_projection',op,index))
                    self.assertEqual(set(r[0] for r in db.execute('SELECT task_id FROM weekly_reports')),
                                     set(active),('weekly_projection',op,index))
                    self.assertEqual(set(r[0] for r in db.execute("SELECT report_id FROM weekly_report_instances WHERE status='withdrawn'")),
                                     retired,('retired_projection',op,index))
                    journal=Counter(r[0] for r in db.execute('SELECT event_type FROM weekly_report_events'))
                    self.assertEqual(journal,Counter({k:v for k,v in
                        [('REPORT_OBSERVED',submitted),('REPORT_SUBMITTED',submitted),
                         ('REPORT_WITHDRAWN',len(retired))] if v}),('journal_counts',op,index))
                    counts['steps']+=1
            return counts

        def minimize(sequence,fails,max_checks=100):
            # Deterministic deletion-based reduction. The predicate must
            # reproduce the same invariant failure; never discard a failing case.
            current=list(sequence)
            checks=0
            index=0
            while index<len(current) and checks<max_checks:
                candidate=current[:index]+current[index+1:]
                checks+=1
                if fails(candidate):
                    current=candidate
                    index=0
                else:
                    index+=1
            return current,checks

        # A deliberately artificial predicate tests the reducer itself; it is
        # not evidence of a production failure or an executed regression.
        example=[('withdraw','x'),('submit','t'),('fault_submit','c'),
                 ('withdraw','t'),('submit','d')]
        def artificial_failure(seq):
            steps=[item for item in seq if item[1]=='t']
            return steps==[('submit','t'),('withdraw','t')]
        reduced,checks=minimize(example,artificial_failure)
        self.assertEqual(reduced,[('submit','t'),('withdraw','t')])
        self.assertTrue(artificial_failure(reduced))
        self.assertTrue(all(not artificial_failure(reduced[:i]+reduced[i+1:]) for i in range(len(reduced))))

        totals=Counter()
        seeds=(7,29,101,20261203)
        for seed in seeds:
            rng=random.Random(seed)
            seq=[(rng.choice(('submit','withdraw','fault_submit','fault_withdraw')),
                  rng.choice(('t','c','d','x'))) for _ in range(72)]
            try:
                totals.update(replay(seq))
            except AssertionError as original:
                # Preserve the failing invariant and operation, not unstable IDs
                # or the position that changes after deletion. Keep full seed.
                def signature(exc):
                    text=str(exc)
                    return next((rule for rule in ('outcome','rollback','identity_reuse','duplicate_identity',
                        'withdrawal_identity','active_projection','weekly_projection','retired_projection','journal_counts')
                        if "('"+rule+"'," in text),None)
                code=signature(original)
                if code is None:
                    raise
                def fails(candidate):
                    try:
                        replay(candidate)
                    except AssertionError as exc:
                        return signature(exc)==code
                    return False
                minimized,attempts=minimize(seq,fails)
                self.fail(json.dumps({'seed':seed,'rule':code,'original_sequence':seq,
                                      'reduced_sequence':minimized,'reduction_checks':attempts})+'\\n'+str(original))
        self.assertEqual(totals['steps'],288)
        for key in ('submitted','withdrawn','rejected','injected_rollback'):
            self.assertGreater(totals[key],0,key)
        self.assertEqual(sum(totals[k] for k in ('submitted','withdrawn','rejected','injected_rollback')),totals['steps'])
        print('CORE_REPORT_SEQUENCE_DEV '+json.dumps({'seeds':list(seeds),'length':72,
              **totals,'reducer_artificial_original':len(example),'reducer_artificial_reduced':len(reduced),
              'reducer_checks':checks,'actual_invariant_failures':0},sort_keys=True))

    def test_two_connections_unique_active_identity(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'test.sqlite')
            a=sqlite3.connect(p,timeout=.01); b=sqlite3.connect(p,timeout=.01)
            try:
                setup(a)
                with a:
                    a.execute('BEGIN IMMEDIATE'); history.migrate(a)
                a.execute('BEGIN IMMEDIATE'); rid=submit(a)
                with self.assertRaises(sqlite3.OperationalError): b.execute('BEGIN IMMEDIATE')
                a.commit()
                with self.assertRaises(sqlite3.IntegrityError):
                    with b: submit(b)
                self.assertEqual(b.execute("SELECT report_id FROM weekly_report_instances WHERE status='active'").fetchone()[0],rid)
            finally:
                a.close(); b.close()

if __name__=='__main__': unittest.main()
