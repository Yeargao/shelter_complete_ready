"""Additive report identity and event journal for the existing weekly projection.

No transaction is opened or committed here: the weekly writer owns it. Observed
legacy rows are not evidence that care occurred or of when the event happened.
"""
import json
import stay_scope
import task_journal

_CLOCK = "strftime('%Y-%m-%dT%H:%M:%fZ','now')"


def migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_instances (
        report_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, animal_id INTEGER,
        intake_date TEXT, staff_id INTEGER NOT NULL, result TEXT NOT NULL,
        note TEXT NOT NULL, reported_at TEXT NOT NULL,
        provenance TEXT NOT NULL CHECK(provenance IN ('legacy_unverified','verified_submission')),
        status TEXT NOT NULL CHECK(status IN ('active','withdrawn','invalidated_unverified')),
        captured_at TEXT NOT NULL)""")
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS weekly_report_instances_active
        ON weekly_report_instances(task_id) WHERE status='active'""")
    db.execute("""CREATE INDEX IF NOT EXISTS weekly_report_instances_animal
        ON weekly_report_instances(animal_id, intake_date, report_id)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_events (
        sequence_number INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id TEXT NOT NULL UNIQUE, report_id TEXT NOT NULL,
        event_type TEXT NOT NULL, recorded_at TEXT NOT NULL,
        actor_id INTEGER, actor_role TEXT, reason TEXT,
        payload TEXT NOT NULL, schema_version INTEGER NOT NULL DEFAULT 1,
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id))""")
    db.execute("""CREATE INDEX IF NOT EXISTS weekly_report_events_report
        ON weekly_report_events(report_id, sequence_number)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_instance_dependencies (
        report_id TEXT NOT NULL, child_task_id TEXT NOT NULL, root_task_id TEXT NOT NULL,
        edge_kind TEXT NOT NULL CHECK(edge_kind IN ('created','supports_existing')),
        PRIMARY KEY(report_id,child_task_id,root_task_id),
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id))""")
    db.execute("""CREATE INDEX IF NOT EXISTS weekly_report_instance_dependencies_child
        ON weekly_report_instance_dependencies(child_task_id,report_id)""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS weekly_report_events_no_update
        BEFORE UPDATE ON weekly_report_events BEGIN SELECT RAISE(ABORT,'report journal is append-only'); END""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS weekly_report_events_no_delete
        BEFORE DELETE ON weekly_report_events BEGIN SELECT RAISE(ABORT,'report journal is append-only'); END""")
    # Also capture rows inserted by legacy import paths and fixtures. Do not
    # assign a current stay to a report of unknown historical provenance.
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_report_instance_observed
        AFTER INSERT ON weekly_report_instances BEGIN
          INSERT INTO weekly_report_events(event_id,report_id,event_type,recorded_at,payload)
          VALUES(lower(hex(randomblob(16))),NEW.report_id,'REPORT_OBSERVED',{_CLOCK},
            json_object('task_id',NEW.task_id,'animal_id',NEW.animal_id,
              'staff_id',NEW.staff_id,'result',NEW.result,'note',NEW.note,
              'reported_at',NEW.reported_at,'provenance',NEW.provenance));
        END""")
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_report_capture_insert
        AFTER INSERT ON weekly_reports BEGIN
          INSERT INTO weekly_report_instances
            (report_id,task_id,animal_id,staff_id,result,note,reported_at,provenance,status,captured_at)
          VALUES(lower(hex(randomblob(16))),NEW.task_id,
            (SELECT animal_id FROM weekly_tasks WHERE task_id=NEW.task_id),NEW.staff_id,
            NEW.result,NEW.note,NEW.reported_at,'legacy_unverified','active',{_CLOCK});
        END""")
    # Non-service deletion is not an authenticated withdrawal. Preserve the
    # identity but distinguish the unknown removal from explicit compensation.
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_report_capture_delete
        AFTER DELETE ON weekly_reports BEGIN
          INSERT INTO weekly_report_events(event_id,report_id,event_type,recorded_at,payload)
          SELECT lower(hex(randomblob(16))),report_id,'REPORT_REMOVED_UNVERIFIED',{_CLOCK},'{{}}'
          FROM weekly_report_instances WHERE task_id=OLD.task_id AND status='active';
          UPDATE weekly_report_instances SET status='invalidated_unverified'
          WHERE task_id=OLD.task_id AND status='active';
        END""")
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS weekly_report_capture_update
        AFTER UPDATE OF staff_id,result,note,reported_at ON weekly_reports
        WHEN OLD.staff_id IS NOT NEW.staff_id OR OLD.result IS NOT NEW.result
          OR OLD.note IS NOT NEW.note OR OLD.reported_at IS NOT NEW.reported_at BEGIN
          INSERT INTO weekly_report_events(event_id,report_id,event_type,recorded_at,payload)
          SELECT lower(hex(randomblob(16))),report_id,'REPORT_CHANGED_UNVERIFIED',{_CLOCK},
            json_object('staff_id',NEW.staff_id,'result',NEW.result,'note',NEW.note,'reported_at',NEW.reported_at)
          FROM weekly_report_instances WHERE task_id=OLD.task_id AND status='active';
          UPDATE weekly_report_instances SET provenance='legacy_unverified',intake_date=NULL
          WHERE task_id=OLD.task_id AND status='active';
        END""")
    # Only the first migration needs to scan the active projection. A marker
    # is committed in the same transaction as backfill and trigger creation.
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_history_migrations (
        migration TEXT PRIMARY KEY)""")
    if not db.execute("SELECT 1 FROM weekly_report_history_migrations WHERE migration='capture-active-v1'").fetchone():
        db.execute("INSERT INTO weekly_report_history_migrations VALUES ('capture-active-v1')")
        db.execute(f"""INSERT INTO weekly_report_instances
            (report_id,task_id,animal_id,staff_id,result,note,reported_at,provenance,status,captured_at)
            SELECT lower(hex(randomblob(16))),r.task_id,t.animal_id,r.staff_id,r.result,r.note,r.reported_at,
                'legacy_unverified','active',{_CLOCK}
            FROM weekly_reports r LEFT JOIN weekly_tasks t ON t.task_id=r.task_id
            WHERE NOT EXISTS (SELECT 1 FROM weekly_report_instances i
                WHERE i.task_id=r.task_id AND i.status='active')""")
    stay_scope.migrate(db)
    task_journal.migrate(db)
    # Existing task-level graph: index both traversal directions and scope.
    db.execute("""CREATE INDEX IF NOT EXISTS weekly_history_tasks_animal
        ON weekly_tasks(animal_id,task_id)""")


def _event(db, report_id, kind, actor_id, actor_role, reason, payload):
    db.execute(f"""INSERT INTO weekly_report_events
        (event_id,report_id,event_type,recorded_at,actor_id,actor_role,reason,payload)
        VALUES(lower(hex(randomblob(16))),?,?,{_CLOCK},?,?,?,?)""",
        (report_id,kind,actor_id,actor_role,reason,json.dumps(payload,ensure_ascii=False,sort_keys=True)))


def _active(db, task_id):
    row = db.execute("""SELECT report_id,provenance FROM weekly_report_instances
        WHERE task_id=? AND status='active'""", (task_id,)).fetchone()
    if row is None:
        raise ValueError('缺少有效回報識別，須核對歷史資料')
    return row


def record_submission(db, task_id, animal_id, intake_date, actor_id):
    """Only invoked by the authenticated successful report transaction."""
    report_id, provenance = _active(db, task_id)
    if provenance != 'legacy_unverified':
        raise ValueError('回報已記錄，不能重複建立事件')
    if not intake_date:
        # Preserve the report but never assert a historical stay without evidence.
        stay = None
    else:
        stay = intake_date
    changed = db.execute("""UPDATE weekly_report_instances
        SET animal_id=?,intake_date=?,provenance='verified_submission'
        WHERE report_id=? AND status='active' AND animal_id=?""",
        (animal_id,stay,report_id,animal_id)).rowcount
    if changed != 1:
        raise ValueError('回報動物與歷史識別不一致')
    stay_id=stay_scope.bind(db,report_id,animal_id,stay)
    instance_id=task_journal.bind_report(db,report_id,task_id)
    _event(db,report_id,'REPORT_SUBMITTED',actor_id,'employee',None,
           {'task_id':task_id,'animal_id':animal_id,'intake_date':stay,'stay_id':stay_id,'task_instance_id':instance_id})
    return report_id


def record_withdrawal(db, task_id, actor_id, actor_role, reason, mode):
    """Caller has already checked policy and preview under BEGIN IMMEDIATE."""
    report_id, _ = _active(db, task_id)
    if db.execute("""UPDATE weekly_report_instances SET status='withdrawn'
        WHERE report_id=? AND status='active'""",(report_id,)).rowcount != 1:
        raise ValueError('回報版本已失效')
    _event(db,report_id,'REPORT_WITHDRAWN',actor_id,actor_role,reason,
           {'task_id':task_id,'mode':mode})
    return report_id


def record_dependency(db, parent_task_id, child_task_id, root_task_id, created):
    """Record exact new support edges; never infer legacy edges from task IDs.

    Reuse (including retained executed tasks) is support, not causal creation.
    The existing dependency projection remains the policy's authority for now.
    """
    source = db.execute("""SELECT report_id,animal_id FROM weekly_report_instances
        WHERE task_id=? AND status='active' AND provenance='verified_submission'""",
        (parent_task_id,)).fetchone()
    if source is None:
        return None
    child = db.execute('SELECT animal_id FROM weekly_tasks WHERE task_id=?', (child_task_id,)).fetchone()
    if child is None or child[0] != source[1]:
        raise ValueError('回報依賴的動物或任務不一致')
    if parent_task_id == child_task_id:
        raise ValueError('回報不可產生自身任務依賴')
    kind = 'created' if created else 'supports_existing'
    changed = db.execute("""INSERT OR IGNORE INTO weekly_report_instance_dependencies
        VALUES (?,?,?,?)""",(source[0],child_task_id,root_task_id,kind)).rowcount
    bound=task_journal.bind_edge(db,source[0],child_task_id,root_task_id)
    if changed:
        _event(db,source[0],'REPORT_DEPENDENCY_LINKED',None,None,None,
               {'child_task_id':child_task_id,'root_task_id':root_task_id,'edge_kind':kind,'instance_bound':bound})
    return source[0]
