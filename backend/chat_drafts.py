"""Server-owned staff report drafts. All writes require caller-owned transactions."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from uuid import uuid4
import hashlib
import json
from fastapi import HTTPException
from pydantic import BaseModel, Field, ValidationError
from report_notes import OptionalNote
import care_workflow as care
import report_reversal as reversal

TZ = ZoneInfo('Asia/Taipei')
LIVE = ('collecting', 'pending')
TTL = timedelta(minutes=30)

class Payload(BaseModel):
    result: str
    note: OptionalNote = Field(default='', max_length=4000)
    administered_date: date | None = None

def now():
    return datetime.now(TZ)

def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS ai_task_versions (
        task_id TEXT PRIMARY KEY, version INTEGER NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS ai_report_drafts (
        draft_id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, session_id TEXT NOT NULL,
        animal_id INTEGER NOT NULL, task_id TEXT NOT NULL, task_version INTEGER NOT NULL,
        intake_date TEXT, clinical_hash TEXT NOT NULL, result TEXT NOT NULL, payload TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('collecting','pending','applied','cancelled','invalidated','expired')),
        created_at TEXT NOT NULL, expires_at TEXT NOT NULL, completed_at TEXT, response TEXT)""")
    db.execute("CREATE INDEX IF NOT EXISTS ai_report_drafts_owner ON ai_report_drafts(user_id,session_id,status)")
    db.execute("CREATE INDEX IF NOT EXISTS ai_report_drafts_task ON ai_report_drafts(task_id,status)")
    # Keep version tombstones: deleting and recreating a task with the same ID
    # must not make any previous draft valid again.
    for event, row in (('INSERT','NEW'),('UPDATE','NEW'),('DELETE','OLD')):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS ai_task_version_{event.lower()}
            AFTER {event} ON weekly_tasks BEGIN
            INSERT INTO ai_task_versions(task_id,version) VALUES ({row}.task_id,1)
            ON CONFLICT(task_id) DO UPDATE SET version=version+1;
            END""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS ai_task_version_animal_stay
        AFTER UPDATE OF is_active,intake_date ON animals
        WHEN OLD.is_active IS NOT NEW.is_active OR OLD.intake_date IS NOT NEW.intake_date
        BEGIN
          INSERT INTO ai_task_versions(task_id,version)
            SELECT task_id,1 FROM weekly_tasks WHERE animal_id=NEW.id
            ON CONFLICT(task_id) DO UPDATE SET version=version+1;
        END""")

def task(db, uid, tid, current):
    if uid == 1:
        raise HTTPException(403,'管理者不可代替員工回報')
    row = db.execute("""SELECT t.*,x.is_active,x.intake_date,
             COALESCE(v.version,0) AS task_version
        FROM weekly_tasks t JOIN animals x ON x.id=t.animal_id
        JOIN weekly_staff_accounts a ON a.staff_id=t.staff_id
        JOIN staff s ON s.id=a.staff_id AND s.profile_id=1
        LEFT JOIN ai_task_versions v ON v.task_id=t.task_id
        WHERE t.task_id=? AND a.user_id=?""",(tid,uid)).fetchone()
    if not row:
        raise HTTPException(409,'任務已不存在或已重新指派，請重新查詢')
    if (not row['is_active'] or row['day'] != current.isoformat()
        or not row['earliest'] or row['earliest'] > current.isoformat()
        or row['state'] not in ('pending','in_progress')
        or db.execute('SELECT 1 FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()
        or db.execute('SELECT 1 FROM weekly_tasks WHERE task_id=?',('carry:'+tid,)).fetchone()):
        raise HTTPException(409,'任務狀態、日期或在所情況已變動，請重新查詢')
    return row

def selection_ref(row):
    """Server-only clarification binding; task version is a tombstone CAS."""
    return {k:row[k] for k in ('task_id','animal_id','label','day','task_version')}


def selected_task(db,uid,ref,current):
    # Old unversioned menus cannot safely be resumed after deployment.
    if not isinstance(ref,dict) or type(ref.get('task_version')) is not int or not isinstance(ref.get('task_id'),str):
        raise HTTPException(409,'任務選擇已失效，請重新查詢')
    row=task(db,uid,ref['task_id'],current)
    if any(ref.get(k)!=v for k,v in selection_ref(row).items()):
        raise HTTPException(409,'任務選擇已變動，請重新查詢')
    return row


def clinical_hash(db, aid):
    snap = reversal.snapshot(db,aid)
    for table in reversal.MEDICAL_TABLES:
        snap[table] = sorted(snap[table], key=dump)
    return hashlib.sha256(dump(snap).encode()).hexdigest()

def validate_payload(db,t,payload,current,collecting=False):
    try:
        data=Payload.model_validate(payload)
    except ValidationError:
        raise HTTPException(422,'回報內容不合法')
    if data.result not in care.allowed(t['label']):
        raise HTTPException(422,'回報結果不適用於此任務')
    if data.administered_date is not None:
        if t['label'] not in ('更新疫苗紀錄','確認疫苗紀錄','疫苗施打') or data.administered_date>current:
            raise HTTPException(422,'實際施打日期不合法')
    if not collecting and t['label']=='更新疫苗紀錄' and data.result=='done' and data.administered_date is None:
        if not db.execute("""SELECT 1 FROM vaccination_records WHERE animal_id=?
            AND vaccine_type='general' AND administered_date IS NOT NULL AND next_due_date IS NOT NULL""",(t['animal_id'],)).fetchone():
            raise HTTPException(422,'缺少可信的實際施打日期')
    return data.model_dump(mode='json')

def load(db,uid,sid,did):
    row=db.execute('SELECT * FROM ai_report_drafts WHERE draft_id=? AND user_id=? AND session_id=?',(did,uid,sid)).fetchone()
    if not row:
        raise HTTPException(404,'找不到此對話的回報草案或無權限')
    return row

def transition(db,row,status,response=None):
    allowed={'collecting':{'pending','cancelled','invalidated','expired'},
             'pending':{'applied','cancelled','invalidated','expired'}}
    if status not in allowed.get(row['status'],set()):
        raise HTTPException(409,'草案狀態已變動，請重新查詢')
    changed=db.execute("""UPDATE ai_report_drafts SET status=?,completed_at=?,response=?
        WHERE draft_id=? AND status=?""",(status,None if status=='pending' else now().isoformat(),
        dump(response) if response is not None else None,row['draft_id'],row['status'])).rowcount
    if changed!=1:
        raise HTTPException(409,'草案已被其他操作處理')

def live_status(db,row,current, *, persist=True):
    if row['status'] not in LIVE:
        return row['status']
    if datetime.fromisoformat(row['expires_at']) <= now():
        if persist:transition(db,row,'expired')
        return 'expired'
    try:
        t=task(db,row['user_id'],row['task_id'],current)
        valid=(t['task_version']==row['task_version'] and t['animal_id']==row['animal_id']
               and t['intake_date']==row['intake_date'] and clinical_hash(db,row['animal_id'])==row['clinical_hash'])
    except HTTPException:
        valid=False
    if not valid:
        if persist:transition(db,row,'invalidated')
        return 'invalidated'
    return row['status']

def prepare(db,uid,sid,cmd,current,collecting=False):
    """Persist a validated server-generated command, never client-submitted data."""
    cmd=dict(cmd)
    replacement=cmd.pop('replaces_draft_id',None)
    selection=cmd.pop('_selection_ref',None)
    status='collecting' if collecting else 'pending'
    old=None
    if cmd.get('draft_id'):
        old=load(db,uid,sid,cmd['draft_id'])
        if live_status(db,old,current)!='collecting':
            raise HTTPException(409,'待補充的草案已失效，請重新描述回報')
    t=task(db,uid,cmd['task_id'],current)
    if selection is not None and selection!=selection_ref(t):
        raise HTTPException(409,'任務選擇已變動，請重新查詢')
    if (t['animal_id']!=cmd['animal_id'] or t['label']!=cmd['label'] or t['day']!=cmd['day']
        or (old and (old['task_id']!=t['task_id'] or old['result']!=cmd['result']))):
        raise HTTPException(409,'任務資料已變動，請重新查詢')
    payload=validate_payload(db,t,{k:cmd.get(k) for k in ('result','note','administered_date')},current,collecting)
    if replacement:
        prior=load(db,uid,sid,replacement)
        before=json.loads(prior['payload'])
        if (collecting or old or live_status(db,prior,current)!='pending'
                or prior['task_id']!=t['task_id'] or prior['animal_id']!=t['animal_id']
                or before['result']!=payload['result']
                or before.get('administered_date')!=payload.get('administered_date')):
            raise HTTPException(409,'原回報草案已變動，請重新查詢')
    if old:
        if status=='pending':
            transition(db,old,'pending')
        db.execute('UPDATE ai_report_drafts SET payload=? WHERE draft_id=?',(dump(payload),old['draft_id']))
        return {**cmd,'draft_id':old['draft_id']}
    # Only one live staff report per conversation. A newer draft for the same
    # task also supersedes drafts in another tab/session.
    for row in db.execute("""SELECT * FROM ai_report_drafts WHERE user_id=? AND (task_id=? OR session_id=?)
        AND status IN ('collecting','pending')""",(uid,t['task_id'],sid)).fetchall():
        transition(db,row,'invalidated')
    created=now()
    did=uuid4().hex
    db.execute("""INSERT INTO ai_report_drafts(draft_id,user_id,session_id,animal_id,task_id,task_version,
        intake_date,clinical_hash,result,payload,status,created_at,expires_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",(did,uid,sid,t['animal_id'],t['task_id'],t['task_version'],
        t['intake_date'],clinical_hash(db,t['animal_id']),payload['result'],dump(payload),status,
        created.isoformat(),(created+TTL).isoformat()))
    return {**cmd,'draft_id':did}

def cancel_session(db,uid,sid):
    records=db.execute("""SELECT * FROM ai_report_drafts WHERE user_id=? AND session_id=?
        AND status IN ('collecting','pending')""",(uid,sid)).fetchall()
    for row in records:
        transition(db,row,'cancelled')
    return len(records)

def statuses(db,uid,sid,current):
    return [{'action_id':row['draft_id'],'status':live_status(db,row,current,persist=False)}
            for row in db.execute('SELECT * FROM ai_report_drafts WHERE user_id=? AND session_id=?',
                                  (uid,sid)).fetchall()]

def confirm(db,row,current,apply):
    """Validate again and apply through the single weekly report writer.
    Return an error separately so expiry/invalidation can commit without clinical writes.
    Writer exceptions propagate and roll back the whole transaction.
    """
    status=live_status(db,row,current)
    if status=='applied':
        return {**json.loads(row['response']),'duplicate':True},None
    if status!='pending':
        return None,'草案已取消、過期、失效或尚未補齊資訊，請重新查詢'
    t=task(db,row['user_id'],row['task_id'],current)
    payload=validate_payload(db,t,json.loads(row['payload']),current)
    apply(db,row['task_id'],{**payload,'expected_day':t['day']})
    children=[]
    for child in db.execute("""SELECT t.task_id,t.label,t.state,t.earliest,t.day,t.staff_id
        FROM weekly_report_dependencies d JOIN weekly_tasks t ON t.task_id=d.child_id
        WHERE d.parent_id=? ORDER BY t.earliest,t.task_id""",(row['task_id'],)):
        children.append({'task_id':child['task_id'],'label':care.display_label(child['label']),
            'state':child['state'],'earliest':child['earliest'],'day':child['day'],'assigned':child['staff_id'] is not None})
    message='已回報'
    if children:
        message+='；實際後續：'+'、'.join(c['label']+('（已指派）' if c['assigned'] else '（尚未指派，請聯絡管理者）')+'，最早 '+c['earliest'] for c in children)
    response={'message':message,'status':'applied','duplicate':False,'followups':children}
    transition(db,row,'applied',response)
    return response,None
