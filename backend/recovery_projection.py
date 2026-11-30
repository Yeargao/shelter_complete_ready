"""Append-only observed projection history for tasks, issues and clinical rows.

A baseline is the state at migration, not an invented pre-migration history.
Replay does not execute care or silently repair drift. Workload is measured in
quarter-hours, the same unit used by the schedule projection.
"""
import json
from collections import defaultdict
import stay_scope

# Only these fixed identifiers are interpolated into SQL.
TABLE_KEYS={'weekly_tasks':('task_id',),'weekly_issues':('task_id',),
            'vaccination_records':('id',),'deworming_events':('animal_id','intake_date'),
            'animals':('id',),'weekly_report_instances':('report_id',),'weekly_care_facts':('fact_id',),
            'weekly_correction_requests':('request_id',),'weekly_reversal_outbox':('notification_id',),
            'weekly_recovery_stays':('stay_id',),'weekly_task_instances':('instance_id',)}
# Metadata only: do not duplicate free-form medical notes, evidence, bearer data
# or unrelated adoption/profile fields in the new aggregate journal.
COLUMNS={
 'animals':('id','intake_date','is_active','health_status','vaccinated','dewormed','sterilized'),
 'weekly_report_instances':('report_id','task_id','animal_id','intake_date','staff_id','result','reported_at','provenance','status','captured_at'),
 'weekly_care_facts':('fact_id','report_id','animal_id','intake_date','kind','status','recorded_at'),
 'weekly_correction_requests':('request_id','report_id','task_id','applicant_id','mode','status','created_at','decided_at','decided_by'),
 'weekly_reversal_outbox':('notification_id','report_id','recipient_staff_id','task_id','kind','created_at','read_at'),
 'weekly_recovery_stays':('stay_id','animal_id','intake_date','observed_at','closed_at','provenance'),
 'weekly_task_instances':('instance_id','task_id','animal_id','stay_id','provenance','observed_at','ended_at','disposition'),
}
VIA_REPORT={'weekly_correction_requests','weekly_reversal_outbox'}

def scope_column(table):
    return 'id' if table=='animals' else 'report_id' if table in VIA_REPORT else 'animal_id'

def scope_expr(table,alias):
    if table in VIA_REPORT:return f'(SELECT animal_id FROM weekly_report_instances WHERE report_id={alias}.report_id)'
    return alias+'.'+scope_column(table)
CLOCK=stay_scope.CLOCK


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_recovery_projection_events (
        sequence INTEGER PRIMARY KEY AUTOINCREMENT, animal_id INTEGER NOT NULL,
        table_name TEXT NOT NULL, row_key TEXT NOT NULL, operation TEXT NOT NULL,
        before_row TEXT, after_row TEXT, observed_at TEXT NOT NULL,
        actor_id INTEGER, actor_role TEXT, reason TEXT)''')
    db.execute('CREATE INDEX IF NOT EXISTS weekly_recovery_projection_scope ON weekly_recovery_projection_events(animal_id,sequence)')
    db.execute('CREATE TABLE IF NOT EXISTS weekly_recovery_projection_migrations (table_name TEXT PRIMARY KEY, columns_json TEXT NOT NULL)')
    for op in ('UPDATE','DELETE'):
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_projection_no_{op.lower()} BEFORE {op} ON weekly_recovery_projection_events
            BEGIN SELECT RAISE(ABORT,'projection journal is append-only'); END''')
    for table,keys in TABLE_KEYS.items():
        available=[x[1] for x in db.execute('PRAGMA table_info('+table+')')]
        if not set((*keys,scope_column(table)))<=set(available): continue
        cols=[c for c in COLUMNS[table] if c in available] if table in COLUMNS else available
        if any(not c.replace('_','').isalnum() for c in cols): raise ValueError('unexpected projection column')
        known=db.execute('SELECT columns_json FROM weekly_recovery_projection_migrations WHERE table_name=?',(table,)).fetchone()
        if known and json.loads(known[0])!=cols: raise ValueError('projection schema changed; explicit journal migration required: '+table)
        def obj(alias): return 'json_object('+','.join("'%s',%s.%s"%(k,alias,k) for k in cols)+')'
        def key(alias): return 'json_array('+','.join(alias+'.'+k for k in keys)+')'
        def insert(alias,op,before,after):
            return f"INSERT INTO weekly_recovery_projection_events(animal_id,table_name,row_key,operation,before_row,after_row,observed_at) SELECT {scope_expr(table,alias)},'{table}',{key(alias)},'{op}',{before},{after},{CLOCK}"
        if not known:
            db.execute(insert('t','baseline','NULL',obj('t'))+' FROM '+table+' t WHERE '+scope_expr(table,'t')+' IS NOT NULL')
            db.execute('INSERT INTO weekly_recovery_projection_migrations VALUES (?,?)',(table,json.dumps(cols)))
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_projection_{table}_insert AFTER INSERT ON {table}
            BEGIN {insert('NEW','insert','NULL',obj('NEW'))} WHERE {scope_expr(table,'NEW')} IS NOT NULL; END''')
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_projection_{table}_delete AFTER DELETE ON {table}
            BEGIN {insert('OLD','delete',obj('OLD'),'NULL')} WHERE {scope_expr(table,'OLD')} IS NOT NULL; END''')
        # Handle a primary key or animal transfer as a delete + insert in the
        # correct aggregate. Ordinary updates retain the full before and after.
        same=scope_expr(table,'OLD')+' IS '+scope_expr(table,'NEW')+' AND '+' AND '.join('OLD.'+k+' IS NEW.'+k for k in keys)
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_projection_{table}_update AFTER UPDATE ON {table}
            BEGIN {insert('OLD','delete',obj('OLD'),'NULL')} WHERE NOT ({same}) AND {scope_expr(table,'OLD')} IS NOT NULL;
            {insert('NEW','insert','NULL',obj('NEW'))} WHERE NOT ({same}) AND {scope_expr(table,'NEW')} IS NOT NULL;
            {insert('NEW','update',obj('OLD'),obj('NEW'))} WHERE ({same}) AND {scope_expr(table,'NEW')} IS NOT NULL; END''')


def version(db,animal_id):
    return db.execute('SELECT COALESCE(MAX(sequence),0) FROM weekly_recovery_projection_events WHERE animal_id=?',(animal_id,)).fetchone()[0]


def audit(db,task,uid,role,operation):
    """An authenticated operation annotation, not a guessed actor for SQL triggers."""
    db.execute('''INSERT INTO weekly_recovery_projection_events(animal_id,table_name,row_key,operation,before_row,observed_at,actor_id,actor_role,reason)
        VALUES (?,?,?,?,?,strftime('%Y-%m-%dT%H:%M:%fZ','now'),?,?,?)''',(task['animal_id'],'weekly_tasks',json.dumps([task['task_id']],ensure_ascii=False,separators=(',',':')),'audit',json.dumps(dict(task),ensure_ascii=False,sort_keys=True),uid,role,operation))


def replay(db,animal_id,through=None):
    if through is None: through=version(db,animal_id)
    maps={t:{} for t in TABLE_KEYS}; warnings=[]
    for e in db.execute('''SELECT * FROM weekly_recovery_projection_events WHERE animal_id=? AND sequence<=? ORDER BY sequence''',(animal_id,through)):
        op=e['operation']; t=e['table_name']; key=e['row_key']
        if op=='audit': continue
        if t not in maps: warnings.append('unknown_table'); continue
        before=json.loads(e['before_row']) if e['before_row'] is not None else None
        after=json.loads(e['after_row']) if e['after_row'] is not None else None
        existing=maps[t].get(key)
        if op in ('update','delete') and existing!=before: warnings.append('event_chain_mismatch:'+t+':'+key)
        # INSERT OR REPLACE can be emitted as INSERT for the same key when
        # recursive SQLite triggers are disabled. The new observed row wins.
        if after is None: maps[t].pop(key,None)
        else: maps[t][key]=after
    return {'animal_id':animal_id,'through':through,'rows':{t:[m[k] for k in sorted(m)] for t,m in maps.items()},'warnings':warnings}


def metrics(rows):
    states=defaultdict(int); workload=defaultdict(int)
    for t in rows['weekly_tasks']:
        states[t['state']]+=1
        if t['state']!='cancelled' and t.get('staff_id') is not None and t.get('day') is not None:
            workload[(t['staff_id'],t['day'])]+=t.get('quarters',0)
    return {'task_states':dict(states),'unresolved_issues':sum(x.get('resolved_at') is None for x in rows['weekly_issues']),
            'assigned_quarters':[{'staff_id':s,'day':d,'quarters':q} for (s,d),q in sorted(workload.items())],
            'active_reports':sum(x['status']=='active' for x in rows.get('weekly_report_instances',[])),
            'pending_corrections':sum(x['status']=='pending' for x in rows.get('weekly_correction_requests',[])),
            'unread_notifications':sum(x.get('read_at') is None for x in rows.get('weekly_reversal_outbox',[])),
            'disputed_facts':sum(x['status']=='disputed' for x in rows.get('weekly_care_facts',[]))}


def verify(db,animal_id,manager):
    if not manager: raise PermissionError('只有管理者可查核事件投影')
    if not db.execute('SELECT 1 FROM animals WHERE id=?',(animal_id,)).fetchone(): raise ValueError('找不到動物')
    replayed=replay(db,animal_id); differences=[]; absent=[]
    for t,keys in TABLE_KEYS.items():
        known=db.execute('SELECT columns_json FROM weekly_recovery_projection_migrations WHERE table_name=?',(t,)).fetchone()
        if not known: absent.append(t); continue
        cols=json.loads(known[0])
        live=[dict(r) for r in db.execute('SELECT '+','.join('t.'+c for c in cols)+' FROM '+t+' t WHERE '+scope_expr(t,'t')+'=?',(animal_id,))]
        def canonical(seq): return sorted(json.dumps(r,sort_keys=True,ensure_ascii=False) for r in seq)
        if canonical(live)!=canonical(replayed['rows'][t]): differences.append(t)
    return {'animal_id':animal_id,'aggregate_version':replayed['through'],'matches':not differences and not replayed['warnings'] and not absent,
            'differences':differences,'warnings':replayed['warnings'],'unobserved_tables':absent,'metrics':metrics(replayed['rows']),
            'scope':'all observed animal rows since migration; not a reconstruction of earlier stays'}
