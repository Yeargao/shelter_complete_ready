"""Evidence-backed traversal of the current stay's exact task incarnations.
Carry is not a new causal edge: only recorded report dependency edges count.
Legacy task-level edges lacking verified report/instance identities are omitted.
"""
from collections import defaultdict, deque
import stay_scope
import task_journal


def current_edges(db, animal_id, *, include_schedule=False, unknown=None):
    """Internal evidence projection; callers must enforce their role scope.\n\n    Report creation is causal; supporting an existing task is not. Neither\n    edge type asserts a scheduling precedence or replaces dependency_policy.\n    """
    scope=stay_scope.current(db,animal_id)
    if not scope: return []
    schedule=',c.earliest AS earliest' if include_schedule else ''
    candidates=db.execute(f'''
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
        LEFT JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id
        LEFT JOIN weekly_report_task_instances ri ON ri.report_id=i.report_id
        LEFT JOIN weekly_task_instances pi ON pi.instance_id=ri.instance_id AND pi.ended_at IS NULL
        LEFT JOIN weekly_tasks p ON p.task_id=i.task_id AND p.task_id=pi.task_id AND p.animal_id=i.animal_id
        LEFT JOIN weekly_report_dependency_instances di ON di.report_id=d.report_id
          AND di.child_task_id=d.child_task_id AND di.root_task_id=d.root_task_id
        LEFT JOIN weekly_task_instances ci ON ci.instance_id=di.child_instance_id AND ci.ended_at IS NULL
        LEFT JOIN weekly_tasks c ON c.task_id=d.child_task_id AND c.task_id=ci.task_id AND c.animal_id=i.animal_id
        WHERE i.animal_id=? AND (rs.stay_id=? OR rs.stay_id IS NULL) AND i.status='active'
        ORDER BY i.task_id,d.child_task_id
    ''',(animal_id,scope)).fetchall()
    verified={}
    def matches(task,instance):
        key=(task,instance)
        if key not in verified:
            verified[key]=task_journal.matches_instance(db,task,instance,animal_id,scope)
        return verified[key]
    # A legacy projection link without any matching typed source is still
    # evidence of an unresolved dependency, not evidence of causal creation.
    # Count by parent/root (the legacy key), not by carried child incarnation.
    if unknown is not None and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='weekly_report_dependencies'").fetchone():
        unknown['support']+=db.execute('''
            SELECT COUNT(*) FROM weekly_report_dependencies l
            JOIN weekly_reports w ON w.task_id=l.parent_id
            JOIN weekly_tasks p ON p.task_id=l.parent_id AND p.animal_id=?
            LEFT JOIN weekly_report_instances i ON i.task_id=l.parent_id AND i.status='active'
            LEFT JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id
            WHERE (rs.stay_id=? OR rs.stay_id IS NULL)
              AND NOT EXISTS (
                SELECT 1 FROM weekly_report_instance_dependencies d
                WHERE d.report_id=i.report_id AND d.root_task_id=l.child_id
              )
        ''',(animal_id,scope)).fetchone()[0]
    result=[]
    for edge in candidates:
        # Preserve the old verified-edge contract, but do not silently lose
        # incomplete active rows through an inner join. Known earlier stays
        # are excluded above. Exact clinical void compensation is not unknown.
        if (edge['stay_id']==scope and edge['child_instance_id'] is None
                and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='weekly_clinical_void_cancelled_tasks'").fetchone()
                and db.execute('''SELECT 1 FROM weekly_report_dependency_instances di
                    JOIN weekly_clinical_void_cancelled_tasks v ON v.report_id=di.report_id
                      AND v.instance_id=di.child_instance_id AND v.task_id=di.child_task_id
                    WHERE di.report_id=? AND di.child_task_id=? AND di.root_task_id=?''',
                    (edge['report_id'],edge['child_id'],edge['root_task_id'])).fetchone()):
            continue
        if (edge['stay_id']!=scope or edge['provenance']!='verified_submission'
                or edge['parent_state']!='done' or edge['child_state'] is None
                or not all(matches(edge[task],edge[instance]) for task,instance in
                           (('parent_id','parent_instance_id'),('child_id','child_instance_id'),
                            ('root_task_id','root_instance_id')))):
            if unknown is not None:
                unknown['support']+=1
            continue
        if edge['child_state']=='cancelled':
            continue
        result.append(edge)
    return result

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
    if staff_id is None or day is None or start is None or quarters <= 0:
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
        and other['start'] is not None and other['quarters'] > 0
        and start < other['start'] + other['quarters'] and other['start'] < end
    ]



def current_projection(db, animal_id):
    """Manager-scoped read model. Unknown legacy scope never becomes a causal edge."""
    import dependency_policy
    import clinical_record_correction as clinical
    scope=stay_scope.current(db,animal_id)
    nodes={}
    edges=[]
    unknown={'task_scope':0,'report_scope':0,'clinical_origin':0,'support':0,'resource_conflict':0}
    def node(kind,key,source,**meta):
        nid=f'{kind}:{key}'
        # A conflict may encounter a task before or after its full projection.
        # Preserve previously observed metadata instead of replacing the node
        # with a narrower cross-resource reference.
        nodes[nid]={**nodes.get(nid,{}),'id':nid,'type':kind,'source':source,**meta}
        return nid
    def edge(kind,src,dst,source,**meta):
        edges.append({'edge_type':kind,'from':src,'to':dst,'source':source,**meta})
    aid=node('animal',animal_id,'animals')
    if not scope:
        return {'stay_id':None,'nodes':list(nodes.values()),'edges':[],'unknown':unknown,'scope_status':'no_current_stay'}
    sid=node('stay',scope,'weekly_recovery_stays')
    edge('scope',aid,sid,'weekly_recovery_stays')
    tasks={}
    for row in db.execute("""SELECT t.task_id,t.label,t.state,t.staff_id,t.day,t.start,t.quarters,
        i.instance_id,i.stay_id,i.provenance
        FROM weekly_tasks t LEFT JOIN weekly_task_instances i ON i.task_id=t.task_id AND i.animal_id=t.animal_id AND i.ended_at IS NULL
        WHERE t.animal_id=? ORDER BY t.task_id""",(animal_id,)):
        if row['stay_id']!=scope or not row['instance_id']:
            unknown['task_scope']+=1
            continue
        task=dict(row)
        tid=node('task_instance',row['instance_id'],'weekly_task_instances',task_id=row['task_id'],
                 label=row['label'],state=row['state'],stay_id=scope)
        tasks[row['task_id']]=(tid,task)
        edge('scope',sid,tid,'weekly_task_instances')
        if row['state']!='cancelled' and row['staff_id'] is not None and row['day'] and row['start'] is not None:
            staff=node('staff',row['staff_id'],'staff')
            shift=node('shift',f"{row['staff_id']}:{row['day']}",'staff/staff_daily_shifts',day=row['day'])
            edge('assignment',tid,shift,'weekly_tasks',start=row['start'],quarters=row['quarters'])
            if not any(e['from']==shift and e['to']==staff for e in edges):
                edge('data_projection',shift,staff,'staff/staff_daily_shifts')
            for conflict in assignment_conflicts(row['task_id'],row['staff_id'],row['day'],row['start'],row['quarters'],
                    db.execute("SELECT task_id,animal_id,staff_id,day,start,quarters,state FROM weekly_tasks WHERE staff_id=? AND day=?",(row['staff_id'],row['day']))):
                other=db.execute('''SELECT i.instance_id,i.animal_id,i.stay_id FROM weekly_task_instances i
                    JOIN weekly_tasks t ON t.task_id=i.task_id AND t.animal_id=i.animal_id
                    WHERE i.task_id=? AND i.ended_at IS NULL''',(conflict['to_task_id'],)).fetchone()
                if other and other['stay_id']==stay_scope.current(db,other['animal_id']) and other['stay_id']:
                    other_node=node('task_instance',other['instance_id'],'weekly_task_instances',task_id=conflict['to_task_id'],stay_id=other['stay_id'])
                    edge('resource_conflict',tid,other_node,'weekly_tasks',staff_id=row['staff_id'],day=row['day'],
                         proposed_interval=conflict['proposed_interval'],existing_interval=conflict['existing_interval'])
                else:
                    unknown['resource_conflict']+=1
    reports={}
    for r in db.execute("""SELECT r.report_id,r.task_id,r.status,r.provenance,s.stay_id,i.instance_id
        FROM weekly_report_instances r LEFT JOIN weekly_recovery_report_stays s ON s.report_id=r.report_id
        LEFT JOIN weekly_report_task_instances i ON i.report_id=r.report_id
        WHERE r.animal_id=? AND r.status='active' ORDER BY r.report_id""",(animal_id,)):
        task=tasks.get(r['task_id'])
        if (not task or task[1]['state']!='done' or task[1]['instance_id']!=r['instance_id']
                or r['stay_id']!=scope or r['provenance']!='verified_submission'):
            unknown['report_scope']+=1
            continue
        rid=node('report',r['report_id'],'weekly_report_instances',stay_id=scope)
        reports[r['report_id']]=rid
        edge('data_projection',task[0],rid,'weekly_report_task_instances')
        v=db.execute("SELECT version_id FROM weekly_report_amendment_versions WHERE report_id=? ORDER BY sequence DESC LIMIT 1",(r['report_id'],)).fetchone()
        if v:
            vid=node('report_version',v[0],'weekly_report_amendment_versions')
            edge('data_projection',rid,vid,'weekly_report_amendment_versions')
        fact=db.execute("SELECT fact_id FROM weekly_care_facts WHERE report_id=?",(r['report_id'],)).fetchone()
        if fact:
            try:
                records=clinical.records(db,fact[0],True)
            except ValueError:
                unknown['clinical_origin']+=1
                continue
            for rec in records:
                if not rec['matches']:
                    unknown['clinical_origin']+=1
                    continue
                record=node('clinical_record',clinical.dump([rec['table'],rec['key']]),rec['table'],verified=rec['verified'])
                edge('data_projection',rid,record,'weekly_clinical_record_origins',fact_id=fact[0])
    groups={}
    for e in current_edges(db,animal_id,unknown=unknown):
        child=tasks.get(e['child_id'])
        root=tasks.get(e['root_task_id'])
        # Root provenance is part of the edge, not merely an opaque label.
        # Never expose an unrelated/ended root incarnation as verified support.
        if (e['report_id'] not in reports or not child or
                child[1]['instance_id']!=e['child_instance_id'] or not root or
                root[1]['instance_id']!=e['root_instance_id']):
            unknown['support']+=1
            continue
        edge(e['edge_type'],reports[e['report_id']],child[0],'weekly_report_instance_dependencies',
             root_instance_id=e['root_instance_id'],stay_id=scope)
        root=e['root_task_id']
        if root not in groups:
            groups[root]=dependency_policy.evaluate(db,e['report_id'],root,excluded=[])
            if not groups[root]['known']:
                unknown['support']+=1
    return {'stay_id':scope,'nodes':list(nodes.values()),'edges':edges,'support_groups':groups,
            'unknown':unknown,'scope_status':'current_observed_projection'}



def scoped_walk(projection, node_id, direction, edge_type=None, depth=1):
    """Read only traversal of already authorized nodes; never an impact verdict."""
    if node_id not in {n['id'] for n in projection['nodes']}:
        raise ValueError('unknown graph node')
    if direction not in ('upstream','downstream') or not 1<=depth<=8:
        raise ValueError('invalid traversal')
    index=defaultdict(list)
    start,end=('to','from') if direction=='upstream' else ('from','to')
    for i,e in enumerate(projection['edges']):
        if edge_type is None or e['edge_type']==edge_type:
            index[e[start]].append((i,e))
    seen={node_id}
    queue=deque([(node_id,0)])
    selected=set()
    while queue:
        nid,distance=queue.popleft()
        if distance>=depth:
            continue
        for i,e in index[nid]:
            selected.add(i)
            other=e[end]
            if other not in seen:
                seen.add(other)
                queue.append((other,distance+1))
    return {**projection,'nodes':[n for n in projection['nodes'] if n['id'] in seen],
            'edges':[e for i,e in enumerate(projection['edges']) if i in selected],
            'traversal':{'node_id':node_id,'direction':direction,'depth':depth,
                         'edge_type':edge_type,'scope':'projected_edges_only','is_cancellation_plan':False}}
