"""Shared weekly schema: production and isolated evaluation use identical DDL.
Legacy assignment import remains the responsibility of weekly_schedule.mount.
Call inside the caller-owned SQLite transaction, after core animal/staff schema.
"""
import llm_service
import report_reversal as reversal
import chat_drafts
import staff_leave


def ensure_shift_event_day(db):
    """Add source-backed daily-shift date without inventing legacy evidence."""
    if 'shift_day' not in {row[1] for row in db.execute('PRAGMA table_info(weekly_events)')}:
        db.execute('ALTER TABLE weekly_events ADD COLUMN shift_day TEXT')


def ensure_task_event_id(db):
    """Add exact provenance for new events; never infer historical task IDs."""
    if 'task_id' not in {row[1] for row in db.execute('PRAGMA table_info(weekly_events)')}:
        db.execute('ALTER TABLE weekly_events ADD COLUMN task_id TEXT')


def migrate_schema(db):
    llm_service.migrate(db)
    db.execute("""CREATE TABLE IF NOT EXISTS staff_daily_shifts (
        staff_id INTEGER NOT NULL, day TEXT NOT NULL, attending INTEGER NOT NULL,
        shift_start TEXT NOT NULL, shift_end TEXT NOT NULL, break_start TEXT, break_end TEXT,
        scheduled_hours REAL NOT NULL, available_hours REAL NOT NULL, PRIMARY KEY (staff_id, day))""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_tasks (
        task_id TEXT PRIMARY KEY, animal_id INTEGER NOT NULL, label TEXT NOT NULL,
        skill TEXT NOT NULL, priority INTEGER NOT NULL, quarters INTEGER NOT NULL,
        earliest TEXT NOT NULL, due TEXT, recurring INTEGER NOT NULL DEFAULT 0,
        day TEXT, staff_id INTEGER, start INTEGER, state TEXT NOT NULL DEFAULT 'pending',
        locked INTEGER NOT NULL DEFAULT 0, reason TEXT, note TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_reports (
        task_id TEXT PRIMARY KEY, staff_id INTEGER NOT NULL, result TEXT NOT NULL,
        note TEXT NOT NULL, reported_at TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_report_withdrawals (
        id INTEGER PRIMARY KEY, task_id TEXT NOT NULL, staff_id INTEGER NOT NULL,
        withdrawn_at TEXT NOT NULL, payload TEXT NOT NULL)""")
    db.execute('CREATE TABLE IF NOT EXISTS weekly_new_tasks (task_id TEXT PRIMARY KEY)')
    reversal.migrate(db)
    import report_amendment
    report_amendment.migrate(db)
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_task_operation_history (
        id INTEGER PRIMARY KEY, task_id TEXT NOT NULL, user_id INTEGER, operation TEXT NOT NULL,
        occurred_at TEXT NOT NULL, before_payload TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_health_report_baseline (
        task_id TEXT PRIMARY KEY, old_status TEXT, event_id INTEGER NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_plans (
        plan_id TEXT PRIMARY KEY, week TEXT NOT NULL, revision TEXT NOT NULL, body TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_applied (
        week TEXT PRIMARY KEY, event_id INTEGER NOT NULL, solver_status TEXT NOT NULL,
        body TEXT NOT NULL, applied_at TEXT NOT NULL)""")


    db.execute("""CREATE TABLE IF NOT EXISTS weekly_issues (
        task_id TEXT PRIMARY KEY, animal_id INTEGER NOT NULL, note TEXT NOT NULL, resolved_at TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS task_photos (
        photo_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, animal_id INTEGER NOT NULL,
        staff_id INTEGER NOT NULL, uploaded_at TEXT NOT NULL, storage_key TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS care_summary_cache (
        task_id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, payload TEXT NOT NULL)""")

    db.execute("""CREATE TABLE IF NOT EXISTS weekly_events (
        id INTEGER PRIMARY KEY, animal_id INTEGER, staff_id INTEGER,
        event TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    ensure_shift_event_day(db)
    ensure_task_event_id(db)
    staff_leave.migrate(db)
    db.execute("""CREATE TRIGGER IF NOT EXISTS weekly_intake AFTER INSERT ON animals
        WHEN NEW.is_active=1 BEGIN INSERT INTO weekly_events(animal_id,event) VALUES (NEW.id,'intake'); END""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS weekly_animal_update AFTER UPDATE OF is_active,health_status ON animals
        WHEN OLD.is_active IS NOT NEW.is_active OR OLD.health_status IS NOT NEW.health_status
        BEGIN INSERT INTO weekly_events(animal_id,event) VALUES (NEW.id,
            CASE WHEN NEW.is_active=0 THEN 'exit' WHEN OLD.is_active=0 THEN 'intake'
                 WHEN NEW.health_status IN ('sick','injured','serious') THEN NEW.health_status ELSE 'health_update' END);
        END""")
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND name='weekly_exit_tasks_v2'").fetchone():
        db.execute("DROP TRIGGER IF EXISTS weekly_exit_tasks")
        db.execute("""CREATE TRIGGER weekly_exit_tasks_v2 AFTER UPDATE OF is_active ON animals
            WHEN OLD.is_active=1 AND NEW.is_active=0
            BEGIN
              INSERT INTO weekly_task_operation_history(task_id,user_id,operation,occurred_at,before_payload)
                SELECT task_id,1,'animal_exit',CURRENT_TIMESTAMP,
                  json_object('state',state,'staff_id',staff_id,'day',day,'start',start,'locked',locked,'reason',reason)
                FROM weekly_tasks WHERE animal_id=NEW.id AND state IN ('pending','in_progress');
              UPDATE weekly_tasks SET state='cancelled', reason='動物已離所'
                WHERE animal_id=NEW.id AND state IN ('pending','in_progress');
            END""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS weekly_staff_change AFTER UPDATE OF skills,attending,
        weekly_hours,available_hours,scheduled_hours,shift_start,shift_end,break_start,break_end ON staff
        WHEN NEW.profile_id=1 BEGIN INSERT INTO weekly_events(staff_id,event) VALUES (NEW.id,'staff_change'); END""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_staff_accounts (
        user_id INTEGER PRIMARY KEY, staff_id INTEGER NOT NULL UNIQUE)""")
    db.execute("""CREATE TABLE IF NOT EXISTS weekly_schedule_migrations (migration TEXT PRIMARY KEY)""")
    chat_drafts.migrate(db)
    reversal.recovery.recovery_projection.migrate(db)
    reversal.recovery.historical_recovery.migrate(db)
