"""Report amendment request and review staging, without reopening completed tasks.

Caller owns BEGIN IMMEDIATE. Staging never changes care data. The verified
apply preserves the original report identity and completed task.
"""
import json
import hashlib
from uuid import uuid4
from datetime import date, timedelta, datetime, timezone
import care_workflow as care
import care_recovery as recovery
import report_history as history
import report_reversal as reversal
import stay_scope
import task_journal
import task_instance_graph
from report_notes import amendment_note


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
    columns={x[1] for x in db.execute('PRAGMA table_info(weekly_report_amendment_versions)')}
    for field in ('old_date','new_date'):
        if field not in columns:
            db.execute('ALTER TABLE weekly_report_amendment_versions ADD COLUMN '+field+' TEXT')
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_amendment_field_overrides (
        report_id TEXT NOT NULL, field TEXT NOT NULL, value TEXT, version_id TEXT NOT NULL,
        PRIMARY KEY(report_id,field))""")
    db.execute('CREATE INDEX IF NOT EXISTS weekly_amendment_versions_report ON weekly_report_amendment_versions(report_id,sequence)')
    for operation in ('UPDATE','DELETE'):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_amendment_version_no_{operation.lower()}
            BEFORE {operation} ON weekly_report_amendment_versions
            BEGIN SELECT RAISE(ABORT,'amendment versions are immutable'); END""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_amendment_write_guard (
        version_id TEXT PRIMARY KEY, task_id TEXT NOT NULL,
        FOREIGN KEY(version_id) REFERENCES weekly_report_amendment_versions(version_id))""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_amendment_photos (
        photo_id TEXT PRIMARY KEY,request_id TEXT NOT NULL,storage_key TEXT NOT NULL,sha256 TEXT NOT NULL,
        position INTEGER NOT NULL,FOREIGN KEY(request_id) REFERENCES weekly_report_amendments(request_id))""")
    db.execute('CREATE INDEX IF NOT EXISTS weekly_amendment_photos_request ON weekly_amendment_photos(request_id,position)')
    db.execute('CREATE TABLE IF NOT EXISTS weekly_amendment_notice_reads (user_id INTEGER NOT NULL, notice_id TEXT NOT NULL, read_at TEXT NOT NULL, PRIMARY KEY(user_id,notice_id))')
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
    return {**dict(row),'photo_ids':_photo_ids(db,request_id)}


def _photo_ids(db,request_id):
    return [r[0] for r in db.execute('SELECT photo_id FROM weekly_amendment_photos WHERE request_id=? ORDER BY position',(request_id,))]


def photo_key(db,request_id,photo_id,uid,manager):
    q=_row(db,request_id)
    if not manager and q['applicant_id']!=uid: raise PermissionError('只能查看本人異常回報照片')
    row=db.execute('SELECT storage_key FROM weekly_amendment_photos WHERE request_id=? AND photo_id=?',(request_id,photo_id)).fetchone()
    if not row: raise ValueError('找不到異常回報照片')
    return row[0]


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
    clinical_date=None
    fact=recovery.fact(db,r['report_id'])
    if fact:
        try:
            records=recovery.clinical_record_correction.records(db,fact['fact_id'],True)
            matching=[x for x in records if x['matches'] and x['record']]
            if len(matching)==1:
                item=matching[0]
                clinical_date=item['record'][recovery.clinical_record_correction.DATE_FIELDS[item['table']]]
        except ValueError:
            pass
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
            'submission_result':r['result'],'submission_note':r['note'],'effective_date':clinical_date,
            'base_version_id':latest['version_id'] if latest else None,
            'label':task['label'],'display_label':care.display_label(task['label']),
            'choices':choices}


def submit(db, task_id, uid, staff_id, report_id, proposed_result, reason,
           proposed_note=None, proposed_date=None, evidence_reference='', base_version_id=None, photos=None, *, save_photo=None):
    if staff_id is None:
        raise PermissionError('只有員工可提出本人異常申請')
    original=options(db,task_id,staff_id)
    if (original['report_id'] != report_id or
            original['base_version_id'] != base_version_id):
        raise ValueError('原回報版本已變動，請重新載入異常回報表單')
    reason=reason.strip()
    proposed_note=amendment_note(proposed_note)
    if not reason:
        raise ValueError('請填寫異常原因')
    from care_photos import validate, save
    photos=photos or []
    if len(photos)>4: raise ValueError('最多四張照片')
    images=[validate(x) for x in photos]
    digests=[hashlib.sha256(x).hexdigest() for x in images]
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
        proposed_date is None and not evidence_reference.strip() and not images):
        raise ValueError('請提供實際更正內容')
    existing=db.execute("""SELECT * FROM weekly_report_amendments
        WHERE report_id=? AND status IN ('pending','awaiting_impact')""",(report_id,)).fetchone()
    if existing:
        keys=('applicant_id','proposed_result','reason','proposed_note','proposed_date','evidence_reference')
        if tuple(existing[k] for k in keys)==(uid,proposed_result,reason,proposed_note,proposed_date,evidence_reference):
            saved=[x[0] for x in db.execute('SELECT sha256 FROM weekly_amendment_photos WHERE request_id=? ORDER BY position',(existing['request_id'],))]
            if saved==digests: return _row(db,existing['request_id'])
        raise ValueError('已有尚未處理的異常申請')
    if db.execute("SELECT 1 FROM weekly_correction_requests WHERE report_id=? AND status='pending'",(report_id,)).fetchone():
        raise ValueError('已有舊版更正申請，須管理者先核對')
    from clip_intake import task_vectors,store_task_photo
    vectors=task_vectors(images)
    request_id=uuid4().hex
    db.execute("""INSERT INTO weekly_report_amendments
        (request_id,report_id,task_id,task_instance_id,animal_id,stay_id,original_result,
         proposed_result,original_note,proposed_note,proposed_date,evidence_reference,reason,
         applicant_id,staff_id,created_at,status,base_version_id)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',?)""",
        (request_id,report_id,task_id,original['task_instance_id'],original['animal_id'],original['stay_id'],
         original['original_result'],proposed_result,original['original_note'],proposed_note,proposed_date,
         evidence_reference,reason,uid,staff_id,recovery.stamp(),original['base_version_id']))
    for position,(image,digest,vector) in enumerate(zip(images,digests,vectors)):
        pid=uuid4().hex
        db.execute('INSERT INTO weekly_amendment_photos VALUES (?,?,?,?,?)',(pid,request_id,(save_photo or save)(image),digest,position))
        store_task_photo(db,"amendment:"+pid,original['animal_id'],image,vector)
    history._event(db,report_id,'AMENDMENT_REQUESTED',uid,'employee',reason,{'request_id':request_id,'proposed_result':proposed_result})
    return _row(db,request_id)


def list_requests(db,uid,manager):
    query="""SELECT q.*,i.reported_at,t.label,a.name AS animal_name,s.name AS staff_name
        FROM weekly_report_amendments q JOIN weekly_report_instances i ON i.report_id=q.report_id
        LEFT JOIN weekly_tasks t ON t.task_id=q.task_id LEFT JOIN animals a ON a.id=q.animal_id
        LEFT JOIN staff s ON s.id=q.staff_id"""
    return [{**dict(row),'photo_ids':_photo_ids(db,row['request_id'])} for row in db.execute(query+('' if manager else ' WHERE q.applicant_id=?')+
                ' ORDER BY q.created_at DESC,q.request_id',() if manager else (uid,))]


def reject(db,request_id,uid,manager,reason):
    if not manager:
        raise PermissionError('只有管理者可審核')
    reason=reason.strip()
    q=_row(db,request_id)
    if q['status']=='rejected' and q['reviewer_id']==uid and q['review_reason']==reason:
        return q
    if q['status'] not in ('pending','awaiting_impact'):
        raise ValueError('申請已處理')
    db.execute("""UPDATE weekly_report_amendments SET status='rejected',reviewer_id=?,
        review_reason=?,reviewed_at=? WHERE request_id=?""",(uid,reason,recovery.stamp(),request_id))
    history._event(db,q['report_id'],'AMENDMENT_REJECTED',uid,'admin',reason,{'request_id':request_id})
    return _row(db,request_id)



def _field_effect(label,result,before):
    if label in care.GROUPS['健康照護']:
        value={'recovered':'healthy','healthy':'healthy','sick':'sick','injured':'injured',
               'abnormal':'needs_review','worsening':'needs_review'}.get(result)
        if result in ('abnormal','worsening') and before in ('sick','injured','serious'):
            value=before
        return ('health_status',value)
    if label=='確認疫苗紀錄':
        return ('vaccinated','yes' if result=='yes' else None)
    if label=='疫苗施打':
        return ('vaccinated','yes' if result=='done' else None)
    if label=='基礎驅蟲':
        return ('dewormed','yes' if result=='done' else None)
    return (None,None)


def _field_plan(db,q,label):
    """Amend the effective observation at its original causal position.
    Original events remain intact. Unknown or external writes fail closed.
    """
    if q['original_result']==q['proposed_result']:
        return None
    rid,aid,scope=q['report_id'],q['animal_id'],q['stay_id']
    effects=db.execute('SELECT before_payload FROM weekly_report_effects WHERE task_id=?',(q['task_id'],)).fetchone()
    if not effects:
        raise ValueError('缺少原回報的欄位快照')
    before=json.loads(effects[0])
    field,value=_field_effect(label,q['proposed_result'],before['fields']['health_status'])
    if not field:
        return None
    snap=recovery.field_snapshot(db,aid)
    h=db.execute('SELECT * FROM weekly_recovery_field_heads WHERE animal_id=? AND stay_id=? AND field=?',(aid,scope,field)).fetchone()
    own=db.execute('SELECT * FROM weekly_recovery_field_events WHERE report_id=? AND field=?',(rid,field)).fetchone()
    if h and (not h['trusted'] or h['expected']!=recovery.dump(snap['fields'][field]) or h['expected_version']!=snap['versions'][field]):
        raise ValueError('欄位有未核對的後續寫入：'+field)
    if db.execute("""SELECT 1 FROM weekly_report_instances i WHERE i.animal_id=? AND i.status='active'
        AND (i.provenance!='verified_submission' OR NOT EXISTS
            (SELECT 1 FROM weekly_recovery_report_stays s WHERE s.report_id=i.report_id))""",(aid,)).fetchone():
        raise ValueError('存在未核對的歷史回報')
    if not own and value is None:
        return None
    if own and not h:
        raise ValueError('缺少可信欄位來源')
    if not own:
        # There is no original field event. Only append when no later field
        # observation exists; otherwise chronological insertion needs review.
        if db.execute("""SELECT 1 FROM weekly_recovery_field_events e
            JOIN weekly_report_instances i ON i.report_id=e.report_id
            WHERE e.animal_id=? AND e.stay_id=? AND e.field=? AND i.reported_at>=
            (SELECT reported_at FROM weekly_report_instances WHERE report_id=?)""",(aid,scope,field,rid)).fetchone():
            raise ValueError('原回報未寫入此欄位且已有後續觀察，須人工核對')
        if not h and (before['versions'][field]!=snap['versions'][field] or before['fields'][field]!=snap['fields'][field]):
            raise ValueError('缺少可信欄位基準')
    rows=db.execute("""SELECT e.report_id,e.value,o.report_id AS overridden,o.value AS effective
        FROM weekly_recovery_field_events e JOIN weekly_report_instances i ON i.report_id=e.report_id
        LEFT JOIN weekly_amendment_field_overrides o ON o.report_id=e.report_id AND o.field=e.field
        LEFT JOIN weekly_care_facts f ON f.report_id=e.report_id
        WHERE e.animal_id=? AND e.stay_id=? AND e.field=? AND
        ((i.status='active' AND (f.fact_id IS NULL OR f.status!='verified_not_performed'))
         OR (i.status='withdrawn' AND i.provenance='verified_submission' AND f.fact_id IS NULL
             AND EXISTS(SELECT 1 FROM weekly_report_events w WHERE w.report_id=i.report_id AND w.event_type='COMPLETION_OBSERVATION_RETAINED'))
         OR (f.fact_id IS NOT NULL AND f.status!='verified_not_performed'))
        ORDER BY e.sequence""",(aid,scope,field)).fetchall()
    baseline=json.loads(h['baseline']) if h else snap['fields'][field]
    projected=baseline
    for row in rows:
        raw=(recovery.dump(value) if value is not None else None) if row['report_id']==rid else (row['effective'] if row['overridden'] else row['value'])
        if raw is not None: projected=json.loads(raw)
    if not own and value is not None: projected=value
    return {'field':field,'value':value,'projected':projected,'baseline':baseline,'insert_event':not bool(own),'old_projection':snap['fields'][field]}


def _apply_field(db,q,plan,version_id,uid,reason):
    if not plan: return
    aid,scope,rid=q['animal_id'],q['stay_id'],q['report_id']
    field=plan['field']
    if field not in recovery.FIELDS: raise ValueError('非法欄位')
    r=recovery.active_report(db,q['task_id'])
    if plan['insert_event']:
        db.execute("""INSERT INTO weekly_recovery_field_events(report_id,animal_id,intake_date,stay_id,field,value)
            VALUES (?,?,?,?,?,?)""",(rid,aid,r['intake_date'],scope,field,recovery.dump(plan['value'])))
    db.execute("""INSERT INTO weekly_amendment_field_overrides VALUES (?,?,?,?)
        ON CONFLICT(report_id,field) DO UPDATE SET value=excluded.value,version_id=excluded.version_id""",
        (rid,field,recovery.dump(plan['value']) if plan['value'] is not None else None,version_id))
    if recovery.field_snapshot(db,aid)['fields'][field]!=plan['projected']:
        db.execute('UPDATE animals SET '+field+'=? WHERE id=?',(plan['projected'],aid))
    snap=recovery.field_snapshot(db,aid)
    db.execute("""INSERT INTO weekly_recovery_field_heads VALUES (?,?,?,?,?,?,?,1)
        ON CONFLICT(animal_id,stay_id,field) DO UPDATE SET expected=excluded.expected,expected_version=excluded.expected_version""",
        (aid,r['intake_date'],scope,field,recovery.dump(plan['baseline']),recovery.dump(plan['projected']),snap['versions'][field]))
    history._event(db,rid,'AMENDMENT_FIELD_PROJECTED',uid,'admin',reason,plan)


def _date_plan(db,q):
    if q['proposed_date'] is None: return None
    fact=recovery.fact(db,q['report_id'])
    if not fact: raise ValueError('缺少可核對的實際醫療紀錄')
    if not q['evidence_reference'].strip() and not q['photo_ids']: raise ValueError('醫療日期更正須提供佐證')
    clinical=recovery.clinical_record_correction
    all_records=clinical.records(db,fact['fact_id'],True)
    records=[x for x in all_records if x['matches'] and x['record']]
    if not all_records and q['original_result']=='failed' and q['proposed_result']=='done':
        return clinical.verified_insert_preview(db,fact['fact_id'],True,q['proposed_date'])
    if len(records)!=1: raise ValueError('醫療紀錄來源不唯一，須先核對')
    item=records[0]
    plan=recovery.clinical_record_correction.preview(db,fact['fact_id'],True,item['table'],item['key'],q['proposed_date'])
    if plan['blockers']: raise ValueError('醫療日期相依資料尚須核對：'+','.join(plan['blockers']))
    return plan


def _retry_target(label,result,target):
    return target==label and result in ('failed','defer','improving','not_recovered')


def _target_spec(label,result,target,today):
    earliest=today
    if _retry_target(label,result,target):
        earliest=(date.fromisoformat(today)+timedelta(days=1)).isoformat()
    return earliest


def _cancel(db,q,tid,uid,reason):
    child=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()
    if not child or child['state']!='pending' or child['animal_id']!=q['animal_id']:
        raise ValueError('待取消任務已變動')
    if any(db.execute('SELECT 1 FROM '+table+' WHERE task_id=?',(tid,)).fetchone() for table in ('weekly_reports','task_photos','weekly_issues')):
        raise ValueError('已存在實際回報、照片或問題，不可取消')
    recovery.notify_cancel(db,q['report_id'],child)
    task_journal.mark_cancel(db,child,uid,'admin',reason,q['report_id'])
    db.execute("""INSERT INTO weekly_task_operation_history(task_id,user_id,operation,occurred_at,before_payload)
        VALUES (?,?, 'amendment_cancel',?,?)""",(tid,uid,recovery.stamp(),recovery.dump(dict(child))))
    if db.execute("""UPDATE weekly_tasks SET state='cancelled',staff_id=NULL,day=NULL,start=NULL,locked=0,
        reason='異常回報批准取消' WHERE task_id=? AND state='pending'""",(tid,)).rowcount!=1:
        raise ValueError('任務取消版本衝突')
    history._event(db,q['report_id'],'AMENDMENT_TASK_CANCELLED',uid,'admin',reason,{'task':dict(child)})
    db.execute('DELETE FROM care_summary_cache WHERE task_id=?',(tid,))


def _unlink(db,q,tid,uid,reason):
    edges=[dict(x) for x in db.execute("""SELECT * FROM weekly_report_instance_dependencies
        WHERE report_id=? AND child_task_id=?""",(q['report_id'],tid))]
    for edge in edges:
        bound=db.execute("""SELECT * FROM weekly_report_dependency_instances
            WHERE report_id=? AND child_task_id=? AND root_task_id=?""",(q['report_id'],tid,edge['root_task_id'])).fetchone()
        history._event(db,q['report_id'],'AMENDMENT_DEPENDENCY_RETIRED',uid,'admin',reason,
                       {'edge':edge,'instances':dict(bound) if bound else None})
        db.execute('DELETE FROM weekly_report_dependency_instances WHERE report_id=? AND child_task_id=? AND root_task_id=?',(q['report_id'],tid,edge['root_task_id']))
        db.execute('DELETE FROM weekly_report_instance_dependencies WHERE report_id=? AND child_task_id=? AND root_task_id=?',(q['report_id'],tid,edge['root_task_id']))
        if not db.execute('SELECT 1 FROM weekly_report_instance_dependencies WHERE report_id=? AND root_task_id=?',(q['report_id'],edge['root_task_id'])).fetchone():
            db.execute('DELETE FROM weekly_report_dependencies WHERE parent_id=? AND child_id=?',(q['task_id'],edge['root_task_id']))


def _satisfied_target(db,q,label,field_plan):
    """Only an exact, later, verified completed health task can replace new work.
    A healthy flag alone, an unrelated visit, or a cancelled task is not proof.
    Physical care and future scheduled observations cannot be waived here.
    """
    if label not in ('優先確認健康狀況','健康問題追蹤','術後健康追蹤'):
        return None
    projected=field_plan['projected'] if field_plan and field_plan['field']=='health_status' else recovery.field_snapshot(db,q['animal_id'])['fields']['health_status']
    if projected!='healthy': return None
    row=db.execute("""SELECT i.report_id,i.task_id,i.reported_at,ti.instance_id,w.result
        FROM weekly_report_instances i JOIN weekly_reports w ON w.task_id=i.task_id
        JOIN weekly_tasks t ON t.task_id=i.task_id
        JOIN weekly_recovery_report_stays rs ON rs.report_id=i.report_id
        JOIN weekly_report_task_instances ri ON ri.report_id=i.report_id
        JOIN weekly_task_instances ti ON ti.instance_id=ri.instance_id AND ti.ended_at IS NULL AND ti.disposition='live'
        WHERE i.animal_id=? AND rs.stay_id=? AND t.label=? AND t.state='done'
          AND i.status='active' AND i.provenance='verified_submission' AND w.result='recovered'
          AND julianday(i.reported_at)>(SELECT julianday(reported_at) FROM weekly_report_instances WHERE report_id=?)
        ORDER BY julianday(i.reported_at) DESC,i.report_id LIMIT 1""",
        (q['animal_id'],q['stay_id'],label,q['report_id'])).fetchone()
    return dict(row) if row else None


def _apply_tasks(db,q,impact,decisions,today,uid,reason,catalog):
    direct=[t for t in impact['tasks'] if t['direct'] and t.get('retire_source')]
    cancelled=[dict(db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(t['task_id'],)).fetchone())
               for t in direct if decisions[t['task_id']]=='cancel']
    override={impact['field_plan']['field']:impact['field_plan']['projected']} if impact['field_plan'] else {}
    retained={t['task_id'] for t in impact['tasks'] if t.get('cascade') and decisions[t['task_id']]=='retain'}
    cascade=recovery.cascade_compensation.expand(db,q['animal_id'],cancelled,
        lambda task: task['task_id'] in retained or reversal.independent_clinical_source(db,{'tasks':[task]},q,override))
    valid_cascade={t['task_id'] for g,d,_ in cascade if d=='remove_pending' for t in g['tasks']}
    for t in impact['tasks']:
        if t.get('cascade') and decisions[t['task_id']]=='cancel' and t['task_id'] not in valid_cascade:
            raise ValueError('多層取消須符合已選擇的上游取消')
    for t in direct:
        tid=t['task_id']
        _unlink(db,q,tid,uid,reason)
        if decisions[tid]=='cancel': _cancel(db,q,tid,uid,reason)
        else:
            history._event(db,q['report_id'],'AMENDMENT_TASK_RETAINED',uid,'admin',reason,{'task_id':tid,'instance_id':t['instance_id']})
            # Explicit manager retention is an independent manual origin for
            # later review; the retired report edge must not count as support.
            if t['state']=='pending' and 'cancel' in t['allowed_decisions']:
                db.execute('INSERT OR IGNORE INTO weekly_new_tasks VALUES (?)',(tid,))
    for t in impact['tasks']:
        if t.get('cascade') and decisions[t['task_id']]=='cancel': _cancel(db,q,t['task_id'],uid,reason)
    for group,decision,why in cascade:
        for child in group['tasks']:
            if child['task_id'] in retained and child['state']=='pending':
                db.execute('INSERT OR IGNORE INTO weekly_new_tasks VALUES (?)',(child['task_id'],))
                history._event(db,q['report_id'],'AMENDMENT_TASK_RETAINED',uid,'admin',reason,{'task_id':child['task_id'],'basis':why})
    target=impact.get('target_plan')
    if target:
        choice=decisions['new_target']
        if choice=='add':
            if not catalog or target['label'] not in catalog: raise ValueError('缺少正式任務規格')
            _,skill,hours,urgent=catalog[target['label']]
            import math
            tid=reversal.child_id(db,q['task_id'])
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,note)
                VALUES (?,?,?,?,?,?,?,?,?)""",(tid,q['animal_id'],target['label'],skill,0 if urgent else 3,math.ceil(hours*4),target['earliest'],target['earliest'],q['original_note'] if q['proposed_note'] is None else q['proposed_note']))
            reversal.link(db,q['task_id'],tid,created=True)
            history._event(db,q['report_id'],'AMENDMENT_TASK_ADDED',uid,'admin',reason,{'task_id':tid,'label':target['label']})
        elif choice=='no_add':
            proof=target.get('satisfied_by')
            if not proof: raise ValueError('必要照護尚未完成，不可略過新增')
            history._event(db,q['report_id'],'AMENDMENT_TARGET_ALREADY_SATISFIED',uid,'admin',reason,proof)
        elif choice.startswith('reuse:'):
            tid=choice[6:]
            reversal.link(db,q['task_id'],tid)
            history._event(db,q['report_id'],'AMENDMENT_TASK_REUSED',uid,'admin',reason,{'task_id':tid})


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
        "SELECT 1 FROM weekly_report_instances i JOIN weekly_reports w ON w.task_id=i.task_id WHERE i.task_id=? AND i.status='active' AND w.result='done'",
        (e['parent_id'],)).fetchone() for e in incoming)
    if original['label']=='更新絕育狀態' and not incoming and q['original_result']!=q['proposed_result']:
        blockers.append('絕育狀態更新的來源未核對')
    old=care.next_task(original['label'],q['original_result'],from_surgery=surgery)
    new=care.next_task(original['label'],q['proposed_result'],from_surgery=surgery)
    timing_changed=old==new and bool(new) and _retry_target(original['label'],q['original_result'],old)!=_retry_target(original['label'],q['proposed_result'],new)
    target_changed=old!=new or timing_changed
    downstream=recovery.downstream(db,q['report_id'])
    if downstream['uncertain'] or downstream['cycle']:
        blockers.append('依賴來源不明或循環，須人工核對')
    direct={e['child_id'] for e in edges if e['parent_id']==q['task_id']}
    actual_edges={x[0] for x in db.execute('SELECT child_task_id FROM weekly_report_instance_dependencies WHERE report_id=?',(q['report_id'],))}
    archived_cancelled={x[0] for x in db.execute('SELECT task_id FROM weekly_clinical_void_cancelled_tasks WHERE report_id=?',(q['report_id'],))}
    if actual_edges-direct-archived_cancelled:
        blockers.append('存在未能對應至目前任務實例的依賴，須核對')
    annual=[dict(x) for x in db.execute('SELECT * FROM weekly_annual_vaccine_sources WHERE report_id=?',(q['report_id'],))]
    # Derive allowed decisions from actual scoped sources, not task labels alone.
    field_plan=None; clinical_plan=None; void_plan=None
    changed_result=q['original_result']!=q['proposed_result']
    if scoped:
        try: field_plan=_field_plan(db,q,original['label'])
        except ValueError as exc: blockers.append(str(exc))
        try: clinical_plan=_date_plan(db,q)
        except ValueError as exc: blockers.append(str(exc))
    fact=recovery.fact(db,q['report_id'])
    if (scoped and changed_result and fact and fact['status']=='disputed'
            and ((original['label'] in ('疫苗施打','基礎驅蟲') and q['proposed_result']=='failed')
                 or (original['label']=='確認疫苗紀錄' and q['proposed_result']=='no'))):
        if q['proposed_date'] is not None:
            blockers.append('作廢未施作紀錄不可同時要求施作日期更正')
        elif not q['evidence_reference'].strip() and not q['photo_ids']:
            blockers.append('醫療事實作廢須提供未施作佐證')
        else:
            try:
                candidate=recovery.clinical_void.preview(db,fact['fact_id'],True,recovery)
                if candidate['blockers']:blockers.append('醫療事實作廢尚須核對：'+','.join(candidate['blockers']))
                else:void_plan=candidate
            except ValueError as exc: blockers.append(str(exc))
    if changed_result and original['label'] in ('疫苗施打','基礎驅蟲','絕育手術'):
        # Explicit non-occurrence / occurrence review is independent of a
        # report version. Never infer administration from a changed dropdown.
        desired='verified_performed' if q['proposed_result']=='done' else 'verified_not_performed'
        if not fact or (fact['status']!=desired and not (desired=='verified_not_performed' and void_plan)):
            blockers.append('實際照護結果須先以獨立醫療事實核對；不可藉更正創造或抹除醫療事實')
        elif original['label']!='絕育手術' and desired=='verified_performed':
            try:
                records=recovery.clinical_record_correction.records(db,fact['fact_id'],True)
                if not (clinical_plan and clinical_plan.get('kind')=='verified_insert') and (not records or not all(x['matches'] and x['record'] and x['verified'] for x in records)):
                    blockers.append('成功施打或驅蟲缺少本回報的可信醫療紀錄；不可自行產生醫療事實')
            except ValueError as exc: blockers.append(str(exc))
        elif desired=='verified_not_performed' and not void_plan:
            records=recovery.clinical_record_correction.origin_rows(db,fact)
            archived=db.execute('SELECT COUNT(*) FROM weekly_clinical_voids WHERE fact_id=?',(fact['fact_id'],)).fetchone()[0]
            if archived!=sum(len(v) for v in records.values()):
                blockers.append('誤報所產生的醫療紀錄須先完成獨立作廢核對')
    if changed_result and fact and original['label']=='確認疫苗紀錄':
        if q['proposed_result']!='no' or (fact['status']!='verified_not_performed' and not void_plan):
            blockers.append('此回報具有實際醫療紀錄，須先核對該醫療事實')
    override={field_plan['field']:field_plan['projected']} if field_plan else {}
    groups={g['root']:g for g in reversal.dependencies(db,q)} if scoped else {}
    tasks=[]
    seeds=[]
    for item in downstream['tasks']:
        t=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(item['task_id'],)).fetchone()
        action=item['impact_action']
        if q['original_result']==q['proposed_result']:
            action='retain_same_result'
        elif item['task_id'] in direct and not target_changed and item['label']==new:
            action='retain_common_rule'
        elif action=='candidate_cancel_pending':
            action='review_candidate_cancel'
        retire=bool(changed_result and target_changed and item['task_id'] in direct and item['label']==old)
        group=groups.get(item['root_task_id'])
        can_cancel=bool(retire and action=='review_candidate_cancel' and group and group['exclusive'] and not group['started']
                        and len(group['tasks'])==1 and t and t['state']=='pending'
                        and not reversal.independent_clinical_source(db,group,q,override)
                        and not any(db.execute('SELECT 1 FROM '+table+' WHERE task_id=?',(item['task_id'],)).fetchone()
                                    for table in ('weekly_reports','task_photos','weekly_issues')))
        if can_cancel: seeds.append(dict(t))
        tasks.append({**item,'instance_id':task_journal.current(db,item['task_id']),
                      'retire_source':retire,'allowed_decisions':['retain','cancel'] if can_cancel else ['retain'],
                      'direct':item['task_id'] in direct,'review_action':action,
                      'earliest':t['earliest'] if t else None,'due':t['due'] if t else None,
                      'day':t['day'] if t else None,'start':t['start'] if t else None})
    if seeds:
        try:
            for group,decision,why in recovery.cascade_compensation.expand(db,q['animal_id'],seeds,
                    lambda task:reversal.independent_clinical_source(db,{'tasks':[task]},q,override)):
                for t in group['tasks']:
                    if any(x['task_id']==t['task_id'] for x in tasks): continue
                    tasks.append({'task_id':t['task_id'],'label':t['label'],'state':t['state'],'instance_id':task_journal.current(db,t['task_id']),
                                  'direct':False,'cascade':True,'review_action':why,
                                  'allowed_decisions':['retain','cancel'] if decision=='remove_pending' else ['retain']})
        except ValueError as exc: blockers.append(str(exc))
    if void_plan:
        allowed={t['task_id']:t for t in tasks if t.get('retire_source') and 'cancel' in t['allowed_decisions']}
        if any(x['task']['task_id'] not in allowed or x['instance_id']!=allowed[x['task']['task_id']]['instance_id'] for x in void_plan['cancellations']):
            blockers.append('醫療作廢與異常回報的衍生任務審核不一致')
    candidates=[]
    target_plan=None
    if new and target_changed and scoped:
        candidates=[dict(x) for x in db.execute("""SELECT t.task_id,t.label,t.state,t.staff_id,t.day,t.start,t.earliest,t.due,i.instance_id
            FROM weekly_tasks t JOIN weekly_task_instances i ON i.task_id=t.task_id AND i.ended_at IS NULL
            WHERE t.animal_id=? AND i.stay_id=? AND i.disposition='live'
                AND t.label=? AND t.state IN ('pending','in_progress') ORDER BY t.earliest,t.task_id""",
            (q['animal_id'],q['stay_id'],new))]
        earliest=_target_spec(original['label'],q['proposed_result'],new,today)
        # Never reuse an unrelated annual vaccine, cancelled incarnation, or
        # candidate whose descendants would introduce a cycle.
        candidates=[c for c in candidates if c['earliest']<=earliest and (not c['due'] or c['due']<=earliest)
                    and not db.execute('SELECT 1 FROM weekly_recovery_support_rules WHERE root_instance_id=?',(c['instance_id'],)).fetchone()
                    and not db.execute('SELECT 1 FROM weekly_annual_vaccine_sources WHERE instance_id=?',(c['instance_id'],)).fetchone()
                    and not any(t['task_id']==c['task_id'] and t['retire_source'] for t in tasks)
                    and not any(e['child_id']==q['task_id'] for e in task_instance_graph.reachable(db,{'animal_id':q['animal_id'],'task_id':c['task_id']})[1])]
        retry=_retry_target(original['label'],q['proposed_result'],new)
        if retry:
            candidates=[c for c in candidates if c['earliest']==earliest and (not c['day'] or c['day']>=earliest)]
        proof=None if retry else _satisfied_target(db,q,new,field_plan)
        choices=['reuse:'+c['task_id'] for c in candidates] or ['add']
        if proof: choices.append('no_add')
        target_plan={'label':new,'earliest':earliest,'allowed_decisions':choices,'satisfied_by':proof}
    projection=db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(q['task_id'],)).fetchone()
    if (not projection or projection['result']!=q['original_result'] or projection['note']!=q['original_note']
            or projection['staff_id']!=r['staff_id'] or projection['reported_at']!=r['reported_at']):
        blockers.append('正式回報投影與有效版本不一致')
    note_only=(q['original_result']==q['proposed_result'] and q['proposed_note'] is not None
               and q['proposed_note']!=q['original_note'] and q['proposed_date'] is None)
    available=bool(scoped and not blockers and (note_only or changed_result or clinical_plan or q['photo_ids'] or q['evidence_reference'].strip()))
    impact={'old_rule_target':old,'new_rule_target':new,'rule_target_unchanged':not target_changed,'rule_timing_changed':timing_changed,
            'downstream':downstream,'tasks':tasks,'existing_target_candidates':candidates,
            'annual_vaccine_sources':annual,'clinical_fact_review':bool(recovery.fact(db,q['report_id'])),
            'blockers':blockers,'application_available':available,'note_only':note_only,
            'field_plan':field_plan,'clinical_plan':clinical_plan,'clinical_void_plan':void_plan,'target_plan':target_plan,
            'application_blocker':None if available else '資料來源或實際醫療事實須核對，或沒有可套用的更正內容'}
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


def apply(db,request_id,uid,manager,today,impact_version,decisions,reason,idempotency_key,confirm,catalog=None):
    """Rollback every business write even if a service caller catches an error."""
    if not db.in_transaction: raise ValueError('正式更正必須位於寫入交易')
    db.execute('SAVEPOINT report_amendment_apply')
    try:
        result=_apply(db,request_id,uid,manager,today,impact_version,decisions,reason,idempotency_key,confirm,catalog)
    except BaseException:
        db.execute('ROLLBACK TO report_amendment_apply'); db.execute('RELEASE report_amendment_apply'); raise
    db.execute('RELEASE report_amendment_apply')
    return result


def _apply(db,request_id,uid,manager,today,impact_version,decisions,reason,idempotency_key,confirm,catalog=None):
    """Apply a version-bound plan atomically; never reopen the source task."""
    if not manager:
        raise PermissionError('只有管理者可正式更正')
    if not db.in_transaction:
        raise ValueError('正式更正必須位於寫入交易')
    if not confirm or not idempotency_key:
        raise ValueError('須明確確認及提供冪等識別')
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
    reviewed=datetime.fromisoformat(q['reviewed_at']) if q['reviewed_at'] else None
    if reviewed is None or datetime.now(timezone.utc)-reviewed>timedelta(minutes=15):
        raise ValueError('影響分析已逾時，請重新預覽')
    impact,version=_impact(db,q,today)
    if version!=impact_version:
        raise ValueError('資料已變動，請重新進行影響分析')
    if not impact['application_available']:
        raise ValueError(impact['application_blocker'])
    expected={t['task_id']:t['allowed_decisions'] for t in impact['tasks']}
    if impact['target_plan']: expected['new_target']=impact['target_plan']['allowed_decisions']
    if set(decisions)!=set(expected) or any(decisions[k] not in allowed for k,allowed in expected.items()):
        raise ValueError('請逐項確認合法的衍生任務處理方式')
    before=_snapshot(db,q)
    effective_note=q['original_note'] if q['proposed_note'] is None else q['proposed_note']
    version_id=uuid4().hex
    # Optional manager remarks are distinct from the mandatory clinical reason.
    # Approval explicitly adopts the applicant's recorded reason when no extra
    # remark is supplied; preserve its provenance, never fabricate an observation.
    clinical_reason=reason.strip()
    if (impact['clinical_void_plan'] or impact['clinical_plan']) and not clinical_reason:
        applicant_reason=q['reason'].strip()
        if not applicant_reason:raise ValueError('缺少原申請的更正原因')
        clinical_reason='依申請原因核准：'+applicant_reason
    if impact['clinical_void_plan']:
        vp=impact['clinical_void_plan']
        def reconcile(cancellations):
            if cancellations!=vp['cancellations']:raise ValueError('醫療作廢的任務預覽已失效')
            _apply_tasks(db,q,impact,decisions,today,uid,reason,catalog)
        recovery.clinical_void.apply(db,vp['fact_id'],True,uid,clinical_reason,
            q['evidence_reference'] or '異常申請照片:'+','.join(q['photo_ids']),vp['fingerprint'],
            'report-amendment-void:'+idempotency_key,recovery,amendment_reconciler=reconcile)
    if impact['clinical_plan']:
        cp=impact['clinical_plan']
        evidence=q['evidence_reference'] or '異常申請照片:'+','.join(q['photo_ids'])
        if cp.get('kind')=='verified_insert':
            recovery.clinical_record_correction.verified_insert(db,cp,uid,clinical_reason,evidence,version_id,recovery)
        else:
            recovery.clinical_record_correction.amend(db,cp['fact_id'],True,uid,cp['table'],cp['key'],cp['new_date'],
                clinical_reason,evidence,cp['fingerprint'],'report-amendment:'+idempotency_key,recovery)
    now=recovery.stamp()
    db.execute("""INSERT INTO weekly_report_amendment_versions
        (version_id,request_id,report_id,prior_version_id,old_result,new_result,old_note,new_note,
         actor_id,created_at,operation_key,operation_hash,old_date,new_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (version_id,request_id,q['report_id'],q['base_version_id'],q['original_result'],q['proposed_result'],
         q['original_note'],effective_note,uid,now,idempotency_key,operation_hash,
         impact['clinical_plan']['before'][recovery.clinical_record_correction.DATE_FIELDS[impact['clinical_plan']['table']]] if impact['clinical_plan'] and impact['clinical_plan']['before'] is not None else None,q['proposed_date']))
    db.execute('INSERT INTO weekly_report_amendment_write_guard VALUES (?,?)',(version_id,q['task_id']))
    changed=db.execute("""UPDATE weekly_reports SET result=?,note=? WHERE task_id=? AND note=? AND result=?""",
        (q['proposed_result'],effective_note,q['task_id'],q['original_note'],q['original_result'])).rowcount
    if changed!=1:
        raise ValueError('正式回報版本已變動')
    db.execute('DELETE FROM weekly_report_amendment_write_guard WHERE version_id=?',(version_id,))
    _apply_field(db,q,impact['field_plan'],version_id,uid,reason)
    if not impact['clinical_void_plan']:_apply_tasks(db,q,impact,decisions,today,uid,reason,catalog)
    if q['original_result']!=q['proposed_result']:
        # Preserve historical issue rows and their resolution; a new issue is
        # recorded only when none exists. Review is not a medical resolution.
        if q['proposed_result'] in care.ISSUE_RESULTS:
            db.execute('INSERT OR IGNORE INTO weekly_issues(task_id,animal_id,note) VALUES (?,?,?)',(q['task_id'],q['animal_id'],effective_note))
        elif q['original_result'] in care.ISSUE_RESULTS:
            db.execute('UPDATE weekly_issues SET resolved_at=COALESCE(resolved_at,?) WHERE task_id=?',(now,q['task_id']))
        db.execute("INSERT INTO weekly_events(animal_id,event) VALUES (?,'report_amended')",(q['animal_id'],))
    db.execute('DELETE FROM care_summary_cache WHERE task_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?)',(q['animal_id'],))
    after=_snapshot(db,q)
    if before['task']!=after['task']: raise ValueError('正式更正不可重開原任務')
    if impact['note_only'] and any(before[k]!=after[k] for k in ('clinical','dependencies')):
        raise ValueError('備註更正不可修改臨床資料或依賴')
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

# Derived station notices: committed requests are the only event source.
NORMAL_REMINDER=timedelta(hours=24)
URGENT_REMINDER=timedelta(minutes=30)
URGENT_OUTCOMES=frozenset(('sick','injured','worsening','abnormal','not_recovered'))
def urgent_amendment(row):
    return (row.get('label') in ('優先確認健康狀況','健康問題追蹤','術後健康追蹤')
            or row['original_result'] in URGENT_OUTCOMES or row['proposed_result'] in URGENT_OUTCOMES)
def amendment_notices(db,uid,manager,now=None):
    now=now or datetime.now(timezone.utc)
    read={r['notice_id']:r['read_at'] for r in db.execute(
        'SELECT notice_id,read_at FROM weekly_amendment_notice_reads WHERE user_id=?',(uid,))}
    notices=[]
    def add(row,kind,at,message):
        nid=row['request_id']+':'+kind
        notices.append({'notice_id':nid,'request_id':row['request_id'],'kind':kind,
            'created_at':at,'read_at':read.get(nid),'urgent':urgent_amendment(row),
            'status':row['status'],'label':row.get('label'),'animal_name':row.get('animal_name'),
            'message':message})
    for row in list_requests(db,uid,manager):
        if manager:
            add(row,'submitted',row['created_at'],'新異常回報：'+row['reason'])
            created=datetime.fromisoformat(row['created_at'])
            limit=URGENT_REMINDER if urgent_amendment(row) else NORMAL_REMINDER
            pending=row['status'] in ('pending','awaiting_impact')
            end=now if pending else datetime.fromisoformat(row['reviewed_at']) if row['reviewed_at'] else created
            if end-created>=limit:
                add(row,'overdue',(created+limit).isoformat(),
                    '緊急異常回報已超過 30 分鐘' if urgent_amendment(row) else '異常回報已超過 24 小時')
        elif row['status'] in ('amended','rejected'):
            if row['status']=='amended':
                plan=json.loads(row['confirmed_plan'] or '{}')
                msg='已批准；更正結果：'+care.result_title(row.get('label') or '',row['proposed_result'])
                msg+='；新增 '+str(sum(v=='add' for v in plan.values()))+'、取消 '+str(sum(v=='cancel' for v in plan.values()))+'、保留 '+str(sum(v=='retain' for v in plan.values()))+'、沿用 '+str(sum(isinstance(v,str) and v.startswith('reuse:') for v in plan.values()))
            else:
                msg='未通過；原回報維持有效'
            if row['review_reason']:msg+='；審核說明：'+row['review_reason']
            add(row,'decision',row['reviewed_at'] or row['created_at'],msg)
    return sorted(notices,key=lambda n:(n['created_at'],n['notice_id']),reverse=True)
def acknowledge_amendment_notice(db,uid,manager,notice_id):
    if not any(n['notice_id']==notice_id for n in amendment_notices(db,uid,manager)):
        raise PermissionError('找不到本人通知')
    db.execute('INSERT OR IGNORE INTO weekly_amendment_notice_reads VALUES (?,?,?)',(uid,notice_id,recovery.stamp()))
