"""Explicit non-occurrence correction. Archive exact erroneous active rows, not care.
Caller owns the write transaction. Never infers record ownership from matching dates.
"""
import json
from uuid import uuid4
import clinical_record_correction as clinical
import report_history as history


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_clinical_voids (
        void_id TEXT PRIMARY KEY, fact_id TEXT NOT NULL, report_id TEXT NOT NULL,
        animal_id INTEGER NOT NULL, stay_id TEXT NOT NULL, table_name TEXT NOT NULL,
        record_key TEXT NOT NULL, archived_row TEXT NOT NULL, actor_id INTEGER NOT NULL,
        reason TEXT NOT NULL, evidence_reference TEXT NOT NULL, occurred_at TEXT NOT NULL,
        observation_sequence INTEGER NOT NULL UNIQUE, UNIQUE(fact_id,table_name,record_key))''')
    db.execute('CREATE TABLE IF NOT EXISTS weekly_clinical_void_cancelled_tasks (report_id TEXT NOT NULL, instance_id TEXT NOT NULL, task_id TEXT NOT NULL, PRIMARY KEY(report_id,instance_id))')
    for op in ('UPDATE','DELETE'):
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_void_cancelled_no_{op.lower()}
        BEFORE {op} ON weekly_clinical_void_cancelled_tasks BEGIN SELECT RAISE(ABORT,'void compensation is immutable'); END''')
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_clinical_void_no_{op.lower()}
        BEFORE {op} ON weekly_clinical_voids BEGIN SELECT RAISE(ABORT,'clinical voids are append-only'); END''')


def _independent_doses(db,aid,stay,report_id,table,other_rows):
    """Prove each preserved row has a distinct, currently verified source.

    Only vaccine doses are supported here; deworming keys span stays and require
    separate historical review. Never infer a source from a date or label.
    """
    if table!='vaccination_records':return []
    proven=[]
    for row in other_rows:
        key=clinical.key_of(table,row)
        owners=db.execute("""SELECT f.fact_id,f.report_id FROM weekly_clinical_record_origins o
            JOIN weekly_care_facts f ON f.fact_id=o.fact_id
            WHERE o.table_name=? AND o.record_key=? AND f.animal_id=?
            AND f.report_id!=? AND f.status='verified_performed'""",(table,clinical.dump(key),aid,report_id)).fetchall()
        if len(owners)!=1:continue
        owner=owners[0]
        try:
            f,r,owner_stay=clinical._scope(db,owner['fact_id'],True)
            source_records=clinical.records(db,owner['fact_id'],True)
        except ValueError:continue
        if owner_stay!=stay or not source_records or not all(x['matches'] and x['record'] for x in source_records):continue
        if not any(x['table']==table and x['key']==key and x['record']==row for x in source_records):continue
        if not db.execute("SELECT 1 FROM weekly_tasks WHERE task_id=? AND animal_id=? AND state='done'",(r['task_id'],aid)).fetchone():continue
        # A verified dose also needs its own captured affirmative field event.
        if not db.execute("SELECT 1 FROM weekly_recovery_field_events WHERE report_id=? AND stay_id=? AND field='vaccinated' AND value=?",(r['report_id'],stay,clinical.dump('yes'))).fetchone():continue
        proven.append({'key':key,'fact_id':f['fact_id'],'report_id':r['report_id'],'task_id':r['task_id'],'record':row})
    return proven


def preview(db,fact_id,manager,recovery):
    f,r,stay=clinical._scope(db,fact_id,manager)
    if f['status']!='disputed': raise ValueError('須先將錯誤照護事實標記爭議')
    records=clinical.records(db,fact_id,manager)
    payload=clinical.origin_rows(db,f)
    if not records or len(records)!=sum(len(v) for v in payload.values()): raise ValueError('缺少完整醫療紀錄來源')
    if not all(x['matches'] and x['record'] and x['record']['animal_id']==f['animal_id'] for x in records): raise ValueError('醫療紀錄已變動或來源不明')
    aid=f['animal_id']; blockers=[]
    if not db.execute("SELECT 1 FROM weekly_tasks WHERE task_id=? AND state='done'",(r['task_id'],)).fetchone():raise ValueError('原回報任務已變動')
    impact=recovery.downstream(db,r['report_id'])
    if impact['uncertain'] or impact['cycle']: blockers.append('unverified_dependencies')
    # Cancel only proven exclusive, unstarted record-update descendants. Other
    # dependent work is not erased merely because a source report was wrong.
    cancellations=[]
    for t in impact['tasks']:
        if t['state']=='cancelled':continue
        tid=t['task_id']; root=t['root_task_id']
        live=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()
        iid=recovery.task_journal.current(db,tid)
        edge=db.execute("SELECT edge_kind FROM weekly_report_instance_dependencies WHERE report_id=? AND child_task_id=? AND root_task_id=?",(r['report_id'],tid,root)).fetchone()
        # A vaccine record-update report can itself introduce a dose and create
        # its annual task. Cancel only when the immutable annual binding proves
        # that this exact instance schedules one of the rows being voided.
        annual_owned=False
        if t['label']=='疫苗施打' and iid and live and clinical.exists(db,'weekly_annual_vaccine_sources'):
            binding=db.execute('SELECT * FROM weekly_annual_vaccine_sources WHERE instance_id=?',(iid,)).fetchone()
            for item in records:
                if item['table']!='vaccination_records' or not binding:continue
                origin=db.execute('SELECT projection_sequence FROM weekly_clinical_record_origins WHERE fact_id=? AND table_name=? AND record_key=?',(fact_id,item['table'],clinical.dump(item['key']))).fetchone()
                if (origin and binding['task_id']==tid and binding['report_id']==r['report_id'] and binding['animal_id']==aid and binding['stay_id']==stay and binding['dose_id']==item['key']['id'] and binding['dose_observation']==origin[0] and live['due']==item['record']['next_due_date']):
                    annual_owned=True
        exclusive=bool(tid==root and edge and edge[0]=='created' and t['impact_action']=='candidate_cancel_pending' and not t['other_sources'] and (t['label'] in ('更新疫苗紀錄','更新驅蟲紀錄','更新驅蟲狀態') or annual_owned) and live and iid)
        if exclusive and clinical.exists(db,'weekly_report_owned_tasks'):
            exclusive=bool(db.execute('SELECT 1 FROM weekly_report_owned_tasks WHERE task_id=?',(root,)).fetchone())
        for table,col in [('weekly_new_tasks','task_id'),('weekly_reports','task_id'),('weekly_issues','task_id'),('task_photos','task_id'),('weekly_retained_dependencies','child_id')]:
            if clinical.exists(db,table) and db.execute('SELECT 1 FROM '+table+' WHERE '+col+'=?',(tid,)).fetchone():exclusive=False
        if clinical.exists(db,'generated_tasks') and db.execute('SELECT 1 FROM generated_tasks WHERE animal_id=? AND label=?',(aid,t['label'])).fetchone():exclusive=False
        if db.execute('SELECT 1 FROM weekly_tasks WHERE task_id=?',('carry:'+tid,)).fetchone():exclusive=False
        if iid and any(iid in x[0] or iid==x[1] for x in db.execute('SELECT groups_json,target_instance FROM weekly_task_existence_rules WHERE animal_id=?',(aid,))):exclusive=False
        if not exclusive:blockers.append('dependent_task:'+tid)
        else:cancellations.append({'task':dict(live),'instance_id':iid})
    cancelled_ids={x['task']['task_id'] for x in cancellations}
    labels={'vaccination_records':'疫苗','deworming_events':'驅蟲'}
    related={}; preserved=[]
    affected_ids={t['task_id'] for t in impact['tasks']}
    for table in sorted({x['table'] for x in records}):
        tasks,legacy=clinical._related(db,aid,table)
        rows=[dict(x) for x in db.execute('SELECT * FROM '+table+' WHERE animal_id=?', (aid,))]
        target_keys={clinical.dump(x['key']) for x in records if x['table']==table}
        others=[row for row in rows if clinical.dump(clinical.key_of(table,row)) not in target_keys]
        proven=_independent_doses(db,aid,stay,r['report_id'],table,others)
        preserved.extend(proven)
        independent_tasks={x['task_id'] for x in proven}
        # An unstarted, undated vaccine-record check is independent of a
        # particular dose. Keep it (and its placement), rather than treating
        # it as a reason that a proven erroneous dose cannot be voided.
        independent_checks=set()
        if table=='vaccination_records':
            for t in tasks:
                tid=t['task_id']
                if (t['label']=='確認疫苗紀錄' and t['state']=='pending' and not t['due']
                    and tid not in affected_ids and tid!=r['task_id']
                    and not db.execute('SELECT 1 FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()):
                    incarnation=db.execute('SELECT stay_id,provenance FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(tid,)).fetchone()
                    if incarnation and incarnation['stay_id']==stay and incarnation['provenance']=='observed_insert':
                        independent_checks.add(tid)
        active=[t for t in tasks if t['task_id']!=r['task_id'] and t['state']!='cancelled' and t['task_id'] not in cancelled_ids and t['task_id'] not in independent_tasks and t['task_id'] not in independent_checks]
        if active or any(legacy.values()):blockers.append('related_schedule:'+table)
        related[table]={'tasks':tasks,'legacy':legacy,'rows':rows,'preserved_independent_checks':sorted(independent_checks)}
        if len(proven)!=len(others):blockers.append('other_clinical_rows:'+table)
    if clinical.exists(db,'task_vaccination_link'):
        for item in records:
            if item['table']=='vaccination_records' and db.execute('SELECT 1 FROM task_vaccination_link WHERE record_id=?',(item['key']['id'],)).fetchone():blockers.append('legacy_vaccination_record_link')
    # Other clinical reports require review unless they are proven independent
    # owners of a preserved, verified dose.
    other=[dict(x) for x in db.execute('''SELECT i.report_id,i.task_id,t.label FROM weekly_report_instances i JOIN weekly_tasks t ON t.task_id=i.task_id WHERE i.animal_id=? AND i.status='active' AND i.report_id!=?''',(aid,r['report_id'])) if any(labels[t] in x['label'] for t in related)]
    independent_reports={x['report_id'] for x in preserved}
    if any(x['report_id'] not in independent_reports for x in other):blockers.append('other_active_clinical_reports')
    snapshot=recovery.field_snapshot(db,aid)
    replay=recovery.replay_plan(db,r['report_id'],snapshot,exclude_fact=True)
    if replay['unverified']: blockers.append('unverified_replay')
    if preserved and replay['changes'].get('vaccinated',snapshot['fields']['vaccinated'])!='yes':blockers.append('independent_dose_field_conflict')
    state={'fact':f,'report':r,'stay':stay,'records':records,'impact':impact,'related':related,'other':other,'snapshot':snapshot,'replay':replay,'version':recovery.recovery_projection.version(db,aid),'blockers':blockers,'cancellations':cancellations,'preserved_independent_doses':preserved}
    return {'fact_id':fact_id,'report_id':r['report_id'],'records':records,'clinical_changes':replay['changes'],'blockers':blockers,'fingerprint':clinical.digest(state),'task_remains_completed':True,'cancellations':cancellations,'preserved_independent_doses':preserved}


def apply(db,fact_id,manager,uid,reason,evidence,fingerprint,key,recovery,*,amendment_reconciler=None):
    if not manager: raise PermissionError('只有管理者可作廢誤報醫療紀錄')
    if not db.in_transaction: raise ValueError('須在寫入交易執行')
    if not reason.strip() or not evidence.strip() or not key.strip(): raise ValueError('須提供原因、佐證與操作識別')
    digest=recovery.operation_hash('clinical_void:'+fact_id,{'reason':reason,'evidence':evidence,'fingerprint':fingerprint})
    prior=recovery.prior_operation(db,uid,key,digest)
    if prior is not None:return prior
    p=preview(db,fact_id,manager,recovery)
    if p['fingerprint']!=fingerprint or p['blockers']:raise ValueError('預覽已失效或仍有依賴：'+','.join(p['blockers']))
    f,r,stay=clinical._scope(db,fact_id,manager)
    aid=f['animal_id']; ids=[]
    # Savepoint ensures even a caller catching the error cannot commit half a void.
    db.execute('SAVEPOINT clinical_void_v5')
    try:
        for item in p['records']:
            table,k,row=item['table'],item['key'],item['record']
            if db.execute('DELETE FROM '+table+' WHERE '+' AND '.join(c+'=?' for c in clinical.TABLES[table]),tuple(k[c] for c in clinical.TABLES[table])).rowcount!=1: raise ValueError('紀錄已變動')
            observed=clinical._last_observation(db,table,k,aid)
            if not observed or observed['operation']!='delete' or json.loads(observed['before_row'])!=row:raise ValueError('缺少作廢觀測事件')
            vid=uuid4().hex;ids.append(vid)
            db.execute('INSERT INTO weekly_clinical_voids VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',(vid,fact_id,r['report_id'],aid,stay,table,clinical.dump(k),clinical.dump(row),uid,reason.strip(),evidence.strip(),recovery.stamp(),observed['sequence']))
        if db.execute("UPDATE weekly_care_facts SET status='verified_not_performed' WHERE fact_id=? AND status='disputed'",(fact_id,)).rowcount!=1:raise ValueError('照護事實已變動')
        def audit(db,task,uid,operation):
            recovery.recovery_projection.audit(db,task,uid,'admin',operation)
            if clinical.exists(db,'weekly_task_operation_history'):
                db.execute('INSERT INTO weekly_task_operation_history(task_id,user_id,operation,occurred_at,before_payload) VALUES (?,?,?,?,?)',(task['task_id'],uid,operation,recovery.stamp(),recovery.dump({'task':task,'reason':reason})))
        cancelled=[]
        if amendment_reconciler is not None:
            # Internal callback only: same savepoint, the amendment service
            # applies the manager's exact retain/cancel choices and new target.
            amendment_reconciler(p['cancellations'])
            for item in p['cancellations']:
                tid=item['task']['task_id']
                live=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(tid,)).fetchone()
                if not live or db.execute('SELECT 1 FROM weekly_report_instance_dependencies WHERE report_id=? AND child_task_id=?',(r['report_id'],tid)).fetchone():
                    raise ValueError('醫療作廢的衍生來源尚未完成審核')
                if live['state']=='cancelled':
                    if any(live[k] is not None for k in ('staff_id','day','start') if k in live.keys()):
                        raise ValueError('取消任務未釋放派工')
                    db.execute('INSERT INTO weekly_clinical_void_cancelled_tasks VALUES (?,?,?)',(r['report_id'],item['instance_id'],tid))
                    cancelled.append(tid)
                elif dict(live)!=item['task'] or not db.execute('SELECT 1 FROM weekly_new_tasks WHERE task_id=?',(tid,)).fetchone():
                    raise ValueError('保留任務須保有原派工及獨立來源')
        else:
            for item in p['cancellations']:
                task=item['task']; tid=task['task_id']
                if recovery.task_journal.current(db,tid)!=item['instance_id']:raise ValueError('衍生任務已變動')
                recovery.cancel_pending_task(db,r['report_id'],task,uid,'admin',reason,audit,preserve_row=True)
                db.execute('INSERT INTO weekly_clinical_void_cancelled_tasks VALUES (?,?,?)',(r['report_id'],item['instance_id'],tid))
                if clinical.exists(db,'weekly_report_dependencies'):db.execute('DELETE FROM weekly_report_dependencies WHERE parent_id=? AND child_id=?',(r['task_id'],tid))
                if clinical.exists(db,'weekly_report_owned_tasks'):db.execute('DELETE FROM weekly_report_owned_tasks WHERE task_id=?',(tid,))
                cancelled.append(tid)
        recovery.apply_replay(db,r['report_id'],recovery.field_snapshot(db,aid))
        history._event(db,r['report_id'],'CLINICAL_RECORD_VOIDED',uid,'admin',reason.strip(),{'void_ids':ids,'evidence_reference':evidence.strip(),'report_remains_active':True})
        if clinical.exists(db,'weekly_events'):db.execute("INSERT INTO weekly_events(animal_id,event) VALUES (?,'clinical_record_voided')",(aid,))
        if clinical.exists(db,'care_summary_cache'):db.execute('DELETE FROM care_summary_cache WHERE task_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?)',(aid,))
        response={'ok':True,'void_ids':ids,'report_id':r['report_id'],'status':'verified_not_performed','task_remains_completed':True,'cancelled_tasks':cancelled,'preserved_independent_doses':[x['key'] for x in p['preserved_independent_doses']]}
        recovery.save_operation(db,uid,key,digest,response)
    except BaseException:
        db.execute('ROLLBACK TO clinical_void_v5');db.execute('RELEASE clinical_void_v5');raise
    db.execute('RELEASE clinical_void_v5')
    return response
