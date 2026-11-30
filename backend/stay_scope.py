"""Observed stay identities; never attribute a historical report to today's stay."""

CLOCK="strftime('%Y-%m-%dT%H:%M:%fZ','now')"


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_recovery_stays (
        stay_id TEXT PRIMARY KEY, animal_id INTEGER NOT NULL, intake_date TEXT,
        observed_at TEXT NOT NULL, closed_at TEXT, provenance TEXT NOT NULL)''')
    db.execute('''CREATE UNIQUE INDEX IF NOT EXISTS weekly_recovery_stay_current
        ON weekly_recovery_stays(animal_id) WHERE closed_at IS NULL''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_recovery_report_stays (
        report_id TEXT PRIMARY KEY, stay_id TEXT NOT NULL,
        FOREIGN KEY(report_id) REFERENCES weekly_report_instances(report_id),
        FOREIGN KEY(stay_id) REFERENCES weekly_recovery_stays(stay_id))''')
    db.execute('CREATE INDEX IF NOT EXISTS weekly_recovery_stay_reports ON weekly_recovery_report_stays(stay_id,report_id)')
    columns={r[1] for r in db.execute('PRAGMA table_info(animals)')}
    if not {'id','intake_date'}<=columns:
        return  # Isolated journal fixtures have no animal projection.
    active='is_active=1' if 'is_active' in columns else '1=1'
    new_active='NEW.is_active=1' if 'is_active' in columns else '1=1'
    changed='OLD.intake_date IS NOT NEW.intake_date'
    if 'is_active' in columns:
        changed+=' OR OLD.is_active IS NOT NEW.is_active'
    db.execute('CREATE TABLE IF NOT EXISTS weekly_recovery_stay_migrations (migration TEXT PRIMARY KEY)')
    if db.execute("INSERT OR IGNORE INTO weekly_recovery_stay_migrations VALUES ('observe-current-v1')").rowcount:
        db.execute(f'''INSERT INTO weekly_recovery_stays(stay_id,animal_id,intake_date,observed_at,provenance)
            SELECT lower(hex(randomblob(16))),id,intake_date,{CLOCK},'observed_current'
            FROM animals WHERE {active} AND NOT EXISTS(SELECT 1 FROM weekly_recovery_stays s
            WHERE s.animal_id=animals.id AND s.closed_at IS NULL)''')
    db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_recovery_stay_insert AFTER INSERT ON animals
        WHEN {new_active} BEGIN
        UPDATE weekly_recovery_stays SET closed_at={CLOCK} WHERE animal_id=NEW.id AND closed_at IS NULL;
        INSERT INTO weekly_recovery_stays VALUES(lower(hex(randomblob(16))),NEW.id,NEW.intake_date,{CLOCK},NULL,'observed_intake'); END''')
    db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_recovery_stay_change AFTER UPDATE ON animals
        WHEN {changed} BEGIN
        UPDATE weekly_recovery_stays SET closed_at={CLOCK} WHERE animal_id=NEW.id AND closed_at IS NULL;
        INSERT INTO weekly_recovery_stays SELECT lower(hex(randomblob(16))),NEW.id,NEW.intake_date,{CLOCK},NULL,'observed_intake'
        WHERE {new_active}; END''')
    db.execute(f'''CREATE TRIGGER IF NOT EXISTS weekly_recovery_stay_delete AFTER DELETE ON animals BEGIN
        UPDATE weekly_recovery_stays SET closed_at={CLOCK} WHERE animal_id=OLD.id AND closed_at IS NULL; END''')


def current(db, animal_id):
    row=db.execute('SELECT stay_id FROM weekly_recovery_stays WHERE animal_id=? AND closed_at IS NULL',(animal_id,)).fetchone()
    return row[0] if row else None


def for_report(db, report_id):
    row=db.execute('SELECT stay_id FROM weekly_recovery_report_stays WHERE report_id=?',(report_id,)).fetchone()
    return row[0] if row else None


def bind(db, report_id, animal_id, intake_date):
    row=db.execute('SELECT stay_id,intake_date FROM weekly_recovery_stays WHERE animal_id=? AND closed_at IS NULL',(animal_id,)).fetchone()
    if not row or not intake_date or row[1]!=intake_date:
        return None
    db.execute('INSERT INTO weekly_recovery_report_stays VALUES (?,?)',(report_id,row[0]))
    return row[0]
