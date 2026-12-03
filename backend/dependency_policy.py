"""Report-instance source groups: OR of AND groups, with unknown provenance fail-closed.

Default existing workflow support is OR (one valid report is sufficient).
Explicit required groups may only reference actual report-instance edges.
No task state is changed by this module; the existing compensation transaction owns writes.
"""
import json
import stay_scope
import task_journal


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_recovery_support_rules (
        stay_id TEXT NOT NULL, root_task_id TEXT NOT NULL, root_instance_id TEXT NOT NULL, groups_json TEXT NOT NULL,
        revision INTEGER NOT NULL, PRIMARY KEY(stay_id,root_instance_id))''')


def _sources(db, root, animal_id, stay_id):
    return list(db.execute('''SELECT DISTINCT i.report_id,i.task_id,i.status,i.provenance,rs.stay_id,di.root_instance_id,
            d.child_task_id,di.child_instance_id
        FROM weekly_report_instance_dependencies d JOIN weekly_report_instances i ON i.report_id=d.report_id
        LEFT JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id
        LEFT JOIN weekly_report_dependency_instances di ON di.report_id=d.report_id AND di.child_task_id=d.child_task_id AND di.root_task_id=d.root_task_id
        WHERE d.root_task_id=? AND i.animal_id=? AND (rs.stay_id=? OR i.status='active')''',(root,animal_id,stay_id)))


def _active_sources(db, root, animal_id, scope, root_instance):
    """One fail-closed source authority for group writes and evaluations."""
    if not task_journal.matches_instance(db,root,root_instance,animal_id,scope):
        return None
    rows=[x for x in _sources(db,root,animal_id,scope) if x[2]=='active']
    if any(x[3]!='verified_submission' or x[4]!=scope or x[5]!=root_instance
           or not task_journal.matches_report(db,x[0],x[1])
           or not task_journal.matches_instance(db,x[1],task_journal.current(db,x[1]),animal_id,scope)
           or not task_journal.matches_instance(db,x[6],x[7],animal_id,scope)
           for x in rows):
        return None
    active={x[0] for x in rows}
    # Compare the existing task-level projection when present. Missing evidence
    # cannot be used to silently remove an active source from a new rule.
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='weekly_report_dependencies'").fetchone():
        legacy={x[0] for x in db.execute('''SELECT d.parent_id FROM weekly_report_dependencies d
            JOIN weekly_reports r ON r.task_id=d.parent_id WHERE d.child_id=?''',(root,))}
        if legacy!={x[1] for x in rows}:
            return None
    return active


def set_groups(db, root_task_id, report_id, groups, expected_revision=0):
    """For a deterministic forward workflow rule, not a client-supplied cancellation plan."""
    r=db.execute('SELECT animal_id,status,provenance FROM weekly_report_instances WHERE report_id=?',(report_id,)).fetchone()
    scope=stay_scope.for_report(db,report_id)
    if not r or not scope or scope!=stay_scope.current(db,r[0]) or r[1]!='active' or r[2]!='verified_submission':
        raise ValueError('unknown current report scope')
    root_instance=task_journal.current(db,root_task_id)
    if not root_instance: raise ValueError('unknown task incarnation')
    if not groups or any(not g or isinstance(g,str) for g in groups): raise ValueError('empty dependency group')
    canonical=sorted({tuple(sorted(set(g))) for g in groups})
    members={m for group in canonical for m in group}
    known=_active_sources(db,root_task_id,r[0],scope,root_instance)
    if known is None or members!=known or report_id not in known:
        raise ValueError('groups must cover actual active report sources')
    old=db.execute('SELECT revision FROM weekly_recovery_support_rules WHERE stay_id=? AND root_instance_id=?',(scope,root_instance)).fetchone()
    revision=old[0] if old else 0
    if revision!=expected_revision: raise ValueError('dependency rule version changed')
    db.execute('''INSERT INTO weekly_recovery_support_rules VALUES (?,?,?,?,?)
        ON CONFLICT(stay_id,root_instance_id) DO UPDATE SET groups_json=excluded.groups_json,revision=excluded.revision''',
        (scope,root_task_id,root_instance,json.dumps(canonical,separators=(',',':')),revision+1))
    return revision+1


def evaluate(db, report_id, root_task_id, excluded=None):
    """Return whether report supports remain after excluding exactly the named report(s)."""
    r=db.execute('SELECT animal_id,status,provenance FROM weekly_report_instances WHERE report_id=?',(report_id,)).fetchone()
    scope=stay_scope.for_report(db,report_id)
    unknown={'known':False,'supported':None,'before_supported':None,'explicit':False,'remaining':[]}
    if not r or not scope or scope!=stay_scope.current(db,r[0]) or r[1]!='active' or r[2]!='verified_submission': return unknown
    root_instance=task_journal.current(db,root_task_id)
    if not root_instance: return unknown
    active=_active_sources(db,root_task_id,r[0],scope,root_instance)
    if active is None or report_id not in active: return unknown
    rule=db.execute('SELECT groups_json,revision FROM weekly_recovery_support_rules WHERE stay_id=? AND root_instance_id=?',(scope,root_instance)).fetchone()
    groups=json.loads(rule[0]) if rule else [[x] for x in sorted(active)]
    # Newly linked sources outside an explicit rule require rule reconciliation.
    all_members={m for group in groups for m in group}
    if not active<=all_members: return unknown
    remaining=active-set(excluded if excluded is not None else [report_id])
    def supports(valid): return any(set(g)<=valid for g in groups)
    return {'known':True,'supported':supports(remaining),'before_supported':supports(active),
            'explicit':bool(rule),'remaining':sorted(remaining),'groups':groups,'revision':rule[1] if rule else 0}
