"""Local-first agent: explicit drafts, role-scoped reads and transactional administrative corrections."""
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import hashlib
import json
import re
import time
from urllib.parse import urlencode
from uuid import uuid4
from chat_page_context import PageContext, contextualize
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
import chat_intent as ci
import chat_telemetry
import chat_extensions
from local_schedule_policy import local_schedule_enabled
import dialogue_state as dst
import chat_workflow_queries as workflow_queries
import care_workflow as care
import care_dialogue as cd
import chat_semantic as semantic
import chat_drafts as drafts
from chat_workflows import guide as work_guide, reverse_topic
import report_reversal as reversal
from shelter_chat import Question
from smart_tools import Command, Check, report

TZ=ZoneInfo('Asia/Taipei')
FIELDS={'health_status':'健康','vaccinated':'疫苗','dewormed':'驅蟲'}
HEALTH={'健康':'healthy','生病':'sick','受傷':'injured','嚴重':'serious','嚴重狀況':'serious','待確認':'needs_review','未確認':'unknown','未知':'unknown'}
TRI={'是':'yes','有':'yes','已接種':'yes','已施打':'yes','已驅蟲':'yes','否':'no','無':'no','未接種':'no','未施打':'no','未驅蟲':'no','待確認':'unknown','未確認':'unknown','未知':'unknown'}
DISPLAY={**{v:k for k,v in HEALTH.items()},'yes':'是','no':'否','unknown':'未確認'}
DATE_KEYS={'vaccination_date':'疫苗日期','deworming_date':'驅蟲日期'}
QUERY=re.compile(r'[?？]|(?:嗎|呢|如何|什麼|多少|幾隻|幾項|哪隻|哪些|有沒有|是否|何時|哪天|怎麼樣)[。！!\s]*$|^(?:請|幫我)?(?:查詢|查一下|查|查看|想知道|請問|列出|顯示|搜尋|找出|有哪些|哪隻|哪些|統計)')
FIELD_WORDS=r'健康(?:登錄|狀況|狀態)?|疫苗(?:紀錄|狀態|接種日期|施打日期|日期)?|驅蟲(?:紀錄|狀態|日期)?'
VALS='|'.join(sorted(set(HEALTH)|set(TRI),key=len,reverse=True))
FIELD_RE=re.compile(r'('+FIELD_WORDS+r')\s*(?:為|是|改成|改為|設為|更新為|[:：=])\s*[「"“]?\s*('+VALS+r')(?=[」"”\s，,。；;、！!]|$)')
DIRECT_RE=re.compile(r'(?:已驅蟲|未驅蟲|已接種|未接種|已施打|未施打)')
DATE_RE=re.compile(r'((?:驅蟲|疫苗(?:接種|施打)?)日期)\s*(?:為|是|改成|改為|[:：=])?\s*([0-9０-９年月日/\-]+|今天|昨天|前天|[一二三四五六七八九十\d]+天前)')
SMART=re.compile(r'提醒|通知|統計|報表|分布|完成率|開啟|前往|我要新增動物|工作流程|自動化流程|(?:新增|建立|安排|加一個|加一項).*任務')
def explicit_report_task_ids(subject, catalog):
    """Recognize actual generated ID families, not arbitrary text or dates.

    Keep IDs opaque: the caller verifies every token against authorized rows.
    Followup may wrap any parent and append UUID collision suffixes; carry
    may wrap either. Legacy rule IDs use catalog labels and optional dates.
    """
    labels='|'.join(re.escape(label) for label in sorted(catalog,key=len,reverse=True))
    base=r'(?:[a-f0-9]{32}|(?:health-event|readmit):[0-9]+|[0-9]+:(?:'+labels+r')(?:@[0-9]{4}-[0-9]{2}-[0-9]{2})?)'
    pattern=r'(?<![A-Za-z0-9_:@-])(?:carry:|followup:)*'+base+r'(?::[a-f0-9]{32})*(?![A-Za-z0-9_:@-])'
    return set(re.findall(pattern,subject))

def today():
    return datetime.now(TZ).date()
def stamp():
    return datetime.now(TZ).isoformat()
def dump(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
norm=ci.normalize
def normalize_date(raw,current):
    v=norm(raw)
    if v in ('今天','昨天','前天'):
        return current-timedelta(days=('今天','昨天','前天').index(v))
    m=re.fullmatch(r'([一二三四五六七八九十]|\d{1,3})天前',v)
    if m:
        n='一二三四五六七八九十'.index(m[1])+1 if not m[1].isdigit() else int(m[1])
        return current-timedelta(days=n)
    v=v.replace('年','-').replace('月','-').replace('日','').replace('/','-')
    try:
        if re.fullmatch(r'\d{4}',v):
            return date(current.year,int(v[:2]),int(v[2:]))
        if re.fullmatch(r'\d{8}',v):
            return date(int(v[:4]),int(v[4:6]),int(v[6:]))
        if re.fullmatch(r'\d{1,2}-\d{1,2}',v):
            m,d=map(int,v.split('-'));return date(current.year,m,d)
        y,m,d=map(int,v.split('-'))
        if not 1900<=y<=9999:raise ValueError()
        return date(y,m,d)
    except (ValueError,OverflowError):
        raise ValueError('日期無效，請輸入 YYYY-MM-DD 或月日，例如 1128') from None

def parse_edit(text,current):
    """Only explicit assertions become drafts, never questions or invented dates."""
    q=norm(text)
    if QUERY.search(q) or re.search(r'(?:已驅蟲|已接種|已施打|未驅蟲)的(?:資料|日期|紀錄)',q):return None
    if re.search(r'診斷|劑量|開藥|用藥|給藥|不要|不用|不是|假設|如果|是否|可能|好像|應該|尚未確定|不確定',q):return None
    if re.search(r'任務|工作流程|提醒|通知|報表|統計|回報|完成|哪些|有沒有|哪天|何時|多少|幾隻|幾個|所有|全部|清單|列表|名單|查詢|查看',q):return None
    changes={}
    dates={}
    def put(key,value):
        if key in changes and changes[key]!=value:raise ValueError('同一欄位有矛盾的數值，請確認')
        changes[key]=value
    for m in FIELD_RE.finditer(q):
        field,val=m.groups()
        key='health_status' if field.startswith('健康') else 'vaccinated' if field.startswith('疫苗') else 'dewormed'
        if '日期' in field:continue
        vocab=HEALTH if key=='health_status' else TRI
        if val not in vocab:raise ValueError('欄位數值不適用')
        if key=='vaccinated' and '驅蟲' in val or key=='dewormed' and val in ('已接種','未接種','已施打','未施打'):
            raise ValueError('欄位數值不適用')
        put(key,vocab[val])
    for m in DIRECT_RE.finditer(q):
        # Explicit field expressions already consumed by the same value are harmless.
        if m[0] in ('已驅蟲','未驅蟲'):put('dewormed',TRI[m[0]])
        else:put('vaccinated',TRI[m[0]])
    m=re.search(r'(?:改成|改為|是|為)\s*([「"])?(健康|生病|受傷|嚴重狀況|待確認|未確認)(?:[」"])?(?:[。！!]|$)',q)
    if m and not changes:put('health_status',HEALTH[m[2]])
    if not changes and re.search(r'是健康的[。！!]*$',q):put('health_status','healthy')
    for m in DATE_RE.finditer(q):
        key='deworming_date' if m[1].startswith('驅蟲') else 'vaccination_date'
        d=normalize_date(m[2],current)
        if d>current:raise ValueError('實際醫療日期不可晚於今日')
        if key in dates and dates[key]!=d.isoformat():raise ValueError('日期互相矛盾，請確認')
        dates[key]=d.isoformat()
        put('dewormed' if key=='deworming_date' else 'vaccinated','yes')
    if re.search(r'(?:驅蟲|疫苗(?:接種|施打)?)日期\s*[:：=]',q) and not dates:
        raise ValueError('請提供有效醫療日期')
    # Avoid partially applying an invalid or omitted explicit field.
    for m in re.finditer(r'('+FIELD_WORDS+r')\s*[:：=]',q):
        field=m[1]
        key=('deworming_date' if field.startswith('驅蟲') else 'vaccination_date') if '日期' in field else 'health_status' if field.startswith('健康') else 'vaccinated' if field.startswith('疫苗') else 'dewormed'
        if key not in changes and key not in dates:raise ValueError('請提供有效的'+field+'數值')
    if not changes and not dates:return None
    return {'changes':changes,'dates':dates}

def migrate(db):
    db.execute('SAVEPOINT agent_schema')
    try:
        _migrate(db)
    except Exception:
        db.execute('ROLLBACK TO agent_schema')
        db.execute('RELEASE agent_schema')
        raise
    db.execute('RELEASE agent_schema')


def _migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS ai_chat_sessions(
        user_id INTEGER NOT NULL, session_id TEXT NOT NULL, animal_id INTEGER,
        read_context TEXT, missing_json TEXT, PRIMARY KEY(user_id,session_id))""")
    columns={r[1] for r in db.execute('PRAGMA table_info(ai_chat_sessions)')}
    additions={'guide_topic':'TEXT','session_version':'INTEGER NOT NULL DEFAULT 0',
        'updated_at':'TEXT','expires_at':'TEXT','active_task_id':'TEXT','pending_draft_id':'TEXT',
        'auth_context':'TEXT','intent':'TEXT','dialogue_state':"TEXT NOT NULL DEFAULT 'IDLE'"}
    for name,ddl in additions.items():
        if name not in columns:
            db.execute('ALTER TABLE ai_chat_sessions ADD COLUMN '+name+' '+ddl)
    db.execute("""CREATE TABLE IF NOT EXISTS ai_action_history(
        action_id TEXT PRIMARY KEY,user_id INTEGER NOT NULL,session_id TEXT NOT NULL,
        animal_id INTEGER NOT NULL,kind TEXT NOT NULL,payload TEXT NOT NULL,
        before_data TEXT NOT NULL,after_data TEXT,status TEXT NOT NULL,
        created_at TEXT NOT NULL,completed_at TEXT,undo_of TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS ai_medical_corrections(
        id INTEGER PRIMARY KEY,action_id TEXT NOT NULL,animal_id INTEGER NOT NULL,
        before_data TEXT NOT NULL,after_data TEXT NOT NULL,created_at TEXT NOT NULL)""")
    db.execute("CREATE INDEX IF NOT EXISTS ai_history_session ON ai_action_history(user_id,session_id,created_at)")

def snapshot(db,aid):
    a=db.execute('SELECT id,name,is_active,intake_date,health_status,vaccinated,dewormed FROM animals WHERE id=?',(aid,)).fetchone()
    if not a:raise HTTPException(404,'找不到動物')
    d=dict(a)
    d['deworming']=[dict(r) for r in db.execute('SELECT * FROM deworming_events WHERE animal_id=? ORDER BY intake_date',(aid,))]
    d['vaccinations']=[dict(r) for r in db.execute('SELECT * FROM vaccination_records WHERE animal_id=? ORDER BY id',(aid,))]
    d['event_id']=db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events WHERE animal_id=?',(aid,)).fetchone()[0]
    return d

def resolve(db,q,active=None,allow_active=False):
    animals=[dict(r) for r in db.execute('SELECT id,name FROM animals ORDER BY id')]
    named=ci.match_named_entities(q,animals)
    animal_q=re.sub(r'(?:員工|照顧人員|照護人員)\s*#?\s*\d{1,6}(?!\d)','',q)
    ids=re.findall(r'(?:動物\s*#?|#)\s*(\d{1,18})(?!\d)',animal_q)
    if len(set(ids))>1:raise ValueError('請指定單一動物編號')
    if ids:
        a=next((a for a in animals if a['id']==int(ids[0])),None)
        if not a:raise ValueError('找不到動物 #'+ids[0])
        if named and (not any(b['id']==a['id'] for b in named) or any(b['name'].casefold()!=a['name'].casefold() for b in named)):raise ValueError('名稱與編號不一致')
        return a['id']
    if len(named)>1:raise ValueError('找到多個動物：'+'、'.join(f"{a['name']} #{a['id']}" for a in named[:10])+'，請指定編號')
    if named:return named[0]['id']
    # An unfamiliar explicit Latin name must not silently fall back to the last animal.
    if re.search(r'[A-Za-z]{2,}',q):return None
    # Detect a new unrecognised subject before a field assignment (Chinese names included).
    m=re.match(r'^(.+?)的(?:健康|疫苗|驅蟲)',q)
    if m and m[1] not in ('他','她','牠','它','這隻','該動物','幫他','幫牠','請幫他'):return None
    subjectless=re.match(r'^(?:那|所以|另外|請|幫我|幫他|幫她|幫牠|他|她|牠|它|這隻|該動物|把|將|更正|修改|更新|登錄|設定|改成|改為|的|\s)*(?:健康|疫苗|驅蟲|已驅蟲|未驅蟲|已接種|未接種|已施打|未施打)',q)
    return active if allow_active and subjectless else None

def describe_edit(before,payload):
    rows=[]
    for key,val in payload['changes'].items():
        rows.append({'field':FIELDS[key],'before':DISPLAY.get(before[key],before[key] or '未確認'),'after':DISPLAY.get(val,val)})
    for key,val in payload['dates'].items():
        old=next((r['completed_date'] for r in before['deworming'] if r['intake_date']==before['intake_date']),None) if key=='deworming_date' else (max((r['administered_date'] for r in before['vaccinations']),default=None))
        rows.append({'field':DATE_KEYS[key],'before':old or '無日期紀錄','after':val})
    return rows

def draft(db,uid,sid,aid,payload,current,kind='edit',undo_of=None):
    before=snapshot(db,aid)
    if not before['is_active']:raise HTTPException(409,'動物已離所，請使用原有歷史資料核對流程')
    if kind=='edit':
        for key,val in payload['dates'].items():
            d=date.fromisoformat(val)
            if d>current or (key=='deworming_date' and val<before['intake_date']):
                raise HTTPException(422,'驅蟲日期須在本次入所期間，醫療日期不可晚於今日')
        old=next((r for r in before['deworming'] if r['intake_date']==before['intake_date']),None)
        if old and payload['dates'].get('deworming_date') not in (None,old['completed_date']) and not payload.get('correction'):
            raise HTTPException(409,'已有驅蟲日期，請明確輸入「更正驅蟲日期：日期」')
        if payload.get('correction') and 'vaccination_date' in payload['dates']:
            records=[r for r in before['vaccinations'] if r['vaccine_type']=='general']
            if len(records)!=1:
                raise HTTPException(409,'更正疫苗日期需有唯一的一般疫苗紀錄；多筆時請使用原有行政核對流程')
            payload['vaccination_correction_id']=records[0]['id']
        if payload['changes'].get('dewormed')=='no' and old:
            raise HTTPException(409,'本次入所有驅蟲紀錄，請先核對醫療紀錄')
        if payload['changes'].get('vaccinated')=='no' and before['vaccinations']:
            raise HTTPException(409,'已有疫苗紀錄，請先核對醫療紀錄')
        changes=describe_edit(before,payload)
    else:
        changes=payload['display']
    db.execute("UPDATE ai_action_history SET status='cancelled' WHERE user_id=? AND session_id=? AND animal_id=? AND status='pending'",(uid,sid,aid))
    aid_action=uuid4().hex
    db.execute("INSERT INTO ai_action_history VALUES (?,?,?,?,?,?,?,NULL,'pending',?,NULL,?)",
               (aid_action,uid,sid,aid,kind,dump(payload),dump(before),stamp(),undo_of))
    return {'type':'animal_action','action_id':aid_action,'animal_id':aid,'name':before['name'],'kind':kind,'changes':changes}

def restore_medical(db,before,target,action_id):
    # The active projection is corrected; the append-only correction ledger retains both versions.
    aid=before['id']
    for key,table,pk in [('deworming','deworming_events','intake_date'),('vaccinations','vaccination_records','id')]:
        old={r[pk]:r for r in before[key]}
        new={r[pk]:r for r in target[key]}
        for k in old.keys()-new.keys():
            db.execute(f'DELETE FROM {table} WHERE animal_id=? AND {pk}=?',(aid,k))
        for k,row in new.items():
            if k in old and old[k]==row:continue
            if k in old:
                cols=[c for c in row if c not in (pk,'animal_id')]
                db.execute(f'UPDATE {table} SET '+','.join(c+'=?' for c in cols)+f' WHERE animal_id=? AND {pk}=?',(*[row[c] for c in cols],aid,k))
            else:
                cols=list(row)
                db.execute(f'INSERT INTO {table} ('+','.join(cols)+') VALUES ('+','.join('?' for _ in cols)+')',tuple(row.values()))
    db.execute('INSERT INTO ai_medical_corrections(action_id,animal_id,before_data,after_data,created_at) VALUES (?,?,?,?,?)',
               (action_id,aid,dump({k:before[k] for k in ('deworming','vaccinations')}),dump({k:target[k] for k in ('deworming','vaccinations')}),stamp()))

def apply_action(db,uid,sid,action_id,month_after,current):
    if uid!=1:raise HTTPException(403,'此操作需要管理者權限')
    r=db.execute('SELECT * FROM ai_action_history WHERE action_id=? AND user_id=? AND session_id=?',(action_id,uid,sid)).fetchone()
    if not r:raise HTTPException(404,'草案不存在或無權限')
    if r['status']=='applied':return {'message':'已執行（不重複修改）','status':'applied','duplicate':True}
    if r['status']!='pending':raise HTTPException(409,'草案已取消或失效')
    before=json.loads(r['before_data']);payload=json.loads(r['payload']);aid=r['animal_id']
    if snapshot(db,aid)!=before or not before['is_active']:
        raise HTTPException(409,'資料已被其他操作更新，請重新產生草案')
    if r['kind']=='undo':
        original=db.execute("SELECT * FROM ai_action_history WHERE action_id=? AND user_id=? AND session_id=? AND status='applied'",(r['undo_of'],uid,sid)).fetchone()
        if not original or json.loads(original['after_data'])!=before:
            raise HTTPException(409,'原操作已變更，無法復原')
        target=json.loads(original['before_data'])
        db.execute('UPDATE animals SET health_status=?,vaccinated=?,dewormed=? WHERE id=?',(target['health_status'],target['vaccinated'],target['dewormed'],aid))
        if any(before[k]!=target[k] for k in ('deworming','vaccinations')):restore_medical(db,before,target,action_id)
        db.execute("UPDATE ai_action_history SET status='undone' WHERE action_id=?",(original['action_id'],))
    else:
        changes=payload['changes']
        if not changes or any(k not in FIELDS for k in changes):
            raise HTTPException(422,'不支援的欄位',headers={'X-Rule-ID':'ADMIN.CORRECTION.FIELD_SET'})
        for key,val in changes.items():
            if val not in (set(HEALTH.values()) if key=='health_status' else set(TRI.values())):
                raise HTTPException(422,'欄位值無效',headers={'X-Rule-ID':'ADMIN.CORRECTION.FIELD_VALUE'})
        db.execute('UPDATE animals SET '+','.join(k+'=?' for k in changes)+' WHERE id=?',(*changes.values(),aid))
        dates=payload['dates']
        if 'deworming_date' in dates:
            d=dates['deworming_date']
            if not before['intake_date']<=d<=current.isoformat():
                raise HTTPException(422,'驅蟲日期無效',headers={'X-Rule-ID':'ADMIN.CORRECTION.DEWORM_DATE_SCOPE'})
            db.execute("""INSERT INTO deworming_events(animal_id,intake_date,completed_date,source) VALUES (?,?,?,?)
                ON CONFLICT(animal_id,intake_date) DO UPDATE SET completed_date=excluded.completed_date
                WHERE deworming_events.completed_date!=excluded.completed_date""",(aid,before['intake_date'],d,'chat:'+action_id))
        if 'vaccination_date' in dates:
            d=date.fromisoformat(dates['vaccination_date'])
            if d>current:
                raise HTTPException(422,'疫苗日期無效',headers={'X-Rule-ID':'ADMIN.CORRECTION.VACCINE_DATE_FUTURE'})
            if payload.get('vaccination_correction_id'):
                db.execute('UPDATE vaccination_records SET administered_date=?,next_due_date=? WHERE id=? AND animal_id=?',(d.isoformat(),month_after(d,12).isoformat(),payload['vaccination_correction_id'],aid))
            else:
                db.execute('INSERT OR IGNORE INTO vaccination_records(animal_id,vaccine_type,administered_date,next_due_date,source) VALUES (?,?,?,?,?)',(aid,'general',d.isoformat(),month_after(d,12).isoformat(),'chat:'+action_id))
        after=snapshot(db,aid)
        if any(before[k]!=after[k] for k in ('deworming','vaccinations')):
            db.execute('INSERT INTO ai_medical_corrections(action_id,animal_id,before_data,after_data,created_at) VALUES (?,?,?,?,?)',(action_id,aid,dump({k:before[k] for k in ('deworming','vaccinations')}),dump({k:after[k] for k in ('deworming','vaccinations')}),stamp()))
    after=snapshot(db,aid)
    if after!=before:
        db.execute("INSERT INTO weekly_events(animal_id,event) VALUES (?,'chat_correction')",(aid,))
        after=snapshot(db,aid)
    db.execute("UPDATE ai_action_history SET status='applied',after_data=?,completed_at=? WHERE action_id=?",(dump(after),stamp(),action_id))
    return {'message':('已復原 ' if r['kind']=='undo' else '已更新 ')+before['name'],'status':'applied','duplicate':False}

class AgentInput(BaseModel):
    question:str=Field(min_length=1,max_length=500)
    session_id:str=Field(pattern=r'^[a-f0-9-]{32,36}$')
    page_context:PageContext|None=None
    expected_session_version:int|None=Field(default=None,ge=0)
class ActionInput(BaseModel):
    session_id:str=Field(pattern=r'^[a-f0-9-]{32,36}$')
    decision:str=Field(pattern=r'^(confirm|cancel)$')

class AdminActionInput(ActionInput):
    expected_preview:str|None=Field(default=None,pattern=r'^[a-f0-9]{64}$')

class AdminPreviewInput(BaseModel):
    session_id:str=Field(pattern=r'^[a-f0-9-]{32,36}$')

def admin_action_session(db,uid,sid,authorization):
    session=db.execute('SELECT * FROM ai_chat_sessions WHERE user_id=? AND session_id=?',(uid,sid)).fetchone()
    if not session or session['auth_context']!=reversal.authorization_context(authorization) or not session['expires_at'] or datetime.fromisoformat(session['expires_at'])<=datetime.now(TZ):
        raise HTTPException(409,'登入或對話已變動，請重新建立草案')
    return session

def admin_action_preview_state(db,uid,sid,action_id,session,current):
    row=db.execute('SELECT * FROM ai_action_history WHERE action_id=? AND user_id=? AND session_id=?',(action_id,uid,sid)).fetchone()
    if not row:raise HTTPException(404,'草案不存在或無權限')
    before=snapshot(db,row['animal_id'])
    original=None
    if row['undo_of']:
        original=db.execute('SELECT * FROM ai_action_history WHERE action_id=? AND user_id=? AND session_id=?',(row['undo_of'],uid,sid)).fetchone()
    version=hashlib.sha256(dump({'action':dict(row),'before':before,'original':dict(original) if original else None,
        'session_version':session['session_version'],'auth_context':session['auth_context'],'day':current.isoformat()}).encode()).hexdigest()
    return row,before,version

def admin_action_projection(value):
    # Return business-visible fields, not generated row IDs, audit metadata or auth material.
    return {**{key:value[key] for key in FIELDS},
        'deworming':[{'intake_date':r['intake_date'],'completed_date':r['completed_date']} for r in value['deworming']],
        'vaccinations':[{'vaccine_type':r['vaccine_type'],'administered_date':r['administered_date'],'next_due_date':r['next_due_date']} for r in value['vaccinations']]}

@contextmanager
def read_only_connection(connect):
    with connect() as db:
        original = db.execute('PRAGMA query_only').fetchone()[0]
        db.execute('PRAGMA query_only=ON')
        try:
            yield db
        finally:
            db.execute(f'PRAGMA query_only={original}')


def mount(legacy,read_chat,smart_command,smart_check,apply_staff_report=None,check_placement=None,schedule_preview=None,cancel_schedule_session=None):
    with legacy.lock,legacy.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        migrate(db)
    router=APIRouter(prefix='/api/agent')
    def turn(question,**kwargs):
        intent=ci.operation_intent(question)
        if intent=='UNCERTAIN':
            intent=kwargs.get('answer',{}).get('operation_intent',intent)
        return {'question':question,'intent':intent,**kwargs}
    def message(question,text):return turn(question,command={'type':'clarify','message':text})

    def checked_session_version(db,uid,sid,authorization):
        session=db.execute('SELECT * FROM ai_chat_sessions WHERE user_id=? AND session_id=?',(uid,sid)).fetchone()
        if session is None:
            return 0
        auth=reversal.authorization_context(authorization)
        if session['auth_context'] and session['auth_context']!=auth:
            raise HTTPException(409,'登入狀態已變動，請重新開啟對話')
        if session['expires_at'] and datetime.fromisoformat(session['expires_at'])<=datetime.now(TZ):
            raise HTTPException(409,'對話已過期，請重新開啟對話')
        missing=json.loads(session['missing_json']) if session['missing_json'] else {}
        if missing.get('amendment_confirmation'):
            raise HTTPException(409,'請先處理或取消待確認的異常回報')
        return session['session_version']

    def run_typed_read_plan(plan,parts,body,request,role):
        # All data comes from existing scoped reads. At most the final step
        # prepares one existing administrative draft; it never commits care.
        uid=request.state.user_id
        sid=body.session_id
        auth=request.headers.get('Authorization','')
        semantic.resolve_function('query_shelter',role)
        has_correction='correction_health' in plan['steps'][-1]
        if has_correction and role!='manager':
            raise HTTPException(403,'此操作需要管理者權限')
        if has_correction:
            semantic.resolve_function('correct_animal_record',role)
        def session_version():
            with read_only_connection(legacy.connect) as db:
                return checked_session_version(db,uid,sid,auth)
        version=session_version()
        if body.expected_session_version is not None and body.expected_session_version!=version:
            raise HTTPException(409,'對話版本已更新，請重新核對')
        candidate=[]
        for step in plan['steps']:
            if 'correction_health' in step:
                candidate.append({'step':step['step'],'intent':'CORRECT','function':'correct_animal_record',
                    'depends_on':step['depends_on'],'input_type':'authorized_animal','output_type':'confirmation_draft',
                    'confirmation_required':True})
            else:
                candidate.append({'step':step['step'],'intent':'QUERY','function':'query_shelter',
                    'depends_on':step['depends_on'],'query_intent':step['query_intent'],
                    'input_type':'authorized_animal' if step['depends_on'] else 'explicit_animal_id',
                    'output_type':'authorized_animal'})
        result=[]
        aid=plan['animal_id']
        verified_outputs={}
        status='completed_read_plan'
        original_snapshot=None
        if has_correction:
            with read_only_connection(legacy.connect) as db:
                if db.execute('SELECT 1 FROM animals WHERE id=?',(aid,)).fetchone():
                    original_snapshot=snapshot(db,aid)
        for index,step in enumerate(plan['steps']):
            parents=step['depends_on']
            # Every declared parent must yield this step's authorized identity.
            # An independent root never inherits an earlier root's identity.
            target=step['animal_id']
            failed_parents=[parent for parent in parents if verified_outputs.get(parent)!=target]
            selected=target if not failed_parents else None
            failed_prior=([prior for prior in range(1,index+1) if verified_outputs.get(prior)!=aid]
                          if 'correction_health' in step else [])
            if failed_parents or failed_prior:
                item=message(parts[index],'前一步未取得已授權的資料，未執行後續操作。')
                item['plan_step_status']='blocked_dependency'
                item['plan_dependency_steps']=list(parents)
                item['plan_failure_reason']='declared_parent_not_verified' if failed_parents else 'prior_read_not_verified'
                item['failed_dependency_steps']=failed_parents or failed_prior
                result.append(item)
                status='blocked_dependency'
                continue
            if 'correction_health' in step:
                # Existing draft and DST own the actual write contract. The
                # preceding authorized identity and original snapshot are
                # revalidated under the same lock and transaction as creation.
                with legacy.lock,legacy.connect() as db:
                    db.execute('BEGIN IMMEDIATE')
                    if checked_session_version(db,uid,sid,auth)!=version:
                        raise HTTPException(409,'對話版本已更新，請重新核對')
                    session=db.execute('SELECT * FROM ai_chat_sessions WHERE user_id=? AND session_id=?',(uid,sid)).fetchone()
                    if (session and session['missing_json']) or db.execute(
                            "SELECT 1 FROM ai_action_history WHERE user_id=? AND session_id=? AND status='pending'",(uid,sid)).fetchone():
                        raise HTTPException(409,'請先處理既有草案，再提出依賴式修改')
                    if not original_snapshot or selected!=aid or snapshot(db,selected)!=original_snapshot:
                        raise HTTPException(409,'動物資料已變動，請重新查詢')
                    payload=parse_edit('健康：'+step['correction_health'],today())
                    if not payload:
                        raise HTTPException(422,'健康登錄值不合法')
                    if not session:
                        db.execute('INSERT INTO ai_chat_sessions(user_id,session_id) VALUES (?,?)',(uid,sid))
                    phase=dst.advance_turn(session['dialogue_state'] if session else dst.Phase.IDLE,dst.Phase.CONFIRMING)
                    cmd=draft(db,uid,sid,selected,payload,today())
                    updated=datetime.now(TZ)
                    changed=db.execute("""UPDATE ai_chat_sessions SET animal_id=?,read_context=NULL,missing_json=NULL,
                        guide_topic=NULL,active_task_id=NULL,pending_draft_id=NULL,intent='CORRECT',dialogue_state=?,
                        auth_context=?,session_version=session_version+1,updated_at=?,expires_at=?
                        WHERE user_id=? AND session_id=? AND session_version=?""",
                        (selected,phase,reversal.authorization_context(auth),updated.isoformat(),
                         (updated+timedelta(minutes=30)).isoformat(),uid,sid,version)).rowcount
                    if changed!=1:
                        raise HTTPException(409,'對話版本已更新，請重新核對')
                item=turn(parts[index],command=cmd)
                item['intent']='CORRECT'
                semantic.record_function(item,'correct_animal_record',role,'draft_prepared')
                item['plan_step_status']='awaiting_confirmation'
                item['plan_dependency_steps']=list(parents)
                result.append(item)
                return {'turns':result,'intent':'CORRECT','session_version':version+1,
                        'dialogue_state':phase,'candidate_plan':candidate,'plan_status':'awaiting_confirmation'}
            query=f"動物 #{selected} {step['field']}"
            read_token=ci.AGENT_READ.set(True)
            plan_token=ci.TYPED_PLAN_READ.set(True)
            try:
                answer=read_chat(Question(question=query,context=None),request)
            finally:
                ci.TYPED_PLAN_READ.reset(plan_token)
                ci.AGENT_READ.reset(read_token)
            decoded=ci.decode_context(legacy.AUTH_SECRET,auth,answer.get('context'))
            authorized=bool(answer.get('source')=='db' and answer.get('sources')
                            and answer.get('intent')==step['query_intent'] and decoded
                            and decoded.get('intent')==step['query_intent']
                            and decoded.get('animal_id')==selected)
            if not authorized:
                # Do not forward an unexpected result or reuse a stale context.
                item=message(parts[index],'未取得可核對且已授權的查詢結果，請確認對象。')
                item['plan_step_status']='read_not_verified'
                item['plan_dependency_steps']=list(parents)
                item['plan_failure_reason']='read_output_not_verified'
                result.append(item)
                status='read_not_verified'
                continue
            verified_outputs[step['step']]=decoded['animal_id']
            item=turn(parts[index],answer=answer)
            item['intent']='QUERY'
            semantic.record_function(item,'query_shelter',role,'read_response')
            item['plan_step_status']='verified_read'
            item['plan_dependency_steps']=list(parents)
            result.append(item)
        if session_version()!=version:
            raise HTTPException(409,'對話版本已更新，請重新核對')
        return {'turns':result,'intent':'QUERY','session_version':version,
                'candidate_plan':candidate,'plan_status':status}

    @router.get('/care-guide')
    def care_guide(request: Request):
        role='manager' if request.state.user_id==1 else 'caregiver'
        semantic.resolve_function('guide_care_workflow',role)
        return {'groups':care.workflow_graph(),
                'capabilities':[{'name':s.name,'roles':list(s.roles),'writes':s.writes,
                                 'confirmation':s.confirmation} for s in semantic.FUNCTIONS.values()]}

    @router.post('/chat')
    @chat_telemetry.measured
    def chat(body:AgentInput,request:Request):
        uid=request.state.user_id;sid=body.session_id
        role='manager' if uid==1 else 'caregiver'
        def handled(item,name,stage):
            return semantic.record_function(item,name,role,stage)
        event=ci.operation_event(body.question)
        raw=event.text
        if not raw:raise HTTPException(422,'請輸入指令')
        # A hypothetical or uncertain compound utterance must not turn its
        # later clause into an independent executable command.
        top_intent=event.intent
        if event.injected:
            return {'turns':[message(raw,'無法執行繞過權限或確認的指令。請描述實際照護需求。')]}
        if event.conditional_compound:
            return {'turns':[message(raw,'這段話包含假設或不確定條件。若要回報，請另行明確描述實際結果；目前未建立草案。')]}
        # Explicit opt-in extension requests do not fall through to model or write routing.
        # Keep existing dialog state unchanged; any pending amendment confirmation
        # must be handled by its original flow rather than bypassed here.
        is_knowledge=chat_extensions.KNOWLEDGE_PREFIX.match(raw)
        is_schedule=chat_extensions.SCHEDULE_PREFIX.match(raw)
        if is_knowledge or is_schedule:
            if is_schedule and role!='manager':
                raise HTTPException(403,'只有管理者可以預覽重新排程')
            def extension_version():
                with read_only_connection(legacy.connect) as db:
                    return checked_session_version(db,uid,sid,request.headers.get('Authorization',''))
            version=extension_version()
            if body.expected_session_version is not None and body.expected_session_version!=version:
                raise HTTPException(409,'對話版本已更新，請重新核對')
            def extension_answer(text,sources):
                return {'answer':text,'source':'rules','sources':sources,'context':None,
                        'fallback_reason':None,'queried_at':stamp(),'intent_source':'local'}
            if is_knowledge:
                semantic.resolve_function('query_shelter_knowledge',role)
                hit=chat_extensions.knowledge_lookup(raw,role)
                answer=extension_answer('\n'.join(hit['lines']),hit['sources'])
                item=turn(raw,answer=answer)
                item['intent']='QUERY'
                item['knowledge_receipt']=chat_extensions.knowledge_receipt(hit)
                handled(item,'query_shelter_knowledge','read_response')
            else:
                semantic.resolve_function('preview_dynamic_schedule',role)
                try:
                    options=chat_extensions.schedule_options(raw,today(),allow_local=local_schedule_enabled())
                except ValueError as exc:
                    item=message(raw,str(exc))
                    item['clarification']={'code':'SCHEDULE_OPTIONS_REQUIRED','slot':'schedule_options','source':'schedule_parser'}
                    return {'turns':[item],'session_version':version}
                if schedule_preview is None:
                    raise HTTPException(503,'排程預覽服務尚未初始化')
                plan=schedule_preview(**options,chat_origin={'session_id':sid,'session_version':version,
                    'auth_context':reversal.authorization_context(request.headers.get('Authorization',''))})
                info=plan['rescheduling']
                quality=info['quality']
                start=options['week']
                end=start+timedelta(days=6)
                scope={'local':'局部','global':'全域','global_fallback':'回退全域'}[info['scope']]
                policy='緊急優先' if options['priority_policy']=='urgent_first' else '工時優先'
                attempted=bool(info.get('solver_attempts'))
                operation=scope+'求解' if attempted else scope+'影響檢查（未求解）'
                detail=(f'{start} 至 {end} 的七天排程預覽：{operation}，{policy}，'
                        f'已排入 {quality["assigned_count"]}/{quality["pending_count"]} 項待辦，'
                        f'已排入但逾期 {quality["late_assigned_count"]} 項，'
                        f'未指派緊急任務 {len(quality["unassigned_urgent_task_ids"])} 項。'
                        f'求解狀態：{plan["solver_status"]}。')
                if plan['solver_status']=='NO_CHANGE':
                    detail+=' 現有排程無需修復，未執行求解或寫入排程。'
                elif not plan['plan_id']:
                    detail+=' 未取得可套用方案；請核對衝突，或明確要求全域預覽。'
                else:
                    detail+=' 本次排程方案尚未套用；先前已儲存的員工設定不受影響。請到資源配置核對後確認儲存。'
                if info.get('fallback_reason'):
                    detail+=' 局部診斷原因：'+info['fallback_reason']+'。'
                sources=['weekly_schedule.preview / '+('CP-SAT' if attempted else 'local impact check')+' / '+info['scope']]
                if 'required_event_counts' in info:
                    event_labels={code:label for label,code in chat_extensions.SCHEDULE_EVENT_LABELS.items()}
                    counts=info['required_event_counts']
                    detail+=' 已核對上次套用後登錄的事件種類：'+'、'.join(
                        f'{event_labels[k]} {v} 筆' for k,v in counts.items())+'。'
                    if 'required_exact_shift_event_counts' in info:
                        detail+=f' 已核對班表日期 {info["required_shift_day"]}：'+'、'.join(
                            f'{event_labels[k]} {v} 筆' for k,v in info['required_exact_shift_event_counts'].items())+'；日期未知不計入。'
                    else:
                        detail+='事件紀錄不代表特定班表日期；'
                    detail+='仍依全部現行七天約束檢查，不僅限指定事件。'
                    sources.append('weekly_events / selected weekly_applied event_id')
                    date_counts=info.get('required_shift_date_counts',{})
                    if date_counts:
                        date_label='全部基準後事件' if 'required_exact_shift_event_counts' in info else '不代表事件限定'
                        detail+=f' 已保存的班表日期證據（{date_label}）：'+'、'.join(
                            f'{event_labels[k]} 範圍內 {v["in_window"]} 筆、範圍外 {v["outside_window"]} 筆、未知 {v["unknown"]} 筆'
                            for k,v in date_counts.items())+'。'
                        sources.append('weekly_events.shift_day / daily shift writer')
                item=turn(raw,answer=extension_answer(detail,sources))
                item['intent']='GUIDE'
                item['schedule_preview']={'day':start.isoformat(),'plan':plan}
                handled(item,'preview_dynamic_schedule','draft_prepared' if plan['plan_id'] else 'cancelled_or_noop')
            if extension_version()!=version:
                raise HTTPException(409,'對話版本已更新，請重新核對')
            return {'turns':[item],'session_version':version,'intent':item['intent']}
        parts=ci.operation_parts(raw)
        if len(parts)>6:raise HTTPException(422,'一次最多六項操作')
        # Multiple observation fragments are not independent write commands.
        # Do not combine explicit task/outcome instructions or ordinary queries.
        import chat_incident as incident
        compound_observation = len(parts)>1 and all(
            incident.assess(p)[1]!='none' and not (
                cd.READ.search(p) or cd.NEXT.search(p) or QUERY.search(p) or ci.injection(p)
                or re.search(r'(?:結果|備註|說明)\s*[:：]|異常回報',p))
            for p in parts)
        if compound_observation:
            parts=[raw]
        candidate_plan=ci.operation_plan(parts)
        if any(p['depends_on'] for p in candidate_plan):
            typed=ci.typed_read_plan(parts)
            if typed is not None:
                return run_typed_read_plan(typed,parts,body,request,role)
            return {'turns':[message(raw,'此指令依賴前一步的實際結果，請先完成並確認前一步，再提出後續操作。尚未建立草案。')],
                    'candidate_plan':candidate_plan,'plan_status':'dependency_requires_separate_confirmation'}
        # Multi-field assignments separated by semicolons remain one atomic edit.
        if len(parts)>1:
            try:
                if all(parse_edit(p,today()) is not None for p in parts):
                    with legacy.connect() as db:
                        subjects={resolve(db,p) for p in parts}
                    if len(subjects-{None})<=1:parts=[raw]
            except ValueError:
                pass
        result=[]
        with legacy.lock,legacy.connect() as db:
            migrate(db)
            db.execute('INSERT OR IGNORE INTO ai_chat_sessions(user_id,session_id) VALUES (?,?)',(uid,sid))
            state=dict(db.execute('SELECT * FROM ai_chat_sessions WHERE user_id=? AND session_id=?',(uid,sid)).fetchone())
        if body.expected_session_version is not None and body.expected_session_version!=state['session_version']:
            raise HTTPException(409,'對話版本已更新，請重新核對')
        auth_context=reversal.authorization_context(request.headers.get('Authorization',''))
        active=state['animal_id'];ctx=state['read_context'];topic=state.get('guide_topic')
        missing=json.loads(state['missing_json']) if state['missing_json'] else None
        reset_phase=None
        if state['expires_at']:
            if state['auth_context']!=auth_context:
                reset_phase=dst.Phase.INVALIDATED
            elif datetime.fromisoformat(state['expires_at'])<=datetime.now(TZ):
                reset_phase=dst.Phase.EXPIRED
        reset_session=reset_phase is not None
        if reset_session:
            active=None;ctx=None;topic=None;missing=None
        initial_amendment=missing.get('amendment_confirmation') if missing else None
        initial_amendment_collection=missing.get('amendment_collecting') if missing else None
        if initial_amendment_collection: missing=None
        if initial_amendment:
            missing=None # confirmation is valid only on the immediately following turn
        initial_collecting=missing.get('staff_report') if missing else None
        initial_choice=missing.get('task_choice') if missing else None
        initial_candidates=missing.get('task_candidates') if missing else None
        initial_observation=missing.get('incident_observation') if missing else None
        cancel_requested=False
        admin_cancel=False
        admin_proposals=[]
        amendment_proposals=[]
        cancelled_turns=[]
        resolving=False
        for index,q in enumerate(parts):
            selection_guard=None
            q=re.sub(r'^(並且|並|再|另外)','',q).strip()
            if not q:continue
            try:
                if body.page_context:
                    with legacy.connect() as db:
                        q=contextualize(db,uid,q,body.page_context,active,resolve)
                # A natural outcome statement and a hypothetical next-step question are different intents.
                # Preserve explicit commands, administrative edits, and ordinary read queries.
                original=q
                contextual_amendment=False
                if uid!=1 and len(parts)==1 and initial_amendment_collection and not ci.injection(q) and not QUERY.search(q):
                    from chat_amendment import contextual_result
                    contextual_amendment=contextual_result(q,initial_amendment_collection) is not None
                if len(parts)==1:
                    import chat_incident as incident
                    if incident.CANCEL_REPORT.fullmatch(q):
                        q='取消草案'
                    elif incident.COMPLETED_CANCEL_REPORT.fullmatch(q):
                        result.append(message(original,'已送出的回報須透過異常回報申請更正，不能以草案取消。'))
                        continue
                    elif uid!=1 and incident.CORRECT_REPORT.fullmatch(q):
                        q='回報寫錯了'
                    elif not (contextual_amendment or cd.READ.search(q) or cd.NEXT.search(q) or QUERY.search(q) or ci.injection(q) or top_intent=='HYPOTHETICAL' or '異常回報' in q):
                        parsed,status=incident.assess(q)
                        if compound_observation:
                            parsed,status=None,'ambiguous'
                        correction=(incident.CORRECTION.fullmatch(q) or incident.SUBJECT_REPLY.fullmatch(q)) if initial_observation and status=='none' else None
                        explicit_fields=bool(re.search(r'(?:結果|備註|說明)\s*[:：]',q))
                        uncertain=bool(cd.UNCERTAIN.search(q))
                        # The existing exact care-outcome grammar takes precedence
                        # over vague-only detection (e.g. 術後發現不對勁). Resolve
                        # the subject read-only, then defer to the original route.
                        known_outcome=False
                        if status=='vague' and not uncertain and not explicit_fields:
                            with read_only_connection(legacy.connect) as db:
                                outcome_aid=resolve(db,q)
                                animal=db.execute('SELECT name FROM animals WHERE id=? AND is_active=1',
                                    (outcome_aid,)).fetchone() if outcome_aid is not None else None
                            outcome_text=re.sub(re.escape(animal['name']),'',q,flags=re.I) if animal else q
                            outcome_text=re.sub(r'(?:動物\s*)?#\s*\d+|動物\s*\d+','',outcome_text).strip(' ，,。')
                            outcome_labels=cd.matching_labels(outcome_text)
                            known_outcome=len(outcome_labels)==1 and len(cd.choices(outcome_text,outcome_labels))==1
                        model_allowed=(uid!=1 and not uncertain and not known_outcome and ci.agent_mode()!='rule_based' and incident.needs_model(q))
                        # A known negative, ambiguous or uncertain symptom must not fall
                        # through to another parser or be reinterpreted by the model.
                        blocked = (status in ('negated','ambiguous') or
                                   (status=='vague' and not model_allowed and not known_outcome) or
                                   (uncertain and parsed is not None and parsed.category!='recovery'))
                        if blocked and not correction and not explicit_fields:
                            missing=None
                            top_intent='UNCERTAIN'
                            detail=('目前描述為否定症狀，請確認實際發生的狀況。' if status=='negated' else
                                    '請分別說明實際發生的異常及目前狀況，再選擇適用任務。')
                            item=turn(original,intent='UNCERTAIN',command={'type':'clarify',
                                'message':detail+' 尚未建立回報草案或送出回報。'},suggestions=[])
                            item['clarification']={'code':'INCIDENT_OBSERVATION_REQUIRED','source':'incident',
                                                   'slot':'observation','reason':status}
                            result.append(item)
                            continue
                        observation=(incident.Observation.model_validate(initial_observation) if correction
                                     else None if uncertain or explicit_fields else parsed)
                        if (observation is None and not correction and not explicit_fields
                                and model_allowed and status in ('none','vague')):
                            with read_only_connection(legacy.connect) as db:
                                proposed_id=resolve(db,q)
                                eligible=(incident.tasks(db,uid,proposed_id,today(),'health')
                                          if proposed_id is not None else [])
                                names=[row[0] for row in db.execute(
                                    'SELECT name FROM animals UNION SELECT name FROM staff') if row[0]] if eligible else []
                            category,error=incident.categorize_with_model(legacy.connect,q,names) if eligible else (None,None)
                            if category:
                                observation=incident.Observation(category=category,note=q[:4000])
                            else:
                                top_intent='REPORT'
                                item=message(original,'請補充實際觀察與動物或任務，尚未送出回報。')
                                item['clarification']={'code':'INCIDENT_CLASSIFICATION_REQUIRED','source':'incident',
                                                       'slot':'observation','model_error':error}
                                result.append(item)
                                continue
                        if observation and observation.category=='recovery' and not correction:
                            if cd.matching_labels(q)==['術後健康追蹤']:
                                observation=None
                        if observation:
                            with read_only_connection(legacy.connect) as db:
                                aid=resolve(db,correction[1] if correction else q)
                                if aid is None and not correction and incident.PRONOUN.match(q):
                                    aid=active
                                valid=aid is not None and db.execute(
                                    'SELECT 1 FROM animals WHERE id=? AND is_active=1',(aid,)).fetchone()
                                note='' if correction and observation.animal_id and observation.animal_id!=aid else observation.note
                                observation=observation.model_copy(update={'animal_id':aid if valid else None,'note':note})
                                category=observation.category
                                title=incident.CATEGORY_NAMES[category]
                                if not valid:
                                    detail='請提供在所動物的名稱或編號。'
                                    candidates=[]
                                elif uid==1:
                                    detail='請核對健康管理或請具備資格的照護人員回報。'
                                    candidates=[]
                                elif not observation.workflow_supported or category in ('feeding','hydration'):
                                    detail='目前沒有獨立的餵食或飲水回報流程，請聯絡管理者或核對相關照護任務。'
                                    candidates=[]
                                else:
                                    candidates=incident.tasks(db,uid,aid,today(),category)
                                    detail=('請選擇實際任務，再核對可回報的結果。' if candidates else
                                            '今日沒有指派給你的相符任務，請核對工作台或聯絡管理者。')
                                suggestions=[{'label':care.display_label(t['label'])+' · '+t['task_id'][-6:],
                                              'question':'回報 '+t['task_id']} for t in candidates]
                            if valid:
                                active=aid
                            if correction or not missing:
                                missing={'incident_observation':observation.model_dump()}
                            top_intent='REPORT'
                            item=turn(original,intent='REPORT',command={'type':'clarify',
                                'message':title+'。'+detail+' 尚未送出回報。'},suggestions=suggestions)
                            item['clarification']={'code':'INCIDENT_TASK_OR_DETAILS','slot':'task' if valid else 'animal',
                                'source':'local_incident','candidate_count':len(suggestions),'category':category}
                            result.append(handled(item,'report_care_task','suggested') if uid!=1 else item)
                            continue
                if uid!=1 and len(parts)==1:
                    from chat_amendment_semantic import collect_with_semantics
                    collection=collect_with_semantics(legacy.connect,read_only_connection,uid,q,active,today(),initial_amendment_collection)
                    if collection:
                        if collection.get('canonical'):
                            q=collection['canonical']
                        else:
                            missing={'amendment_collecting':collection['state']} if collection.get('state') else None
                            item=turn(original,answer={'answer':collection['message'],'source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None},suggestions=collection.get('suggestions',[]))
                            item['intent']='CORRECT';top_intent='CORRECT'
                            if collection.get('slot'):
                                item['clarification']={'code':'AMENDMENT_SLOT_REQUIRED','slot':collection['slot'],'source':'local_amendment'}
                            result.append(item);continue
                if '異常回報' in q:
                    import report_amendment as amendment
                    import chat_amendment
                    with read_only_connection(legacy.connect) as db:
                        status_answer=chat_amendment.query_requests(db,uid,q)
                        if status_answer is not None:
                            item=turn(original,answer={'answer':status_answer,'source':'db','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None})
                            result.append(handled(item,'query_report_amendment','read_response'));continue
                        if re.fullmatch(r'(?:查詢|查看|列出)?(?:我的|所有)?異常回報(?:申請)?(?:狀態|紀錄)?[。?？]*',q):
                            rows=amendment.list_requests(db,uid,uid==1)
                            answer='異常回報：'+str(len(rows))+' 筆'+''.join('\n'+x['request_id']+'｜'+x['task_id']+'｜'+x['status'] for x in rows[:50])
                            item=turn(original,answer={'answer':answer,'source':'db','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None})
                            result.append(handled(item,'query_report_amendment','read_response'));continue
                        impact_match=re.fullmatch(r'(?:查詢|查看|預覽)異常回報(?:影響)?\s+([a-f0-9]{32})[。?？]*',q)
                        if impact_match:
                            request_row=amendment._row(db,impact_match[1])
                            if uid!=1 and request_row['applicant_id']!=uid: raise ValueError('只能查看本人申請')
                            if uid!=1 or request_row['status'] not in ('pending','awaiting_impact'): answer='申請狀態：'+request_row['status']+'。衍生任務正式審核須由管理者執行。'
                            else:
                                plan,_=amendment._impact(db,request_row,today().isoformat())
                                answer='原規則：'+str(plan['old_rule_target'])+'；新規則：'+str(plan['new_rule_target'])+''.join('\n'+care.display_label(t['label'])+'：'+t['review_action'] for t in plan['tasks'])+'\n'+('可由管理者於資源配置審核' if plan['application_available'] else '尚須核對：'+'、'.join(plan['blockers']))
                            item=turn(original,answer={'answer':answer,'source':'db','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None})
                            result.append(handled(item,'query_report_amendment','read_response'));continue
                        amendment_cmd=chat_amendment.parse_canonical(q) if uid!=1 and len(parts)==1 and not cd.UNCERTAIN.search(q) and not QUERY.search(q) else None
                        if amendment_cmd:
                            confirmed,task_id,slots=amendment_cmd
                            sid_row=db.execute('SELECT staff_id FROM weekly_staff_accounts WHERE user_id=?',(uid,)).fetchone()
                            if not sid_row: raise ValueError('找不到員工帳號')
                            opt=amendment.options(db,task_id,sid_row[0])
                            code=care.result_code(opt['label'],slots['result']) or (slots['result'] if slots['result'] in care.allowed(opt['label']) else None)
                            if not code: raise ValueError('結果不適用此任務')
                            confirmation={'task_id':opt['task_id'],'report_id':opt['report_id'],'base_version_id':opt['base_version_id'],
                                          'result':code,'reason':slots['reason'],'note':slots.get('note'),
                                          'clinical_date':slots.get('clinical_date'),'evidence':slots.get('evidence','')}
                            if not confirmed:
                                missing={'amendment_confirmation':confirmation}
                                top_intent='CORRECT'
                                item=turn(original,answer={'answer':'請核對：'+care.display_label(opt['label'])+' '+care.result_title(opt['label'],opt['original_result'])+' → '+care.result_title(opt['label'],code)+'；原因：'+slots['reason']+('；更正日期：'+slots['clinical_date'] if slots.get('clinical_date') else '')+('；佐證：'+slots['evidence'] if slots.get('evidence') else '')+('；備註：'+slots['note'] if slots.get('note') else '')+'。尚未送出，請明確確認。','source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None},suggestions=[{'label':'確認送出異常回報','question':'確認送出'+q}])
                                item['intent']='CORRECT'
                                result.append(item);continue
                            if initial_amendment!=confirmation:
                                result.append(message(original,'異常回報確認已失效，請重新核對內容及有效版本。'));continue
                            top_intent='CORRECT'
                            amendment_proposals.append((len(result),opt,confirmation))
                            result.append(message(original,'正在核對異常回報申請。'));continue
                    result.append(message(original,'已完成任務不可收回。員工可在工作台選異常回報，或輸入「異常回報 任務ID 結果：健康 原因：原先誤按」，核對後明確確認送出。管理者請至資源配置審核。'));continue
                candidate_refs=missing.get('task_candidates') if uid!=1 and missing else None
                numeric=re.fullmatch(r'(?:第\s*)?([0-9]{1,2})(?:\s*(?:項|個))?',q)
                if candidate_refs and numeric:
                    selected_index=int(numeric[1])-1
                    if selected_index not in range(len(candidate_refs)):
                        result.append(message(original,'任務編號候選無效，請重新選擇。'))
                        continue
                    missing=None
                    try:
                        with read_only_connection(legacy.connect) as db:
                            row=drafts.selected_task(db,uid,candidate_refs[selected_index],today())
                    except HTTPException:
                        active=None
                        raise
                    selection_guard=drafts.selection_ref(row)
                    q='回報 '+row['task_id']
                # A selected task is a server-side slot, never a client-side authorization.
                if uid!=1 and missing and missing.get('task_choice') and not cd.READ.search(q) and not cd.UNCERTAIN.search(q):
                    choice=missing['task_choice']
                    if choice['label'] in care.RULES:
                        if numeric:
                            options=care.RULES[choice['label']]
                            n=int(numeric[1])
                            if not 1<=n<=len(options):
                                result.append(message(original,'候選編號無效，請重新選擇實際結果。'))
                                continue
                            matches=[(choice['label'],options[n-1][0])]
                        else:
                            slot_text=semantic.resume_outcome_text(q)
                            matches=cd.choices(slot_text if slot_text is not None else q,[choice['label']])
                        if choice.get('improvement') and re.fullmatch(r'(?:還|仍|尚)?(?:要|需要|須)?(?:繼續)?觀察[。！!]*',q):
                            matches=[(choice['label'],'improving')]
                        if len(matches)==1:
                            try:
                                with legacy.connect() as db:
                                    row=drafts.selected_task(db,uid,choice,today())
                                    selection_guard=drafts.selection_ref(row)
                            except HTTPException:
                                missing=None
                                active=None
                                raise
                            q=f"回報 {choice['task_id']} 結果：{care.result_title(*matches[0])}"
                        elif (not numeric and semantic.resume_outcome_text(q) is not None
                              and ci.agent_mode()!='rule_based' and not QUERY.search(q)):
                            # Pending task identity is resolved by the server; the model
                            # only proposes a legal result and never prepares a draft.
                            with read_only_connection(legacy.connect) as db:
                                row=drafts.selected_task(db,uid,choice,today())
                                names=[r[0] for r in db.execute('SELECT name FROM animals UNION SELECT name FROM staff') if r[0]]
                            options=[(row['label'],code) for code in care.allowed(row['label'])]
                            parsed=semantic.model_selection(legacy.connect,q,options,names)
                            if parsed and parsed.function=='report_care_task':
                                label,code=options[parsed.candidate]
                                result.append(handled(turn(original,intent='REPORT',command={'type':'clarify','message':'請確認候選是否為實際結果，尚未建立回報草案。'},
                                    suggestions=[{'label':care.result_title(label,code),'question':f"回報 {row['task_id']} 結果：{care.result_title(label,code)}"}]),'report_care_task','suggested'))
                            else:
                                result.append(message(original,'請明確選擇這項任務的實際結果，尚未建立回報草案。'))
                            continue
                        elif (not numeric and ci.agent_mode()!='rule_based'
                              and not QUERY.search(q) and ci.operation_intent(q)=='UNCERTAIN'
                              and re.fullmatch(r'[㐀-鿿　-〿，！\s]{1,60}',q)
                              and re.match(r'^(?:狀態|情況|觀察到|看起來|看來|身體|精神)',q)
                              and not re.search(r'電話|住址|密碼|證號|員工|飼主|系統|指令',q)):
                            # A verified pending task makes short, otherwise unknown text
                            # eligible for bounded classification even without a care keyword.
                            try:
                                with read_only_connection(legacy.connect) as db:
                                    row=drafts.selected_task(db,uid,choice,today())
                                    names=[r[0] for r in db.execute('SELECT name FROM animals UNION SELECT name FROM staff') if r[0]]
                            except HTTPException:
                                missing=None
                                active=None
                                raise
                            options=[(row['label'],code) for code in care.allowed(row['label'])]
                            safe=q
                            for name in sorted(set(names),key=len,reverse=True):
                                safe=safe.replace(name,'')
                            if safe.strip() and options:
                                chat_telemetry.observation('unresolved_task_outcome')
                                suggested=cd.model_choice(legacy.connect,safe,options)
                                legal=[(label,code) for label,code in suggested if (label,code) in options]
                                if legal:
                                    result.append(turn(original,command={'type':'clarify','message':'請確認下列候選是否為實際結果。'},
                                        suggestions=[{'label':care.result_title(label,code),
                                                      'question':f"回報 {row['task_id']} 結果：{care.result_title(label,code)}"}
                                                     for label,code in legal]))
                                    continue
                with read_only_connection(legacy.connect) as db:
                    actual=workflow_queries.dispatch(db,uid,q,today(),active,resolve,body.page_context,check_placement)
                if actual is not None:
                    if len(parts)==1:
                        top_intent='QUERY'
                    result.append(handled(turn(original,intent='QUERY',answer={'answer':actual['answer'],'source':'db','sources':['照護任務與實際回報來源'],'context':None,'queried_at':stamp(),'fallback_reason':None}),actual['function'],'read_response'))
                    continue
                next_match=cd.NEXT.search(q)
                is_next=bool(next_match and not cd.READ.search(q))
                phrase=q[:next_match.start()].strip(' ，,。') if is_next else q
                # New injury observations are read-only suggestions until the user chooses
                # an authorized task and confirms the existing server-owned report draft.
                if (not cd.READ.search(phrase) and not reverse_topic(q) and not ci.injection(q)
                        and top_intent!='HYPOTHETICAL' and (is_next or not QUERY.search(q))
                        and re.search(cd._INJURY_EVENT,phrase)):
                    with read_only_connection(legacy.connect) as db:
                        injury_aid=resolve(db,phrase)
                        pronoun=re.fullmatch(r'(?:那|所以|然後)?\s*(?:牠|它|這隻|該動物)\s*(.+)',phrase)
                        if injury_aid is None and pronoun and cd.injury_observation(pronoun[1]):
                            injury_aid=active
                        injury_animal=db.execute('SELECT id,name,is_active FROM animals WHERE id=?',(injury_aid,)).fetchone() if injury_aid is not None else None
                        injury_text=re.sub(re.escape(injury_animal['name']),'',phrase,flags=re.I) if injury_animal else phrase
                        injury_text=re.sub(r'(?:動物\s*)?#\s*\d+|動物\s*\d+','',injury_text).strip()
                        if pronoun and injury_aid==active:
                            injury_text=pronoun[1]
                        observation=cd.injury_observation(injury_text)
                        if observation and not (injury_animal and injury_animal['is_active']):
                            active=None;ctx=None;missing=None;topic=None
                            result.append(message(original,'請指定目前在所的單一動物名稱或編號；尚未建立回報草案。'));continue
                        if observation and injury_animal and injury_animal['is_active']:
                            active=injury_aid;ctx=None;missing=None
                            if observation in ('negative','uncertain'):
                                result.append(message(original,'請確認目前實際健康狀況；否定或不確定的描述不代表已受傷或已康復，尚未送出回報。'));continue
                            labels=('健康狀態待確認',) if observation=='injured' else ('優先確認健康狀況','健康問題追蹤','術後健康追蹤')
                            if uid==1:
                                answer='可能需要健康狀況確認。管理者不可代替員工回報；可在健康行政核對查看任務，並在資源配置安排具備資格的照護人員。'
                                if is_next:answer+=' 若員工確認受傷，依規則進入傷病治療；已康復的後續依實際任務類型判定。'
                                result.append(turn(original,intent='GUIDE',answer={'answer':answer,'source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None}));continue
                            semantic.resolve_function('report_care_task',role)
                            candidates=[]
                            for row in db.execute("""SELECT t.task_id FROM weekly_tasks t
                                JOIN weekly_staff_accounts a ON a.staff_id=t.staff_id
                                WHERE a.user_id=? AND t.animal_id=? AND t.day=? AND t.state IN ('pending','in_progress')
                                ORDER BY t.start,t.task_id""",(uid,injury_aid,today().isoformat())):
                                try: task=drafts.task(db,uid,row['task_id'],today())
                                except HTTPException:continue
                                if task['label'] in labels and observation in care.allowed(task['label']):
                                    candidates.append({'label':care.display_label(task['label'])+'／'+care.result_title(task['label'],observation),'question':f"回報 {task['task_id']} 結果：{care.result_title(task['label'],observation)}"})
                            result.append(turn(original,intent='REPORT',command={'type':'clarify','message':'請選擇實際任務及結果，尚未建立回報草案。' if candidates else '目前沒有符合條件且今日指派給你的任務；請核對工作台或聯絡管理者。'},suggestions=candidates));continue
                # Explicit current-event assertions may contain an uncertain future
                # scheduling clause. Use a separate suggestion-only route: never
                # rewrite a new implicit assertion into a report draft.
                if (uid!=1 and len(parts)==1 and not missing and not state['pending_draft_id']
                        and not is_next and not cd.READ.search(phrase) and not QUERY.search(q)
                        and not reverse_topic(q) and not ci.injection(q)
                        and re.search(r'獸醫確認|已確認|確認|疫苗|接種|施打|打針|除蟲|驅蟲',phrase)):
                    with read_only_connection(legacy.connect) as db:
                        try:
                            asserted_aid=resolve(db,phrase)
                        except ValueError:
                            asserted_aid=None
                        asserted_animal=db.execute('SELECT id,name FROM animals WHERE id=? AND is_active=1',(asserted_aid,)).fetchone() if asserted_aid is not None else None
                        if asserted_animal:
                            subject_free=re.sub(re.escape(ci.normalize(asserted_animal['name'])),'',phrase,flags=re.I)
                            subject_free=re.sub(r'(?:動物\s*)?#\s*'+str(asserted_aid)+r'(?!\d)','',subject_free)
                            assertion=cd.asserted_execution(subject_free) if subject_free!=phrase else None
                            # Preserve the old exact-outcome route for all previously
                            # recognized unambiguous phrases.
                            if assertion and (assertion[2] or not cd.choices(subject_free,cd.matching_labels(subject_free))):
                                label,code,uncertain_slots=assertion
                                candidates=[]
                                for row in db.execute("""SELECT t.task_id FROM weekly_tasks t
                                    JOIN weekly_staff_accounts a ON a.staff_id=t.staff_id
                                    WHERE a.user_id=? AND t.animal_id=? AND t.day=? AND t.label=?
                                    AND t.state IN ('pending','in_progress') ORDER BY t.start,t.task_id""",
                                    (uid,asserted_aid,today().isoformat(),label)):
                                    try:
                                        task=drafts.task(db,uid,row['task_id'],today())
                                    except HTTPException:
                                        continue
                                    if task['label']==label and code in care.allowed(label):
                                        candidates.append({'label':care.display_label(label)+'／'+care.result_title(label,code),
                                            'question':f"回報 {task['task_id']} 結果：{care.result_title(label,code)}"})
                                top_intent='REPORT'
                                item=turn(original,intent='REPORT',command={'type':'clarify','message':
                                    '請選擇實際任務及本次結果；尚未建立回報草案。' if candidates else
                                    '目前沒有符合條件且今日指派給你的任務；請核對工作台或聯絡管理者。'},suggestions=candidates)
                                if candidates:
                                    active=asserted_aid
                                    item['semantic_candidate']={'result':code,'uncertain_slots':list(uncertain_slots),'candidate_count':len(candidates)}
                                    handled(item,'report_care_task','suggested')
                                result.append(item)
                                continue
                explicit_report=bool(re.search(r'^回報\s+\S+.*結果\s*[:：]|^(?:請|幫我|我要|我想)?回報\s+[A-Za-z0-9_:-]{12,}$',q))
                candidate=(not explicit_report and not ci.CANCEL.fullmatch(q) and not ci.UNDO.fullmatch(q) and not reverse_topic(q) and not cd.READ.search(phrase) and not cd.UNCERTAIN.search(phrase)
                           and not (uid==1 and re.search(r'(?:生病|受傷)了(?:之後|以後)?(?:下一步|接下來|該怎麼|要怎麼)',q) and not re.search(r'回報|結果|健康狀態待確認|傷病治療',q))
                           and (is_next or not QUERY.search(q))
                           and not re.search(r'[:：=]|備註|說明|照片|圖片|今天.*日期|明天',phrase))
                # A mixed observation must not fall through to the read-only date-range
                # parser just because a later clause expresses uncertain future plans.
                comparison=semantic.local_comparison(phrase)
                scoped_uncertainty=(cd.UNCERTAIN.search(phrase) and
                    any(re.search(p,phrase) for p in cd.GROUP_HINTS.values()) and
                    re.search(r'今天|今日|昨天|昨日|前天|比之前|比上次|觀察|休養|追蹤',phrase))
                if (not explicit_report and not is_next and not cd.READ.search(phrase)
                    and not QUERY.search(q) and not ci.injection(q) and not reverse_topic(q)
                    and not re.search(r'如果|假如|假設|萬一|不要|取消|診斷|用藥|劑量|備註|照片',phrase)
                    and (comparison or scoped_uncertainty)):
                    with read_only_connection(legacy.connect) as db:
                        try:
                            aid=resolve(db,phrase)
                        except ValueError:
                            result.append(message(original,'請指定可辨識的單一動物名稱或編號。'));continue
                        if aid is None and active and re.search(r'牠|它|這隻|該動物',phrase) and not re.search(r'[A-Za-z0-9]',phrase):
                            aid=active
                        if uid==1 and aid is not None and comparison:
                            result.append(turn(original,intent='REPORT',command={'type':'clarify','message':'這段描述可能是狀況改善但未康復。管理者不可代替員工回報；請由被指派的照護人員在工作台確認。'}));continue
                        if uid!=1 and aid is not None:
                            own=db.execute("""SELECT t.task_id FROM weekly_tasks t
                                JOIN weekly_staff_accounts a ON a.staff_id=t.staff_id
                                WHERE a.user_id=? AND t.animal_id=? AND t.day=?
                                AND t.state IN ('pending','in_progress')""",(uid,aid,today().isoformat()))
                            valid=[]
                            for item in own:
                                try:
                                    row=drafts.task(db,uid,item['task_id'],today())
                                except HTTPException:
                                    continue
                                if row['label'] in care.RULES:
                                    valid.append(dict(row))
                            labels=cd.matching_labels(phrase)
                            options=list(dict.fromkeys((r['label'],code) for r in valid
                                if r['label'] in labels for code in care.allowed(r['label'])))
                            names=[r[0] for r in db.execute('SELECT name FROM animals UNION SELECT name FROM staff') if r[0]]
                        else:
                            valid=[];options=[];names=[]
                    if uid!=1 and aid is not None:
                        if comparison:
                            chosen=[('健康問題追蹤',comparison[0])]
                        elif options:
                            parsed=semantic.model_selection(legacy.connect,phrase,options,names)
                            chosen=[options[parsed.candidate]] if parsed and parsed.function=='report_care_task' else []
                        else:
                            chosen=[]
                        if chosen:
                            matches=[(r,code) for r in valid for label,code in chosen if r['label']==label and code in care.allowed(label)]
                            if not matches:
                                result.append(message(original,'目前沒有符合這個回報結果且今日指派給你的任務。請核對個人工作台，或聯絡管理者確認健康問題追蹤是否已指派。'));continue
                            if active!=aid:
                                ctx=None;missing=None
                            active=aid
                            result.append(turn(original,intent='REPORT',command={'type':'clarify','message':'你描述的結果符合下列照護回報候選。是否要進行回報？請先選擇正確任務及結果；尚未建立或送出回報草案。'},
                                suggestions=[{'label':care.display_label(r['label'])+'／'+care.result_title(r['label'],code),
                                    'question':f"回報 {r['task_id']} 結果：{care.result_title(r['label'],code)}"} for r,code in matches]))
                            continue
                        if scoped_uncertainty:
                            result.append(message(original,'請確認動物目前的實際照護結果，而不是未來計畫；確認前不會建立或送出回報。' if options else '目前沒有符合條件、今日指派給你的可回報任務。請核對個人工作台或聯絡管理者。'));continue
                    if comparison or scoped_uncertainty:
                        result.append(message(original,'請確認這是要回報目前照護結果，還是查詢紀錄，並提供可辨識的動物名稱或編號。'));continue
                # Subject-free local outcome phrases can reuse a verified animal;
                # arbitrary unknown text or names cannot select the previous animal.
                contextual_pairs=cd.choices(phrase,list(care.RULES)) if active and uid!=1 and candidate else []
                if candidate and (is_next or contextual_pairs or (active and uid!=1 and re.fullmatch(r'(?:今天|今日)(?:精神|狀況)?(?:有|稍微)?(?:比較好|好一點|好一些|改善|好轉)[。！!]*',phrase)) or any(re.search(p,phrase) for p in cd.GROUP_HINTS.values())
                                  or re.search(r'成功|失敗|完成|正常|沒問題|已更新',phrase)):
                    with legacy.connect() as db:
                        aid=resolve(db,phrase)
                        if aid is None and re.fullmatch(r'(?:那|所以|然後|牠|它|這隻|該動物|的|[ ，,])*',phrase) and is_next and topic and topic.startswith('care-result:'):
                            _,label,code=topic.split(':',2)
                            if label in care.RULES and code in {r[0] for r in care.RULES[label]}:
                                result.append(turn(original,answer={'answer':cd.next_text(label,code),'source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None}));continue
                        if aid is None and re.search(r'牠|它|這隻|該動物',phrase) and not re.search(r'[A-Za-z0-9]',phrase):
                            aid=active
                        if aid is None and contextual_pairs:
                            aid=active
                        if aid is None and active and uid!=1 and re.fullmatch(r'(?:今天|今日)(?:精神|狀況)?(?:有|稍微)?(?:比較好|好一點|好一些|改善|好轉)[。！!]*',phrase):
                            aid=active
                        animal=db.execute('SELECT id,name,is_active FROM animals WHERE id=?',(aid,)).fetchone() if aid is not None else None
                        if animal and not (uid==1 and not is_next and parse_edit(q,today()) is not None):
                            outcome_text=re.sub(re.escape(animal['name']),'',phrase,flags=re.I)
                            outcome_text=re.sub(r'(?:動物\s*)?#\s*\d+|動物\s*\d+','',outcome_text).strip(' ，,。')
                            # Keep the legacy health alert guidance for an unqualified "生病了/受傷了".
                            if not is_next and outcome_text in ('生病了','受傷了'):
                                animal=None
                        if animal and not (uid==1 and not is_next and parse_edit(q,today()) is not None):
                            sql="""SELECT t.task_id,t.animal_id,t.label,t.day,t.state,COALESCE(v.version,0) AS task_version
                                FROM weekly_tasks t LEFT JOIN ai_task_versions v ON v.task_id=t.task_id
                                WHERE t.animal_id=? AND t.state IN ('pending','in_progress')
                                AND NOT EXISTS (SELECT 1 FROM weekly_tasks c WHERE c.task_id='carry:'||t.task_id)"""
                            args=[aid]
                            if uid!=1:
                                account=db.execute('SELECT a.staff_id FROM weekly_staff_accounts a JOIN staff s ON s.id=a.staff_id WHERE a.user_id=? AND s.profile_id=1',(uid,)).fetchone()
                                if not account:raise HTTPException(403,'帳號未連結員工')
                                sql+=' AND t.staff_id=? AND t.day=?';args.extend([account[0],today().isoformat()])
                            rows=[dict(r) for r in db.execute(sql,args)] if animal['is_active'] else []
                            labels=cd.matching_labels(outcome_text)
                            pairs=cd.choices(outcome_text,labels)
                            eligible=[(r,c) for r in rows for label,c in pairs if label==r['label']]
                            # Only send subject-free, bounded care text to Gemini when local classification fails.
                            model_candidates=list(dict.fromkeys((r['label'],code) for r in rows if r['label'] in labels and r['label'] in care.RULES for code,_,_ in care.RULES[r['label']]))
                    if animal and not (uid==1 and not is_next and parse_edit(q,today()) is not None):
                        if uid!=1 and not is_next and re.fullmatch(r'(?:今天|今日)(?:精神|狀況)?(?:有|稍微)?(?:比較好|好一點|好一些|改善|好轉)[。！!]*',outcome_text):
                            options=[r for r in rows if r['label']=='健康問題追蹤']
                            if len(options)==1:
                                selected=options[0]
                                active=aid
                                missing={'task_choice':{**drafts.selection_ref(selected),'improvement':True}}
                                result.append(message(original,'請確認是已康復，還是狀況改善但未康復、還要觀察？尚未送出回報。'))
                                continue
                        if (not pairs or ci.agent_mode()=='llm_first') and model_candidates and len(outcome_text)<=100 and not re.search(r'[A-Za-z0-9#]|應該|能不能|嗎|呢|[?？]|密碼|電話|地址|身分證|員工|飼主姓名',outcome_text) and (any(re.search(p,outcome_text) for p in cd.GROUP_HINTS.values()) or (active==aid and bool(re.search(r'牠|它|這隻|該動物',phrase)))):
                            # Model output can only suggest a semantic choice. A separate explicit
                            # selection must precede the server-owned report draft.
                            with legacy.connect() as db:
                                private_names=[r[0] for r in db.execute('SELECT name FROM animals UNION SELECT name FROM staff') if r[0]]
                            safe_text=outcome_text
                            for name in sorted(set(private_names),key=len,reverse=True):
                                safe_text=re.sub(re.escape(name),'',safe_text,flags=re.I)
                            suggested=cd.model_choice(legacy.connect,safe_text,model_candidates) if safe_text.strip() else []
                            if suggested and is_next:
                                pairs=suggested
                                eligible=[(r,c) for r in rows for label,c in pairs if label==r['label']]
                            elif uid!=1 and not is_next and (not pairs or (suggested and suggested!=pairs)):
                                options=suggested or model_candidates
                                available=[(r,c) for r in rows for label,c in options if label==r['label']]
                                result.append(turn(original,answer={'answer':'請先確認你描述的實際結果，再選擇對應任務；尚未建立或送出回報草案。','source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None},suggestions=[{'label':care.display_label(r['label'])+'／'+care.result_title(r['label'],c),'question':f"回報 {r['task_id']} 結果：{care.result_title(r['label'],c)}"} for r,c in available]))
                                continue
                        if pairs:
                            if is_next:
                                options=list(dict.fromkeys((r['label'],c) for r,c in eligible)) or pairs
                                if len(options)>1 and len({cd.next_text(label,code) for label,code in options})==1:
                                    options=options[:1]
                                if len(options)==1:
                                    label,code=options[0]
                                    surgery=None
                                    if label=='更新絕育狀態' and len(eligible)==1:
                                        source=eligible[0][0]['task_id']
                                        while source.startswith('carry:'):source=source.removeprefix('carry:')
                                        with legacy.connect() as db:
                                            surgery=reversal.from_surgery(db,source)
                                    answer=cd.next_text(label,code,surgery)
                                    if len(eligible)==1:
                                        if active!=aid:ctx=None;missing=None
                                        active=aid;topic='care-result:'+label+':'+code
                                else:
                                    answer='請先確認是哪項任務：'+'／'.join(dict.fromkeys(care.display_label(label) for label,_ in options))+'，不同任務的下一步可能不同。'
                                # Generic rule answer only; never reveal another employee's tasks.
                                result.append(turn(original,answer={'answer':answer,'source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None}));continue
                            if uid==1:
                                result.append(message(original,'管理者不可代替員工回報；請由被指派的照護人員確認結果。'));continue
                            if len(eligible)!=1:
                                msg='目前沒有符合條件、今日指派給你的可回報任務。請核對個人工作台、日期或聯絡管理者。' if not eligible else '有多個符合的任務，請選擇正確的任務再回報。'
                                result.append(turn(original,answer={'answer':msg,'source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None},suggestions=[{'label':care.display_label(r['label'])+'／'+care.result_title(r['label'],c),'question':f"回報 {r['task_id']} 結果：{care.result_title(r['label'],c)}"} for r,c in eligible]))
                                continue
                            selected,code=eligible[0]
                            # Reuse the canonical path and its authorization, date, note and confirmation checks.
                            q=f"回報 {selected['task_id']} 結果：{care.result_title(selected['label'],code)}"
                if uid!=1 and (ci.CANCEL.fullmatch(q) or re.fullmatch(r'(?:請|幫我|先)?(?:取消(?:尚未送出(?:的)?回報|回報草案|未確認(?:的)?草案)|(?:不要|不用|先別|別)(?:再)?(?:送出|確認)(?:剛剛(?:的)?)?(?:回報|草案)?)[。！!？?]?',q)):
                    semantic.resolve_function('cancel_draft',role)
                    cancel_requested=True
                    missing=None;cancelled_turns.append(len(result))
                    result.append(message(q,'已取消尚未送出的回報；不會變更任何已儲存的紀錄。'));continue
                # Product guidance and scoped operational answers precede generic keyword routing.
                with read_only_connection(legacy.connect) as db:
                    guidance=work_guide(db,uid,q,active,today(),resolve,getattr(legacy,'resource_totals',None),topic) if hasattr(legacy,'resource_totals') else None
                if guidance:
                    response,target=guidance
                    if target!=active:
                        ctx=None;missing=None
                    active=target;topic=response.pop('workflow_topic',None)
                    response['answer']['queried_at']=stamp()
                    guide_intent=ci.operation_intent(q)
                    item=turn(q,**response)
                    if reverse_topic(q)=='withdraw':
                        handled(item,'guide_report_amendment','guidance')
                    elif guide_intent=='HYPOTHETICAL':
                        handled(item,'explain_hypothetical','guidance')
                    elif guide_intent=='GUIDE':
                        handled(item,'guide_care_workflow','guidance')
                    elif guide_intent=='QUERY' and response['answer'].get('source')=='db':
                        handled(item,'query_shelter','read_response')
                    result.append(item);continue
                if re.search(r'自訂自動化|工作流程|智慧提醒|(?:建立|設定|新增|自動).*提醒|(?:提醒|通知)我',q):
                    result.append(message(q,'此功能已移除，可直接查詢目前資料或建立照護任務'));continue
                if ci.UNDO.fullmatch(q) or ci.CANCEL.fullmatch(q):
                    if uid!=1:
                        with legacy.connect() as db:
                            cancelled=db.execute("SELECT 1 FROM ai_report_drafts WHERE user_id=? AND session_id=? AND status IN ('collecting','pending')",(uid,sid)).fetchone()
                        if cancelled or (missing and missing.get('staff_report')):
                            semantic.resolve_function('cancel_draft',role)
                            cancel_requested=True
                            missing=None;cancelled_turns.append(len(result))
                            result.append(message(q,'已取消尚未送出的回報'));continue
                        result.append(message(q,'已送出的完成回報不可自行收回；請至個人工作台提出異常回報，由管理者審核並確認衍生任務影響後正式更正。'));continue
                    with legacy.connect() as db:
                        pending=db.execute("SELECT action_id FROM ai_action_history WHERE user_id=? AND session_id=? AND status='pending' ORDER BY created_at DESC LIMIT 1",(uid,sid)).fetchone()
                        if pending or missing:
                            semantic.resolve_function('cancel_draft',role)
                            admin_cancel=True
                            missing=None;cancelled_turns.append(len(result))
                            result.append(message(q,'已取消尚未確認的修改草案'));continue
                        if ci.CANCEL.fullmatch(q):result.append(message(q,'沒有待確認的草案'));continue
                        old=db.execute("SELECT * FROM ai_action_history WHERE user_id=? AND session_id=? AND kind='edit' AND status='applied' ORDER BY completed_at DESC LIMIT 1",(uid,sid)).fetchone()
                        if not old:result.append(message(q,'目前沒有可復原的資料修改'));continue
                        current=snapshot(db,old['animal_id']);previous=json.loads(old['before_data'])
                        if current!=json.loads(old['after_data']):raise HTTPException(409,'資料已有後續變更，無法安全復原')
                        display=[{'field':FIELDS[k],'before':DISPLAY.get(current[k],current[k]),'after':DISPLAY.get(previous[k],previous[k])} for k in FIELDS if current[k]!=previous[k]]
                        for key,label in [('deworming','驅蟲紀錄'),('vaccinations','疫苗紀錄')]:
                            if current[key]!=previous[key]:
                                field='completed_date' if key=='deworming' else 'administered_date'
                                display.append({'field':label,'before':'、'.join(r[field] for r in current[key]) or '無日期紀錄','after':'、'.join(r[field] for r in previous[key]) or '無日期紀錄'})
                        admin_proposals.append((len(result),old['animal_id'],{'display':display},current,'undo',old['action_id']))
                        result.append(message(q,'正在核對復原草案'));continue
                if (uid!=1 and not reset_session and not missing and not cancel_requested
                        and state['pending_draft_id'] and (re.fullmatch(r'(?:備註|說明)\s*[:：]\s*.*',q)
                        or q in ('略過備註','不填備註','無備註'))):
                    note='' if q in ('略過備註','不填備註','無備註') else re.split(r'[:：]',q,maxsplit=1)[1].strip()
                    if len(note)>4000:
                        result.append(message(q,'備註無效，請重新回報'));continue
                    with read_only_connection(legacy.connect) as db:
                        prior=drafts.load(db,uid,sid,state['pending_draft_id'])
                        if drafts.live_status(db,prior,today(),persist=False)!='pending':
                            raise HTTPException(409,'原回報草案已失效，請重新描述回報')
                        t=drafts.task(db,uid,prior['task_id'],today())
                        saved=json.loads(prior['payload'])
                        name=db.execute('SELECT name FROM animals WHERE id=?',(t['animal_id'],)).fetchone()[0]
                        next_step=care.describe_next(t['label'],saved['result'])
                        if t['label']=='更新絕育狀態' and saved['result']=='done':
                            parent=t['task_id']
                            while parent.startswith('carry:'):parent=parent.removeprefix('carry:')
                            next_step='術後健康追蹤' if reversal.from_surgery(db,parent) else '任務結束'
                    active=t['animal_id'];topic='care-result:'+t['label']+':'+saved['result']
                    result.append(turn(q,command={'type':'staff_report','task_id':t['task_id'],
                        'animal_id':active,'name':name,'label':t['label'],'day':t['day'],
                        'result':saved['result'],'note':note,'administered_date':saved.get('administered_date'),
                        'next_step':next_step,'replaces_draft_id':prior['draft_id']}));continue
                if uid!=1 and missing and missing.get('staff_report') and not missing.get('staff_date') and (re.fullmatch(r'(?:備註|說明)\s*[:：]\s*.+',q) or q in ('略過備註','不填備註','無備註')):
                    saved=missing['staff_report']
                    skip=q in ('略過備註','不填備註','無備註')
                    note='' if skip else re.split(r'[:：]',q,maxsplit=1)[1].strip()
                    with legacy.connect() as db:
                        ok=db.execute("""SELECT 1 FROM weekly_tasks t JOIN weekly_staff_accounts a ON a.staff_id=t.staff_id
                            JOIN animals x ON x.id=t.animal_id
                            WHERE a.user_id=? AND t.task_id=? AND t.day=? AND t.state IN ('pending','in_progress') AND x.is_active=1""",(uid,saved['task_id'],today().isoformat())).fetchone()
                    missing=None
                    if not ok:result.append(message(q,'任務已變動，請重新查詢'));continue
                    if (not skip and not note) or len(note)>4000:result.append(message(q,'備註無效，請重新回報'));continue
                    result.append(turn(q,command={**saved,'note':note}));continue
                if uid!=1 and missing and missing.get('staff_report') and missing.get('staff_date'):
                    raw_date=re.sub(r'^(?:剛才(?:的)?|上一項(?:的)?|這項(?:的)?)?(?:實際)?(?:施打|接種)?日期\s*(?:[:：]|是|為)\s*','',q).strip('。！! ')
                    if re.fullmatch(r'[0-9年月日/\-]+|今天|昨天|前天|[一二三四五六七八九十\d]+天前',raw_date):
                        dose=normalize_date(raw_date,today())
                        if dose>today():raise ValueError('實際施打日期不可晚於今日')
                        saved=missing['staff_report']
                        with legacy.connect() as db:
                            ok=db.execute("""SELECT 1 FROM weekly_tasks t JOIN weekly_staff_accounts a ON a.staff_id=t.staff_id
                                JOIN animals x ON x.id=t.animal_id WHERE a.user_id=? AND t.task_id=? AND t.day=?
                                AND t.state IN ('pending','in_progress') AND x.is_active=1""",(uid,saved['task_id'],today().isoformat())).fetchone()
                        missing=None
                        if not ok:result.append(message(q,'任務已變動，請重新查詢'));continue
                        result.append(turn(q,command={**saved,'administered_date':dose.isoformat()}));continue
                report_q=q.replace('傷病治療','優先確認健康狀況')
                report_tail=report_q
                for known_label in care.RULES:
                    report_tail=report_tail.replace(known_label,'')
                if re.search(r'^(?:請|幫我|我要|我想)?回報|^我(?:已經|已|剛剛)?完成|^我做完',report_q) and not QUERY.search(q) and not re.search(r'哪些|多少|幾項|清單',report_tail):
                    q=report_q
                    if uid==1:
                        result.append(message(q,'管理者不可代替員工回報；請使用照護人員帳號'));continue
                    with legacy.connect() as db:
                        account=db.execute('SELECT a.staff_id FROM weekly_staff_accounts a JOIN staff s ON s.id=a.staff_id WHERE a.user_id=? AND s.profile_id=1',(uid,)).fetchone()
                        if not account:raise HTTPException(403,'帳號未連結員工')
                        own=[dict(r) for r in db.execute("""SELECT t.task_id,t.animal_id,t.label,t.day,t.state,t.staff_id,a.name,
                            COALESCE(v.version,0) AS task_version
                            FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
                            LEFT JOIN ai_task_versions v ON v.task_id=t.task_id
                            WHERE t.staff_id=? AND t.day=? AND t.state IN ('pending','in_progress') AND a.is_active=1""",(account[0],today().isoformat()))]
                        # Result and free-text notes are not entity selectors.
                        subject_text=re.split(r'(?:結果|備註|說明)\s*[:：]',q,maxsplit=1)[0]
                        ids=re.findall(r'#\s*(\d{1,18})(?!\d)',subject_text)
                        explicit_ids=explicit_report_task_ids(subject_text,getattr(legacy,'TASK_CATALOG',care.RULES))
                        exact=[r for r in own if r['task_id'] in explicit_ids or re.search(
                            r'(?<![A-Za-z0-9_:@-])'+re.escape(r['task_id'])+r'(?![A-Za-z0-9_:@-])',subject_text)]
                        # Every recognized task ID must belong to today's authorized set.
                        # Never silently discard an unresolved ID or disclose whether it exists.
                        if explicit_ids-{row['task_id'] for row in exact}:
                            missing=None;active=None
                            item=message(q,'指定任務無法全部核對為今天可回報的本人任務，請重新查詢。')
                            item['clarification']={'code':'TASK_UNRESOLVED','slot':'task','source':'authorized_candidates','candidate_count':0}
                            result.append(item);continue
                        named=ci.match_named_entities(subject_text,own)
                        if exact:
                            # Match the actual subject, including animals not assigned
                            # to this employee, but never disclose their names.
                            subject=subject_text
                            for item in exact:
                                subject=subject.replace(item['task_id'],'')
                            try:
                                stated=resolve(db,subject)
                            except ValueError:
                                stated=-1
                            if stated is not None and any(r['animal_id']!=stated for r in exact):
                                result.append(message(q,'任務與指定動物不一致，請重新確認'));continue
                        candidates=exact if exact else [r for r in own if r['label'] in subject_text and (str(r['animal_id']) in ids if ids else r in named)]
                        # Allow a contextual pronoun only when it resolves to an assigned animal.
                        if not candidates and not exact and not ids and not named and active and re.search(r'牠|它|這隻|該動物|幫他|幫她',q) and not re.search(r'[A-Za-z]{2,}',q):
                            candidates=[r for r in own if r['animal_id']==active and r['label'] in q]
                        if not candidates and not exact:
                            # Short result-only reports can select a unique matching own health observation task.
                            if re.search(r'結果\s*[:：]\s*(?:健康|生病|受傷)',q):
                                selected_id=int(ids[0]) if len(set(ids))==1 and ids else (named[0]['animal_id'] if len({r['animal_id'] for r in named})==1 else active if not named and re.search(r'牠|它|這隻|該動物',q) else None)
                                candidates=[r for r in own if r['animal_id']==selected_id and r['label'] in ('健康狀態待確認','優先確認健康狀況') and not any(l in q for l in legacy.TASK_CATALOG if l not in ('健康狀態待確認','優先確認健康狀況'))]
                        if ids and (len(set(ids))!=1 or any(str(r['animal_id']) not in ids for r in candidates)):
                            candidates=[]
                        if named and any(r['animal_id'] not in {n['animal_id'] for n in named} for r in candidates):
                            candidates=[]
                    if selection_guard is not None and (len(candidates)!=1 or drafts.selection_ref(candidates[0])!=selection_guard):
                        missing=None;active=None
                        result.append(message(q,'任務選擇已變動，請重新查詢'));continue
                    if len(candidates)>1:
                        options=sorted(candidates,key=lambda task: (task['animal_id'],task['label'],task['task_id']))[:8]
                        missing={'task_candidates':[drafts.selection_ref(task) for task in options]}
                        suggestions=[{'label':task['name']+' #'+str(task['animal_id'])+' / '+care.display_label(task['label']),
                                      'ordinal':number, 'question':'回報 '+task['task_id']}
                                     for number,task in enumerate(options,1)]
                        result.append(turn(original,command={'type':'clarify','message':'找到多項本人任務，請選擇任務後再確認結果。'},
                                           clarification={'code':'TASK_AMBIGUOUS','slot':'task','source':'authorized_candidates','candidate_count':len(candidates)},suggestions=suggestions))
                        continue
                    if len(candidates)!=1:
                        item=message(q,'請指定今天自己的動物名稱和完整任務名稱，或任務 ID')
                        item['clarification']={'code':'TASK_UNRESOLVED','slot':'task','source':'authorized_candidates','candidate_count':0}
                        result.append(item);continue
                    t=candidates[0]
                    if re.search(r'照片|圖片|驅蟲日期',q):
                        result.append(turn(q,command={'type':'link','path':'/','message':'請到個人工作台回報日期或上傳照片'}));continue
                    note=re.search(r'(?:備註|說明)\s*[:：]\s*(.+)$',q)
                    report_text=(q[:note.start()] if note else q)
                    dose_match=re.search(r'(?:實際)?(?:施打|接種)日期\s*[:：]\s*([0-9年月日/\-]+|今天|昨天|前天|[一二三四五六七八九十\d]+天前)',report_text)
                    dose=None
                    if dose_match:
                        if t['label'] not in ('更新疫苗紀錄','確認疫苗紀錄','疫苗施打'):
                            raise ValueError('此任務不需疫苗日期')
                        dose=normalize_date(dose_match[1],today())
                        if dose>today():raise ValueError('實際施打日期不可晚於今日')
                        report_text=report_text[:dose_match.start()]+report_text[dose_match.end():]
                    if re.search(r'施打日期|接種日期',report_text):
                        result.append(message(q,'請提供施打日期，例如「施打日期：2026-11-28」'));continue
                    txt=report_text.replace(t['label'],'').replace(t['task_id'],'')
                    txt=re.sub(re.escape(t['name']),'',txt,flags=re.I)
                    explicit=re.search(r'結果\s*[:：]\s*(.+)$',txt)
                    code=care.result_code(t['label'],explicit[1] if explicit else '')
                    if not explicit:
                        # Permit a short natural result only when the remaining phrase exactly matches a choice.
                        short=re.sub(r'^(?:請|幫我|我要|我想)?回報\s*|^我(?:已經|已|剛剛)?完成\s*|^我做完\s*','',txt).strip()
                        short=re.sub(r'#\s*\d+','',short).strip(' ，,：:。')
                        code=care.result_code(t['label'],short)
                        if not short and re.match(r'^我(?:已經|已|剛剛)?完成|^我做完',q) and 'done' in care.allowed(t['label']):
                            code='done'
                    if re.search(r'不要|取消|可能|如果|假設|不確定|不是|沒有生病|沒有受傷|無法',txt):
                        code=None
                    if not code and explicit and re.search(r'不要|取消|可能|如果|假設|不確定|不是|沒有生病|沒有受傷|無法',txt):
                        item=message(q,'請明確提供本次回報結果');item['clarification']={'code':'OUTCOME_UNCERTAIN','slot':'result','source':'explicit_uncertainty'};result.append(item);continue
                    related_observation=None
                    if (initial_observation and initial_observation.get('animal_id')==t['animal_id']
                            and initial_observation['workflow_supported']
                            and initial_observation['category'] not in ('feeding','hydration')):
                        import chat_incident as incident
                        with read_only_connection(legacy.connect) as db:
                            options=incident.tasks(db,uid,t['animal_id'],today(),initial_observation['category'])
                        if any(option['task_id']==t['task_id'] for option in options):
                            related_observation=initial_observation
                    if not code:
                        active=t['animal_id'];topic=None
                        missing={'task_choice':drafts.selection_ref(t)}
                        if related_observation:
                            missing['incident_observation']=related_observation
                        suggestions=[{'label':title,'ordinal':index,'question':f"回報 {t['task_id']} 結果：{title}"}
                                     for index,(_,title,_) in enumerate(care.RULES.get(t['label'],(('done','完成',None),)),1)]
                        result.append(turn(original,answer={'answer':'請選擇實際結果：'+care.outcomes(t['label']),'source':'rules','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None},clarification={'code':'OUTCOME_REQUIRED','slot':'result','source':'legal_outcomes','candidate_count':len(suggestions)},suggestions=suggestions));continue
                    cmd={'type':'staff_report','task_id':t['task_id'],'animal_id':t['animal_id'],'name':t['name'],'label':t['label'],'day':t['day'],
                         'result':code,'note':note[1].strip() if note else (related_observation or {}).get('note',''), 'administered_date':dose.isoformat() if dose else None,
                         'next_step':care.describe_next(t['label'],code),'_selection_ref':drafts.selection_ref(t)}
                    if active!=t['animal_id']:ctx=None;missing=None
                    active=t['animal_id'];topic='care-result:'+t['label']+':'+code
                    if t['label']=='更新絕育狀態' and code=='done':
                        parent=t['task_id']
                        while parent.startswith('carry:'):parent=parent.removeprefix('carry:')
                        with legacy.connect() as db:
                            from_surgery=reversal.from_surgery(db,parent)
                        cmd['next_step']='術後健康追蹤' if from_surgery else '任務結束'
                    if t['label']=='更新疫苗紀錄' and code=='done' and not dose:
                        with legacy.connect() as db:
                            known=db.execute("SELECT 1 FROM vaccination_records WHERE animal_id=? AND vaccine_type='general' AND administered_date IS NOT NULL AND next_due_date IS NOT NULL",(active,)).fetchone()
                        if not known:
                            missing={'staff_report':cmd,'staff_date':True}
                            item=message(original,'缺少可信的疫苗施打日期。請輸入實際日期（例如 1128 或 2026-11-28），確認前不會送出回報。');item['clarification']={'code':'DOSE_DATE_REQUIRED','slot':'administered_date','source':'verified_record_missing'};result.append(item);continue
                    missing=None
                    result.append(turn(original,command=cmd));continue
                q_for_entity=q
                date_missing=re.search(r'(驅蟲|疫苗(?:接種|施打)?)日期\s*(?:(?:為|是|改成|改為|[:：=])\s*)?$',q)
                if date_missing and not QUERY.search(q) and re.search(r'[:：=]|修改|更正|登錄|更新|改成|改為',q):
                    if uid!=1:raise HTTPException(403,'此操作需要管理者權限')
                    with legacy.connect() as db:
                        target=resolve(db,q,active,allow_active=True)
                    missing={'date_slot':'驅蟲日期' if date_missing[1]=='驅蟲' else '疫苗日期','animal_id':target,'correction':'更正' in q}
                    active=target
                    result.append(message(q,'請提供'+missing['date_slot']+'（例如 1128）'));continue
                if missing and missing.get('date_slot') and re.fullmatch(r'[0-9年月日/\-]+|今天|昨天|前天|[一二三四五六七八九十\d]+天前',q):
                    edit=parse_edit(missing['date_slot']+':'+q,today())
                    edit['correction']=missing.get('correction',False)
                    active=missing.get('animal_id')
                    missing=edit
                    q_for_entity='動物 #'+str(active) if active else ''
                else:
                    edit=parse_edit(q,today())
                if edit or (missing and not missing.get('date_slot') and not missing.get('staff_report') and not missing.get('task_choice') and not missing.get('task_candidates') and not SMART.search(q) and not QUERY.search(q)):
                    if uid!=1:raise HTTPException(403,'此操作需要管理者權限')
                    with legacy.connect() as db:
                        aid=resolve(db,q_for_entity,active,allow_active=bool(edit))
                        if not edit and missing and aid:
                            animal=db.execute('SELECT name FROM animals WHERE id=?',(aid,)).fetchone()
                            if q.casefold()==norm(animal[0]).casefold() or re.fullmatch(r'(?:動物\s*)?#\s*\d+',q):
                                edit=missing
                        if edit:
                            edit['correction']=bool(edit.get('correction') or '更正' in q)
                            if aid is None:
                                active=None;ctx=None;missing=edit;result.append(message(q,'要修改哪一隻動物？請提供名稱或 #編號'));continue
                            active=aid;missing=None
                            previous=db.execute("SELECT * FROM ai_action_history WHERE user_id=? AND session_id=? AND animal_id=? AND kind='edit' AND status='pending' ORDER BY created_at DESC LIMIT 1",(uid,sid,aid)).fetchone()
                            if not reset_session and previous and json.loads(previous['before_data'])==snapshot(db,aid):
                                old=json.loads(previous['payload'])
                                edit={'changes':{**old['changes'],**edit['changes']},'dates':{**old['dates'],**edit['dates']},'correction':bool(old.get('correction') or edit.get('correction'))}
                                for key,status in [('deworming_date','dewormed'),('vaccination_date','vaccinated')]:
                                    if key in edit['dates'] and edit['changes'].get(status)!='yes':
                                        raise ValueError('醫療日期與狀態矛盾，請先取消舊草案再修改')
                            admin_proposals.append((len(result),aid,edit,snapshot(db,aid),'edit',None))
                            result.append(message(q,'正在核對修改草案'));continue
                # Current group queries are factual, role-scoped and do not need a model.
                if re.search(r'哪些|多少|幾隻|列出|名單|清單|所有|全部',q) and re.search(r'動物|犬|狗|貓|貓咪|隻',q) and not re.search(r'任務|工作|排程|班表|統計|報表|昨天|明天|上週|下週|過去|最近|未來',q):
                    conditions=[]
                    for words,field,value in [(r'未驅蟲','dewormed','no'),(r'已驅蟲','dewormed','yes'),(r'未接種|未施打','vaccinated','no'),(r'已接種|已施打','vaccinated','yes'),(r'疫苗(?:紀錄|狀態)?\s*(?:為|是|[:：])?\s*(?:未確認|待確認)','vaccinated','unknown'),(r'驅蟲(?:紀錄|狀態)?\s*(?:為|是|[:：])?\s*(?:未確認|待確認)','dewormed','unknown'),(r'健康(?:狀況|狀態|登錄)?\s*(?:為|是|[:：])?\s*(?:未確認|待確認)','health_status','unknown'),(r'生病','health_status','sick'),(r'受傷','health_status','injured')]:
                        if re.search(words,q):conditions.append((field,value))
                    attention=bool(re.search(r'特別注意|需要注意|健康異常|健康不好|身體不好',q))
                    if conditions or attention:
                        if len(conditions)>1 and not re.search(r'且|並|同時|又|和|與|或',q):
                            result.append(message(q,'請確認多個條件是同時符合，還是符合其中一個即可'));continue
                        with legacy.connect() as db:
                            args=[]
                            clauses=[]
                            for field,value in conditions:
                                if value=='unknown' and field=='health_status':
                                    clauses.append("health_status IN ('unknown','needs_review')")
                                else:
                                    clauses.append(field+'=?');args.append(value)
                            if attention:
                                clauses.append("(health_status IN ('unknown','needs_review','sick','injured','serious') OR EXISTS(SELECT 1 FROM weekly_issues i WHERE i.animal_id=animals.id AND i.resolved_at IS NULL))")
                            joiner=' OR ' if '或' in q else ' AND '
                            query="SELECT id,name FROM animals WHERE is_active=1 AND ("+joiner.join(clauses)+")"
                            if uid!=1:
                                query+=" AND EXISTS(SELECT 1 FROM weekly_tasks t JOIN weekly_staff_accounts s ON s.staff_id=t.staff_id WHERE t.animal_id=animals.id AND s.user_id=? AND t.state!='cancelled')";args.append(uid)
                            if re.search(r'狗|犬',q) and '貓' not in q:query+=" AND species='dog'"
                            if '貓' in q and not re.search(r'狗|犬',q):query+=" AND species='cat'"
                            found=list(db.execute(query+' ORDER BY id',args))
                        lines=[f'目前符合條件且可查看的在所動物共 {len(found)} 隻。']
                        if not re.search(r'多少|幾隻',q):lines.extend(f"{r['name']} #{r['id']}" for r in found[:20])
                        if len(found)>20 and not re.search(r'多少|幾隻',q):lines.append('顯示前 20 隻，完整資料請至動物列表。')
                        active=None;ctx=None;missing=None
                        result.append(turn(q,answer={'answer':'\n'.join(lines),'source':'db','sources':['在所動物登錄'],'context':None,'fallback_reason':None,'queried_at':stamp()}));continue
                if uid==1 and SMART.search(q) and ((not QUERY.search(q) and not re.search(r'哪些|什麼|有沒有|是否|幾項|多少|誰|哪位',q)) or re.search(r'統計|報表|分布|完成率',q)):
                    # Legacy tools use signed read context. Inject the selected subject only for explicit pronouns.
                    smart_q=q
                    if active and re.search(r'(?:他|牠|它|這隻|該動物)',q) and not re.search(r'#\d+',q):
                        with legacy.connect() as db:
                            if resolve(db,q) is None:smart_q=q+' 動物 #'+str(active)
                    c=smart_command(Command(text=smart_q,context=ctx),request)
                    out=turn(q,command=c)
                    if c['type']=='report':
                        with legacy.connect() as db:out['report']=report(db,c['kind'],c['start'],c['end'])
                    if c['type']=='task':
                        out['check']=smart_check(Check(animal_id=c['animal_id'],label=c['label']),request)
                        active=c['animal_id']
                    result.append(out);continue
                if re.search(r'修改|更正|改成|改為|更新|登錄|設定|[:：=]',q) and not QUERY.search(q) and re.search(FIELD_WORDS,q):
                    result.append(message(q,'請提供要修改的欄位與數值，例如「健康：健康」'));continue
                read_q=q
                # Both roles may reuse a verified active animal for a narrowly scoped read.
                # The existing read endpoint still authorizes the animal and all returned data.
                if active and re.fullmatch(r'(?:那|所以|另外|他|她|牠|它|這隻|的|請問|\s)*(?:健康(?:狀況|狀態|登錄)?|疫苗(?:紀錄|日期)?|驅蟲(?:紀錄|日期)?|最近照護回報|照護回報|資料)[呢嗎?？。]*',q):
                    read_q=q+' 動物 #'+str(active)
                if uid!=1 and re.fullmatch(r'(?:我要|請|幫我)?(?:開啟|前往|看)(?:個人工作台|照護人員工作台|今日工作|動物列表)',q):
                    result.append(turn(q,command={'type':'link','path':'/animals' if '動物列表' in q else '/','message':'開啟頁面'}));continue
                if uid==1:
                    with legacy.connect() as db:
                        # Use the server-side active entity only on animal-specific follow-ups.
                        selected=resolve(db,q,active,allow_active=False)
                    if selected is None and re.fullmatch(r'.+?(?:資料|詳細資料|基本資料)[。?？]*',q) and q not in ('資料','詳細資料','基本資料') and not re.search(r'員工|人員|班表|任務|資源|收容所|派工',q):
                        active=None;ctx=None
                        result.append(message(q,'找不到指定動物，請提供正確名稱或 #編號'));continue
                    if selected:
                        active=selected
                        if re.fullmatch(r'.*?(?:資料|詳細資料|基本資料)[。?？]*',q):read_q=q+' 健康狀況'
                    elif active and re.fullmatch(r'(?:那|所以|另外|他|她|牠|它|這隻|的|請問|\s)*(?:健康(?:狀況|狀態|登錄)?|疫苗(?:紀錄|日期)?|驅蟲(?:紀錄|日期)?|資料)[呢嗎?？。]*',q):
                        read_q=q+' 動物 #'+str(active)
                    elif re.search(r'[A-Za-z]{2,}',q) and re.search(r'健康|疫苗|驅蟲|資料',q):
                        active=None;ctx=None
                        result.append(message(q,'找不到指定動物，請提供正確名稱或 #編號'));continue
                agent_token=ci.AGENT_READ.set(True)
                try:answer=read_chat(Question(question=read_q,context=ctx),request)
                finally:ci.AGENT_READ.reset(agent_token)
                ctx=answer.get('context')
                decoded=ci.decode_context(legacy.AUTH_SECRET,request.headers.get('Authorization',''),answer.get('context'))
                if answer.get('sources') and decoded and decoded.get('animal_id'):
                    if active!=decoded['animal_id']:topic=None;missing=None
                    active=decoded['animal_id']
                elif re.search(r'資料|健康|疫苗|驅蟲|照護回報',q) and not answer.get('sources'):
                    active=None;ctx=None;topic=None;missing=None
                item=turn(q,answer=answer)
                if answer.get('intent') and answer['intent']!='unknown':
                    handled(item,'query_shelter','read_response')
                result.append(item)
            except (ValueError,PermissionError,HTTPException) as e:
                detail=str(e.detail) if isinstance(e,HTTPException) else str(e)
                if re.search(r'多個動物|單一動物編號|找不到動物|找不到指定動物|名稱與編號不一致|目前沒有可查看的動物紀錄',detail):
                    active=None;ctx=None;missing=None;topic=None
                    resolving=True
                result.append(message(q,detail))
        if top_intent=='UNCERTAIN' and len(result)==1:
            top_intent=result[0]['intent']
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            version=db.execute('SELECT session_version FROM ai_chat_sessions WHERE user_id=? AND session_id=?',(uid,sid)).fetchone()
            if not version or version[0]!=state['session_version']:
                raise HTTPException(409,'對話已有其他更新，請重新確認目前對象及操作')
            if uid==1:
                if reset_session or admin_cancel:
                    db.execute("UPDATE ai_action_history SET status='cancelled' WHERE user_id=? AND session_id=? AND status='pending'",(uid,sid))
                for pos,aid,payload,before,kind,undo in admin_proposals:
                    if admin_cancel or len(admin_proposals)>1:
                        result[pos]=message(raw,'請將不同修改分開確認；尚未建立草案。')
                    elif snapshot(db,aid)!=before:
                        raise HTTPException(409,'動物資料已變動，請重新核對')
                    else:
                        try:
                            semantic.resolve_function('correct_animal_record',role)
                            result[pos]=handled(turn(result[pos]['question'],command=draft(db,uid,sid,aid,payload,today(),kind,undo)),'correct_animal_record','draft_prepared')
                        except (ValueError,HTTPException) as exc:
                            result[pos]=message(raw,str(exc.detail) if isinstance(exc,HTTPException) else str(exc))
            if uid!=1:
                if reset_session or cancel_requested:
                    drafts.cancel_session(db,uid,sid)
                # Do not construct multiple active report drafts from a compound turn.
                proposed=[item for item in result if item.get('command',{}).get('type')=='staff_report']
                if len(proposed)+(1 if missing and missing.get('staff_report') else 0)>1 or (cancel_requested and (proposed or missing)):
                    for item in proposed:
                        item['command']={'type':'clarify','message':'請一次確認一項回報，尚未建立草案。'}
                    missing=None
                # An unchanged collecting draft does not need to be recreated on a read.
                for item in result:
                    cmd=item.get('command',{})
                    if cmd.get('type')=='staff_report':
                        try:
                            semantic.resolve_function('report_care_task',role)
                            item['command']=drafts.prepare(db,uid,sid,cmd,today())
                            handled(item,'report_care_task','draft_prepared')
                        except HTTPException as exc:item['command']={'type':'clarify','message':str(exc.detail)}
                if missing and missing.get('staff_report'):
                    try:
                        semantic.resolve_function('report_care_task',role)
                        missing['staff_report']=drafts.prepare(db,uid,sid,missing['staff_report'],today(),collecting=True)
                    except HTTPException as exc:
                        missing=None;result.append(message(raw,str(exc.detail)))
            cmd=next((item['command'] for item in reversed(result) if item.get('command',{}).get('type')=='staff_report'),None)
            collecting=missing.get('staff_report') if missing else None
            if initial_amendment_collection and not missing and not cmd and not cancel_requested and top_intent in ('QUERY','GUIDE','HYPOTHETICAL'):
                missing={'amendment_collecting':initial_amendment_collection}
            if initial_observation and not initial_choice and not missing and not cmd and not cancel_requested and not admin_cancel and top_intent in ('QUERY','GUIDE','HYPOTHETICAL'):
                missing={'incident_observation':initial_observation}
            if uid!=1 and initial_choice and not missing and not cmd and not cancel_requested and top_intent in ('QUERY','GUIDE','HYPOTHETICAL'):
                try:
                    drafts.selected_task(db,uid,initial_choice,today())
                    missing={'task_choice':initial_choice}
                    if initial_observation:
                        missing['incident_observation']=initial_observation
                    active=initial_choice['animal_id']
                except HTTPException:
                    pass
            if uid!=1 and initial_candidates and not missing and not cmd and not cancel_requested and top_intent in ('QUERY','GUIDE','HYPOTHETICAL'):
                try:
                    for binding in initial_candidates:
                        drafts.selected_task(db,uid,binding,today())
                    missing={'task_candidates':initial_candidates}
                except HTTPException:
                    pass
            if uid!=1 and missing and (missing.get('task_choice') or missing.get('task_candidates')):
                try:
                    bindings=missing.get('task_candidates') or [missing['task_choice']]
                    for binding in bindings:
                        drafts.selected_task(db,uid,binding,today())
                except HTTPException:
                    missing=None;active=None
                    for item in result:
                        if (item.get('clarification') or {}).get('code') in ('TASK_AMBIGUOUS','OUTCOME_REQUIRED'):
                            item.pop('suggestions',None)
                    result.append(message(raw,'任務選擇已變動，請重新查詢'))
            choice=missing.get('task_choice') if missing else None
            candidate_menu=missing.get('task_candidates') if missing else None
            selected=cmd or collecting
            if uid!=1 and (choice or candidate_menu):
                drafts.cancel_session(db,uid,sid)
            if uid!=1 and not choice and not candidate_menu and not selected and not reset_session and not cancel_requested and state['pending_draft_id']:
                prior=db.execute('SELECT * FROM ai_report_drafts WHERE draft_id=? AND user_id=? AND session_id=?',
                    (state['pending_draft_id'],uid,sid)).fetchone()
                if prior and prior['status'] in drafts.LIVE:
                    if active==prior['animal_id'] or top_intent in ('QUERY','GUIDE','HYPOTHETICAL'):
                        if drafts.live_status(db,prior,today()) in drafts.LIVE:
                            selected={'task_id':prior['task_id'],'draft_id':prior['draft_id']}
                            if top_intent in ('QUERY','GUIDE','HYPOTHETICAL'):
                                active=prior['animal_id']
                                if state['missing_json'] and not missing:
                                    missing=json.loads(state['missing_json'])
                    else:
                        drafts.transition(db,prior,'invalidated')
            admin_pending=uid==1 and db.execute(
                "SELECT 1 FROM ai_action_history WHERE user_id=? AND session_id=? AND status='pending'",
                (uid,sid)
            ).fetchone()
            if cancel_requested or admin_cancel:
                top_intent='CANCEL_DRAFT'
                requested_phase=dst.Phase.CANCELLED
            elif candidate_menu:
                requested_phase=dst.Phase.RESOLVING
            elif missing:
                requested_phase=dst.Phase.COLLECTING
            elif selected or admin_pending:
                requested_phase=dst.Phase.CONFIRMING
            elif resolving:
                requested_phase=dst.Phase.RESOLVING
            else:
                requested_phase=dst.Phase.IDLE
            phase=dst.advance_turn(state['dialogue_state'],requested_phase,reset=reset_phase)
            # A retained collection slot is state, not the current user's intent.
            new_report_context = ((collecting and collecting != initial_collecting)
                                  or (choice and choice != initial_choice)
                                  or (candidate_menu and candidate_menu != initial_candidates))
            if cmd or (top_intent == 'UNCERTAIN' and new_report_context):
                top_intent='REPORT'
            for position,opt,confirmed in amendment_proposals:
                import report_amendment as amendment
                semantic.resolve_function('submit_report_amendment',role)
                try:
                    submitted=amendment.submit(db,opt['task_id'],uid,opt['staff_id'],opt['report_id'],confirmed['result'],confirmed['reason'],proposed_note=confirmed['note'],proposed_date=confirmed['clinical_date'],evidence_reference=confirmed['evidence'],base_version_id=opt['base_version_id'])
                except (PermissionError,ValueError) as exc:
                    raise HTTPException(409,str(exc)) from exc
                result[position]=handled(turn(result[position]['question'],answer={'answer':'異常回報已送出，待管理者審核。申請編號：'+submitted['request_id']+'；原回報仍有效。','source':'db','sources':[],'context':None,'queried_at':stamp(),'fallback_reason':None}),'submit_report_amendment','submitted')
            updated=datetime.now(TZ)
            updated_rows=db.execute("""UPDATE ai_chat_sessions SET animal_id=?,read_context=?,missing_json=?,guide_topic=?,
                active_task_id=?,pending_draft_id=?,intent=?,dialogue_state=?,auth_context=?,session_version=session_version+1,
                updated_at=?,expires_at=? WHERE user_id=? AND session_id=? AND session_version=?""",
                (active,ctx,dump(missing) if missing else None,topic,selected.get('task_id') if selected else choice['task_id'] if choice else None,
                 selected.get('draft_id') if selected else None,top_intent,phase,auth_context,updated.isoformat(),
                 (updated+timedelta(minutes=30)).isoformat(),uid,sid,state['session_version'])).rowcount
            if updated_rows!=1:
                raise HTTPException(409,'對話版本已更新，請重新核對')
        for position in cancelled_turns:
            if position < len(result):
                handled(result[position],'cancel_draft','cancelled_or_noop')
                result[position]['intent']='CANCEL_DRAFT'
        # Correction guidance must offer a navigable UI even when the chat
        # cannot finish collection. This is navigation only, never a write.
        for item in result:
            body_text=(item.get('answer') or {}).get('answer','') or (item.get('command') or {}).get('message','') or ''
            if (item.get('intent')=='CORRECT' or '異常回報' in body_text) and not item.get('links'):
                if uid==1:
                    item['links']=[{'path':'/resources?amendment=1','label':'前往異常回報審核'}]
                else:
                    params={'amendment':'1'}
                    context=((missing or {}).get('amendment_collecting') or
                             (missing or {}).get('amendment_confirmation') or initial_amendment_collection or initial_amendment or {})
                    task_id=context.get('task_id')
                    if task_id:
                        with read_only_connection(legacy.connect) as db:
                            target=db.execute("""SELECT t.day FROM weekly_tasks t
                                JOIN weekly_reports w ON w.task_id=t.task_id
                                JOIN weekly_staff_accounts a ON a.staff_id=w.staff_id
                                WHERE a.user_id=? AND t.task_id=? AND t.state='done'""",(uid,task_id)).fetchone()
                        if target and target['day']:
                            params.update(day=target['day'],task=task_id)
                    item['links']=[{'path':'/?'+urlencode(params),'label':'前往工作台異常回報'}]
            if item.get('command',{}).get('type')=='staff_report':
                item['intent']='REPORT'
        if len(result)==1 and (cancel_requested or admin_cancel or
                (top_intent=='REPORT' and new_report_context)):
            result[0]['intent']=top_intent
        return {'turns':result,'intent':top_intent,'dialogue_state':phase,'session_version':state['session_version']+1,
                'candidate_plan':ci.operation_plan(parts),'plan_status':'handled_by_existing_routes'}

    @router.post('/schedule-previews/cancel')
    def cancel_schedule_previews(body:AdminPreviewInput,request:Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'僅管理者可取消排程預覽')
        if cancel_schedule_session is None:
            raise HTTPException(503,'排程預覽服務尚未初始化')
        return cancel_schedule_session(body.session_id,request.headers.get('Authorization',''))

    @router.post('/actions/{action_id}/preview')
    def preview_admin_action(action_id:str,body:AdminPreviewInput,request:Request):
        uid=request.state.user_id
        if uid!=1:raise HTTPException(403,'此操作需要管理者權限')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            session=admin_action_session(db,uid,body.session_id,request.headers.get('Authorization',''))
            current=today()
            row,before,version=admin_action_preview_state(db,uid,body.session_id,action_id,session,current)
            if row['status']!='pending':raise HTTPException(409,'草案已處理或不存在')
            # The existing writer is SQL-only. Never commit its simulated mutations.
            db.execute('SAVEPOINT admin_action_preview')
            try:
                apply_action(db,uid,body.session_id,action_id,legacy.month_after,current)
                after=snapshot(db,row['animal_id'])
                result={'status':'preview','preview_version':version,'animal_id':row['animal_id'],'kind':row['kind'],
                        'before':admin_action_projection(before),'after':admin_action_projection(after),
                        'would_record_event':before['event_id']!=after['event_id']}
            finally:
                db.execute('ROLLBACK TO admin_action_preview')
                db.execute('RELEASE admin_action_preview')
            return result

    @router.post('/actions/{action_id}')
    @chat_telemetry.decision_endpoint('correct_animal_record','action_id')
    def action(action_id:str,body:AdminActionInput,request:Request):
        uid=request.state.user_id
        if uid!=1:raise HTTPException(403,'此操作需要管理者權限')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE');migrate(db)
            session=admin_action_session(db,uid,body.session_id,request.headers.get('Authorization',''))
            if body.decision=='cancel':
                n=db.execute("UPDATE ai_action_history SET status='cancelled' WHERE action_id=? AND user_id=? AND session_id=? AND status='pending'",(action_id,uid,body.session_id)).rowcount
                if not n:raise HTTPException(409,'草案已處理或不存在')
                phase=dst.draft_decision(session['dialogue_state'],'cancelled')
                db.execute('UPDATE ai_chat_sessions SET dialogue_state=?,session_version=session_version+1 WHERE user_id=? AND session_id=?',(phase,uid,body.session_id))
                return {'message':'已取消','status':'cancelled'}
            current=today()
            expected_preview=getattr(body,'expected_preview',None)
            if expected_preview is not None:
                row,_,version=admin_action_preview_state(db,uid,body.session_id,action_id,session,current)
                # Existing applied-action replay is idempotent, even after its old preview expires.
                if row['status']!='applied' and expected_preview!=version:
                    raise HTTPException(409,'預覽已失效，請重新核對')
            outcome=apply_action(db,uid,body.session_id,action_id,legacy.month_after,current)
            if outcome.get('duplicate'):
                return outcome
            phase=session['dialogue_state']
            if phase==dst.Phase.CONFIRMING and outcome.get('status')=='applied':
                phase=dst.draft_decision(phase,'applied')
            db.execute('UPDATE ai_chat_sessions SET dialogue_state=?,session_version=session_version+1 WHERE user_id=? AND session_id=?',(phase,uid,body.session_id))
            return outcome


    @router.post('/report-drafts/{draft_id}')
    @chat_telemetry.decision_endpoint('report_care_task','draft_id')
    def report_draft(draft_id:str,body:ActionInput,request:Request):
        uid=request.state.user_id
        if uid==1:raise HTTPException(403,'管理者不可代替員工回報')
        if apply_staff_report is None:raise HTTPException(503,'回報服務尚未初始化')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=drafts.load(db,uid,body.session_id,draft_id)
            session=db.execute('SELECT * FROM ai_chat_sessions WHERE user_id=? AND session_id=?',(uid,body.session_id)).fetchone()
            if not session or session['auth_context']!=reversal.authorization_context(request.headers.get('Authorization','')):
                raise HTTPException(409,'登入狀態已變動，請重新建立草案')
            if row['status'] in drafts.LIVE and (session['pending_draft_id']!=draft_id or not session['expires_at'] or
                    datetime.fromisoformat(session['expires_at'])<=datetime.now(TZ)):
                raise HTTPException(409,'對話或回報對象已變動，請重新建立草案')
            if body.decision=='cancel':
                if row['status'] in drafts.LIVE:drafts.transition(db,row,'cancelled')
                elif row['status']!='cancelled':raise HTTPException(409,'草案已處理')
                db.execute("""UPDATE ai_chat_sessions SET missing_json=NULL,pending_draft_id=NULL,
                    dialogue_state='CANCELLED',session_version=session_version+1
                    WHERE user_id=? AND session_id=? AND pending_draft_id=?""",(uid,body.session_id,draft_id))
                return {'message':'已取消','status':'cancelled'}
            response,error=drafts.confirm(db,row,today(),lambda conn,tid,payload:apply_staff_report(conn,tid,payload,request))
            # A premature confirmation of a collecting draft is rejected but
            # must not destroy the pending slot or prevent the next reply.
            actual_status=db.execute('SELECT status FROM ai_report_drafts WHERE draft_id=?',(draft_id,)).fetchone()[0]
            phase={'applied':'COMPLETED','expired':'EXPIRED','invalidated':'INVALIDATED','cancelled':'CANCELLED'}.get(actual_status)
            if phase and session['pending_draft_id']==draft_id:
                phase=dst.draft_decision(session['dialogue_state'],actual_status)
                db.execute("""UPDATE ai_chat_sessions SET missing_json=NULL,pending_draft_id=NULL,dialogue_state=?,
                    session_version=session_version+1 WHERE user_id=? AND session_id=? AND pending_draft_id=?""",
                    (phase,uid,body.session_id,draft_id))
        if error:raise HTTPException(409,error)
        return response

    @router.post('/report-drafts')
    def cancel_reports(body:ActionInput,request:Request):
        if body.decision!='cancel':raise HTTPException(422,'僅允許取消草案')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            session=db.execute('SELECT auth_context FROM ai_chat_sessions WHERE user_id=? AND session_id=?',
                               (request.state.user_id,body.session_id)).fetchone()
            if session and session['auth_context']!=reversal.authorization_context(request.headers.get('Authorization','')):
                raise HTTPException(409,'登入狀態已變動')
            drafts.cancel_session(db,request.state.user_id,body.session_id)
            db.execute("""UPDATE ai_chat_sessions SET missing_json=NULL,pending_draft_id=NULL,dialogue_state='CANCELLED',
                session_version=session_version+1 WHERE user_id=? AND session_id=?""",(request.state.user_id,body.session_id))
        return {'status':'cancelled'}

    @router.post('/evaluate')
    def evaluation(request:Request):
        if request.state.user_id!=1:raise HTTPException(403,'此功能限管理者')
        from agent_evaluation import evaluate_workflows
        return evaluate_workflows()
    @router.get('/actions')
    def statuses(session_id:str,request:Request):
        uid=request.state.user_id
        with read_only_connection(legacy.connect) as db:
            session=db.execute('SELECT auth_context,session_version FROM ai_chat_sessions WHERE user_id=? AND session_id=?',
                               (uid,session_id)).fetchone()
            authorization=reversal.authorization_context(request.headers.get('Authorization',''))
            if session and session['auth_context'] and session['auth_context']!=authorization:
                raise HTTPException(409,'登入狀態已變動')
            actions=[dict(r) for r in db.execute(
                'SELECT action_id,status FROM ai_action_history WHERE user_id=? AND session_id=?',(uid,session_id))]
            if uid!=1:
                actions.extend(drafts.statuses(db,uid,session_id,today()))
            return {'actions':actions,'session_version':session['session_version'] if session else 0}
    return router
