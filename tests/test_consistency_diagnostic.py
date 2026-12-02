"""Exercise the read-only consistency diagnostic against a disposable SQLite fixture."""
import importlib.util
import json
import subprocess
import sys
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

spec=importlib.util.spec_from_file_location("inspect_consistency_findings",Path(__file__).resolve().parents[1]/"backend/tools/inspect_consistency_findings.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DiagnosticTest(unittest.TestCase):
    def test_incremental_rule_ids_against_independent_state_model(self):
        import random
        import consistency_audit as audit
        rng=random.Random(20261203)
        with sqlite3.connect(':memory:') as db:
            db.row_factory=sqlite3.Row
            db.executescript("""
                CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,is_active INTEGER,intake_date TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT);
                CREATE TABLE vaccination_records(animal_id INTEGER,administered_date TEXT);
                CREATE TABLE deworming_events(animal_id INTEGER,intake_date TEXT,completed_date TEXT);
                CREATE TABLE weekly_issues(animal_id INTEGER,resolved_at TEXT);
                """)
            model={i:('unknown',False,True) for i in range(1,7)}
            db.executemany("INSERT INTO animals VALUES (?,'synthetic',1,'2026-01-01','healthy','unknown','unknown')",[(i,) for i in model])
            current=date(2026,2,1)
            audit.refresh(db,current)
            db.commit()
            for step in range(120):
                aid=rng.choice(list(model))
                status,record,active=rng.choice(('yes','no','unknown')),rng.choice((True,False)),rng.choice((True,False))
                model[aid]=(status,record,active)
                with db:
                    db.execute('UPDATE animals SET vaccinated=?,is_active=? WHERE id=?',(status,int(active),aid))
                    db.execute('DELETE FROM vaccination_records WHERE animal_id=?',(aid,))
                    if record:
                        db.execute("INSERT INTO vaccination_records VALUES (?,'2026-01-15')",(aid,))
                    audit.refresh(db,current)
                expected={(i,'CARE.VACCINE.DATE_MISSING' if s=='yes' else 'CARE.VACCINE.STATUS_CONFLICT')
                          for i,(s,r,on) in model.items() if on and ((s=='yes' and not r) or (s=='no' and r))}
                actual={(f['animal_id'],f['rule_id']) for f in audit.result(db)}
                self.assertEqual(actual,expected,(step,aid,model))
                self.assertTrue(all(f['severity']=='review' for f in audit.result(db)))
            before=list(db.iterdump())
            try:
                with db:
                    db.execute("UPDATE animals SET vaccinated='yes',is_active=1 WHERE id=1")
                    audit.refresh(db,current)
                    raise RuntimeError('injected')
            except RuntimeError:
                pass
            self.assertEqual(list(db.iterdump()),before)

    def test_multi_seed_full_reference_across_dirty_scopes_and_dates(self):
        """Independent review-rule oracle; no calls to inspect() in expected results."""
        from collections import Counter
        from math import ceil
        from random import Random
        from time import perf_counter
        import consistency_audit as audit

        times=[]
        checked=[]
        coverage=set()
        comparisons=0
        for seed in (7,29,101,20261203):
            rng=Random(seed)
            with sqlite3.connect(':memory:') as db:
                db.row_factory=sqlite3.Row
                db.executescript("""
                    CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,is_active INTEGER,intake_date TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT);
                    CREATE TABLE vaccination_records(animal_id INTEGER,administered_date TEXT);
                    CREATE TABLE deworming_events(animal_id INTEGER,intake_date TEXT,completed_date TEXT);
                    CREATE TABLE weekly_issues(animal_id INTEGER,resolved_at TEXT);
                    """)
                ids=tuple(range(1,9))
                animals={i:[1,'2026-01-10','healthy','unknown','unknown'] for i in ids}
                vaccines={}
                worms={}
                issues={}
                db.executemany("INSERT INTO animals VALUES (?,'fixture',?,?,?,?,?)",
                               [(i,*animals[i]) for i in ids])
                days=('2026-01-01','2026-02-01','2026-04-01')
                current=date.fromisoformat(days[1])
                raw_dates=(None,'2026-01-01','2026-01-15','2026-03-15','invalid')
                def expected():
                    findings=Counter()
                    for aid,(active,intake,health,vaccinated,dewormed) in animals.items():
                        if not active:
                            continue
                        v=[value for owner,value in vaccines.values() if owner==aid]
                        w=[value for owner,stay,value in worms.values() if owner==aid and stay==intake]
                        def add(code):
                            findings[aid,code]+=1
                        if vaccinated=='yes' and not any(v):
                            add('CARE.VACCINE.DATE_MISSING')
                        if vaccinated=='no' and v:
                            add('CARE.VACCINE.STATUS_CONFLICT')
                        if dewormed=='yes' and not w:
                            add('CARE.DEWORM.CURRENT_STAY_MISSING')
                        if dewormed=='no' and w:
                            add('CARE.DEWORM.STATUS_CONFLICT')
                        if health=='healthy' and any(owner==aid and ended is None for owner,ended in issues.values()):
                            add('CARE.HEALTH.OPEN_ISSUE')
                        # Independent oracle uses a finite set of fixture date
                        # literals, not production parsing or cached findings.
                        if intake not in days and intake!='2026-01-10':
                            add('STAY.DATE_INVALID')
                            valid_intake=False
                        else:
                            valid_intake=True
                            if intake>current.isoformat():
                                add('STAY.DATE_FUTURE')
                        for source,values in (('vaccination_records',v),('deworming_events',w)):
                            for value in values:
                                if value in (None,'invalid'):
                                    add('CARE.DATE_INVALID.'+source)
                                else:
                                    if value>current.isoformat():
                                        add('CARE.DATE_FUTURE.'+source)
                                    if source=='deworming_events' and valid_intake and value<intake:
                                        add('CARE.DEWORM.BEFORE_STAY')
                    return findings
                audit.refresh(db,current)
                db.commit()
                for step in range(180):
                    aid=rng.choice(ids)
                    op=rng.randrange(5)
                    with db:
                        if op==0:
                            row=[rng.choice((0,1)),rng.choice((*days,'2026-01-10','invalid')),
                                 rng.choice(('healthy','sick')),rng.choice(('yes','no','unknown')),
                                 rng.choice(('yes','no','unknown'))]
                            animals[aid]=row
                            db.execute("UPDATE animals SET is_active=?,intake_date=?,health_status=?,vaccinated=?,dewormed=? WHERE id=?",
                                       (*row,aid))
                        elif op in (1,2,3):
                            table,model,values=(
                                ('vaccination_records',vaccines,(aid,rng.choice(raw_dates))) if op==1 else
                                ('deworming_events',worms,(aid,rng.choice((animals[aid][1],'2026-01-10')),rng.choice(raw_dates))) if op==2 else
                                ('weekly_issues',issues,(aid,rng.choice((None,'2026-01-20')))))
                            key=rng.randrange(1,13)
                            columns={
                                'vaccination_records':('animal_id','administered_date'),
                                'deworming_events':('animal_id','intake_date','completed_date'),
                                'weekly_issues':('animal_id','resolved_at')}[table]
                            if key in model and rng.randrange(4)==0:
                                db.execute(f'DELETE FROM {table} WHERE rowid=?',(key,))
                                del model[key]
                            elif key in model:
                                db.execute(f"UPDATE {table} SET "+','.join(c+'=?' for c in columns)+" WHERE rowid=?",(*values,key))
                                model[key]=values
                            else:
                                db.execute(f"INSERT INTO {table}(rowid,"+','.join(columns)+") VALUES ("+','.join('?' for _ in range(len(values)+1))+")",(key,*values))
                                model[key]=values
                        else:
                            current=date.fromisoformat(rng.choice(days))
                        started=perf_counter()
                        observation=audit.refresh(db,current)
                        actual=Counter((f['animal_id'],f['rule_id']) for f in audit.result(db))
                        times.append((perf_counter()-started)*1000)
                        checked.append(observation['checked_count'])
                        gold=expected()
                        self.assertEqual(actual,gold,(seed,step,op,aid))
                        coverage.update(code for _,code in gold)
                        comparisons+=1
                self.assertEqual(audit.refresh(db,current)['checked_count'],0)
        # Every declared health-v2 review rule must appear in the oracle
        # at least once; missing coverage is a failure, not omitted data.
        all_rules={'CARE.VACCINE.DATE_MISSING','CARE.VACCINE.STATUS_CONFLICT',
                   'CARE.DEWORM.CURRENT_STAY_MISSING','CARE.DEWORM.STATUS_CONFLICT',
                   'CARE.HEALTH.OPEN_ISSUE','STAY.DATE_FUTURE','STAY.DATE_INVALID',
                   'CARE.DEWORM.BEFORE_STAY'}
        all_rules.update('CARE.DATE_'+kind+'.'+source for kind in ('FUTURE','INVALID')
                         for source in ('vaccination_records','deworming_events'))
        self.assertEqual(coverage,all_rules)
        ordered=sorted(times)
        print('CORE_AUDIT_REFERENCE '+json.dumps({
            'seeds':[7,29,101,20261203],'comparisons':comparisons,
            'matching_comparisons':comparisons,'rules_exercised':sorted(coverage),
            'checked_entities_total':sum(checked),'population':8,
            'refresh_and_cached_read_p50_ms':ordered[ceil(len(ordered)*.50)-1],
            'refresh_and_cached_read_p95_ms':ordered[ceil(len(ordered)*.95)-1]}))

    def test_reports_real_inconsistency_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"test.sqlite3"
            with sqlite3.connect(path) as db:
                db.executescript("""
                CREATE TABLE animals(id INTEGER,name TEXT,is_active INTEGER,intake_date TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT);
                CREATE TABLE vaccination_records(animal_id INTEGER,administered_date TEXT);
                CREATE TABLE deworming_events(animal_id INTEGER,intake_date TEXT,completed_date TEXT);
                CREATE TABLE weekly_issues(animal_id INTEGER,resolved_at TEXT);
                INSERT INTO animals VALUES(1,'test',1,'2026-01-01','healthy','yes','no');
                INSERT INTO animals VALUES(2,'inactive',0,'2026-01-01','healthy','yes','no');
                """)
            before=path.read_bytes()
            result=module.diagnose(path,date(2026,2,1))
            self.assertEqual(result["animals_checked"],1)
            self.assertEqual(len(result["findings"]),1)
            self.assertEqual(result["findings"][0]["animal_id"],1)
            self.assertEqual(result["findings"][0]["source"],"animals / vaccination_records")
            self.assertEqual(result["write_operations"],0)
            self.assertEqual(path.read_bytes(),before)
            self.assertEqual(module.diagnose(path,date(2026,2,1),2)["findings"],[])
            with sqlite3.connect(path) as db:
                db.execute("CREATE TABLE consistency_cache(animal_id INTEGER PRIMARY KEY,findings TEXT)")
                db.execute("INSERT INTO consistency_cache VALUES (1,'[]')")
                db.execute("CREATE TABLE weekly_reports(task_id TEXT,note TEXT)")
                db.execute("INSERT INTO weekly_reports VALUES ('old','private note')")
            before=path.read_bytes()
            result=module.diagnose(path,date(2026,2,1),include_evidence=True)
            e=result["evidence"][0]
            self.assertEqual(e["animal_id"],1)
            self.assertEqual(e["sources"]["animals"][0]["vaccinated"],"yes")
            self.assertTrue(e["cache_differs"])
            self.assertEqual(len(e["source_fingerprint"]),64)
            self.assertNotIn("weekly_reports",e["sources"])
            self.assertEqual(path.read_bytes(),before)
            for flag in ([],["--include-evidence"]):
                cli=subprocess.run([sys.executable,str(spec.origin),str(path),"--date","2026-02-01","--animal-id","1",*flag],check=True,capture_output=True,text=True,encoding="utf-8")
                parsed=json.loads(cli.stdout)
                self.assertEqual(parsed["findings"],result["findings"])
                self.assertEqual("evidence" in parsed,bool(flag))
                if flag:self.assertEqual(parsed["evidence"],result["evidence"])
                self.assertEqual(parsed["write_operations"],0)
                self.assertEqual(path.read_bytes(),before)


if __name__=="__main__":
    unittest.main()
