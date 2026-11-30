"""One-time immutable migration evidence for legacy care and schedule rows.

Observations do not attest physical care, assign stays, or authorize reversal.
The caller owns the same SQLite transaction as the schema migration.
"""
import base64
import hashlib
import json

TABLES = (
    'animal_stay_history','task_report_history','weekly_report_withdrawals',
    'task_animal_baseline','task_vaccination_link','task_overrides',
    'weekly_report_effects','weekly_report_dependencies','weekly_report_owned_tasks',
    'weekly_retained_dependencies','weekly_health_report_baseline',
    'weekly_task_operation_history','weekly_reports','weekly_tasks',
    'vaccination_records','deworming_events','assignment_snapshot',
    'task_metadata','generated_tasks',
)


def _encode(row):
    def fallback(x):
        if isinstance(x,bytes):return {'__sqlite_blob_base64__':base64.b64encode(x).decode('ascii')}
        raise TypeError(type(x).__name__)
    return json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'),default=fallback)


def _hash(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_legacy_recovery_manifest (
        table_name TEXT PRIMARY KEY, row_count INTEGER NOT NULL, digest TEXT NOT NULL,
        observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
    db.execute('''CREATE TABLE IF NOT EXISTS weekly_legacy_recovery_archive (
        table_name TEXT NOT NULL, ordinal INTEGER NOT NULL, payload TEXT NOT NULL,
        row_hash TEXT NOT NULL, PRIMARY KEY(table_name,ordinal))''')
    for table in ('weekly_legacy_recovery_manifest','weekly_legacy_recovery_archive'):
        for op in ('UPDATE','DELETE'):
            db.execute(f'''CREATE TRIGGER IF NOT EXISTS {table}_no_{op.lower()} BEFORE {op} ON {table}
                BEGIN SELECT RAISE(ABORT,'legacy recovery evidence is immutable'); END''')
    # Savepoint handles caller catching a migration error, without committing the outer transaction.
    db.execute('SAVEPOINT legacy_recovery_archive_v9')
    try:
        for name in TABLES:
            if db.execute('SELECT 1 FROM weekly_legacy_recovery_manifest WHERE table_name=?',(name,)).fetchone():continue
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(name,)).fetchone():continue
            cursor=db.execute('SELECT * FROM '+name)
            columns=[x[0] for x in cursor.description]
            rows=sorted(_encode(dict(zip(columns,tuple(r)))) for r in cursor)
            hashes=[_hash(row) for row in rows]
            db.executemany('INSERT INTO weekly_legacy_recovery_archive VALUES (?,?,?,?)',((name,i,row,h) for i,(row,h) in enumerate(zip(rows,hashes))))
            db.execute('INSERT INTO weekly_legacy_recovery_manifest(table_name,row_count,digest) VALUES (?,?,?)',(name,len(rows),_hash('\n'.join(hashes))))
    except BaseException:
        db.execute('ROLLBACK TO legacy_recovery_archive_v9');db.execute('RELEASE legacy_recovery_archive_v9');raise
    db.execute('RELEASE legacy_recovery_archive_v9')


def verify(db,manager):
    if not manager:raise PermissionError('只有管理者可核對歷史遷移')
    manifests=db.execute('SELECT table_name,row_count,digest FROM weekly_legacy_recovery_manifest ORDER BY table_name').fetchall()
    results=[]
    for name,count,digest in manifests:
        rows=db.execute('SELECT ordinal,payload,row_hash FROM weekly_legacy_recovery_archive WHERE table_name=? ORDER BY ordinal',(name,)).fetchall()
        hashes=[_hash(row[1]) for row in rows]
        valid=(len(rows)==count and all(row[0]==i and row[2]==hashes[i] for i,row in enumerate(rows)) and _hash('\n'.join(hashes))==digest)
        results.append({'table':name,'count':count,'archive_integrity':valid})
    extra=db.execute('''SELECT COUNT(*) FROM weekly_legacy_recovery_archive a WHERE NOT EXISTS
        (SELECT 1 FROM weekly_legacy_recovery_manifest m WHERE m.table_name=a.table_name)''').fetchone()[0]
    return {'tables':results,'archived_rows':sum(x['count'] for x in results),
            'archive_integrity':not extra and all(x['archive_integrity'] for x in results),
            'orphan_archive_rows':extra,'provenance':'observed_unverified',
            'authorizes_automatic_correction':False,
            'missing_tables':[n for n in TABLES if n not in {x['table'] for x in results}]}
