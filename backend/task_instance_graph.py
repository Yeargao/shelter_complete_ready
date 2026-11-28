"""Evidence-backed traversal of current-stay report dependencies."""
from collections import defaultdict, deque


def reachable(db, task):
    edges = db.execute("""
        SELECT d.parent_id,d.child_id,p.label AS parent_label,p.staff_id AS parent_staff,
               c.label AS child_label,c.staff_id AS child_staff,c.state AS child_state,
               p.state AS parent_state
        FROM weekly_report_dependencies d
        JOIN weekly_tasks p ON p.task_id=d.parent_id
        JOIN weekly_reports r ON r.task_id=p.task_id
        JOIN weekly_tasks c ON c.task_id=d.child_id
        WHERE p.animal_id=? AND c.animal_id=p.animal_id AND p.state='done'
          AND c.state!='cancelled' AND substr(r.reported_at,1,10)>=?
        ORDER BY d.parent_id,d.child_id
    """, (task['animal_id'], task['intake_date'] or '')).fetchall()
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for edge in edges:
        outgoing[edge['parent_id']].append(edge)
        incoming[edge['child_id']].append(edge)
    start = task['task_id']

    def walk(index, next_key):
        seen_nodes = {start}
        nodes = deque([start])
        while nodes:
            node = nodes.popleft()
            for edge in index[node]:
                yield edge
                next_id = edge[next_key]
                if next_id not in seen_nodes:
                    seen_nodes.add(next_id)
                    nodes.append(next_id)

    return list(walk(incoming, 'parent_id')), list(walk(outgoing, 'child_id'))
