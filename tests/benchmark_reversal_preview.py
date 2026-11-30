"""Measure the existing real SQLite dry-run preview without mutating live records."""
import argparse,hashlib,json,statistics,time,tracemalloc,resource
from pathlib import Path
from hybrid_corpus import validate
from run_hybrid_scenarios import Scenario

def graph_fixture(db, scenario, reversal, size):
    """Add actual task and report edges, all scoped to the benchmark animal."""
    assert size >= 100
    root = scenario.tids[0]
    day = scenario.day
    staff = scenario.sid
    aid = scenario.ids[0]
    nodes = [f'bench-graph-{i}' for i in range(size)]
    # Reserve some leaves for direct impact. Other nodes form a branching tree.
    direct_count = max(4, len(str(size)) * 2)
    tree = nodes[:-direct_count]
    direct = nodes[-direct_count:]
    shared = direct[0]
    internal = set(tree[:len(tree) // 2])
    db.executemany("""INSERT INTO weekly_tasks
        (task_id,animal_id,label,skill,priority,quarters,earliest,due,state,staff_id,day,start)
        VALUES (?,?,'健康狀態待確認','health:observation',1,1,?,?,?,?,?,?)""",
        ((node, aid, day, day, 'done' if node in internal else 'pending',
          staff if assigned else None, day if assigned else None, 36 if assigned else None)
         for i, node in enumerate(nodes) for assigned in (node in internal or i % 2 == 0,)))
    db.executemany("INSERT INTO weekly_reports(task_id,staff_id,result,note,reported_at) VALUES (?,?,'healthy','',?)",
                   ((node, staff, day + 'T09:00:00+08:00') for node in tree if node in internal))
    # The benchmark generates a synthetic graph, not historical care. Register
    # known fixture submissions with exact stay and instance identity before
    # creating edges. No clinical facts are inferred from imported rows.
    snapshot=reversal.snapshot(db,aid)
    for node in tree:
        if node in internal:
            reversal.report_history.record_submission(db,node,aid,snapshot['intake_date'],2)
            reversal.save_effects(db,node,snapshot,snapshot)
            reversal.recovery.capture_effects(db,node,'健康狀態待確認',snapshot,snapshot,2)
    for i, node in enumerate(tree):
        reversal.link(db, root if i == 0 else tree[(i - 1) // 2], node, created=True)
    for node in direct:
        reversal.link(db, root, node, created=True)
    reversal.link(db, tree[0], shared)
    return {'nodes': size + 1, 'edges': size + 1, 'depth': len(tree).bit_length(),
            'synthetic_nodes': size, 'shared_child': shared, 'completed_child': tree[0],
            'exclusive_children': direct[1:]}


def fingerprint_database(db):
    digest = hashlib.sha256()
    for line in db.iterdump():
        digest.update(line.encode('utf-8') + b'\n')
    return digest.hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--rows',type=int,required=True);p.add_argument('--output',required=True);p.add_argument('--graph',action='store_true')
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
        graph = None
        with s.main.connect() as db:
            if a.graph:
                graph = graph_fixture(db, s, rev, a.rows)
            else:
                db.executemany("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,state)
                    VALUES (?,?,'健康狀態待確認','health:observation',1,1,?,?,'pending')""",
                    ((f'bench-unrelated-{i}',s.ids[1],s.day,s.day) for i in range(a.rows)))
        with s.main.connect() as db:
            record=db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(s.tids[0],)).fetchone()
            before=rev.preview_fingerprint(db,s.ids[0],s.tids[0],s.sid,s.day,'correction')
            changes=db.total_changes
            db_fingerprint_before=fingerprint_database(db)
            # Make accidental live SQL writes fail throughout the measured path.
            db.execute('PRAGMA query_only=ON')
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
                if graph:
                    children = {child['task_id']: child for child in plan['children']}
                    assert children[graph['shared_child']]['action'] == 'retain'
                    assert children[graph['completed_child']]['action'] == 'retain'
                    assert all(children[node]['action'] == 'remove' for node in graph['exclusive_children'])
                    assert sum(children[node]['released_quarters'] for node in graph['exclusive_children']) > 0
                    assert plan['policy']['requires_review']
            _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
            assert rev.preview_fingerprint(db,s.ids[0],s.tids[0],s.sid,s.day,'correction')==before
            db_fingerprint_after=fingerprint_database(db)
            assert db_fingerprint_before==db_fingerprint_after
            observed_impact = {
                'considered_tasks': len(plan['children']),
                'remove': sum(child['action']=='remove' for child in plan['children']),
                'retain': sum(child['action']=='retain' for child in plan['children']),
                'released_quarters': sum(child['released_quarters'] for child in plan['children']),
            }
            report={'unrelated_task_rows':0 if graph else a.rows,
                    'graph':graph,'impact':observed_impact,
                    'latency_samples_ms':times,
                    'before_sha256':db_fingerprint_before,'after_sha256':db_fingerprint_after,'database_bytes':db_bytes,'trials':len(times),
                    'latency_ms':{'mean':statistics.mean(times),'p50':statistics.median(times),
                                  'p95':sorted(times)[28],'max':max(times)},
                    'python_traced_peak_bytes':peak,'process_peak_rss_kib_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    'live_db_unchanged':True}
            Path(a.output).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
    finally:
        s.tearDown();Scenario.tearDownClass()
if __name__=='__main__':main()
