"""Shared report effects, dependency provenance and conservative clinical correction.

The weekly report transaction is the only writer of report effects. Legacy
reports lack reliable before-images; they may be reviewed but never guessed.
"""
import json
import sqlite3
import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import care_workflow as care

FIELDS = ('health_status', 'vaccinated', 'dewormed', 'sterilized')
MEDICAL_TABLES = ('vaccination_records', 'deworming_events')


def rows(db, sql, args=()):
    return [dict(r) for r in db.execute(sql, args)]


def migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS ai_reversal_previews (
        preview_id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, session_id TEXT,
        animal_id INTEGER NOT NULL, task_id TEXT NOT NULL, mode TEXT NOT NULL,
        plan_hash TEXT NOT NULL, created_at TEXT NOT NULL, expires_at TEXT NOT NULL)""")
    columns={r[1] for r in db.execute('PRAGMA table_info(ai_reversal_previews)')}
    for name,kind in (('chat_session_id','TEXT'),('chat_session_version','INTEGER')):
        if name not in columns:db.execute('ALTER TABLE ai_reversal_previews ADD COLUMN '+name+' '+kind)
    db.execute("CREATE INDEX IF NOT EXISTS ai_reversal_previews_owner ON ai_reversal_previews(user_id,task_id)")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_effects (
        task_id TEXT PRIMARY KEY, before_payload TEXT NOT NULL, after_payload TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_dependencies (
        parent_id TEXT NOT NULL, child_id TEXT NOT NULL, PRIMARY KEY(parent_id,child_id))""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_owned_tasks (task_id TEXT PRIMARY KEY)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_retained_dependencies (
        parent_id TEXT NOT NULL, child_id TEXT NOT NULL, result TEXT NOT NULL,
        PRIMARY KEY(parent_id,child_id,result))""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_clinical_versions (
        animal_id INTEGER NOT NULL, field TEXT NOT NULL, version INTEGER NOT NULL,
        PRIMARY KEY(animal_id,field))""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS weekly_report_provenance_cleanup
        AFTER DELETE ON weekly_tasks BEGIN
          DELETE FROM weekly_report_effects WHERE task_id=OLD.task_id;
          DELETE FROM weekly_report_dependencies WHERE parent_id=OLD.task_id OR child_id=OLD.task_id;
          DELETE FROM weekly_report_owned_tasks WHERE task_id=OLD.task_id;
          DELETE FROM weekly_retained_dependencies WHERE parent_id=OLD.task_id OR child_id=OLD.task_id;
        END""")
    for field in FIELDS:
        # Count even a same-value write: another valid report may affirm it.
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_clinical_version_{field}
            AFTER UPDATE OF {field} ON animals BEGIN
              INSERT INTO weekly_clinical_versions VALUES (NEW.id,'{field}',1)
                ON CONFLICT(animal_id,field) DO UPDATE SET version=version+1;
            END""")


def snapshot(db, animal_id):
    animal = dict(db.execute('SELECT * FROM animals WHERE id=?',(animal_id,)).fetchone())
    versions = {r['field']:r['version'] for r in db.execute(
        'SELECT field,version FROM weekly_clinical_versions WHERE animal_id=?',(animal_id,))}
    return {'fields':{f:animal[f] for f in FIELDS},
            'versions':{f:versions.get(f,0) for f in FIELDS},
            'intake_date':animal['intake_date'],
            **{table:rows(db,f'SELECT * FROM {table} WHERE animal_id=?',(animal_id,))
               for table in MEDICAL_TABLES}}


def save_effects(db, task_id, before, after):
    db.execute('INSERT OR REPLACE INTO weekly_report_effects VALUES (?,?,?)',
               (task_id,json.dumps(before,ensure_ascii=False),json.dumps(after,ensure_ascii=False)))


def root(task_id):
    while task_id.startswith('carry:'):
        task_id=task_id.removeprefix('carry:')
    return task_id


def child_id(db, parent):
    base='followup:'+parent
    return base if not db.execute('SELECT 1 FROM weekly_tasks WHERE task_id=?',(base,)).fetchone() else base+':'+uuid4().hex


def link(db, parent, child, created=False):
    child=root(child)
    if created:
        db.execute('INSERT OR IGNORE INTO weekly_report_owned_tasks VALUES (?)',(child,))
    db.execute('INSERT OR IGNORE INTO weekly_report_dependencies VALUES (?,?)',(parent,child))


def from_surgery(db, task_id):
    child=root(task_id)
    if db.execute("""SELECT 1 FROM weekly_report_dependencies d
        JOIN weekly_tasks t ON t.task_id=d.parent_id
        JOIN weekly_reports r ON r.task_id=d.parent_id
        WHERE d.child_id=? AND t.label='絕育手術' AND r.result='done'""",(child,)).fetchone():
        return True
    # Legacy tasks created before provenance was introduced.
    if (db.execute('SELECT 1 FROM weekly_report_dependencies WHERE child_id=?',(child,)).fetchone()
            or db.execute('SELECT 1 FROM weekly_report_owned_tasks WHERE task_id=?',(child,)).fetchone()):
        return False
    return child.startswith('followup:') and bool(db.execute(
        "SELECT 1 FROM weekly_tasks WHERE task_id=? AND label='絕育手術'",
        (child.removeprefix('followup:'),)).fetchone())


def retained(db, parent, label, result, due=None):
    for r in db.execute("""SELECT child_id FROM weekly_retained_dependencies
        WHERE parent_id=? AND result=?""",(parent,result)):
        for task in rows(db,"SELECT * FROM weekly_tasks WHERE label=? AND state IN ('in_progress','done')",(label,)):
            if root(task['task_id'])==r['child_id'] and (due is None or task['due']==due):
                return task['task_id']
    return None


def completed_replay(db, parent, result):
    """Historical re-registration after actual downstream care must not replay clinical writes."""
    retained_roots={r[0] for r in db.execute(
        'SELECT child_id FROM weekly_retained_dependencies WHERE parent_id=? AND result=?',(parent,result))}
    if not retained_roots:
        return None
    parent_row=db.execute('SELECT animal_id FROM weekly_tasks WHERE task_id=?',(parent,)).fetchone()
    if not parent_row:
        return None
    completed=db.execute("""SELECT t.task_id FROM weekly_tasks t JOIN weekly_reports r ON r.task_id=t.task_id
        WHERE t.animal_id=? AND t.state='done'""",(parent_row[0],))
    if not any(root(row[0]) in retained_roots for row in completed):
        return None
    archived=db.execute('SELECT payload FROM weekly_report_withdrawals WHERE task_id=? ORDER BY id DESC LIMIT 1',(parent,)).fetchone()
    if not archived:
        return None
    context=json.loads(archived[0])
    return context if context.get('report',{}).get('result')==result else None


def dependencies(db, record):
    task_id=record['task_id']
    roots={r[0] for r in db.execute('SELECT child_id FROM weekly_report_dependencies WHERE parent_id=?',(task_id,))}
    # Include historical explicit follow-up IDs and carry descendants. For old
    # reports, missing provenance prevents automatic cancellation when uncertain.
    has_effects=db.execute('SELECT 1 FROM weekly_report_effects WHERE task_id=?',(task_id,)).fetchone()
    if not has_effects:
        roots.add('followup:'+task_id)
    baseline=db.execute('SELECT event_id FROM weekly_health_report_baseline WHERE task_id=?',(task_id,)).fetchone()
    if baseline:
        roots.add('health-event:'+str(baseline[0]))
    candidates=rows(db,'SELECT * FROM weekly_tasks WHERE animal_id=?',(record['animal_id'],))
    groups={}
    for child in candidates:
        key=root(child['task_id'])
        if key in roots:
            groups.setdefault(key,[]).append(child)
    result=[]
    for key,children in groups.items():
        other=db.execute("""SELECT 1 FROM weekly_report_dependencies d
            JOIN weekly_reports r ON r.task_id=d.parent_id
            WHERE d.child_id=? AND d.parent_id!=?""",(key,task_id)).fetchone()
        manual=any(db.execute('SELECT 1 FROM weekly_new_tasks WHERE task_id=?',(c['task_id'],)).fetchone() for c in children)
        owned=db.execute('SELECT 1 FROM weekly_report_owned_tasks WHERE task_id=?',(key,)).fetchone()
        # Legacy source reconstruction is deliberately conservative.
        exclusive=bool((owned or (baseline and key=='health-event:'+str(baseline[0])))
                       and has_effects and not other and not manual)
        started=any(c['state'] in ('in_progress','done') for c in children)
        result.append({'root':key,'tasks':children,'exclusive':exclusive,'started':started,
                       'uncertain':not bool(has_effects) and not other and not manual})
    return result


def independent_clinical_source(db, group, record):
    """Check current, transaction-local facts, not a second connection's stale view."""
    aid=record['animal_id']
    animal=db.execute('SELECT * FROM animals WHERE id=?',(aid,)).fetchone()
    for child in group['tasks']:
        label=child['label']
        if db.execute('SELECT 1 FROM generated_tasks WHERE animal_id=? AND label=?',(aid,label)).fetchone():
            return True
        if label=='優先確認健康狀況' and animal['health_status'] in ('sick','injured','serious'):
            return True
        if label=='疫苗施打' and child['due']:
            latest=db.execute("""SELECT next_due_date FROM vaccination_records WHERE animal_id=?
                AND vaccine_type='general' ORDER BY administered_date DESC,id DESC LIMIT 1""",(aid,)).fetchone()
            if latest and latest[0]==child['due']:
                return True
        if label=='基礎驅蟲' and db.execute('SELECT 1 FROM animal_stay_history WHERE animal_id=?',(aid,)).fetchone():
            if not db.execute('SELECT 1 FROM deworming_events WHERE animal_id=? AND intake_date=?',(aid,animal['intake_date'])).fetchone():
                return True
    return False


def status(db, record, sid, today):
    if not record or (sid is not None and record['staff_id']!=sid):
        return {'allowed':False,'reason':'找不到可收回的本人回報','requires_review':False,'can_correct':False}
    effects=db.execute('SELECT after_payload FROM weekly_report_effects WHERE task_id=?',(record['task_id'],)).fetchone()
    current_intake=db.execute('SELECT intake_date FROM animals WHERE id=?',(record['animal_id'],)).fetchone()[0]
    can_correct=bool(effects and json.loads(effects[0])['intake_date']==current_intake)
    issue=db.execute('SELECT resolved_at FROM weekly_issues WHERE task_id=?',(record['task_id'],)).fetchone()
    children=dependencies(db,record)
    reasons=[]
    if not record['is_active']:reasons.append('動物已離所')
    if record['reported_at'][:10]!=today:reasons.append('跨日回報')
    if issue and issue['resolved_at']:reasons.append('問題已結案')
    if any(c['started'] for c in children):reasons.append('衍生任務已開始或完成')
    if any(c['uncertain'] for c in children):reasons.append('舊回報的衍生來源無法確認')
    cancellable=[c for c in children if c['exclusive'] and not c['started'] and not independent_clinical_source(db,c,record)]
    return {'allowed':sid is None or (bool(record['is_active']) and not reasons),
            'reason':'；'.join(reasons) if reasons else None,'requires_review':bool(reasons),
            'can_correct':can_correct,
            'cancel_count':len(cancellable),
            'retain_count':len(children)-len(cancellable)}


def restore_clinical(db, record):
    effects=db.execute('SELECT * FROM weekly_report_effects WHERE task_id=?',(record['task_id'],)).fetchone()
    if not effects:
        raise ValueError('舊回報沒有原始資料快照，不能自動復原醫療資料')
    before,after=json.loads(effects['before_payload']),json.loads(effects['after_payload'])
    aid=record['animal_id']
    current=snapshot(db,aid)
    if current['intake_date']!=after['intake_date']:
        raise ValueError('動物入所期間已變更，須人工核對醫療紀錄')
    preserved=[]
    other_effects=[]
    for row in rows(db,"""SELECT e.* FROM weekly_report_effects e JOIN weekly_reports r ON r.task_id=e.task_id
        JOIN weekly_tasks t ON t.task_id=e.task_id WHERE t.animal_id=? AND e.task_id!=?""",(aid,record['task_id'])):
        other_effects.append((row['task_id'],json.loads(row['before_payload']),json.loads(row['after_payload'])))
    for field in FIELDS:
        previous_version=before['versions'][field]
        report_version=after['versions'][field]
        if previous_version==report_version:
            continue
        if current['versions'][field]!=report_version or current['fields'][field]!=after['fields'][field]:
            # Do not overwrite a subsequent valid write. Rebase only a directly
            # linked successor's before-image, so a later correction of that
            # successor cannot resurrect the now-invalid value.
            successors=[(tid,b,a) for tid,b,a in other_effects if
                        b['versions'][field]==report_version and a['versions'][field]>report_version]
            if len(successors)==1:
                tid,b,a=successors[0]
                b['fields'][field]=before['fields'][field]
                b['versions'][field]=previous_version
                save_effects(db,tid,b,a)
            preserved.append(field)
        else:
            if current['fields'][field]!=before['fields'][field]:
                db.execute(f'UPDATE animals SET {field}=? WHERE id=?',(before['fields'][field],aid))
            new_version=db.execute('SELECT version FROM weekly_clinical_versions WHERE animal_id=? AND field=?',(aid,field)).fetchone()[0]
            predecessors=[(tid,b,a) for tid,b,a in other_effects if
                          a['versions'][field]==previous_version and b['versions'][field]<previous_version]
            if len(predecessors)==1:
                tid,b,a=predecessors[0]
                a['versions'][field]=new_version
                save_effects(db,tid,b,a)
    # Remove only rows introduced by this exact report, never a pre-existing
    # administration. Later reports in the same workflow may rely on these rows.
    for table in MEDICAL_TABLES:
        inserted=[r for r in after[table] if r not in before[table]]
        group='疫苗' if table=='vaccination_records' else '驅蟲'
        labels=tuple(care.GROUPS[group])
        marks=','.join('?' for _ in labels)
        later=db.execute(f"""SELECT 1 FROM weekly_reports r JOIN weekly_tasks t ON t.task_id=r.task_id
            WHERE t.animal_id=? AND r.task_id!=? AND t.label IN ({marks})
            AND julianday(r.reported_at)>=julianday(?)""",(aid,record['task_id'],*labels,record['reported_at'])).fetchone()
        for row in inserted:
            field='vaccinated' if table=='vaccination_records' else 'dewormed'
            if row not in current[table] or later or current['versions'][field]!=after['versions'][field]:
                preserved.append(table)
                continue
            if table=='vaccination_records':
                if db.execute('SELECT 1 FROM task_vaccination_link WHERE record_id=? AND animal_id=?',(row['id'],aid)).fetchone():
                    preserved.append(table)
                    continue
                db.execute('DELETE FROM vaccination_records WHERE id=? AND animal_id=?',(row['id'],aid))
            else:
                db.execute('DELETE FROM deworming_events WHERE animal_id=? AND intake_date=? AND completed_date=?',
                           (aid,row['intake_date'],row['completed_date']))
    return sorted(set(preserved))


def child_decisions(db,record,groups):
    """The same decision used by preview and the real withdrawal transaction."""
    decisions=[]
    for group in groups:
        if group['started']:
            decision,reason='retain','衍生任務已開始或完成，保留實際照護'
        elif group['uncertain']:
            decision,reason='retain','舊回報來源不完整，須人工核對'
        elif not group['exclusive']:
            decision,reason='retain','另有有效來源、人工建立，或不能確認為本回報專屬'
        elif independent_clinical_source(db,group,record):
            decision,reason='retain','醫療資料仍有獨立照護需求'
        else:
            decision,reason='remove_pending','僅本回報產生，且沒有其他有效照護需求'
        decisions.append((group,decision,reason))
    return decisions


def preview_fingerprint(db, animal_id, task_id, sid, today, mode):
    """Conservative same-animal fingerprint, including version counters and active sources."""
    tables = {}
    selectors = {
        'weekly_tasks': 'animal_id=?',
        'weekly_issues': 'animal_id=?',
        'weekly_events': 'animal_id=?',
        **{table:'task_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?)'
           for table in ('weekly_reports','weekly_report_effects','weekly_report_owned_tasks',
             'weekly_new_tasks','weekly_health_report_baseline','ai_task_versions',
             'weekly_task_operation_history','weekly_report_withdrawals')},
        **{table:'parent_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?) OR child_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?)'
           for table in ('weekly_report_dependencies','weekly_retained_dependencies')},
    }
    canonical=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    for table, where in selectors.items():
        tables[table]=sorted(rows(db,'SELECT * FROM '+table+' WHERE '+where,(animal_id,)*where.count('?')),key=canonical)
    animal=dict(db.execute('SELECT id,is_active,intake_date FROM animals WHERE id=?',(animal_id,)).fetchone())
    state={'animal':animal,'clinical':snapshot(db,animal_id),'tables':tables,
           'task_id':task_id,'staff':sid,'day':today,'mode':mode}
    for table in MEDICAL_TABLES:
        state['clinical'][table]=sorted(state['clinical'][table],key=canonical)
    return hashlib.sha256(canonical(state).encode()).hexdigest()


def store_preview(db,uid,animal_id,task_id,mode,plan_hash,session_id=None,chat_session_id=None,chat_session_version=None):
    created=datetime.now(timezone.utc)
    pid=uuid4().hex
    db.execute('DELETE FROM ai_reversal_previews WHERE expires_at<=?',(created.isoformat(),))
    db.execute("""INSERT INTO ai_reversal_previews
        (preview_id,user_id,session_id,animal_id,task_id,mode,plan_hash,created_at,expires_at,chat_session_id,chat_session_version)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)""",(pid,uid,session_id,animal_id,task_id,mode,plan_hash,
        created.isoformat(),(created+timedelta(minutes=15)).isoformat(),chat_session_id,chat_session_version))
    return pid


def authorization_context(authorization):
    """Bind a preview to the authenticated login without retaining bearer credentials."""
    return hashlib.sha256(authorization.strip().encode('utf-8')).hexdigest()


def validate_preview(db,pid,uid,record,sid,today,mode,session_id,consume=True):
    p=db.execute('SELECT * FROM ai_reversal_previews WHERE preview_id=? AND user_id=?',(pid,uid)).fetchone()
    if (not p or p['task_id']!=record['task_id'] or p['animal_id']!=record['animal_id']
        or not session_id or p['session_id']!=session_id
        or p['mode']!=mode or datetime.fromisoformat(p['expires_at'])<=datetime.now(timezone.utc)
        or p['plan_hash']!=preview_fingerprint(db,record['animal_id'],record['task_id'],sid,today,mode)):
        raise ValueError('逆向操作預覽已失效，請重新核對最新影響')
    if p['chat_session_id'] is not None:
        session=db.execute('SELECT session_version,auth_context,expires_at FROM ai_chat_sessions WHERE user_id=? AND session_id=?',
                           (uid,p['chat_session_id'])).fetchone()
        if (not session or session['session_version']!=p['chat_session_version'] or session['auth_context']!=session_id
            or not session['expires_at'] or datetime.fromisoformat(session['expires_at'])<=datetime.now(timezone.utc)):
            raise ValueError('對話版本已變動，請重新核對逆向預覽')
    # Consumption and the real operation share the same transaction. On any
    # writer/policy error the deletion rolls back with the rest of the operation.
    if consume and db.execute('DELETE FROM ai_reversal_previews WHERE preview_id=?',(pid,)).rowcount!=1:
        raise ValueError('逆向操作預覽已使用')


def build_withdrawal_plan(db,record,sid,today,mode='completion'):
    """Read-only preview: simulate correction on a private in-memory snapshot.
    The live database is never written, including when restore_clinical fails.
    """
    if mode not in ('completion','correction'):
        raise ValueError('請選擇收回完成回報或誤報更正')
    if db.in_transaction:
        raise ValueError('請使用獨立唯讀連線產生預覽')
    clone=sqlite3.connect(':memory:')
    clone.row_factory=sqlite3.Row
    try:
        db.backup(clone)
        r=clone.execute("""SELECT r.*,t.animal_id,t.label,t.staff_id AS assigned_staff_id,t.day,a.is_active
            FROM weekly_reports r JOIN weekly_tasks t ON t.task_id=r.task_id
            JOIN animals a ON a.id=t.animal_id WHERE r.task_id=? AND t.state='done'
            AND (? IS NULL OR (r.staff_id=? AND t.staff_id=?))""",(record['task_id'],sid,sid,sid)).fetchone()
        if not r:
            raise ValueError('找不到可收回的本人回報')
        fingerprint=preview_fingerprint(clone,r['animal_id'],r['task_id'],sid,today,mode)
        policy=status(clone,r,sid,today)
        groups=dependencies(clone,r)
        before=snapshot(clone,r['animal_id'])
        preserved=[]
        if mode=='correction' and not policy['can_correct']:
            return {'plan_hash':fingerprint,'mode':mode,'policy':policy,'blocked':'缺少原始快照或入所期間已變更，請人工核對醫療資料',
                    'children':[],'clinical_changes':{},'preserved':list(FIELDS)+list(MEDICAL_TABLES)}
        if mode=='correction':
            preserved=restore_clinical(clone,r)
        after=snapshot(clone,r['animal_id'])
        changes={f:{'before':before['fields'][f],'after':after['fields'][f]}
                 for f in FIELDS if before['fields'][f]!=after['fields'][f]}
        for table in MEDICAL_TABLES:
            removed=sum(row not in after[table] for row in before[table])
            if removed:changes[table]={'removed_records':removed}
        children=[]
        for group,decision,reason in child_decisions(clone,r,groups):
            for child in group['tasks']:
                remove=decision=='remove_pending' and child['state']=='pending'
                children.append({'task_id':child['task_id'],'label':care.display_label(child['label']),
                    'state':child['state'],'action':'remove' if remove else 'retain',
                    'reason':reason,'assigned':child['staff_id'] is not None,
                    'released_quarters':child['quarters'] if remove and child['staff_id'] is not None else 0})
        cross_day=r['reported_at'][:10]!=today
        return {'plan_hash':fingerprint,'mode':mode,'policy':policy,'blocked':None,'children':children,
                'original_state':'cancelled' if not r['is_active'] else 'pending',
                'retain_assignment':bool(r['assigned_staff_id'] is not None and (not cross_day or not r['is_active'])),
                'cross_day':cross_day,'animal_exited':not bool(r['is_active']),
                'clinical_changes':changes,'preserved':preserved,
                'unchanged_clinical':[f for f in (*FIELDS,*MEDICAL_TABLES) if f not in changes]}
    finally:
        clone.close()
