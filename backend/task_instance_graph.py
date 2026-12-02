"""Evidence-backed traversal of the current stay's exact task incarnations.
Carry is not a new causal edge: only recorded report dependency edges count.
Legacy task-level edges lacking verified report/instance identities are omitted.
"""
from collections import defaultdict, deque
import stay_scope


def current_edges(db, animal_id, *, include_schedule=False):
    """Internal evidence projection; callers must enforce their role scope.\n\n    Report creation is causal; supporting an existing task is not. Neither\n    edge type asserts a scheduling precedence or replaces dependency_policy.\n    """
    scope=stay_scope.current(db,animal_id)
    if not scope: return []
    schedule=',c.earliest AS earliest' if include_schedule else ''
    return db.execute(f'''
        SELECT i.task_id AS parent_id,d.child_task_id AS child_id,
               p.label AS parent_label,p.staff_id AS parent_staff,
               c.label AS child_label,c.staff_id AS child_staff,c.state AS child_state,
               p.state AS parent_state,i.reported_at AS reported_at,
               i.report_id AS report_id,rs.stay_id AS stay_id,
               pi.instance_id AS parent_instance_id,ci.instance_id AS child_instance_id,
               di.root_instance_id AS root_instance_id,d.root_task_id AS root_task_id,
               d.edge_kind AS edge_kind,i.provenance AS provenance,
               CASE d.edge_kind WHEN 'created' THEN 'causal'
                    WHEN 'supports_existing' THEN 'existence_support'
                    ELSE 'unknown' END AS edge_type{schedule}
        FROM weekly_report_instance_dependencies d
        JOIN weekly_report_instances i ON i.report_id=d.report_id
        JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id
        JOIN weekly_report_task_instances ri ON ri.report_id=i.report_id
        JOIN weekly_task_instances pi ON pi.instance_id=ri.instance_id AND pi.ended_at IS NULL
        JOIN weekly_tasks p ON p.task_id=i.task_id AND p.task_id=pi.task_id AND p.animal_id=i.animal_id
        JOIN weekly_report_dependency_instances di ON di.report_id=d.report_id
          AND di.child_task_id=d.child_task_id AND di.root_task_id=d.root_task_id
        JOIN weekly_task_instances ci ON ci.instance_id=di.child_instance_id AND ci.ended_at IS NULL
        JOIN weekly_tasks c ON c.task_id=d.child_task_id AND c.task_id=ci.task_id AND c.animal_id=i.animal_id
        WHERE i.animal_id=? AND rs.stay_id=? AND i.status='active' AND i.provenance='verified_submission'
          AND p.state='done' AND c.state!='cancelled'
        ORDER BY i.task_id,d.child_task_id
    ''',(animal_id,scope)).fetchall()

def reachable(db, task):
    edges=current_edges(db,task['animal_id'])
    outgoing,incoming=defaultdict(list),defaultdict(list)
    for edge in edges:
        outgoing[edge['parent_id']].append(edge)
        incoming[edge['child_id']].append(edge)
    start=task['task_id']
    def walk(index,next_key):
        seen={start}; queue=deque([start])
        while queue:
            node=queue.popleft()
            for edge in index[node]:
                yield edge
                nxt=edge[next_key]
                if nxt not in seen:
                    seen.add(nxt);queue.append(nxt)
    return list(walk(incoming,'parent_id')),list(walk(outgoing,'child_id'))


def assignment_conflicts(task_id, staff_id, day, start, quarters, assignments):
    """Timed resource-conflict edges, not care causation or cancellation edges.

    The caller supplies the existing authorized schedule rows.
    """
    if staff_id is None or day is None or start is None:
        return []
    end = start + quarters
    return [
        {'edge_type':'resource_conflict','from_task_id':task_id,
         'to_task_id':other['task_id'],'staff_id':staff_id,'day':day,
         'proposed_interval':[start,end],
         'existing_interval':[other['start'],other['start']+other['quarters']],
         'source':'weekly_tasks','validity':'observed_overlap'}
        for other in assignments
        if other['task_id'] != task_id and other['staff_id'] == staff_id
        and other['day'] == day and other['state'] != 'cancelled'
        and other['start'] is not None
        and start < other['start'] + other['quarters'] and other['start'] < end
    ]
