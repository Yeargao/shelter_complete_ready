"""Additive recovery policies; caller owns the authenticated SQLite transaction.

The legacy weekly projection is still authoritative for scheduling. This module
never performs clinical care, sends external notifications or commits a transaction.
Unknown provenance is a review condition, not evidence of physical care.
"""
import hashlib
import json
from collections import defaultdict, deque
from datetime import datetime, timezone
from uuid import uuid4

import report_history as history
import stay_scope
import dependency_policy
import task_journal
import clinical_record_correction
import recovery_projection
import cascade_compensation
import clinical_void
import annual_vaccine_schedule
import historical_recovery

FIELDS = ('health_status', 'vaccinated', 'dewormed', 'sterilized')
# Existing workflow names, not translated UI labels. Failed attempts are not
# proof of successful administration; they still require factual verification.
PHYSICAL = {'疫苗施打', '基礎驅蟲', '補做驅蟲', '絕育手術', '優先確認健康狀況', '傷病治療'}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_care_facts (
        fact_id TEXT PRIMARY KEY, report_id TEXT NOT NULL UNIQUE, animal_id INTEGER NOT NULL,
        intake_date TEXT, kind TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL,
        recorded_at TEXT NOT NULL, FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id))''')
    db.execute('''CREATE INDEX IF NOT EXISTS weekly_care_facts_scope
        ON weekly_care_facts(animal_id,intake_date)''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_correction_requests (
        request_id TEXT PRIMARY KEY, report_id TEXT NOT NULL, task_id TEXT NOT NULL,
        applicant_id INTEGER NOT NULL, mode TEXT NOT NULL, reason TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected','withdrawn','obsolete')),
        created_at TEXT NOT NULL, decided_at TEXT, decided_by INTEGER, decision_reason TEXT,
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id))''')
    db.execute('''CREATE UNIQUE INDEX IF NOT EXISTS weekly_correction_pending
        ON weekly_correction_requests(report_id) WHERE status='pending' ''')
    db.execute('''CREATE INDEX IF NOT EXISTS weekly_correction_owner
        ON weekly_correction_requests(applicant_id,created_at)''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_reversal_idempotency (
        actor_id INTEGER NOT NULL, op_key TEXT NOT NULL, request_hash TEXT NOT NULL,
        response TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(actor_id,op_key))''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_reversal_outbox (
        notification_id TEXT PRIMARY KEY, report_id TEXT NOT NULL, recipient_staff_id INTEGER NOT NULL,
        task_id TEXT NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL,
        read_at TEXT, UNIQUE(report_id,recipient_staff_id,task_id,kind))''')
    db.execute('''CREATE INDEX IF NOT EXISTS weekly_reversal_outbox_staff
        ON weekly_reversal_outbox(recipient_staff_id,read_at)''')
    # Projection replay is opt-in per trustworthy field chain. Legacy rows or
    # writes outside the captured stream cannot silently become replay events.
    # V2 local candidate chains were scoped by date only. Preserve them for audit,
    # but never infer a stay_id or reuse them for automatic replay.
    for table in ('weekly_recovery_field_heads','weekly_recovery_field_events'):
        cols={r[1] for r in db.execute('PRAGMA table_info('+table+')')}
        if cols and 'stay_id' not in cols:
            db.execute('ALTER TABLE '+table+' RENAME TO '+table+'_v2_unverified')
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='index' AND name='weekly_recovery_field_scope' AND tbl_name='weekly_recovery_field_events_v2_unverified'").fetchone():
        db.execute('DROP INDEX weekly_recovery_field_scope')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_recovery_field_heads (
        animal_id INTEGER NOT NULL, intake_date TEXT NOT NULL, stay_id TEXT NOT NULL, field TEXT NOT NULL,
        baseline TEXT NOT NULL, expected TEXT NOT NULL, expected_version INTEGER NOT NULL,
        trusted INTEGER NOT NULL, PRIMARY KEY(animal_id,stay_id,field))''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_recovery_field_events (
        sequence INTEGER PRIMARY KEY AUTOINCREMENT, report_id TEXT NOT NULL, animal_id INTEGER NOT NULL,
        intake_date TEXT NOT NULL, stay_id TEXT NOT NULL, field TEXT NOT NULL, value TEXT NOT NULL,
        UNIQUE(report_id,field))''')
    db.execute('''CREATE INDEX IF NOT EXISTS weekly_recovery_field_scope
        ON weekly_recovery_field_events(animal_id,stay_id,field,sequence)''')
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_amendment_field_overrides (
        report_id TEXT NOT NULL, field TEXT NOT NULL, value TEXT, version_id TEXT NOT NULL,
        PRIMARY KEY(report_id,field))""")
    dependency_policy.migrate(db)
    clinical_record_correction.migrate(db)
    recovery_projection.migrate(db)
    cascade_compensation.migrate(db)
    clinical_void.migrate(db)
    annual_vaccine_schedule.migrate(db)


def active_report(db, task_id):
    return db.execute("SELECT * FROM weekly_report_instances WHERE task_id=? AND status='active'", (task_id,)).fetchone()


def fact(db, report_id):
    return db.execute('SELECT * FROM weekly_care_facts WHERE report_id=?',(report_id,)).fetchone()


def capture_effects(db, task_id, label, before, after, actor_id):
    r=active_report(db, task_id)
    if not r or r['provenance']!='verified_submission':
        return
    rid, aid, stay = r['report_id'], r['animal_id'], r['intake_date']
    introduced={table:[x for x in after.get(table,[]) if x not in before.get(table,[])]
                for table in ('vaccination_records','deworming_events')}
    # A report attests that care may have occurred; it is not independent clinical verification.
    if label in PHYSICAL or any(introduced.values()):
        payload={'label':label,'result':r['result'],'records':introduced,'reported_at':r['reported_at']}
        fact_id=uuid4().hex
        db.execute('INSERT INTO weekly_care_facts VALUES (?,?,?,?,?,?,?,?)',
                   (fact_id,rid,aid,stay,label,dump(payload),'attested_needs_verification',stamp()))
        clinical_record_correction.bind_origins(db,fact_id,aid,before,introduced)
        history._event(db,rid,'CARE_FACT_ATTESTED',actor_id,'employee',None,payload)
    stay_id=stay_scope.for_report(db,rid)
    if not stay_id or stay_id!=stay_scope.current(db,aid) or not stay or before.get('intake_date')!=stay or after.get('intake_date')!=stay:
        return
    for field in FIELDS:
        bv,av=before['versions'][field],after['versions'][field]
        if bv==av:
            continue
        old,new=dump(before['fields'][field]),dump(after['fields'][field])
        head=db.execute('SELECT * FROM weekly_recovery_field_heads WHERE animal_id=? AND stay_id=? AND field=?',
                        (aid,stay_id,field)).fetchone()
        if head is None:
            # A legacy active report may have written the same field. We cannot
            # infer its causal position from a before image alone.
            legacy=db.execute("""SELECT 1 FROM weekly_report_instances WHERE animal_id=? AND status='active'
                AND (provenance!='verified_submission' OR NOT EXISTS(SELECT 1 FROM weekly_recovery_report_stays rs WHERE rs.report_id=weekly_report_instances.report_id)) AND report_id!=?""",(aid,rid)).fetchone()
            db.execute('INSERT INTO weekly_recovery_field_heads VALUES (?,?,?,?,?,?,?,?)',
                       (aid,stay,stay_id,field,old,new,av,0 if legacy else 1))
        else:
            trusted=int(bool(head['trusted'] and head['expected']==old and head['expected_version']==bv))
            db.execute('''UPDATE weekly_recovery_field_heads SET expected=?,expected_version=?,trusted=?
                WHERE animal_id=? AND stay_id=? AND field=?''',(new,av,trusted,aid,stay_id,field))
        db.execute('INSERT INTO weekly_recovery_field_events(report_id,animal_id,intake_date,stay_id,field,value) VALUES (?,?,?,?,?,?)',
                   (rid,aid,stay,stay_id,field,new))
        history._event(db,rid,'REPORT_FIELD_OBSERVED',actor_id,'employee',None,{'field':field,'value':json.loads(new)})


def field_snapshot(db, animal_id):
    row=db.execute('SELECT intake_date,health_status,vaccinated,dewormed,sterilized FROM animals WHERE id=?',(animal_id,)).fetchone()
    versions=dict(db.execute('SELECT field,version FROM weekly_clinical_versions WHERE animal_id=?',(animal_id,)))
    return {'intake_date':row['intake_date'],'fields':{f:row[f] for f in FIELDS},'versions':{f:versions.get(f,0) for f in FIELDS}}


def replay_plan(db, report_id, snapshot, exclude_fact=False):
    """Pure read: rebuild only fields for which a complete captured chain is known."""
    r=db.execute('SELECT * FROM weekly_report_instances WHERE report_id=?',(report_id,)).fetchone()
    if not r or r['status']!='active' or not r['intake_date'] or r['intake_date']!=snapshot['intake_date']:
        return {'changes':{},'unverified':['stay_or_report']}
    stay_id=stay_scope.for_report(db,report_id)
    if not stay_id or stay_id!=stay_scope.current(db,r['animal_id']) or not task_journal.matches_report(db,report_id,r['task_id']):
        return {'changes':{},'unverified':['stay_or_report']}
    changes,unknown={},[]
    # A report can be changed outside the service without updating a clinical version.
    gap=db.execute("""SELECT 1 FROM weekly_report_instances i
        LEFT JOIN weekly_recovery_field_events e ON e.report_id=i.report_id
        WHERE i.animal_id=? AND ((i.status='active' AND (i.provenance!='verified_submission' OR NOT EXISTS(SELECT 1 FROM weekly_recovery_report_stays rs WHERE rs.report_id=i.report_id)))
        OR (i.status='invalidated_unverified' AND e.stay_id=?)) LIMIT 1""",(r['animal_id'],stay_id)).fetchone()
    if gap: return {'changes':{},'unverified':['unverified_report_history']}
    own=db.execute('SELECT field FROM weekly_recovery_field_events WHERE report_id=?',(report_id,)).fetchall()
    for entry in own:
        field=entry[0]
        h=db.execute('SELECT * FROM weekly_recovery_field_heads WHERE animal_id=? AND stay_id=? AND field=?',
                     (r['animal_id'],stay_id,field)).fetchone()
        if (not h or not h['trusted'] or h['expected']!=dump(snapshot['fields'][field]) or
            h['expected_version']!=snapshot['versions'][field]):
            unknown.append(field); continue
        # A different report that is still valid OR a protected physical fact
        # is an independent source. Never re-run a procedure from its event.
        latest=db.execute('''SELECT CASE WHEN o.report_id IS NOT NULL THEN o.value ELSE e.value END FROM weekly_recovery_field_events e
            JOIN weekly_report_instances i ON i.report_id=e.report_id
            LEFT JOIN weekly_care_facts f ON f.report_id=e.report_id
            LEFT JOIN weekly_amendment_field_overrides o ON o.report_id=e.report_id AND o.field=e.field
            WHERE e.animal_id=? AND e.stay_id=? AND e.field=? AND (o.report_id IS NULL OR o.value IS NOT NULL) AND
            ((i.status='active' AND i.report_id!=? AND (f.fact_id IS NULL OR f.status!='verified_not_performed'))
            OR (i.status='withdrawn' AND i.provenance='verified_submission' AND f.fact_id IS NULL
                AND EXISTS(SELECT 1 FROM weekly_report_events w WHERE w.report_id=i.report_id
                    AND w.event_type='COMPLETION_OBSERVATION_RETAINED'))
            OR (f.fact_id IS NOT NULL AND f.status!='verified_not_performed' AND (?=0 OR i.report_id!=?)))
            ORDER BY e.sequence DESC LIMIT 1''',(r['animal_id'],stay_id,field,report_id,int(exclude_fact),report_id)).fetchone()
        new=json.loads(latest[0] if latest else h['baseline'])
        if new!=snapshot['fields'][field]: changes[field]=new
    return {'changes':changes,'unverified':unknown}


def apply_replay(db, report_id, snapshot):
    """Must be called under BEGIN IMMEDIATE after preview revalidation."""
    p=replay_plan(db,report_id,snapshot)
    if p['unverified']:
        raise ValueError('缺少可信事件鏈：'+','.join(p['unverified']))
    r=db.execute('SELECT * FROM weekly_report_instances WHERE report_id=?',(report_id,)).fetchone()
    for field,value in p['changes'].items():
        assert field in FIELDS
        db.execute(f'UPDATE animals SET {field}=? WHERE id=?',(value,r['animal_id']))
        version=db.execute('SELECT version FROM weekly_clinical_versions WHERE animal_id=? AND field=?',(r['animal_id'],field)).fetchone()[0]
        db.execute('''UPDATE weekly_recovery_field_heads SET expected=?,expected_version=?
            WHERE animal_id=? AND stay_id=? AND field=?''',(dump(value),version,r['animal_id'],stay_scope.for_report(db,report_id),field))
    return p


def withdrawal_replay(db,report_id,snapshot,mode):
    """Completion retains a trusted non-procedure observation; correction replays it."""
    p=replay_plan(db,report_id,snapshot)
    if mode=='completion' and fact(db,report_id) is None and not p['unverified']:
        return {**p,'changes':{},'retain_observation':True}
    return {**p,'retain_observation':False}


def apply_withdrawal_replay(db,report_id,snapshot,mode,uid,role):
    if not db.in_transaction:raise ValueError('收回回報須在寫入交易內執行')
    p=withdrawal_replay(db,report_id,snapshot,mode)
    if p['unverified']:raise ValueError('缺少可信事件鏈：'+','.join(p['unverified']))
    if p['retain_observation']:
        # Explicit event distinguishes new preserved observations from older
        # completion withdrawals that may actually have replayed their fields.
        history._event(db,report_id,'COMPLETION_OBSERVATION_RETAINED',uid,role,None,
                       {'fields':[row[0] for row in db.execute('SELECT field FROM weekly_recovery_field_events WHERE report_id=? ORDER BY field',(report_id,))]})
        return p
    return apply_replay(db,report_id,snapshot)


def downstream(db, report_id):
    """Scoped report-instance traversal. Supports are not new causal creation.

    Returns review evidence, not a blanket cancellation set. Carry IDs are
    resolved via root_task_id but not turned into additional causal edges.
    """
    root=db.execute('SELECT * FROM weekly_report_instances WHERE report_id=?',(report_id,)).fetchone()
    stay_id=stay_scope.for_report(db,report_id)
    if not root or not root['intake_date'] or root['provenance']!='verified_submission' or not stay_id or stay_id!=stay_scope.current(db,root['animal_id']) or not task_journal.matches_report(db,report_id,root['task_id']):
        return {'tasks':[], 'uncertain':True, 'cycle':False}
    edges=db.execute('''SELECT d.*,i.task_id AS source_task,t.state,t.staff_id,t.label,t.quarters,
            target.report_id AS target_report, ts.stay_id AS target_stay, di.child_instance_id AS expected_instance, ti.instance_id AS live_instance,
            di.root_instance_id AS expected_root,i.provenance AS source_provenance
        FROM weekly_report_instance_dependencies d JOIN weekly_report_instances i ON i.report_id=d.report_id
        LEFT JOIN weekly_tasks t ON t.task_id=d.child_task_id AND t.animal_id=i.animal_id
        LEFT JOIN weekly_report_instances target ON target.task_id=t.task_id AND target.status='active'
        LEFT JOIN weekly_report_dependency_instances di ON di.report_id=d.report_id AND di.child_task_id=d.child_task_id AND di.root_task_id=d.root_task_id
        LEFT JOIN weekly_task_instances ti ON ti.task_id=d.child_task_id AND ti.ended_at IS NULL
        JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id
        LEFT JOIN weekly_recovery_report_stays ts ON ts.report_id=target.report_id
        WHERE i.animal_id=? AND rs.stay_id=? AND i.status='active' ''',(root['animal_id'],stay_id)).fetchall()
    outgoing=defaultdict(list); supports=defaultdict(set)
    for edge in edges:
        e=dict(edge); outgoing[e['report_id']].append(e); supports[e['root_task_id']].add(e['report_id'])
    seen={report_id}; queue=deque([report_id]); tasks={}; uncertain=False; cycle=False
    # Limit traversal to known scope; any edge returning to an ancestor is
    # detected with topological cycle detection over the visited report graph.
    graph=defaultdict(set)
    while queue:
        parent=queue.popleft()
        for e in outgoing[parent]:
            if db.execute('SELECT 1 FROM weekly_clinical_void_cancelled_tasks WHERE report_id=? AND instance_id=? AND task_id=?',(parent,e['expected_instance'],e['child_task_id'])).fetchone():
                continue  # exact void compensation; never infer from a recycled task_id
            if (not e['expected_instance'] or e['expected_instance']!=e['live_instance'] or e['state'] is None
                or e['source_provenance']!='verified_submission'
                or not task_journal.matches_report(db,parent,e['source_task'])
                or not task_journal.matches_instance(db,e['source_task'],task_journal.current(db,e['source_task']),root['animal_id'],stay_id)
                or not task_journal.matches_instance(db,e['child_task_id'],e['expected_instance'],root['animal_id'],stay_id)
                or not task_journal.matches_instance(db,e['root_task_id'],e['expected_root'],root['animal_id'],stay_id)):
                uncertain=True; continue
            item=tasks.setdefault(e['child_task_id'],{'task_id':e['child_task_id'],'label':e['label'],
                'state':e['state'],'staff_id':e['staff_id'],'quarters':e['quarters'],'root_task_id':e['root_task_id'],
                'other_sources':0,'protected':False})
            child=e['target_report']
            if child:
                if e['target_stay']!=stay_id:
                    uncertain=True; continue
                graph[parent].add(child)
                if fact(db,child): item['protected']=True
                if child not in seen: seen.add(child); queue.append(child)
    indegree={x:0 for x in seen}
    for children in graph.values():
        for child in children: indegree[child]+=1
    ready=deque(x for x,n in indegree.items() if n==0); visited=0
    while ready:
        n=ready.popleft();visited+=1
        for c in graph[n]:
            indegree[c]-=1
            if indegree[c]==0:ready.append(c)
    cycle=visited!=len(seen)
    direct={e['root_task_id'] for e in outgoing[report_id]}
    for t in tasks.values():
        t['other_sources']=len(supports[t['root_task_id']]-{report_id})
        if t['root_task_id'] not in direct:
            t['impact_action']='retain_indirect_source'
            continue
        p=dependency_policy.evaluate(db,report_id,t['root_task_id'])
        if not p['known']:
            t['impact_action']='review_unknown_source'; uncertain=True
        elif p['supported']:
            t['impact_action']='retain_sufficient_sources'
        elif t['state'] in ('in_progress','done') or t['protected']:
            t['impact_action']='retain_executed_review'
        elif t['state']=='pending':
            t['impact_action']='candidate_cancel_pending'  # final manual/clinical rules still decide
        else:
            t['impact_action']='retain_inactive'
    return {'tasks':sorted(tasks.values(),key=lambda t:t['task_id']),'uncertain':uncertain,'cycle':cycle}


def protection(db, record):
    r=active_report(db,record['task_id'])
    if not r: return {'blocked':'缺少有效回報識別','impact':{'tasks':[],'uncertain':True,'cycle':False}}
    label_row=db.execute('SELECT label FROM weekly_tasks WHERE task_id=?',(record['task_id'],)).fetchone()
    if not label_row: return {'blocked':'任務已不存在','impact':{'tasks':[],'uncertain':True,'cycle':False}}
    label=label_row[0]
    impact=downstream(db,r['report_id'])
    block=None
    f=fact(db,r['report_id'])
    if (f and f['status']!='verified_not_performed') or (label in PHYSICAL and not f):
        block='本回報涉及實際照護或未核對的照護事實，須由管理者另行核對；不可一般收回後重做。'
    elif impact['cycle'] or (impact['uncertain'] and r['provenance']=='verified_submission'):
        block='依賴循環或入所期間無法安全核對。'
    return {'blocked':block,'impact':impact,'requires_fact_review':bool(f and f['status']=='verified_not_performed')}


def request_correction(db, task_id, applicant_id, staff_id, mode, reason):
    r=active_report(db,task_id)
    if not r or staff_id is None or r['staff_id']!=staff_id:
        raise PermissionError('只能申請更正本人有效回報')
    if mode not in ('completion','correction') or not reason.strip():
        raise ValueError('請填寫更正原因')
    old=db.execute("SELECT * FROM weekly_correction_requests WHERE report_id=? AND status='pending'",(r['report_id'],)).fetchone()
    if old:
        if old['applicant_id']==applicant_id and old['mode']==mode and old['reason']==reason.strip(): return dict(old)
        raise ValueError('已有待審核申請，請先撤回')
    request_id=uuid4().hex
    db.execute('''INSERT INTO weekly_correction_requests(request_id,report_id,task_id,applicant_id,mode,reason,status,created_at)
        VALUES (?,?,?,?,?,?,'pending',?)''',(request_id,r['report_id'],task_id,applicant_id,mode,reason.strip(),stamp()))
    history._event(db,r['report_id'],'CORRECTION_REQUESTED',applicant_id,'employee',reason.strip(),{'request_id':request_id,'mode':mode})
    return dict(db.execute('SELECT * FROM weekly_correction_requests WHERE request_id=?',(request_id,)).fetchone())


def requests(db, uid, manager):
    # Obsolete is derived for reads; no mutation occurs during a query.
    query="""SELECT q.*,i.status AS report_status,t.label,i.animal_id FROM weekly_correction_requests q
        JOIN weekly_report_instances i ON i.report_id=q.report_id LEFT JOIN weekly_tasks t ON t.task_id=q.task_id"""
    args=() if manager else (uid,)
    result=[]
    for row in db.execute(query+('' if manager else ' WHERE q.applicant_id=?')+' ORDER BY q.created_at DESC',args):
        item=dict(row)
        if item['status']=='pending' and item['report_status']!='active': item['status']='obsolete'
        result.append(item)
    return result


def check_approval(db, request_id, task_id, mode, manager):
    if not manager: raise PermissionError('只有管理者可核准更正申請')
    q=db.execute('SELECT * FROM weekly_correction_requests WHERE request_id=?',(request_id,)).fetchone()
    r=active_report(db,task_id)
    if not q or q['status']!='pending' or q['task_id']!=task_id or q['mode']!=mode or not r or q['report_id']!=r['report_id']:
        raise ValueError('更正申請已失效或不符合目前回報')
    return q


def decide(db, request_id, uid, manager, decision, reason, approved_report_id=None):
    q=db.execute('SELECT * FROM weekly_correction_requests WHERE request_id=?',(request_id,)).fetchone()
    if not q: raise ValueError('找不到更正申請')
    if decision=='withdrawn':
        if manager or q['applicant_id']!=uid: raise PermissionError('只能撤回本人申請')
    elif decision in ('approved','rejected'):
        if not manager: raise PermissionError('只有管理者可審核')
        if not reason.strip(): raise ValueError('請填寫審核原因')
    else: raise ValueError('未知審核操作')
    if q['status']!='pending': raise ValueError('申請已處理')
    # Approval only after the real compensation succeeded in the SAME transaction.
    if decision=='approved':
        target=db.execute('SELECT status FROM weekly_report_instances WHERE report_id=?',(q['report_id'],)).fetchone()
        if approved_report_id!=q['report_id'] or not target or target[0]!='withdrawn':
            raise ValueError('核准必須與正式收回交易一致')
    else:
        r=active_report(db,q['task_id'])
        if not r or r['report_id']!=q['report_id']: raise ValueError('原回報已失效')
    db.execute('UPDATE weekly_correction_requests SET status=?,decided_at=?,decided_by=?,decision_reason=? WHERE request_id=?',
               (decision,stamp(),uid,reason,request_id))
    history._event(db,q['report_id'],{'approved':'CORRECTION_APPROVED','rejected':'CORRECTION_REJECTED','withdrawn':'CORRECTION_REQUEST_WITHDRAWN'}[decision],
                   uid,'admin' if manager else 'employee',reason,{'request_id':request_id})


def invalidate_requests(db, report_id, except_request=None):
    for q in db.execute("SELECT request_id FROM weekly_correction_requests WHERE report_id=? AND status='pending'",(report_id,)).fetchall():
        if q[0]==except_request: continue
        db.execute("UPDATE weekly_correction_requests SET status='obsolete',decided_at=? WHERE request_id=?",(stamp(),q[0]))
        history._event(db,report_id,'CORRECTION_REQUEST_OBSOLETE',None,None,None,{'request_id':q[0]})


def operation_hash(task_id, body):
    return hashlib.sha256(dump({'task_id':task_id,'body':body}).encode()).hexdigest()


def prior_operation(db, uid, key, fingerprint):
    row=db.execute('SELECT request_hash,response FROM weekly_reversal_idempotency WHERE actor_id=? AND op_key=?',(uid,key)).fetchone()
    if not row: return None
    if row[0]!=fingerprint: raise ValueError('冪等識別已用於不同操作內容')
    return json.loads(row[1])


def save_operation(db, uid, key, fingerprint, response):
    db.execute('INSERT INTO weekly_reversal_idempotency VALUES (?,?,?,?,?)',(uid,key,fingerprint,dump(response),stamp()))


def notify_cancel(db, report_id, child):
    if child['staff_id'] is None: return
    db.execute('''INSERT OR IGNORE INTO weekly_reversal_outbox(notification_id,report_id,recipient_staff_id,task_id,kind,payload,created_at)
        VALUES (?,?,?,?,'assignment_cancelled',?,?)''',(uuid4().hex,report_id,child['staff_id'],child['task_id'],
        dump({'label':child['label'],'day':child['day'],'quarters':child['quarters']}),stamp()))


def notifications(db, staff_id):
    if staff_id is None: raise PermissionError('只可查看本人通知')
    return [dict(x) for x in db.execute('SELECT * FROM weekly_reversal_outbox WHERE recipient_staff_id=? AND read_at IS NULL ORDER BY created_at DESC',(staff_id,))]


def acknowledge(db, staff_id, notification_id):
    if staff_id is None: raise PermissionError('只可確認本人通知')
    if not db.execute('UPDATE weekly_reversal_outbox SET read_at=COALESCE(read_at,?) WHERE notification_id=? AND recipient_staff_id=?',
                      (stamp(),notification_id,staff_id)).rowcount: raise PermissionError('找不到本人通知')


def check_rereport(db, task_id, intake_date, result, next_label):
    if next_label not in PHYSICAL:
        return
    previous=db.execute("""SELECT report_id,result FROM weekly_report_instances WHERE task_id=? AND intake_date=?
        AND status='withdrawn' AND report_id IN (SELECT rs.report_id FROM weekly_recovery_report_stays rs JOIN weekly_recovery_stays st ON st.stay_id=rs.stay_id WHERE st.closed_at IS NULL) ORDER BY captured_at DESC,report_id DESC""",(task_id,intake_date)).fetchall()
    for row in previous:
        if row['result']==result:
            continue
        # Retained dependencies are written by the existing compensation transaction.
        # Detect a completed/started physical task under this prior report; do not
        # let a changed answer create another medical task without review.
        if db.execute("""SELECT 1 FROM weekly_report_instance_dependencies d
            JOIN weekly_tasks t ON t.task_id=d.child_task_id
            LEFT JOIN weekly_report_instances i ON i.task_id=t.task_id AND i.status='active'
            LEFT JOIN weekly_care_facts f ON f.report_id=i.report_id
            WHERE d.report_id=? AND t.state IN ('in_progress','done') AND (f.fact_id IS NOT NULL OR t.label=?)""",
            (row['report_id'],next_label)).fetchone():
            raise ValueError('先前回報已有實際照護或進行中任務，變更結果前須核對醫療紀錄')


def fact_review_preview(db, fact_id, manager):
    """Read-only, versioned manager review. No raw clinical record is deleted."""
    if not manager: raise PermissionError('只有管理者可核對照護事實')
    f=db.execute('SELECT * FROM weekly_care_facts WHERE fact_id=?',(fact_id,)).fetchone()
    if not f: raise ValueError('找不到照護事實')
    r=db.execute('SELECT * FROM weekly_report_instances WHERE report_id=?',(f['report_id'],)).fetchone()
    scope=stay_scope.for_report(db,f['report_id'])
    current=stay_scope.current(db,f['animal_id'])
    task=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(r['task_id'],)).fetchone()
    same_stay=bool(scope and scope==current and r['status']=='active' and r['provenance']=='verified_submission' and task and task['state']=='done' and task_journal.matches_report(db,r['report_id'],r['task_id']))
    data=json.loads(f['payload'])
    # Include immutable records introduced by an approved amendment without
    # rewriting the original fact attestation.
    data={**data,'records':clinical_record_correction.origin_rows(db,f)}
    records=any(data['records'].values())
    impact=downstream(db,r['report_id'])
    replay=replay_plan(db,r['report_id'],field_snapshot(db,f['animal_id'])) if same_stay else {'changes':{},'unverified':['stay_or_report']}
    # Verify actual existence/content of known clinical rows where available,
    # and include the whole current field head + impact in the fingerprint.
    allowed=[]
    if same_stay and not db.execute('SELECT 1 FROM weekly_clinical_voids WHERE fact_id=?',(fact_id,)).fetchone():
        if f['status']!='verified_performed': allowed.append('verified_performed')
        if f['status']!='disputed': allowed.append('disputed')
        if not records and f['status']!='verified_not_performed' and not impact['uncertain'] and not impact['cycle'] and not replay['unverified'] and not any(t['state'] in ('in_progress','done') for t in impact['tasks']):
            allowed.append('verified_not_performed')
    evidence={'fact':dict(f),'report':dict(r),'task':dict(task) if task else None,'stay_id':scope,'current_stay_id':current,
              'impact':impact,'replay':replay,'allowed':allowed,
              'field_snapshot':field_snapshot(db,f['animal_id']) if same_stay else None}
    # Hash all same-stay factual/clinical state, not only the visible outcome.
    clinical={}
    for table in ('vaccination_records','deworming_events'):
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
            clinical[table]=sorted([dict(x) for x in db.execute('SELECT * FROM '+table+' WHERE animal_id=?',(f['animal_id'],))],key=dump)
    evidence['clinical']=clinical
    related_table=('vaccination_records' if '疫苗' in f['kind'] else 'deworming_events' if '驅蟲' in f['kind'] else None)
    if related_table and clinical.get(related_table) and 'verified_not_performed' in allowed:
        allowed.remove('verified_not_performed')
        records=True
    return {'fact_id':fact_id,'report_id':r['report_id'],'task_id':r['task_id'],'animal_id':f['animal_id'],
            'status':f['status'],'payload':data,'allowed':allowed,'impact':impact,'preserves_clinical_rows':True,
            'blocked_reason':('既有醫療紀錄不可由此流程判定未發生；先標記爭議並人工核對' if records else None),
            'fingerprint':hashlib.sha256(dump(evidence).encode()).hexdigest()}


def fact_reviews(db, manager):
    if not manager: raise PermissionError('只有管理者可查看照護事實核對')
    return [dict(x) for x in db.execute('''SELECT f.fact_id,f.report_id,f.animal_id,f.kind,f.status,i.task_id,f.recorded_at
        FROM weekly_care_facts f JOIN weekly_report_instances i ON i.report_id=f.report_id
        JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id JOIN weekly_recovery_stays st ON st.stay_id=rs.stay_id
        WHERE i.status='active' AND st.closed_at IS NULL ORDER BY f.recorded_at DESC''')]


def review_fact(db, fact_id, uid, manager, decision, reason, evidence_reference, fingerprint, key):
    """Manager attestation correction; a real record dispute is not record deletion.

    Must run in caller-owned write transaction. A verified non-occurrence only
    unlocks a subsequent manager-reviewed report reversal; it never reopens care
    or changes the animal projection by itself.
    """
    if not manager: raise PermissionError('只有管理者可核對照護事實')
    if not reason.strip() or not evidence_reference.strip() or not key.strip(): raise ValueError('須提供核對原因、佐證與操作識別')
    digest=operation_hash('care_fact:'+fact_id,{'decision':decision,'reason':reason,'evidence':evidence_reference,'fingerprint':fingerprint})
    prior=prior_operation(db,uid,key,digest)
    if prior is not None: return prior
    p=fact_review_preview(db,fact_id,manager)
    if p['fingerprint']!=fingerprint: raise ValueError('照護事實預覽已變動')
    if decision not in p['allowed']: raise ValueError('此照護事實不可採用指定更正方式')
    if db.execute('UPDATE weekly_care_facts SET status=? WHERE fact_id=? AND status=?',(decision,fact_id,p['status'])).rowcount!=1:
        raise ValueError('照護事實版本已變動')
    history._event(db,p['report_id'],'CARE_FACT_CORRECTED',uid,'admin',reason.strip(),
                   {'fact_id':fact_id,'before':p['status'],'after':decision,'evidence_reference':evidence_reference.strip()})
    response={'ok':True,'fact_id':fact_id,'status':decision,'report_id':p['report_id']}
    save_operation(db,uid,key,digest,response)
    return response


def build_preview(db, record, sid, today, mode, *, status, dependencies, snapshot, child_decisions, fingerprint, display_label, medical_tables):
    """Read transaction on the live connection; no database copy or mutation.

    The hypothetical state is a field dictionary. Existing manual and clinical
    dependency policy is evaluated against it by the caller's shared functions.
    """
    if mode not in ('completion','correction'): raise ValueError('請選擇收回完成回報或誤報更正')
    if db.in_transaction: raise ValueError('請使用獨立唯讀連線產生預覽')
    db.execute('BEGIN')
    try:
        r=db.execute('''SELECT r.*,t.animal_id,t.label,t.staff_id AS assigned_staff_id,t.day,a.is_active
            FROM weekly_reports r JOIN weekly_tasks t ON t.task_id=r.task_id JOIN animals a ON a.id=t.animal_id
            WHERE r.task_id=? AND t.state='done' AND (? IS NULL OR (r.staff_id=? AND t.staff_id=?))''',
            (record['task_id'],sid,sid,sid)).fetchone()
        if not r: raise ValueError('找不到可收回的本人回報')
        plan_hash=fingerprint(db,r['animal_id'],r['task_id'],sid,today,mode)
        policy=status(db,r,sid,today,mode)
        if policy.get('blocked') or (mode=='correction' and not policy['can_correct']):
            return {'plan_hash':plan_hash,'mode':mode,'policy':policy,
                'blocked':policy.get('blocked') or '缺少可信事件或入所期間已變更，請人工核對醫療資料',
                'children':[],'clinical_changes':{},'preserved':list(FIELDS)+list(medical_tables)}
        rid=active_report(db,r['task_id'])
        before=snapshot(db,r['animal_id'])
        p=withdrawal_replay(db,rid['report_id'],before,mode) if rid else {'changes':{},'unverified':['report']}
        if p['unverified']: raise ValueError('缺少可信事件鏈：'+','.join(p['unverified']))
        changes={f:{'before':before['fields'][f],'after':value} for f,value in p['changes'].items()}
        projected={**before['fields'],**p['changes']}
        children=[]
        for group,decision,reason in child_decisions(db,r,dependencies(db,r),animal_override=projected):
            for child in group['tasks']:
                remove=decision=='remove_pending' and child['state']=='pending'
                children.append({'task_id':child['task_id'],'label':display_label(child['label']),
                    'state':child['state'],'action':'remove' if remove else 'retain','reason':reason,
                    'assigned':child['staff_id'] is not None,
                    'released_quarters':child['quarters'] if remove and child['staff_id'] is not None else 0})
        impact=protection(db,r)['impact']
        impact['tasks']=[{k:v for k,v in t.items() if k!='staff_id' or sid is None or v==sid} for t in impact['tasks']]
        cross_day=r['reported_at'][:10]!=today
        return {'plan_hash':plan_hash,'mode':mode,'policy':policy,'blocked':None,'children':children,
                'original_state':'cancelled' if not r['is_active'] else 'pending',
                'retain_assignment':bool(r['assigned_staff_id'] is not None and (not cross_day or not r['is_active'])),
                'cross_day':cross_day,'animal_exited':not bool(r['is_active']),
                'clinical_changes':changes,'preserved':list(medical_tables),'dependency_impact':impact,
                'unchanged_clinical':[f for f in (*FIELDS,*medical_tables) if f not in changes]}
    finally:
        # Only the read transaction opened here is closed. No caller write is lost.
        db.rollback()


def cancel_pending_task(db,report_id,child,uid,role,reason,audit,*,preserve_row=False):
    """Shared direct/transitive compensation, inside caller's write transaction."""
    if not db.in_transaction: raise ValueError('補償操作須位於寫入交易')
    live=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(child['task_id'],)).fetchone()
    if not live or dict(live)!=dict(child) or live['state']!='pending':
        raise ValueError('衍生任務狀態已變動，須重新預覽')
    audit(db,child,uid,'withdraw_derived_task')
    notify_cancel(db,report_id,child)
    task_journal.mark_cancel(db,child,uid,role,reason,report_id)
    history._event(db,report_id,'TASK_CANCELLED',uid,role,reason,{'task':dict(child),'reason':'report_reversal'})
    for table in ('weekly_new_tasks','care_summary_cache'):
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
            db.execute('DELETE FROM '+table+' WHERE task_id=?',(child['task_id'],))
    if preserve_row:
        # Historical schemas may not have all optional scheduling columns.
        # Release every existing placement column without deleting the task.
        fields={"state":"'cancelled'","staff_id":"NULL","day":"NULL","start":"NULL",
                "locked":"0","reason":"'醫療事實核對取消'"}
        assignments=','.join(f'{name}={value}' for name,value in fields.items() if name in live.keys())
        statement="UPDATE weekly_tasks SET "+assignments+" WHERE task_id=? AND state='pending'"
    else:
        statement="DELETE FROM weekly_tasks WHERE task_id=? AND state='pending'"
    if db.execute(statement,(child['task_id'],)).rowcount!=1:
        raise ValueError('取消任務未符合預覽')
