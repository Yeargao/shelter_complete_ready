"""Explicit binding between an annual task instance and the dose it schedules.
Only newly created, report-owned annual tasks are automatically reschedulable.
Existing unbound or shared appointments remain blockers, never guessed by dates.
"""
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from uuid import uuid4
import report_history as history
import task_journal
import stay_scope


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_annual_vaccine_sources(
        instance_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, report_id TEXT NOT NULL,
        animal_id INTEGER NOT NULL, stay_id TEXT NOT NULL, dose_id INTEGER NOT NULL,
        dose_observation INTEGER NOT NULL, original_due TEXT NOT NULL)''')
    for op in ('UPDATE','DELETE'):
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_annual_vaccine_no_{op.lower()}
          BEFORE {op} ON weekly_annual_vaccine_sources BEGIN SELECT RAISE(ABORT,'annual vaccine sources are immutable'); END''')


def bind(db,parent,child,dose):
    """Called only after a new annual task and its real report edge exist."""
    import clinical_record_correction as clinical
    r=db.execute("SELECT * FROM weekly_report_instances WHERE task_id=? AND status='active' AND provenance='verified_submission'",(parent,)).fetchone()
    t=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(child,)).fetchone()
    iid=task_journal.current(db,child)
    if not r or not t or not iid or t['animal_id']!=r['animal_id'] or t['label']!='疫苗施打' or t['state']!='pending' or t['due']!=dose['next_due_date'] or dose['animal_id']!=r['animal_id']:return False
    scope=stay_scope.for_report(db,r['report_id'])
    if not scope or scope!=stay_scope.current(db,r['animal_id']):return False
    if not db.execute("SELECT 1 FROM weekly_report_instance_dependencies WHERE report_id=? AND child_task_id=? AND edge_kind='created'",(r['report_id'],child)).fetchone():return False
    observed=clinical._last_observation(db,'vaccination_records',{'id':dose['id']},r['animal_id'])
    if not observed or observed['operation'] not in ('insert','update','baseline') or json.loads(observed['after_row'])!=dict(dose):return False
    db.execute('INSERT INTO weekly_annual_vaccine_sources VALUES (?,?,?,?,?,?,?,?)',(iid,child,r['report_id'],r['animal_id'],scope,dose['id'],observed['sequence'],dose['next_due_date']))
    history._event(db,r['report_id'],'ANNUAL_VACCINE_SOURCE_BOUND',None,None,None,{'task_id':child,'instance_id':iid,'dose_id':dose['id'],'dose_observation':observed['sequence']})


def plan(db,fact,r,stay,old,new,tasks,related):
    """Returns exact pending schedule changes and related report exemptions."""
    import clinical_record_correction as clinical
    if old['vaccine_type']!='general':return [],set()
    # An earlier dose cannot control the next appointment; reject if date
    # correction would alter which dose is the latest.
    latest=db.execute("SELECT id FROM vaccination_records WHERE animal_id=? AND vaccine_type='general' ORDER BY administered_date DESC,id DESC LIMIT 1",(r['animal_id'],)).fetchone()
    if not latest or latest[0]!=old['id'] or db.execute("SELECT 1 FROM vaccination_records WHERE animal_id=? AND vaccine_type='general' AND id!=? AND administered_date>=?",(r['animal_id'],old['id'],new['administered_date'])).fetchone():return [],set()
    origin=db.execute('SELECT projection_sequence FROM weekly_clinical_record_origins WHERE fact_id=? AND table_name=? AND record_key=?',(fact['fact_id'],'vaccination_records',clinical.dump({'id':old['id']}))).fetchone()
    if not origin:return [],set()
    sequences={origin[0],*(x[0] for x in db.execute('SELECT projection_sequence FROM weekly_clinical_record_amendments WHERE fact_id=? AND table_name=? AND record_key=?',(fact['fact_id'],'vaccination_records',clinical.dump({'id':old['id']}))))}
    changes=[]; exempt=set()
    for t in tasks:
        if t['task_id']==r['task_id'] or t['state']!='pending' or t['label']!='疫苗施打' or t.get('due')!=old['next_due_date']:continue
        iid=task_journal.current(db,t['task_id'])
        b=db.execute('SELECT * FROM weekly_annual_vaccine_sources WHERE instance_id=?',(iid,)).fetchone()
        if not b or b['stay_id']!=stay or b['animal_id']!=r['animal_id'] or b['dose_id']!=old['id'] or b['dose_observation'] not in sequences:continue
        source=db.execute("SELECT i.*,t.label FROM weekly_report_instances i JOIN weekly_tasks t ON t.task_id=i.task_id WHERE i.report_id=? AND i.status='active' AND i.provenance='verified_submission'",(b['report_id'],)).fetchone()
        if not source or source['label']!='更新疫苗紀錄' or not task_journal.matches_report(db,source['report_id'],source['task_id']) or stay_scope.for_report(db,source['report_id'])!=stay:continue
        edges={x[0] for x in db.execute('''SELECT DISTINCT i.report_id FROM weekly_report_instance_dependencies d JOIN weekly_report_instances i ON i.report_id=d.report_id WHERE d.child_task_id=? AND i.status='active' ''',(t['task_id'],))}
        if edges!={source['report_id']}:continue
        if not db.execute('SELECT 1 FROM weekly_report_dependency_instances WHERE report_id=? AND child_task_id=? AND child_instance_id=? AND root_instance_id=?',(source['report_id'],t['task_id'],iid,iid)).fetchone():continue
        if clinical.exists(db,'weekly_report_dependencies'):
            legacy={x[0] for x in db.execute('SELECT parent_id FROM weekly_report_dependencies d JOIN weekly_reports r ON r.task_id=d.parent_id WHERE child_id=?',(t['task_id'],))}
            if legacy!={source['task_id']}:continue
        for table,col in [('weekly_issues','task_id'),('task_photos','task_id'),('weekly_reports','task_id'),('weekly_retained_dependencies','child_id')]:
            if clinical.exists(db,table) and db.execute('SELECT 1 FROM '+table+' WHERE '+col+'=?',(t['task_id'],)).fetchone():break
        else:table=None
        if table:continue
        if clinical.exists(db,'generated_tasks') and db.execute("SELECT 1 FROM generated_tasks WHERE animal_id=? AND label='疫苗施打'",(r['animal_id'],)).fetchone():continue
        if clinical.exists(db,'weekly_new_tasks') and db.execute('SELECT 1 FROM weekly_new_tasks WHERE task_id=?',(t['task_id'],)).fetchone():continue
        if clinical.exists(db,'weekly_task_existence_rules') and any(iid in x[0] for x in db.execute('SELECT groups_json FROM weekly_task_existence_rules')):continue
        if db.execute("SELECT 1 FROM weekly_tasks WHERE animal_id=? AND label='疫苗施打' AND due=? AND task_id!=? AND state!='cancelled'",(r['animal_id'],new['next_due_date'],t['task_id'])).fetchone():continue
        if not {'earliest','due','start','locked','reason'}<=t.keys():continue
        after={**t,'due':new['next_due_date'],'earliest':max(new['next_due_date'],datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()),'staff_id':None,'day':None,'start':None,'locked':0,'reason':'疫苗日期已更正，待重新指派'}
        changes.append({'before':t,'after':after,'instance_id':iid,'source_report_id':source['report_id']});exempt.add(source['report_id'])
    # More than one annual task bound to the same dose is itself an ambiguity.
    return (changes,exempt) if len(changes)==1 else ([],set())


def apply(db,change,uid,reason,recovery):
    before,after=change['before'],change['after']; tid=before['task_id'];rid=change['source_report_id']
    live=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()
    if not live or dict(live)!=before or task_journal.current(db,tid)!=change['instance_id'] or before['state']!='pending':raise ValueError('年度派工已變動')
    recovery.recovery_projection.audit(db,before,uid,'admin','annual_vaccine_rescheduled')
    if recovery.clinical_record_correction.exists(db,'weekly_task_operation_history'):
        db.execute('INSERT INTO weekly_task_operation_history(task_id,user_id,operation,occurred_at,before_payload) VALUES (?,?,?,?,?)',(tid,uid,'annual_vaccine_rescheduled',recovery.stamp(),recovery.dump({'task':before,'reason':reason})))
    keys=('due','earliest','staff_id','day','start','locked','reason')
    db.execute('UPDATE weekly_tasks SET '+','.join(k+'=?' for k in keys)+' WHERE task_id=?',tuple(after[k] for k in keys)+(tid,))
    if before['staff_id'] is not None:
        # One notification per schedule change; later amendments must notify again.
        db.execute('''INSERT INTO weekly_reversal_outbox(notification_id,report_id,recipient_staff_id,task_id,kind,payload,created_at) VALUES (?,?,?,?,?,?,?)''',(uuid4().hex,rid,before['staff_id'],tid,'annual_vaccine_rescheduled:'+uuid4().hex,recovery.dump({'label':before['label'],'day':before['day'],'quarters':before['quarters'],'new_due':after['due']}),recovery.stamp()))
    history._event(db,rid,'ANNUAL_VACCINE_RESCHEDULED',uid,'admin',reason,{'before':before,'after':after,'instance_id':change['instance_id']})
