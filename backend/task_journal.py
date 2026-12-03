"""Task-row incarnation and append-only lifecycle observations.

Legacy stable task_id remains a UI/schedule projection key. instance_id is the
immutable identity of one insertion of that row. Observed SQL writes do not
invent historical actors or imply actual clinical care.
"""
from datetime import datetime, timezone
import json
from uuid import uuid4
import stay_scope

CLOCK=stay_scope.CLOCK


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_task_instances (
        instance_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, animal_id INTEGER NOT NULL,
        stay_id TEXT, provenance TEXT NOT NULL, observed_at TEXT NOT NULL,
        ended_at TEXT, disposition TEXT NOT NULL DEFAULT 'live')''')
    db.execute('''CREATE UNIQUE INDEX IF NOT EXISTS weekly_task_instance_current
        ON weekly_task_instances(task_id) WHERE ended_at IS NULL''')
    db.execute('''CREATE INDEX IF NOT EXISTS weekly_task_instance_scope ON weekly_task_instances(animal_id,stay_id,task_id)''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_task_lifecycle_events (
        sequence INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT NOT NULL UNIQUE,
        instance_id TEXT NOT NULL, event_type TEXT NOT NULL, observed_at TEXT NOT NULL,
        actor_id INTEGER, actor_role TEXT, payload TEXT NOT NULL, schema_version INTEGER NOT NULL DEFAULT 1,
        FOREIGN KEY(instance_id) REFERENCES weekly_task_instances(instance_id))''')
    db.execute('CREATE INDEX IF NOT EXISTS weekly_task_lifecycle_instance ON weekly_task_lifecycle_events(instance_id,sequence)')
    db.execute('''CREATE TRIGGER IF NOT EXISTS weekly_task_events_no_update BEFORE UPDATE ON weekly_task_lifecycle_events
        BEGIN SELECT RAISE(ABORT,'task event journal is append-only'); END''')
    db.execute('''CREATE TRIGGER IF NOT EXISTS weekly_task_events_no_delete BEFORE DELETE ON weekly_task_lifecycle_events
        BEGIN SELECT RAISE(ABORT,'task event journal is append-only'); END''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_report_task_instances (
        report_id TEXT PRIMARY KEY, instance_id TEXT NOT NULL,
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id),
        FOREIGN KEY(instance_id) REFERENCES weekly_task_instances(instance_id))''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_report_dependency_instances (
        report_id TEXT NOT NULL, child_task_id TEXT NOT NULL, root_task_id TEXT NOT NULL,
        child_instance_id TEXT NOT NULL, root_instance_id TEXT NOT NULL,
        PRIMARY KEY(report_id,child_task_id,root_task_id),
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id),
        FOREIGN KEY(child_instance_id) REFERENCES weekly_task_instances(instance_id),
        FOREIGN KEY(root_instance_id) REFERENCES weekly_task_instances(instance_id))''')
    db.execute('CREATE INDEX IF NOT EXISTS weekly_dependency_root_instance ON weekly_report_dependency_instances(root_instance_id,report_id)')
    db.execute('CREATE TABLE IF NOT EXISTS weekly_task_journal_migrations (migration TEXT PRIMARY KEY)')
    if db.execute("INSERT OR IGNORE INTO weekly_task_journal_migrations VALUES ('observe-current-v1')").rowcount:
        db.execute(f'''INSERT INTO weekly_task_instances(instance_id,task_id,animal_id,provenance,observed_at)
            SELECT lower(hex(randomblob(16))),task_id,animal_id,'legacy_unverified',{CLOCK} FROM weekly_tasks''')
        db.execute(f'''INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,payload)
            SELECT lower(hex(randomblob(16))),instance_id,'TASK_OBSERVED',{CLOCK},json_object('task_id',task_id,'animal_id',animal_id)
            FROM weekly_task_instances''')
    columns={r[1] for r in db.execute('PRAGMA table_info(weekly_tasks)')}
    fields=[f for f in ('task_id','animal_id','label','state','staff_id','day','start','quarters','locked','reason','earliest','due') if f in columns]
    def snapshot(alias): return 'json_object('+','.join("'%s',%s.%s"%(f,alias,f) for f in fields)+')'
    # An INSERT OR REPLACE without recursive triggers still closes the prior incarnation.
    db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_task_capture_insert AFTER INSERT ON weekly_tasks BEGIN
        INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,payload)
        SELECT lower(hex(randomblob(16))),instance_id,'TASK_REPLACED_UNVERIFIED',{CLOCK},'{{}}'
        FROM weekly_task_instances WHERE task_id=NEW.task_id AND ended_at IS NULL;
        UPDATE weekly_task_instances SET ended_at={CLOCK},disposition='replaced_unverified'
        WHERE task_id=NEW.task_id AND ended_at IS NULL;
        INSERT INTO weekly_task_instances(instance_id,task_id,animal_id,stay_id,provenance,observed_at)
        VALUES(lower(hex(randomblob(16))),NEW.task_id,NEW.animal_id,
          (SELECT stay_id FROM weekly_recovery_stays WHERE animal_id=NEW.animal_id AND closed_at IS NULL),'observed_insert',{CLOCK});
        INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,payload)
        SELECT lower(hex(randomblob(16))),instance_id,'TASK_CREATED',{CLOCK},{snapshot('NEW')}
        FROM weekly_task_instances WHERE task_id=NEW.task_id AND ended_at IS NULL; END''')
    db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_task_capture_delete AFTER DELETE ON weekly_tasks BEGIN
        INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,payload)
        SELECT lower(hex(randomblob(16))),instance_id,'TASK_REMOVED_UNVERIFIED',{CLOCK},{snapshot('OLD')}
        FROM weekly_task_instances WHERE task_id=OLD.task_id AND ended_at IS NULL AND disposition!='cancelled';
        UPDATE weekly_task_instances SET ended_at={CLOCK},disposition=CASE WHEN disposition='cancelled' THEN disposition ELSE 'removed_unverified' END
        WHERE task_id=OLD.task_id AND ended_at IS NULL; END''')
    if 'state' in columns:
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_task_capture_state AFTER UPDATE OF state ON weekly_tasks
        WHEN OLD.state IS NOT NEW.state BEGIN
        INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,payload)
        SELECT lower(hex(randomblob(16))),instance_id,CASE NEW.state WHEN 'in_progress' THEN 'TASK_STARTED'
          WHEN 'done' THEN 'TASK_COMPLETED' WHEN 'cancelled' THEN 'TASK_CANCELLED' WHEN 'pending' THEN 'TASK_REOPENED' ELSE 'TASK_STATE_OBSERVED' END,
          {CLOCK},json_object('before',{snapshot('OLD')},'after',{snapshot('NEW')})
        FROM weekly_task_instances WHERE task_id=NEW.task_id AND ended_at IS NULL; END''')
    placement=[x for x in ('staff_id','day','start') if x in columns]
    if 'staff_id' in placement:
        changed=' OR '.join('OLD.'+x+' IS NOT NEW.'+x for x in placement)
        db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_task_capture_placement AFTER UPDATE OF {','.join(placement)} ON weekly_tasks
        WHEN ({changed}) AND (OLD.staff_id IS NOT NULL OR NEW.staff_id IS NOT NULL) BEGIN
        INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,payload)
        SELECT lower(hex(randomblob(16))),instance_id,CASE WHEN NEW.staff_id IS NULL THEN 'TASK_UNASSIGNED' ELSE 'TASK_ASSIGNED' END,
        {CLOCK},json_object('before',{snapshot('OLD')},'after',{snapshot('NEW')})
        FROM weekly_task_instances WHERE task_id=NEW.task_id AND ended_at IS NULL; END''')


def current(db, task_id):
    row=db.execute('SELECT instance_id FROM weekly_task_instances WHERE task_id=? AND ended_at IS NULL',(task_id,)).fetchone()
    return row[0] if row else None


def matches_instance(db, task_id, instance_id, animal_id, stay_id):
    """Exact current identity, rejecting contradictory animal/stay evidence.

    Preserve the existing explicit report/edge binding contract for observed
    legacy incarnations with NULL stay; this does not infer a missing stay.
    """
    if not instance_id or not stay_id:
        return False
    return db.execute('''SELECT 1 FROM weekly_task_instances i
        JOIN weekly_tasks t ON t.task_id=i.task_id AND t.animal_id=i.animal_id
        WHERE i.instance_id=? AND i.task_id=? AND i.animal_id=?
          AND i.ended_at IS NULL AND (i.stay_id IS NULL OR i.stay_id=?)''',
        (instance_id,task_id,animal_id,stay_id)).fetchone() is not None


def bind_report(db, report_id, task_id):
    instance=current(db,task_id)
    if not instance: raise ValueError('missing task incarnation')
    origin=db.execute('SELECT stay_id FROM weekly_task_instances WHERE instance_id=?',(instance,)).fetchone()[0]
    scope=stay_scope.for_report(db,report_id)
    if origin and origin!=scope: raise ValueError('task belongs to another stay')
    db.execute('INSERT INTO weekly_report_task_instances VALUES (?,?)',(report_id,instance))
    return instance


def bind_edge(db, report_id, child_id, root_id):
    child,root=current(db,child_id),current(db,root_id)
    if not child or not root: return False
    scope=stay_scope.for_report(db,report_id)
    for instance in (child,root):
        origin=db.execute('SELECT stay_id FROM weekly_task_instances WHERE instance_id=?',(instance,)).fetchone()[0]
        if origin and origin!=scope: raise ValueError('dependency belongs to another stay')
    row=db.execute('''SELECT child_instance_id,root_instance_id FROM weekly_report_dependency_instances
        WHERE report_id=? AND child_task_id=? AND root_task_id=?''',(report_id,child_id,root_id)).fetchone()
    if row:
        if tuple(row)!=(child,root): raise ValueError('dependency refers to a previous task incarnation')
        return True
    db.execute('INSERT INTO weekly_report_dependency_instances VALUES (?,?,?,?,?)',(report_id,child_id,root_id,child,root))
    return True


def mark_cancel(db, task, actor_id, actor_role, reason, report_id):
    instance=current(db,task['task_id'])
    if not instance or task['state']!='pending': raise ValueError('only current pending task can be cancelled')
    if db.execute("UPDATE weekly_task_instances SET disposition='cancelled' WHERE instance_id=? AND disposition='live'",(instance,)).rowcount!=1:
        raise ValueError('task incarnation already cancelled')
    db.execute('''INSERT INTO weekly_task_lifecycle_events(event_id,instance_id,event_type,observed_at,actor_id,actor_role,payload)
        VALUES (?,?,?,?,?,?,?)''',(uuid4().hex,instance,'TASK_CANCELLED',datetime.now(timezone.utc).isoformat(),actor_id,actor_role,
        json.dumps({'task':dict(task),'reason':reason,'report_id':report_id},ensure_ascii=False,sort_keys=True)))
    return instance


def matches_report(db, report_id, task_id):
    row=db.execute('SELECT instance_id FROM weekly_report_task_instances WHERE report_id=?',(report_id,)).fetchone()
    return bool(row and row[0]==current(db,task_id))
