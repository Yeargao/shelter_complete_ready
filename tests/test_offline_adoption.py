"""Acceptance on disposable copies of the checked-in synthetic seed."""
from contextlib import closing
import importlib.util
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'scripts')]
from adoption_showcase import FIELDS
from offline_adoption import MODEL_SHA, digest, saved, values
from offline_analysis import SCHEMA, backup, merge, verify

SEED = ROOT / 'backend/adoption_assets/adoption_only_seed.sqlite3'


class OfflineAdoptionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.source = backup(SEED, root / 'analysis.sqlite3')
        self.target = backup(SEED, root / 'adoption-only-demo-test.sqlite3')
        with closing(sqlite3.connect(self.source)) as db, db:
            db.row_factory = sqlite3.Row
            row = db.execute(f"SELECT {','.join(FIELDS)} FROM animals WHERE is_active=1 ORDER BY id LIMIT 1").fetchone()
            self.animal_id = row['id']
            db.execute(SCHEMA)
            db.execute("""
                INSERT INTO offline_adoption_analysis
                  (animal_id,status,reason,model_version,model_sha256,analyzed_at,input_sha256,identity_sha256)
                VALUES (?,?,?,?,?,?,?,?)
            """, (self.animal_id, 'unavailable', 'fixture', 'test', MODEL_SHA,
                  '2026-12-10T00:00:00+00:00', digest(values(db, row)), digest(dict(row))))

    def test_merge_twice_preserves_business_tables(self):
        def business_dump():
            with closing(sqlite3.connect(self.target)) as db:
                return [line for line in db.iterdump() if 'offline_adoption_analysis' not in line]
        before = business_dump()
        merge(self.source, self.target)
        merge(self.source, self.target)
        verify(self.target)
        self.assertEqual(before, business_dump())

    def test_wal_backup_keeps_committed_rows_and_refuses_to_overwrite(self):
        root = Path(self.temp.name)
        source, output = root / 'wal-source.sqlite3', root / 'wal-copy.sqlite3'
        with closing(sqlite3.connect(source)) as db:
            self.assertEqual(db.execute('PRAGMA journal_mode=WAL').fetchone()[0], 'wal')
            db.execute('CREATE TABLE example(value INTEGER)')
            db.execute('INSERT INTO example VALUES (42)')
            db.commit()
            self.assertTrue(Path(str(source) + '-wal').exists())
            backup(source, output)
            with closing(sqlite3.connect(output)) as copy:
                self.assertEqual(copy.execute('SELECT value FROM example').fetchall(), [(42,)])
            with self.assertRaises(FileExistsError):
                backup(source, output)

    def test_merge_rejects_changed_stay_and_rolls_back_schema(self):
        with closing(sqlite3.connect(self.target)) as db, db:
            db.execute("UPDATE animals SET intake_date='2026-01-01' WHERE id=?", (self.animal_id,))
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            merge(self.source, self.target)
        with closing(sqlite3.connect(self.target)) as db:
            self.assertIsNone(db.execute("SELECT 1 FROM sqlite_master WHERE name='offline_adoption_analysis'").fetchone())

    def test_name_change_keeps_result_but_feature_change_is_stale(self):
        merge(self.source, self.target)
        with closing(sqlite3.connect(self.target)) as db, db:
            db.row_factory = sqlite3.Row
            def result():
                return saved(db, db.execute('SELECT * FROM animals WHERE id=?', (self.animal_id,)).fetchone())['status']
            db.execute("UPDATE animals SET name='Renamed' WHERE id=?", (self.animal_id,))
            self.assertEqual(result(), 'unavailable')
            db.execute('UPDATE animals SET age_months=age_months+1 WHERE id=?', (self.animal_id,))
            self.assertEqual(result(), 'stale')

    def test_runtime_http_without_native_model(self):
        merge(self.source, self.target)
        env = dict(os.environ, SHELTER_DB_PATH=str(self.target), ADOPTION_ONLY_MODE='1',
                   ADOPTION_SHOWCASE_ISOLATED_ACK='1', ADOPTION_EXPERIMENTAL_ENABLED='1',
                   ADOPTION_SHOWCASE_ENABLED='1', SHELTER_LOW_MEMORY_MODE='0', SHELTER_CLIP_ENABLED='0',
                   SHELTER_BIFOR_ENABLED='0', SHELTER_PHOTO_BUCKET='', SHELTER_REQUIRE_OBJECT_STORAGE='0',
                   SHELTER_UPLOAD_DIR=str(Path(self.temp.name) / 'uploads'), SHELTER_AUTH_PASSWORDS='',
                   LLM_ENABLED='0', LLM_DATA_APPROVED='0', GEMINI_API_KEY='', GOOGLE_API_KEY='')
        env.pop('PYTHONPATH', None)
        subprocess.run([sys.executable, '-c', '''
import sqlite3, os, sys
from unittest.mock import patch
from fastapi.testclient import TestClient
import main
animal_id = int(sys.argv[1])
path = f'/api/adoption/analysis/{animal_id}'
with TestClient(main.app) as client, patch('adoption_speed.native_xgboost', side_effect=AssertionError('native model accessed')):
    assert client.get('/healthz').status_code == 200
    assert client.get(path).status_code == 401
    def headers(password):
        return {'Authorization': 'Bearer ' + client.post('/api/auth/login',json={'password':password}).json()['token']}
    manager, staff = headers('01'), headers('02')
    assert client.get(path, headers=staff).status_code == 403
    detail = client.get(path, headers=manager)
    assert detail.status_code == 200, detail.text
    assert detail.json()['status'] == 'unavailable'
    with sqlite3.connect(os.environ['SHELTER_DB_PATH']) as db:
        other = db.execute('SELECT id FROM animals WHERE is_active=1 AND id<>? ORDER BY id LIMIT 1', (animal_id,)).fetchone()[0]
    assert client.get(f'/api/adoption/analysis/{other}', headers=manager).json()['status'] == 'unanalysed'
    payload = {'query':'','snapshot':True,'page':{'offset':0,'limit':12}}
    browse = client.post('/api/adoption/browse', json=payload, headers=manager)
    assert browse.status_code == 200, browse.text
    body = browse.json()
    assert body['page']['total'] == 80 and all(r['predicted_adoption_speed'] is None for r in body['recommendations']), body['page']
    page = client.post('/api/adoption/browse-page', json={'snapshot_id':body['snapshot_id'],'page':{'offset':12,'limit':12}}, headers=manager)
    assert page.status_code == 200 and page.json()['page']['offset'] == 12, page.text
    payload['query'] = 'brown dog'
    assert client.post('/api/adoption/browse', json=payload, headers=manager).status_code == 503
    assert 'xgboost' not in sys.modules and 'shap' not in sys.modules
''', str(self.animal_id)], cwd=ROOT / 'backend', env=env, check=True)

    @unittest.skipUnless(importlib.util.find_spec('xgboost'), 'Install pinned offline requirements for native parity')
    def test_native_full_seed_and_shap(self):
        output = Path(self.temp.name) / 'native.sqlite3'
        runner = """
import runpy
import sys

def forbid_network(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo'):
        raise AssertionError('Offline analysis attempted network access')

sys.addaudithook(forbid_network)
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        subprocess.run([sys.executable, '-c', runner, str(ROOT / 'scripts/offline_analysis.py'), 'analyze',
                        '--repo', str(ROOT), '--source', str(SEED), '--output', str(output)],
                       check=True, env=dict(os.environ, OMP_NUM_THREADS='1'))
        verify(output)
        with closing(sqlite3.connect(output)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM offline_adoption_analysis').fetchone()[0], 80)
            self.assertGreater(db.execute("SELECT count(*) FROM offline_adoption_analysis WHERE status='analyzed'").fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()
