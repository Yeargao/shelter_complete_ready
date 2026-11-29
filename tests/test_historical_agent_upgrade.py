"""Generate SQLite fixtures with each fixed historical backend, then upgrade in place."""
import argparse
from contextlib import closing
from datetime import datetime
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo


def python_in(directory, env, command, *args):
    subprocess.run([sys.executable, '-c', command, *args], cwd=directory, env=env, check=True)


VERIFY_API = """
from fastapi.testclient import TestClient
import main
import sys
from uuid import uuid4

phase, task_id = sys.argv[1:]
client = TestClient(main.app)
session = uuid4().hex
login = client.post('/api/auth/login', json={'password': '02'})
assert login.status_code == 200, login.text
header = {'Authorization': 'Bearer ' + login.json()['token']}
query = client.post('/api/agent/chat', headers=header,
                    json={'question': 'MigrationFixture 資料', 'session_id': session})
assert query.status_code == 200, query.text
assert 'MigrationFixture' in query.json()['turns'][-1]['answer']['answer'], query.text
if phase == 'apply':
    reply = client.post('/api/agent/chat', headers=header, json={
        'question': '回報 ' + task_id + ' 結果：健康 備註：Migration', 'session_id': session,
    })
    assert reply.status_code == 200, reply.text
    draft = reply.json()['turns'][-1]['command']
    assert draft['type'] == 'staff_report' and draft['task_id'] == task_id, draft
    confirmation = client.post('/api/agent/report-drafts/' + draft['draft_id'], headers=header,
                               json={'session_id': session, 'decision': 'confirm'})
    assert confirmation.status_code == 200, confirmation.text
    assert confirmation.json()['status'] == 'applied'
"""


def migrate_matrix(historical, revision):
    current = Path(__file__).resolve().parents[1] / 'backend'
    observed = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=historical, text=True).strip()
    if observed != revision:
        raise ValueError('historical checkout SHA mismatch')
    with TemporaryDirectory() as location:
        path = Path(location) / 'generated.sqlite3'
        path.touch()
        env = {**os.environ, 'SHELTER_DB_PATH': str(path), 'LLM_ENABLED': '0',
               'GEMINI_API_KEY': '', 'GOOGLE_API_KEY': '', 'SHELTER_AUTH_PASSWORDS': '',
               'SHELTER_PHOTO_BUCKET': '', 'SHELTER_REQUIRE_OBJECT_STORAGE': '0',
               'PYTHONIOENCODING': 'utf-8'}
        python_in(historical, env, 'import main')
        day = datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()
        task = 'migration-fixture-report'
        with closing(sqlite3.connect(path)) as db, db:
            animal = db.execute("""INSERT INTO animals(name,species,breed,age_months,sex,health_status,
                vaccinated,dewormed,sterilized,intake_date,is_active)
                VALUES ('MigrationFixture','dog','Mixed',12,'female','unknown','unknown','unknown','unknown',?,1)""",
                (day,)).lastrowid
            staff = db.execute('SELECT id FROM staff WHERE profile_id=1 ORDER BY id LIMIT 1').fetchone()[0]
            db.execute('DELETE FROM weekly_staff_accounts WHERE user_id=2 OR staff_id=?', (staff,))
            db.execute('INSERT INTO weekly_staff_accounts VALUES (2,?)', (staff,))
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,due,day,staff_id,start,state)
                VALUES (?,?,'健康狀態待確認','health:observation',1,1,?,?,?,?,36,'pending')""",
                (task, animal, day, day, day, staff))
            source_schema = [row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        python_in(current, env, VERIFY_API, 'apply', task)
        python_in(current, env, VERIFY_API, 'verify', task)
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
            assert db.execute('SELECT name,health_status FROM animals WHERE id=?', (animal,)).fetchall() == [
                ('MigrationFixture', 'healthy')]
            assert db.execute('SELECT result FROM weekly_reports WHERE task_id=?', (task,)).fetchall() == [('healthy',)]
            assert db.execute('SELECT state FROM weekly_tasks WHERE task_id=?', (task,)).fetchall() == [('done',)]
            post_schema = [row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            assert set(source_schema) <= set(post_schema)
        return {'historical_sha': revision, 'source_schema': source_schema, 'post_schema': post_schema,
                'upgraded_api': True, 'repeat_startup': True, 'formal_reports': 1,
                'integrity_check': 'ok', 'foreign_key_violations': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--historical-backend', type=Path, required=True)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = migrate_matrix(args.historical_backend, args.revision)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
