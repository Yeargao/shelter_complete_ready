"""Report amendment request and review staging, without reopening completed tasks.

Caller owns BEGIN IMMEDIATE. No clinical, schedule or effective report writes
are performed here; a separate verified application transaction is required.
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
    return {'report_id':r['report_id'],'task_id':task_id,
            'task_instance_id':bound[0] if bound else None,'animal_id':r['animal_id'],
            'stay_id':stay_scope.for_report(db,r['report_id']),'staff_id':r['staff_id'],
            'reported_at':r['reported_at'],'original_result':r['result'],'original_note':r['note'],
            'label':task['label'],'choices':[{'code':code,'title':title} for code,title,_ in care.RULES[task['label']]]}


def submit(db, task_id, uid, staff_id, report_id, proposed_result, reason,
           proposed_note=None, proposed_date=None, evidence_reference=''):
    if staff_id is None:
        raise PermissionError('只有員工可提出本人異常申請')
    original=options(db,task_id,staff_id)
    if original['report_id'] != report_id:
        raise ValueError('原回報版本已變動')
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
         applicant_id,staff_id,created_at,status)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'pending')""",
        (request_id,report_id,task_id,original['task_instance_id'],original['animal_id'],original['stay_id'],
         original['original_result'],proposed_result,original['original_note'],proposed_note,proposed_date,
         evidence_reference,reason,uid,staff_id,recovery.stamp()))
    history._event(db,report_id,'AMENDMENT_REQUESTED',uid,'employee',reason,{'request_id':request_id,'proposed_result':proposed_result})
    return _row(db,request_id)


def list_requests(db,uid,manager):
    query="""SELECT q.*,i.reported_at,t.label,a.name AS animal_name
        FROM weekly_report_amendments q JOIN weekly_report_instances i ON i.report_id=q.report_id
        LEFT JOIN weekly_tasks t ON t.task_id=q.task_id LEFT JOIN animals a ON a.id=q.animal_id"""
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


def preview(db,request_id,uid,manager,today):
    if not manager:
        raise PermissionError('只有管理者可審核')
    q=_row(db,request_id)
    if q['status'] not in ('pending','awaiting_impact'):
        raise ValueError('申請已處理')
    original=options(db,q['task_id'],None)
    if original['report_id']!=q['report_id'] or original['task_instance_id']!=q['task_instance_id']:
        raise ValueError('原回報或任務實例已變動')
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
        if item['task_id'] in direct and old==new and item['label']==new:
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
    impact={'old_rule_target':old,'new_rule_target':new,'rule_target_unchanged':old==new,
            'downstream':downstream,'tasks':tasks,'existing_target_candidates':candidates,
            'annual_vaccine_sources':annual,'clinical_fact_review':bool(recovery.fact(db,q['report_id'])),
            'blockers':blockers,'application_available':False,
            'application_blocker':'正式更正交易尚未整合；此預覽不可用於取消或建立任務'}
    version=hashlib.sha256(recovery.dump({'request_id':request_id,'result':q['proposed_result'],
        'source':reversal.preview_fingerprint(db,q['animal_id'],q['task_id'],None,today,'amendment'),
        'impact':impact}).encode()).hexdigest()
    db.execute("""UPDATE weekly_report_amendments SET status='awaiting_impact',reviewer_id=?,
        reviewed_at=?,impact_version=?,impact_json=? WHERE request_id=?""",
        (uid,recovery.stamp(),version,recovery.dump(impact),request_id))
    if q['impact_version']!=version:
        history._event(db,q['report_id'],'AMENDMENT_IMPACT_PREVIEWED',uid,'admin',None,
                       {'request_id':request_id,'impact_version':version})
    return {'request':_row(db,request_id),'impact':impact,'impact_version':version}
