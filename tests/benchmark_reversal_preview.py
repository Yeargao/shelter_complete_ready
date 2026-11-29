"""Measure the existing real SQLite dry-run preview without mutating live records."""
import argparse,json,statistics,time,tracemalloc,resource
from pathlib import Path
from hybrid_corpus import validate
from run_hybrid_scenarios import Scenario

def main():
    p=argparse.ArgumentParser();p.add_argument('--rows',type=int,required=True);p.add_argument('--output',required=True)
    a=p.parse_args();assert a.rows>=0
    Scenario.setUpClass()
    s=Scenario()
    try:
        s.setUp()
        corpus, _, _, _ = validate()
        case = next(case for case in corpus['cases']
                    if case['category'] == 'health' and case['path'] == 'confirm'
                    and case['result'] == 'injured')
        s.clarifications = corpus['clarification_turns']
        s.assert_initial(case)
        s.execute(case)
        s.assert_final(case)
        missing_safety = set(case['safety']) - s.observed_safety
        assert not missing_safety, missing_safety
        import report_reversal as rev
        with s.main.connect() as db:
            db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,state)
                VALUES (?,?,'健康狀態待確認','health:observation',1,1,?,?,'pending')""",
                ((f'bench-unrelated-{i}',s.ids[1],s.day,s.day) for i in range(a.rows)))
        with s.main.connect() as db:
            record=db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(s.tids[0],)).fetchone()
            before=rev.preview_fingerprint(db,s.ids[0],s.tids[0],s.sid,s.day,'correction')
            changes=db.total_changes
            db_bytes=db.execute('PRAGMA page_count').fetchone()[0]*db.execute('PRAGMA page_size').fetchone()[0]
            tracemalloc.start();times=[]
            for _ in range(30):
                start=time.perf_counter()
                plan=rev.build_withdrawal_plan(db,record,s.sid,s.day,'correction')
                times.append((time.perf_counter()-start)*1000)
                assert plan['plan_hash']==before and plan['blocked'] is None
                assert plan['clinical_changes']['health_status']['before']=='injured'
                assert plan['clinical_changes']['health_status']['after']=='unknown'
                assert db.total_changes==changes
            _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
            assert rev.preview_fingerprint(db,s.ids[0],s.tids[0],s.sid,s.day,'correction')==before
            report={'unrelated_task_rows':a.rows,'database_bytes':db_bytes,'trials':len(times),
                    'latency_ms':{'mean':statistics.mean(times),'p50':statistics.median(times),
                                  'p95':sorted(times)[28],'max':max(times)},
                    'python_traced_peak_bytes':peak,'process_peak_rss_kib_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    'live_db_unchanged':True}
            Path(a.output).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
    finally:
        s.tearDown();Scenario.tearDownClass()
if __name__=='__main__':main()
