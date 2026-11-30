"""Existence prerequisites for *planned* tasks, distinct from report causality.

Only deterministic forward code may register a complete exclusive creation rule.
Rules name immutable task instances and represent OR-of-AND existence support,
not execution readiness. Executed tasks and independent origins are never removed.
"""
from collections import defaultdict, deque
import json
import task_journal
import stay_scope


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_task_existence_rules (
        target_instance TEXT PRIMARY KEY, animal_id INTEGER NOT NULL, stay_id TEXT NOT NULL,
        groups_json TEXT NOT NULL, rule_source TEXT NOT NULL)''')
    db.execute('CREATE INDEX IF NOT EXISTS weekly_task_existence_scope ON weekly_task_existence_rules(animal_id,stay_id)')
    for op in ('UPDATE','DELETE'):
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_task_existence_no_{op.lower()} BEFORE {op} ON weekly_task_existence_rules
        BEGIN SELECT RAISE(ABORT,'existence rules are immutable for an incarnation'); END''')


def _instance(db,i):
    row=db.execute('SELECT * FROM weekly_task_instances WHERE instance_id=?',(i,)).fetchone()
    return dict(row) if row else None


def _current(db,tid,scope,aid):
    i=task_journal.current(db,tid)
    instance=_instance(db,i)
    if not instance or instance['animal_id']!=aid or instance['stay_id']!=scope or instance['provenance']!='observed_insert' or instance['disposition']!='live':
        raise ValueError('前置任務須為可信的本次入所任務實例')
    return i


def _rules(db,aid,scope):
    return {x['target_instance']:json.loads(x['groups_json']) for x in db.execute('SELECT * FROM weekly_task_existence_rules WHERE animal_id=? AND stay_id=?',(aid,scope))}


def _order(rules):
    indegree=defaultdict(int); outgoing=defaultdict(set)
    for target,groups in rules.items():
        indegree[target]+=0
        for group in groups:
            for parent in group:
                indegree[parent]+=0
                if target not in outgoing[parent]:
                    indegree[target]+=1; outgoing[parent].add(target)
    q=deque(sorted(x for x in indegree if not indegree[x])); order=[]
    while q:
        x=q.popleft();order.append(x)
        for y in sorted(outgoing[x]):
            indegree[y]-=1
            if not indegree[y]:q.append(y)
    if len(order)!=len(indegree):raise ValueError('任務存在依賴含循環')
    return order,outgoing


def _exists(db,table): return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone())

def _manual_or_report(db,t):
    tid=t['task_id'];root=tid
    while root.startswith('carry:'):root=root[6:]
    # Manual, retained historical, or report-produced work cannot be treated as
    # exclusively planned by this new rule. All active report supports count.
    if _exists(db,'weekly_new_tasks') and db.execute('SELECT 1 FROM weekly_new_tasks WHERE task_id IN (?,?)',(tid,root)).fetchone():return True
    if _exists(db,'generated_tasks') and db.execute('SELECT 1 FROM generated_tasks WHERE animal_id=? AND label=?',(t['animal_id'],t['label'])).fetchone():return True
    if _exists(db,'weekly_report_dependencies') and db.execute('''SELECT 1 FROM weekly_report_dependencies d JOIN weekly_reports r ON r.task_id=d.parent_id WHERE d.child_id IN (?,?)''',(tid,root)).fetchone():return True
    if db.execute('''SELECT 1 FROM weekly_report_dependency_instances d JOIN weekly_report_instances r ON r.report_id=d.report_id WHERE r.status='active' AND (d.child_instance_id=? OR d.root_instance_id=?)''',(task_journal.current(db,tid),task_journal.current(db,tid))).fetchone():return True
    for table in ('weekly_reports','weekly_issues','task_photos','weekly_retained_dependencies'):
        if not _exists(db,table):continue
        col='child_id' if table=='weekly_retained_dependencies' else 'task_id'
        if db.execute('SELECT 1 FROM '+table+' WHERE '+col+' IN (?,?)',(tid,root)).fetchone():return True
    return False


def register(db,target_task_id,groups,rule_source):
    """Forward-only trusted service API. No client-supplied cancellation plan."""
    if not db.in_transaction: raise ValueError('前置任務須在建立交易中登錄')
    if not rule_source or not isinstance(groups,(list,tuple)) or not groups or any(not isinstance(g,(tuple,list)) or not g for g in groups):raise ValueError('缺少完整來源規則')
    t=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(target_task_id,)).fetchone()
    if not t or t['state']!='pending' or _manual_or_report(db,t):raise ValueError('非專屬待辦，不可登錄存在依賴')
    aid=t['animal_id'];scope=stay_scope.current(db,aid);target=_current(db,target_task_id,scope,aid)
    if not scope:raise ValueError('沒有有效入所期間')
    canonical=sorted({tuple(sorted({_current(db,p,scope,aid) for p in g})) for g in groups})
    rules=_rules(db,aid,scope)
    if target in rules:raise ValueError('任務實例已有存在規則')
    rules[target]=canonical;_order(rules)
    db.execute('INSERT INTO weekly_task_existence_rules VALUES (?,?,?,?,?)',(target,aid,scope,json.dumps(canonical,separators=(',',':')),rule_source))
    return target


def _availability(db,i,aid,scope):
    item=_instance(db,i)
    if not item or item['animal_id']!=aid or item['stay_id']!=scope:return None,None
    if item['ended_at'] is not None:return (False if item['disposition']=='cancelled' else None),None
    if task_journal.current(db,item['task_id'])!=i:return None,None
    t=db.execute('SELECT * FROM weekly_tasks WHERE task_id=? AND animal_id=?',(item['task_id'],aid)).fetchone()
    return (t['state']!='cancelled',dict(t)) if t else (None,None)


def _supported(groups,values):
    results=[]
    for group in groups:
        flags=[values[x] for x in group]
        results.append(False if False in flags else None if None in flags else True)
    return True if True in results else None if None in results else False


def expand(db,animal_id,seed_tasks,independent):
    """Deterministic transitive plan. Caller supplies real direct cancellations.

    No DB writes. Unknown provenance stops automatic removal. An executed or
    independently supported intermediate remains a valid source for descendants.
    """
    scope=stay_scope.current(db,animal_id);rules=_rules(db,animal_id,scope)
    if not rules or not seed_tasks:return []
    order,outgoing=_order(rules)
    seeds={task_journal.current(db,t['task_id']) for t in seed_tasks}
    if any(x in rules for x in seeds):raise ValueError('直接回報取消與任務存在規則衝突，須重新核對')
    affected=set();q=deque(x for x in seeds if x in outgoing)
    while q:
        for y in outgoing[q.popleft()]:
            if y not in affected:affected.add(y);q.append(y)
    if not affected:return []
    entries={i:_availability(db,i,animal_id,scope) for i in order}
    before={i:x[0] for i,x in entries.items()};after={**before,**{i:False for i in seeds}}
    result=[]
    for target in order:
        if target not in affected:continue
        prior=entries[target][0];task=entries[target][1]
        if prior is None:raise ValueError('衍生任務實例已變動，須重新核對')
        if not prior:continue
        was,still=_supported(rules[target],before),_supported(rules[target],after)
        if still is True:continue
        if was is not True or still is None:raise ValueError('存在依賴來源不完整或已失效，須重新核對')
        started=task['state'] in ('in_progress','done')
        if started:
            decision,reason='retain','多層衍生任務已開始或完成，保留並由管理者核對'
        elif task['state']!='pending' or _manual_or_report(db,task) or independent(task):
            decision,reason='retain','多層衍生任務仍有獨立來源或歷史紀錄'
        else:
            decision,reason='remove_pending','所有已登錄的存在來源均失效'
            after[target]=False
        result.append(({'root':task['task_id'],'tasks':[task],'started':started,'exclusive':decision=='remove_pending','uncertain':False,'prerequisite_only':True},decision,reason))
    return result
