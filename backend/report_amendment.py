"""Report amendment request and review staging, without reopening completed tasks.

Caller owns BEGIN IMMEDIATE. Staging never changes care data. The verified
note-only apply preserves original report instances and all clinical/schedule data.
"""
import json
import hashlib
from uuid import uuid4
from datetime import date
import care_workflow as care
import care_recovery as recovery
import report_history as history
import report_reversal as reversal
import stay_scope
import task_journal
import task_instance_graph


def migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_amendments (
        request_id TEXT PRIMARY KEY, report_id TEXT NOT NULL,
        task_id TEXT NOT NULL, task_instance_id TEXT, animal_id INTEGER NOT NULL,
        stay_id TEXT, original_result TEXT NOT NULL, proposed_result TEXT NOT NULL,
        original_note TEXT NOT NULL, proposed_note TEXT, proposed_date TEXT,
        evidence_reference TEXT NOT NULL, reason TEXT NOT NULL,
        applicant_id INTEGER NOT NULL, staff_id INTEGER NOT NULL, created_at TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('pending','awaiting_impact','amended','rejected')),
        reviewer_id INTEGER, review_reason TEXT, reviewed_at TEXT,
        impact_version TEXT, impact_json TEXT, confirmed_plan TEXT,
        before_snapshot TEXT, after_snapshot TEXT, applied_at TEXT,
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id))""")
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS weekly_report_amendments_open
        ON weekly_report_amendments(report_id) WHERE status IN ('pending','awaiting_impact')""")
    db.execute("""CREATE INDEX IF NOT EXISTS weekly_report_amendments_applicant
        ON weekly_report_amendments(applicant_id,created_at)""")
    columns={x[1] for x in db.execute('PRAGMA table_info(weekly_report_amendments)')}
    if 'base_version_id' not in columns:
        db.execute('ALTER TABLE weekly_report_amendments ADD COLUMN base_version_id TEXT')
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_amendment_versions (
        sequence INTEGER PRIMARY KEY AUTOINCREMENT, version_id TEXT NOT NULL UNIQUE,
        request_id TEXT NOT NULL UNIQUE, report_id TEXT NOT NULL, prior_version_id TEXT,
        old_result TEXT NOT NULL, new_result TEXT NOT NULL, old_note TEXT NOT NULL, new_note TEXT NOT NULL,
        actor_id INTEGER NOT NULL, created_at TEXT NOT NULL, operation_key TEXT NOT NULL,
        operation_hash TEXT NOT NULL, FOREIGN KEY(request_id) REFERENCES weekly_report_amendments(request_id),
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id),
        UNIQUE(actor_id,operation_key))""")
    db.execute('CREATE INDEX IF NOT EXISTS weekly_amendment_versions_report ON weekly_report_amendment_versions(report_id,sequence)')
    for operation in ('UPDATE','DELETE'):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_amendment_version_no_{operation.lower()}
            BEFORE {operation} ON weekly_report_amendment_versions
            BEGIN SELECT RAISE(ABORT,'amendment versions are immutable'); END""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_amendment_write_guard (
        version_id TEXT PRIMARY KEY, task_id TEXT NOT NULL,
        FOREIGN KEY(version_id) REFERENCES weekly_report_amendment_versions(version_id))""")
    db.execute('CREATE TABLE IF NOT EXISTS weekly_report_amendment_migrations (migration TEXT PRIMARY KEY)')
    if db.execute("INSERT OR IGNORE INTO weekly_report_amendment_migrations VALUES ('controlled-note-projection-v1')").rowcount:
        # Preserve the original report-instance row. Uncontrolled legacy writes
        # retain the old invalidation behavior; only the transaction-local,
        # exact version guard permits this approved projection write.
        db.execute('DROP TRIGGER IF EXISTS weekly_report_capture_update')
        db.execute(f"""CREATE TRIGGER weekly_report_capture_update
            AFTER UPDATE OF staff_id,result,note,reported_at ON weekly_reports
            WHEN (OLD.staff_id IS NOT NEW.staff_id OR OLD.result IS NOT NEW.result
                OR OLD.note IS NOT NEW.note OR OLD.reported_at IS NOT NEW.reported_at)
            AND NOT EXISTS (
                SELECT 1 FROM weekly_report_amendment_write_guard g
                JOIN weekly_report_amendment_versions v ON v.version_id=g.version_id
                JOIN weekly_report_instances i ON i.report_id=v.report_id
                WHERE g.task_id=OLD.task_id AND i.task_id=OLD.task_id AND i.status='active'
                AND i.staff_id=OLD.staff_id AND OLD.staff_id=NEW.staff_id
                AND i.reported_at=OLD.reported_at AND OLD.reported_at=NEW.reported_at
                AND v.old_result=OLD.result AND v.new_result=NEW.result
                AND v.old_note=OLD.note AND v.new_note=NEW.note
            ) BEGIN
              INSERT INTO weekly_report_events(event_id,report_id,event_type,recorded_at,payload)
              SELECT lower(hex(randomblob(16))),report_id,'REPORT_CHANGED_UNVERIFIED',{history._CLOCK},
                json_object('staff_id',NEW.staff_id,'result',NEW.result,'note',NEW.note,'reported_at',NEW.reported_at)
              FROM weekly_report_instances WHERE task_id=OLD.task_id AND status='active';
              UPDATE weekly_report_instances SET provenance='legacy_unverified',intake_date=NULL
              WHERE task_id=OLD.task_id AND status='active';
            END""")


def _latest(db,report_id):
    return db.execute("""SELECT * FROM weekly_report_amendment_versions
        WHERE report_id=? ORDER BY sequence DESC LIMIT 1""",(report_id,)).fetchone()



def _row(db, request_id):
    row = db.execute('SELECT * FROM weekly_report_amendments WHERE request_id=?',(request_id,)).fetchone()
    if not row:
        raise ValueError('找不到異常申請')
    return dict(row)


def options(db, task_id, staff_id):
    r = recovery.active_report(db,task_id)
    task = db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(task_id,)).fetchone()
    if not r or not task or task['state'] != 'done':
        raise ValueError('找不到已完成的有效回報')
    if staff_id is not None and r['staff_id'] != staff_id:
        raise PermissionError('只能查詢本人回報')
    if task['label'] not in care.RULES:
        raise ValueError('不適用正式照護任務')
    bound = db.execute('SELECT instance_id FROM weekly_report_task_instances WHERE report_id=?',(r['report_id'],)).fetchone()
    latest=_latest(db,r['report_id'])
    # General reporting validates care.allowed(), including historical
    # compatibility codes. Do not strand reports using those codes.
    standard={code for code,_,_ in care.RULES[task['label']]}
    choices=[{'code':code,'title':care.result_title(task['label'],code),
              'compatibility_only':code not in standard}
             for code in care.allowed(task['label'])]
    return {'report_id':r['report_id'],'task_id':task_id,
            'task_instance_id':bound[0] if bound else None,'animal_id':r['animal_id'],
            'stay_id':stay_scope.for_report(db,r['report_id']),'staff_id':r['staff_id'],
            'reported_at':r['reported_at'],'original_result':latest['new_result'] if latest else r['result'],
            'original_note':latest['new_note'] if latest else r['note'],
            'submission_result':r['result'],'submission_note':r['note'],
            'base_version_id':latest['version_id'] if latest else None,
            'label':task['label'],'display_label':care.display_label(task['label']),
            'choices':choices}


def submit(db, task_id, uid, staff_id, report_id, proposed_result, reason,
           proposed_note=None, proposed_date=None, evidence_reference='', base_version_id=None):
    if staff_id is None:
        raise PermissionError('只有員工可提出本人異常申請')
    original=options(db,task_id,staff_id)
    if (original['report_id'] != report_id or
            original['base_version_id'] != base_version_id):
        raise ValueError('原回報版本已變動，請重新載入異常回報表單')
    reason=reason.strip()
    if not reason:
        raise ValueError('請填寫異常原因')
    if proposed_result not in {x['code'] for x in original['choices']}:
        raise ValueError('不合法的更正回報結果')
    if proposed_date is not None:
        try:
            if date.fromisoformat(proposed_date).isoformat()!=proposed_date:
                raise ValueError()
        except (TypeError,ValueError):
            raise ValueError('日期須為 YYYY-MM-DD') from None
    if (proposed_result==original['original_result'] and
        (proposed_note is None or proposed_note==original['original_note']) and
        proposed_date is None and not evidence_reference.strip()):
        raise ValueError('請提供實際更正內容')
    existing=db.execute("""SELECT * FROM weekly_report_amendments
        WHERE report_id=? AND status IN ('pending','awaiting_impact')""",(report_id,)).fetchone()
    if existing:
        keys=('applicant_id','proposed_result','reason','proposed_note','proposed_date','evidence_reference')
        if tuple(existing[k] for k in keys)==(uid,proposed_result,reason,proposed_note,proposed_date,evidence_reference):
            return dict(existing)
        raise ValueError('已有尚未處理的異常申請')
    if db.execute("SELECT 1 FROM weekly_correction_requests WHERE report_id=? AND status='pending'",(report_id,)).fetchone():
        raise ValueError('已有舊版更正申請，須管理者先核對')
    request_id=uuid4().hex
    db.execute("""INSERT INTO weekly_report_amendments
        (request_id,report_id,task_id,task_instance_id,animal_id,stay_id,original_result,
         proposed_result,original_note,proposed_note,proposed_date,evidence_reference,reason,
         applicant_id,staff_id,created_at,status,base_version_id)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',?)""",
        (request_id,report_id,task_id,original['task_instance_id'],original['animal_id'],original['stay_id'],
         original['original_result'],proposed_result,original['original_note'],proposed_note,proposed_date,
         evidence_reference,reason,uid,staff_id,recovery.stamp(),original['base_version_id']))
    history._event(db,report_id,'AMENDMENT_REQUESTED',uid,'employee',reason,{'request_id':request_id,'proposed_result':proposed_result})
    return _row(db,request_id)


def list_requests(db,uid,manager):
    query="""SELECT q.*,i.reported_at,t.label,a.name AS animal_name,s.name AS staff_name
        FROM weekly_report_amendments q JOIN weekly_report_instances i ON i.report_id=q.report_id
        LEFT JOIN weekly_tasks t ON t.task_id=q.task_id LEFT JOIN animals a ON a.id=q.animal_id
        LEFT JOIN staff s ON s.id=q.staff_id"""
    return [dict(row) for row in db.execute(query+('' if manager else ' WHERE q.applicant_id=?')+
                ' ORDER BY q.created_at DESC,q.request_id',() if manager else (uid,))]


def reject(db,request_id,uid,manager,reason):
    if not manager:
        raise PermissionError('只有管理者可審核')
    reason=reason.strip()
    if not reason:
        raise ValueError('請填寫拒絕原因')
    q=_row(db,request_id)
    if q['status']=='rejected' and q['reviewer_id']==uid and q['review_reason']==reason:
        return q
    if q['status'] not in ('pending','awaiting_impact'):
        raise ValueError('申請已處理')
    db.execute("""UPDATE weekly_report_amendments SET status='rejected',reviewer_id=?,
        review_reason=?,reviewed_at=? WHERE request_id=?""",(uid,reason,recovery.stamp(),request_id))
    history._event(db,q['report_id'],'AMENDMENT_REJECTED',uid,'admin',reason,{'request_id':request_id})
    return _row(db,request_id)


def _impact(db,q,today):
    original=options(db,q['task_id'],None)
    if (original['report_id']!=q['report_id'] or original['task_instance_id']!=q['task_instance_id']
            or original['base_version_id']!=q['base_version_id']
            or original['original_result']!=q['original_result'] or original['original_note']!=q['original_note']):
        raise ValueError('原回報版本或任務實例已變動')
    r=recovery.active_report(db,q['task_id'])
    scoped=bool(q['stay_id'] and q['stay_id']==stay_scope.current(db,q['animal_id'])
                and task_journal.matches_report(db,q['report_id'],q['task_id'])
                and r['provenance']=='verified_submission')
    blockers=[]
    if not scoped:
        blockers.append('入所期間或回報實例來源未核對')
    # Surgery provenance is based on the recorded incoming task incarnation,
    # never on the historical followup:/carry: naming convention.
    edges=task_instance_graph.current_edges(db,q['animal_id'],include_schedule=True) if scoped else []
    incoming=[e for e in edges if e['child_id']==q['task_id']]
    surgery=any(e['parent_label']=='絕育手術' and db.execute(
        "SELECT 1 FROM weekly_report_instances WHERE task_id=? AND status='active' AND result='done'",
        (e['parent_id'],)).fetchone() for e in incoming)
    if original['label']=='更新絕育狀態' and not incoming:
        blockers.append('絕育狀態更新的來源未核對')
    old=care.next_task(original['label'],q['original_result'],from_surgery=surgery)
    new=care.next_task(original['label'],q['proposed_result'],from_surgery=surgery)
    downstream=recovery.downstream(db,q['report_id'])
    if downstream['uncertain'] or downstream['cycle']:
        blockers.append('依賴來源不明或循環，須人工核對')
    direct={e['child_id'] for e in edges if e['parent_id']==q['task_id']}
    actual_edges={x[0] for x in db.execute('SELECT child_task_id FROM weekly_report_instance_dependencies WHERE report_id=?',(q['report_id'],))}
    if actual_edges-direct:
        blockers.append('存在未能對應至目前任務實例的依賴，須核對')
    annual=[dict(x) for x in db.execute('SELECT * FROM weekly_annual_vaccine_sources WHERE report_id=?',(q['report_id'],))]
    # Distinguish a rule-level target change from a task-level action. No
    # automatic cancellation is authorized by this preliminary evidence.
    tasks=[]
    for item in downstream['tasks']:
        t=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(item['task_id'],)).fetchone()
        action=item['impact_action']
        if q['original_result']==q['proposed_result']:
            action='retain_same_result'
        elif item['task_id'] in direct and old==new and item['label']==new:
            action='retain_common_rule'
        elif action=='candidate_cancel_pending':
            action='review_candidate_cancel'
        tasks.append({**item,'instance_id':task_journal.current(db,item['task_id']),
                      'direct':item['task_id'] in direct,'review_action':action,
                      'earliest':t['earliest'] if t else None,'due':t['due'] if t else None,
                      'day':t['day'] if t else None,'start':t['start'] if t else None})
    candidates=[]
    if new and new!=old and scoped:
        candidates=[dict(x) for x in db.execute("""SELECT t.task_id,t.label,t.state,t.staff_id,t.day,t.start,t.earliest,t.due,i.instance_id
            FROM weekly_tasks t JOIN weekly_task_instances i ON i.task_id=t.task_id AND i.ended_at IS NULL
            WHERE t.animal_id=? AND i.stay_id=? AND i.disposition='live'
                AND t.label=? AND t.state IN ('pending','in_progress') ORDER BY t.earliest,t.task_id""",
            (q['animal_id'],q['stay_id'],new))]
    projection=db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(q['task_id'],)).fetchone()
    if (not projection or projection['result']!=q['original_result'] or projection['note']!=q['original_note']
            or projection['staff_id']!=r['staff_id'] or projection['reported_at']!=r['reported_at']):
        blockers.append('正式回報投影與有效版本不一致')
    note_only=(q['original_result']==q['proposed_result'] and q['proposed_note'] is not None
               and q['proposed_note']!=q['original_note'] and q['proposed_date'] is None)
    available=bool(note_only and scoped and not blockers)
    impact={'old_rule_target':old,'new_rule_target':new,'rule_target_unchanged':old==new,
            'downstream':downstream,'tasks':tasks,'existing_target_candidates':candidates,
            'annual_vaccine_sources':annual,'clinical_fact_review':bool(recovery.fact(db,q['report_id'])),
            'blockers':blockers,'application_available':available,'note_only':note_only,
            'application_blocker':None if available else '結果與日期的正式更正交易尚未整合，或資料來源須核對'}
    version=hashlib.sha256(recovery.dump({'request_id':q['request_id'],'result':q['proposed_result'],
        'note':q['proposed_note'],'date':q['proposed_date'],'base_version_id':q['base_version_id'],
        'source':reversal.preview_fingerprint(db,q['animal_id'],q['task_id'],None,today,'amendment'),
        'impact':impact}).encode()).hexdigest()
    return impact,version


def preview(db,request_id,uid,manager,today):
    if not manager:
        raise PermissionError('只有管理者可審核')
    q=_row(db,request_id)
    if q['status'] not in ('pending','awaiting_impact'):
        raise ValueError('申請已處理')
    impact,version=_impact(db,q,today)
    db.execute("""UPDATE weekly_report_amendments SET status='awaiting_impact',reviewer_id=?,
        reviewed_at=?,impact_version=?,impact_json=? WHERE request_id=?""",
        (uid,recovery.stamp(),version,recovery.dump(impact),request_id))
    if q['impact_version']!=version:
        history._event(db,q['report_id'],'AMENDMENT_IMPACT_PREVIEWED',uid,'admin',None,
                       {'request_id':request_id,'impact_version':version})
    return {'request':_row(db,request_id),'impact':impact,'impact_version':version}


def _snapshot(db,q):
    return {'report':dict(db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(q['task_id'],)).fetchone()),
            'task':dict(db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(q['task_id'],)).fetchone()),
            'clinical':reversal.snapshot(db,q['animal_id']),
            'dependencies':[dict(x) for x in db.execute("""SELECT * FROM weekly_report_instance_dependencies
                WHERE report_id=? ORDER BY child_task_id,root_task_id""",(q['report_id'],))]}


def apply(db,request_id,uid,manager,today,impact_version,decisions,reason,idempotency_key,confirm):
    """Apply the verified note-only contract. Other corrections fail closed.

    No task, dependency or medical record is modified by this phase.
    """
    if not manager:
        raise PermissionError('只有管理者可正式更正')
    if not db.in_transaction:
        raise ValueError('正式更正必須位於寫入交易')
    if not confirm or not reason.strip() or not idempotency_key:
        raise ValueError('須明確確認、填寫審核原因及冪等識別')
    q=_row(db,request_id)
    operation_hash=hashlib.sha256(recovery.dump({'request_id':request_id,'impact_version':impact_version,
        'decisions':decisions,'reason':reason.strip(),'confirm':confirm}).encode()).hexdigest()
    prior=db.execute('SELECT * FROM weekly_report_amendment_versions WHERE actor_id=? AND operation_key=?',
                     (uid,idempotency_key)).fetchone()
    if prior:
        if prior['request_id']!=request_id or prior['operation_hash']!=operation_hash:
            raise ValueError('冪等識別已使用於其他更正內容')
        return q
    if q['status']!='awaiting_impact' or q['impact_version']!=impact_version:
        raise ValueError('申請未審核或影響分析版本已失效')
    impact,version=_impact(db,q,today)
    if version!=impact_version:
        raise ValueError('資料已變動，請重新進行影響分析')
    if not impact['application_available']:
        raise ValueError(impact['application_blocker'])
    expected={t['task_id']:'retain' for t in impact['tasks']}
    if decisions!=expected:
        raise ValueError('請逐項確認保留相關任務；備註更正不可更改任務')
    before=_snapshot(db,q)
    version_id=uuid4().hex
    now=recovery.stamp()
    db.execute("""INSERT INTO weekly_report_amendment_versions
        (version_id,request_id,report_id,prior_version_id,old_result,new_result,old_note,new_note,
         actor_id,created_at,operation_key,operation_hash) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (version_id,request_id,q['report_id'],q['base_version_id'],q['original_result'],q['proposed_result'],
         q['original_note'],q['proposed_note'],uid,now,idempotency_key,operation_hash))
    db.execute('INSERT INTO weekly_report_amendment_write_guard VALUES (?,?)',(version_id,q['task_id']))
    changed=db.execute("""UPDATE weekly_reports SET note=? WHERE task_id=? AND note=? AND result=?""",
        (q['proposed_note'],q['task_id'],q['original_note'],q['original_result'])).rowcount
    if changed!=1:
        raise ValueError('正式回報版本已變動')
    db.execute('DELETE FROM weekly_report_amendment_write_guard WHERE version_id=?',(version_id,))
    after=_snapshot(db,q)
    if any(before[k]!=after[k] for k in ('task','clinical','dependencies')):
        raise ValueError('備註更正不可修改任務、臨床資料或依賴')
    changed=db.execute("""UPDATE weekly_report_amendments SET status='amended',reviewer_id=?,
        review_reason=?,reviewed_at=?,confirmed_plan=?,before_snapshot=?,after_snapshot=?,applied_at=?
        WHERE request_id=? AND status='awaiting_impact' AND impact_version=?""",
        (uid,reason.strip(),now,recovery.dump(decisions),recovery.dump(before),recovery.dump(after),now,
         request_id,impact_version)).rowcount
    if changed!=1:
        raise ValueError('更正申請已被其他操作處理')
    history._event(db,q['report_id'],'REPORT_AMENDED',uid,'admin',reason.strip(),
        {'request_id':request_id,'version_id':version_id,'prior_version_id':q['base_version_id'],
         'before':before,'after':after,'impact_version':impact_version})
    return _row(db,request_id)
