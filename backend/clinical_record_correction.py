"""Correct a proven clinical row without claiming that a procedure was undone.

Only the manager-facing date amendment is supported. Unverified/legacy rows,
ambiguous ownership, stale state and date-dependent work are review blockers.
The caller owns the authenticated BEGIN IMMEDIATE transaction.
"""
import calendar
from datetime import date
import hashlib
import json
from uuid import uuid4
import stay_scope
import task_journal
import report_history as history
import annual_vaccine_schedule as annual

TABLES={'vaccination_records':('id',),'deworming_events':('animal_id','intake_date')}
DATE_FIELDS={'vaccination_records':'administered_date','deworming_events':'completed_date'}


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_clinical_record_amendments (
        sequence INTEGER PRIMARY KEY AUTOINCREMENT, amendment_id TEXT UNIQUE NOT NULL,
        fact_id TEXT NOT NULL, report_id TEXT NOT NULL, animal_id INTEGER NOT NULL, stay_id TEXT NOT NULL,
        table_name TEXT NOT NULL, record_key TEXT NOT NULL, before_row TEXT NOT NULL, after_row TEXT NOT NULL,
        actor_id INTEGER NOT NULL, reason TEXT NOT NULL, evidence_reference TEXT NOT NULL, occurred_at TEXT NOT NULL, projection_sequence INTEGER NOT NULL)''')
    db.execute('CREATE INDEX IF NOT EXISTS weekly_clinical_amendment_fact ON weekly_clinical_record_amendments(fact_id,table_name,record_key,sequence)')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_clinical_record_origins (
        fact_id TEXT NOT NULL, table_name TEXT NOT NULL, record_key TEXT NOT NULL, projection_sequence INTEGER NOT NULL UNIQUE,
        PRIMARY KEY(fact_id,table_name,record_key))''')
    for op in ('UPDATE','DELETE'):
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_clinical_origin_no_{op.lower()}
            BEFORE {op} ON weekly_clinical_record_origins BEGIN SELECT RAISE(ABORT,'clinical origins are immutable'); END''')
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_clinical_amendment_no_{op.lower()}
            BEFORE {op} ON weekly_clinical_record_amendments BEGIN SELECT RAISE(ABORT,'clinical amendments are append-only'); END''')


def dump(v): return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(v): return hashlib.sha256(dump(v).encode()).hexdigest()
def exists(db,t): return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(t,)).fetchone())
def key_of(table,row): return {k:row[k] for k in TABLES[table]}
def get_row(db,table,key):
    row=db.execute('SELECT * FROM '+table+' WHERE '+' AND '.join(k+'=?' for k in TABLES[table]),tuple(key[k] for k in TABLES[table])).fetchone()
    return dict(row) if row else None


def _last_observation(db,table,key,aid):
    row_key=json.dumps([key[k] for k in TABLES[table]],ensure_ascii=False,separators=(',',':'))
    return db.execute('SELECT * FROM weekly_recovery_projection_events WHERE animal_id=? AND table_name=? AND row_key=? ORDER BY sequence DESC LIMIT 1',(aid,table,row_key)).fetchone()


def bind_origins(db,fact_id,aid,before,introduced):
    # Exact insertion proof: changed existing rows, identical reinsertions, and
    # legacy facts cannot acquire ownership just because their values match.
    for table,items in introduced.items():
        if table not in TABLES or not exists(db,table):continue
        for row in items:
            if not set(TABLES[table])<=row.keys() or row.get('animal_id')!=aid:continue
            key=key_of(table,row)
            if any(all(x.get(k)==v for k,v in key.items()) for x in before.get(table,[])):continue
            e=_last_observation(db,table,key,aid)
            if e and e['operation']=='insert' and json.loads(e['after_row'])==row:
                db.execute('INSERT OR IGNORE INTO weekly_clinical_record_origins VALUES (?,?,?,?)',(fact_id,table,dump(key),e['sequence']))


def _scope(db,fact_id,manager):
    if not manager: raise PermissionError('只有管理者可更正醫療紀錄')
    f=db.execute('SELECT * FROM weekly_care_facts WHERE fact_id=?',(fact_id,)).fetchone()
    if not f: raise ValueError('找不到照護事實')
    r=db.execute('SELECT * FROM weekly_report_instances WHERE report_id=?',(f['report_id'],)).fetchone()
    stay=stay_scope.for_report(db,f['report_id'])
    if not r or not stay or stay!=stay_scope.current(db,f['animal_id']) or r['status']!='active' or r['provenance']!='verified_submission' or not task_journal.matches_report(db,r['report_id'],r['task_id']):
        raise ValueError('缺少可信的本次入所回報')
    task=db.execute('SELECT animal_id,state FROM weekly_tasks WHERE task_id=?',(r['task_id'],)).fetchone()
    if not task or task['animal_id']!=f['animal_id'] or task['state']!='done' or r['animal_id']!=f['animal_id']:
        raise ValueError('原始回報任務已變動，須人工核對')
    return dict(f),dict(r),stay


def origin_rows(db,fact):
    """Original attestation plus exact, immutable, manager-approved insertions."""
    data=json.loads(fact['payload']).get('records',{})
    rows={table:list(data.get(table,[])) for table in TABLES}
    for event in db.execute("""SELECT table_name,after_row FROM weekly_clinical_record_amendments
        WHERE fact_id=? AND before_row='null' ORDER BY sequence""",(fact['fact_id'],)):
        table=event['table_name']
        if table in rows: rows[table].append(json.loads(event['after_row']))
    return rows


def records(db,fact_id,manager):
    f,r,stay=_scope(db,fact_id,manager)
    out=[]
    origins=origin_rows(db,f)
    for table,keys in TABLES.items():
        for origin in origins[table]:
            if not all(k in origin for k in keys) or not exists(db,table): continue
            key=key_of(table,origin)
            last=db.execute('''SELECT after_row,projection_sequence FROM weekly_clinical_record_amendments WHERE fact_id=? AND table_name=? AND record_key=? ORDER BY sequence DESC LIMIT 1''',(fact_id,table,dump(key))).fetchone()
            expected=json.loads(last[0]) if last else origin
            live=get_row(db,table,key)
            origin_proof=db.execute('SELECT projection_sequence FROM weekly_clinical_record_origins WHERE fact_id=? AND table_name=? AND record_key=?',(fact_id,table,dump(key))).fetchone()
            observed=_last_observation(db,table,key,f['animal_id'])
            expected_sequence=last['projection_sequence'] if last else (origin_proof[0] if origin_proof else None)
            same_incarnation=bool(origin_proof and observed and observed['sequence']==expected_sequence)
            out.append({'table':table,'key':key,'record':live,'matches':live==expected and same_incarnation,'verified':f['status']=='verified_performed'})
    return out


def verified_insert_preview(db,fact_id,manager,clinical_date):
    """Record a separately verified, previously omitted administration.
    Never adopt an existing row by matching dates or infer care from a result.
    """
    f,r,stay=_scope(db,fact_id,manager)
    table={'疫苗施打':'vaccination_records','基礎驅蟲':'deworming_events'}.get(f['kind'])
    if not table or f['status']!='verified_performed' or r['result']!='failed':
        raise ValueError('須先核對原先失敗回報的實際醫療事實')
    if any(origin_rows(db,f).values()):
        raise ValueError('已有本回報的醫療來源，不可重建')
    try:
        d=date.fromisoformat(clinical_date)
        if d.isoformat()!=clinical_date or not date.fromisoformat(r['intake_date'])<=d<=date.fromisoformat(r['reported_at'][:10]):
            raise ValueError()
    except (TypeError,ValueError):
        raise ValueError('實際日期須位於入所至原回報期間') from None
    aid=f['animal_id']
    existing=[dict(x) for x in db.execute('SELECT * FROM '+table+' WHERE animal_id=?',(aid,))]
    # A known same-stay record or another clinical report requires independent
    # reconciliation; do not duplicate it or claim ownership by coincidence.
    if table=='vaccination_records':
        if any(x['administered_date']>=r['intake_date'] for x in existing):
            raise ValueError('本次入所已有疫苗紀錄，須核對來源，不可重複建立')
        try: due=date(d.year+1,d.month,min(d.day,calendar.monthrange(d.year+1,d.month)[1])).isoformat()
        except ValueError: raise ValueError('疫苗日期超出可用範圍') from None
        after={'animal_id':aid,'vaccine_type':'general','administered_date':clinical_date,'next_due_date':due,'source':'staff_report'}
    else:
        if any(x['intake_date']==r['intake_date'] for x in existing):
            raise ValueError('本次入所已有驅蟲紀錄，須核對來源，不可重複建立')
        after={'animal_id':aid,'intake_date':r['intake_date'],'completed_date':clinical_date,'source':'staff_report'}
    other=[dict(x) for x in db.execute("""SELECT i.report_id,i.task_id,t.label FROM weekly_report_instances i
        JOIN weekly_tasks t ON t.task_id=i.task_id JOIN weekly_recovery_report_stays s ON s.report_id=i.report_id
        WHERE i.animal_id=? AND s.stay_id=? AND i.status='active' AND i.report_id!=?""",(aid,stay,r['report_id']))
        if ('疫苗' if table=='vaccination_records' else '驅蟲') in x['label']]
    if other: raise ValueError('存在本次入所的其他有效醫療回報，須核對來源')
    return {'kind':'verified_insert','fact_id':fact_id,'table':table,'new_date':clinical_date,
            'before':None,'after':after,'schedule_changes':[],'blockers':[],
            'fingerprint':digest({'fact':f,'report':r,'stay':stay,'after':after,'existing':sorted(existing,key=dump),'other':other})}


def verified_insert(db,plan,uid,reason,evidence,version_id,recovery):
    if not db.in_transaction or not reason.strip() or not evidence.strip():
        raise ValueError('須在審核交易提供實際醫療佐證')
    p=verified_insert_preview(db,plan['fact_id'],True,plan['new_date'])
    if p!=plan: raise ValueError('醫療補登預覽已變動')
    f,r,stay=_scope(db,p['fact_id'],True)
    table=p['table']; row=p['after']
    cols=tuple(row)
    cursor=db.execute('INSERT INTO '+table+'('+','.join(cols)+') VALUES ('+','.join('?' for _ in cols)+')',tuple(row[k] for k in cols))
    key={'id':cursor.lastrowid} if table=='vaccination_records' else key_of(table,row)
    live=get_row(db,table,key)
    if not live or any(live[k]!=value for k,value in row.items()):
        raise ValueError('醫療補登未符合預覽')
    bind_origins(db,f['fact_id'],f['animal_id'],{}, {table:[live]})
    observed=_last_observation(db,table,key,f['animal_id'])
    origin=db.execute('SELECT projection_sequence FROM weekly_clinical_record_origins WHERE fact_id=? AND table_name=? AND record_key=?',
                      (f['fact_id'],table,dump(key))).fetchone()
    if not origin or not observed or origin[0]!=observed['sequence'] or observed['operation']!='insert':
        raise ValueError('缺少可信補登事件')
    db.execute("""INSERT INTO weekly_clinical_record_amendments(amendment_id,fact_id,report_id,animal_id,stay_id,
        table_name,record_key,before_row,after_row,actor_id,reason,evidence_reference,occurred_at,projection_sequence)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(version_id,f['fact_id'],r['report_id'],f['animal_id'],stay,
        table,dump(key),dump(None),dump(live),uid,reason,evidence,recovery.stamp(),observed['sequence']))
    history._event(db,r['report_id'],'CLINICAL_RECORD_VERIFIED_INSERTED',uid,'admin',reason,
                   {'version_id':version_id,'record':live,'evidence_reference':evidence})
    return live


def _related(db,aid,table):
    # All date-dependent active schedule rows and legacy rows are included in
    # the preflight. An undated record-update task does not use the dose date.
    term='疫苗' if table=='vaccination_records' else '驅蟲'
    tasks=[dict(x) for x in db.execute('SELECT * FROM weekly_tasks WHERE animal_id=? AND label LIKE ? ORDER BY task_id',(aid,'%'+term+'%'))]
    legacy={}
    for t in ('task_metadata','assignment_snapshot','generated_tasks'):
        if exists(db,t):
            cols={x[1] for x in db.execute('PRAGMA table_info('+t+')')}
            if 'task_id' in cols:
                legacy[t]=[dict(x) for x in db.execute('SELECT * FROM '+t+' WHERE task_id LIKE ? ORDER BY task_id',(str(aid)+':%'+term+'%',))]
    return tasks,legacy


def preview(db,fact_id,manager,table,key,new_date):
    f,r,stay=_scope(db,fact_id,manager)
    if table not in TABLES or not isinstance(key,dict) or set(key)!=set(TABLES[table]): raise ValueError('不支援的醫療紀錄識別')
    if f['status']!='verified_performed': raise ValueError('請先核對照護已發生')
    try:
        d=date.fromisoformat(new_date)
        if d.isoformat()!=new_date: raise ValueError()
        earliest=date.fromisoformat(r['intake_date']); latest=date.fromisoformat(r['reported_at'][:10])
    except (ValueError,TypeError): raise ValueError('日期必須為 YYYY-MM-DD，且入所及回報日期可信') from None
    if not earliest<=d<=latest: raise ValueError('更正日期須位於入所至回報期間')
    matches=[x for x in records(db,fact_id,manager) if x['table']==table and x['key']==key]
    if len(matches)!=1 or not matches[0]['record'] or not matches[0]['matches']: raise ValueError('紀錄來源或內容已變動')
    old=matches[0]['record']
    if old['animal_id']!=f['animal_id']: raise ValueError('紀錄與動物不一致')
    if table=='deworming_events' and old['intake_date']!=r['intake_date']: raise ValueError('驅蟲紀錄跨入所期間')
    if old.get(DATE_FIELDS[table])==new_date: raise ValueError('日期未變更')
    new={**old,DATE_FIELDS[table]:new_date}
    if table=='vaccination_records':
        try: new['next_due_date']=date(d.year+1,d.month,min(d.day,calendar.monthrange(d.year+1,d.month)[1])).isoformat()
        except ValueError: raise ValueError('疫苗下次日期超出可用範圍') from None
        if db.execute('SELECT 1 FROM vaccination_records WHERE animal_id=? AND vaccine_type=? AND administered_date=? AND id!=?',(old['animal_id'],old['vaccine_type'],new_date,old['id'])).fetchone(): raise ValueError('更正日期已有相同疫苗紀錄')
    # Another report may have relied on the same active clinical record even
    # when it did not create the row. Do not guess that it is independent.
    related=[]
    for o in db.execute('''SELECT i.report_id,i.task_id,t.label FROM weekly_report_instances i JOIN weekly_tasks t ON t.task_id=i.task_id WHERE i.animal_id=? AND i.status='active' AND i.report_id!=? ORDER BY i.report_id''',(f['animal_id'],r['report_id'])):
        if ('疫苗' if table=='vaccination_records' else '驅蟲') in o['label']: related.append(dict(o))
    tasks,legacy=_related(db,f['animal_id'],table)
    schedule_changes,exempt=annual.plan(db,f,r,stay,old,new,tasks,related) if table=='vaccination_records' else ([],set())
    rescheduled={x['before']['task_id'] for x in schedule_changes}|{x['task_id'] for x in related if x['report_id'] in exempt}
    blockers=[]
    for t in tasks:
        if t['task_id']==r['task_id'] or t['state']=='cancelled' or t['task_id'] in rescheduled: continue
        if t['label'] in ('更新疫苗紀錄','更新驅蟲紀錄','更新驅蟲狀態') and t['state']=='pending' and (not t.get('due') or t.get('due')==t.get('earliest')): continue
        blockers.append(t['task_id'])
    if any(legacy.values()): blockers.append('legacy_schedule_metadata')
    if table=='vaccination_records' and exists(db,'task_vaccination_link'):
        links=[dict(x) for x in db.execute('SELECT * FROM task_vaccination_link WHERE record_id=? ORDER BY animal_id,label',(old['id'],))]
        if links: blockers.append('legacy_vaccination_record_link')
        legacy['task_vaccination_link']=links
    if any(x['report_id'] not in exempt for x in related): blockers.append('other_active_clinical_reports')
    current_rows=sorted([dict(x) for x in db.execute('SELECT * FROM '+table+' WHERE animal_id=?',(f['animal_id'],))],key=dump)
    aggregate_version=db.execute('SELECT COALESCE(MAX(sequence),0) FROM weekly_recovery_projection_events WHERE animal_id=?',(f['animal_id'],)).fetchone()[0]
    evidence={'fact':f,'report':r,'stay':stay,'before':old,'after':new,'tasks':tasks,'legacy':legacy,'related':related,'blockers':blockers,'schedule_changes':schedule_changes,'current_rows':current_rows,'aggregate_version':aggregate_version}
    return {'fact_id':fact_id,'table':table,'key':key,'new_date':new_date,'before':old,'after':new,'blockers':blockers,'schedule_changes':schedule_changes,'fingerprint':digest(evidence)}


def amend(db,fact_id,manager,uid,table,key,new_date,reason,evidence_reference,fingerprint,op_key,recovery):
    if not manager: raise PermissionError('只有管理者可更正醫療紀錄')
    if not db.in_transaction: raise ValueError('醫療更正須在寫入交易中執行')
    if not reason.strip() or not evidence_reference.strip() or not op_key.strip(): raise ValueError('須提供更正原因、佐證與操作識別')
    op_hash=recovery.operation_hash('clinical_amend:'+fact_id,{'table':table,'key':key,'new_date':new_date,'reason':reason,'evidence':evidence_reference,'fingerprint':fingerprint})
    prior=recovery.prior_operation(db,uid,op_key,op_hash)
    if prior is not None: return prior
    p=preview(db,fact_id,manager,table,key,new_date)
    if fingerprint!=p['fingerprint']: raise ValueError('醫療紀錄預覽已變動')
    if p['blockers']: raise ValueError('尚有相依回報或派工，須先核對：'+','.join(p['blockers']))
    f,r,stay=_scope(db,fact_id,manager)
    db.execute('SAVEPOINT clinical_amend_v5')
    try:
        cols=[DATE_FIELDS[table]]+(['next_due_date'] if table=='vaccination_records' else [])
        changed=db.execute('UPDATE '+table+' SET '+','.join(k+'=?' for k in cols)+' WHERE '+' AND '.join(k+'=?' for k in TABLES[table]),tuple(p['after'][k] for k in cols)+tuple(key[k] for k in TABLES[table])).rowcount
        if changed!=1 or get_row(db,table,key)!=p['after']: raise ValueError('醫療紀錄更正未符合預覽')
        observation=_last_observation(db,table,key,f['animal_id'])
        if not observation or observation['operation']!='update' or json.loads(observation['after_row'])!=p['after']: raise ValueError('缺少臨床資料更正觀測事件')
        for change in p['schedule_changes']: annual.apply(db,change,uid,reason.strip(),recovery)
        amendment_id=uuid4().hex
        db.execute('''INSERT INTO weekly_clinical_record_amendments(amendment_id,fact_id,report_id,animal_id,stay_id,table_name,record_key,before_row,after_row,actor_id,reason,evidence_reference,occurred_at,projection_sequence) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',(amendment_id,fact_id,r['report_id'],f['animal_id'],stay,table,dump(key),dump(p['before']),dump(p['after']),uid,reason.strip(),evidence_reference.strip(),recovery.stamp(),observation['sequence']))
        history._event(db,r['report_id'],'CLINICAL_RECORD_AMENDED',uid,'admin',reason.strip(),{'amendment_id':amendment_id,'before':p['before'],'after':p['after'],'evidence_reference':evidence_reference.strip()})
        if exists(db,'weekly_events'): db.execute("INSERT INTO weekly_events(animal_id,event) VALUES (?,'clinical_record_amended')",(f['animal_id'],))
        if exists(db,'care_summary_cache'): db.execute('DELETE FROM care_summary_cache WHERE task_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?)',(f['animal_id'],))
        response={'ok':True,'amendment_id':amendment_id,'record':p['after'],'schedule_changes':p['schedule_changes']}
        recovery.save_operation(db,uid,op_key,op_hash,response)
    except BaseException:
        db.execute('ROLLBACK TO clinical_amend_v5');db.execute('RELEASE clinical_amend_v5');raise
    db.execute('RELEASE clinical_amend_v5')
    return response
