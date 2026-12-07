"""Test the actual tracked source-only seed and bootstrap protections."""
from contextlib import closing
import hashlib
import json
import os
import subprocess
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from adoption_only_runtime import SEED,DIGEST,provision,validate_db
from adoption_speed import AdoptionSpeedPredictor
from bifor_showcase_seed import ARCHIVE,MODEL_SHA,SyntheticShowcaseAdoptionService
from adoption_priority_policy import QUESTIONS

class AdoptionOnly(unittest.TestCase):
    def test_actual_seed_and_no_overwrite(self):
        self.assertEqual(hashlib.sha256(SEED.read_bytes()).hexdigest(),DIGEST.read_text().strip())
        validate_db(SEED,seed=True)
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'adoption-only-demo-test.sqlite3'
            self.assertEqual(provision(dest),dest)
            with closing(sqlite3.connect(dest)) as db:
                db.row_factory=sqlite3.Row
                svc=SyntheticShowcaseAdoptionService(AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA))
                rows=svc.recommendations(db,dict.fromkeys(QUESTIONS,2))['recommendations']
                self.assertEqual(len(rows),80)
                db.execute("UPDATE animals SET vaccinated='no' WHERE id=1");db.commit()
            before=dest.read_bytes()
            provision(dest)
            self.assertEqual(dest.read_bytes(),before)
            with self.assertRaises(ValueError):provision(Path(td)/'showcase.sqlite3')
            wrong=Path(td)/'adoption-only-demo-bad.sqlite3'
            wrong.write_bytes(b'not a database')
            with self.assertRaises((ValueError,sqlite3.Error)):provision(wrong)
            self.assertEqual(wrong.read_bytes(),b'not a database')
            self.assertEqual(hashlib.sha256(SEED.read_bytes()).hexdigest(),DIGEST.read_text().strip())

    def test_v7_fresh_seed_enrichment_isolated(self):
        from adoption_only_runtime import V7_AUSTIN_BLOB,v7_alias_names
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'adoption-only-demo-v7-test.sqlite3'
            source_before=hashlib.sha256(SEED.read_bytes()).hexdigest()
            self.assertEqual(provision(dest,enrich_demo=True),dest)
            validate_db(dest)
            with closing(sqlite3.connect(SEED.as_uri()+'?mode=ro',uri=True)) as base, closing(sqlite3.connect(dest)) as db:
                before=base.execute('SELECT id,health_status,vaccinated,dewormed,sterilized FROM animals ORDER BY id').fetchall()
                after=db.execute('SELECT id,health_status,vaccinated,dewormed,sterilized FROM animals ORDER BY id').fetchall()
                self.assertEqual([r[0] for r in before],[r[0] for r in after])
                self.assertEqual([sum(a[i]!=b[i] for a,b in zip(before,after)) for i in range(1,5)],[8,8,8,8])
                names=db.execute('SELECT name FROM animals ORDER BY id').fetchall()
                self.assertEqual([r[0] for r in names],[r[0] for r in v7_alias_names()])
                self.assertEqual(db.execute('SELECT COUNT(*) FROM v7_demo_aliases WHERE source_git_blob=?',(V7_AUSTIN_BLOB,)).fetchone()[0],80)
                self.assertEqual(db.execute('SELECT animal_id,sha256 FROM bifor_showcase_photos ORDER BY id').fetchall(),
                                 base.execute('SELECT animal_id,sha256 FROM bifor_showcase_photos ORDER BY id').fetchall())
                self.assertEqual(db.execute('SELECT * FROM bifor_showcase_source ORDER BY animal_id').fetchall(),
                                 base.execute('SELECT * FROM bifor_showcase_source ORDER BY animal_id').fetchall())
                self.assertEqual(db.execute('SELECT COUNT(*) FROM vaccination_records').fetchone()[0],base.execute('SELECT COUNT(*) FROM vaccination_records').fetchone()[0]-8)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM deworming_events').fetchone()[0],base.execute('SELECT COUNT(*) FROM deworming_events').fetchone()[0]-8)
                self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
            live_before=dest.read_bytes()
            provision(dest,enrich_demo=True)
            self.assertEqual(dest.read_bytes(),live_before)
            self.assertEqual(hashlib.sha256(SEED.read_bytes()).hexdigest(),source_before)

    def test_v8_real_seed_and_description_round_trip(self):
        backend=Path(__file__).resolve().parents[1]/'backend'
        source_hash=hashlib.sha256(SEED.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as td:
            directory=Path(td)
            dest=directory/'adoption-only-demo-v8-test.sqlite3'
            export_path=directory/'exchange'
            env={**os.environ,'PYTHONPATH':str(backend),'ADOPTION_ONLY_MODE':'1',
                 'ADOPTION_SHOWCASE_ISOLATED_ACK':'1','SHELTER_V8_DEMO_ENRICH':'1',
                 'SHELTER_CLIP_ENABLED':'0','SHELTER_BIFOR_ENABLED':'0','LLM_ENABLED':'0',
                 'SHELTER_DB_PATH':str(dest)}
            run=lambda *args, **kw:subprocess.run([sys.executable,*args],env=env,capture_output=True,text=True,**kw)
            exercise="""from datetime import date,timedelta
from fastapi.testclient import TestClient
from main import app,connect
with TestClient(app) as client:
    headers={'Authorization':'Bearer '+client.post('/api/auth/login',json={'password':'01'}).json()['token']}
    for _ in range(2):
        response=client.get('/api/schedule/week',params={'week':str(date.today()+timedelta(days=7))},headers=headers)
        assert response.status_code==200, response.status_code
    with connect() as db:
        rows=db.execute('SELECT animal_id,label FROM weekly_tasks').fetchall()
        assert len(rows)==len({tuple(row) for row in rows})==250, len(rows)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
"""
            asset=backend/'adoption_assets'/'shelter_v8_animal_descriptions.json'
            self.assertEqual(hashlib.sha256(asset.read_bytes()).hexdigest(),
                             '7a3b5fcb83cf035495076a5dec45b681a0f444cd00d38f92cc98ae596f16a420')
            expected={r['animal_id']:r['description'] for r in json.loads(asset.read_text(encoding='utf-8'))}
            self.assertEqual(len(expected),80)
            snapshot=None
            for _ in range(2):
                result=run('-c',exercise)
                self.assertEqual(result.returncode,0,result.stderr)
                with closing(sqlite3.connect(dest)) as db:
                    self.assertEqual(dict(db.execute('SELECT id,description FROM animals')),expected)
                    current=db.execute('SELECT task_id,animal_id,label,state,staff_id,day,start FROM weekly_tasks ORDER BY task_id').fetchall()
                    self.assertEqual(len(current),250)
                    if snapshot is not None:
                        self.assertEqual(current,snapshot)
                    snapshot=current
                    self.assertEqual(db.execute('SELECT COUNT(*) FROM v7_demo_aliases').fetchone()[0],80)
                    self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
                with closing(sqlite3.connect(SEED.as_uri()+'?mode=ro',uri=True)) as base, closing(sqlite3.connect(dest)) as db:
                    for table,order in [('bifor_showcase_source','animal_id'),('bifor_showcase_photos','id')]:
                        query=f'SELECT * FROM {table} ORDER BY {order}'
                        self.assertEqual(db.execute(query).fetchall(),base.execute(query).fetchall())
            cli=str(backend/'tools'/'animal_descriptions.py')
            result=run(cli,'export',str(dest),str(export_path))
            self.assertEqual(result.returncode,0,result.stderr)
            roster=json.loads((export_path/'animals.json').read_text())
            self.assertEqual(len(roster),80)
            self.assertTrue(all('展示犬' not in a['name'] and '（合成）' not in a['name'] for a in roster))
            self.assertEqual(sum(len(a['photos']) for a in roster),240)
            self.assertTrue(all(hashlib.sha256((export_path/p['path']).read_bytes()).hexdigest()==p['sha256']
                                for a in roster for p in a['photos']))
            first,second=roster[:2]
            self.assertEqual({a['animal_id']:a['description'] for a in roster},expected)
            csv_path=directory/'descriptions.csv'
            csv_path.write_text(f"animal_id,description\n{first['animal_id']},黑白短毛\n",encoding='utf-8')
            # Existing initialized descriptions must not be overwritten by exchange.
            self.assertEqual(run(cli,'import',str(dest),str(csv_path)).returncode,1)
            with closing(sqlite3.connect(dest)) as db:
                self.assertEqual(dict(db.execute('SELECT id,description FROM animals')),expected)
                # Clear only two rows on this disposable test copy to exercise
                # the existing empty-field importer and rollback contracts.
                db.executemany("UPDATE animals SET description='' WHERE id=?",
                               [(first['animal_id'],),(second['animal_id'],)])
                db.commit()
            self.assertIn('import: 1 animals',run(cli,'import',str(dest),str(csv_path)).stdout)
            self.assertIn('import: 0 animals',run(cli,'import',str(dest),str(csv_path)).stdout)
            json_path=directory/'descriptions.json'
            valid={'animal_id':second['animal_id'],'name':second['name'],'description':'左耳有白斑'}
            for invalid in (valid, {**valid,'animal_id':9999},{**valid,'name':'incorrect'},
                            {**valid,'description':' '},{**valid,'description':'x'*1001}):
                json_path.write_text(json.dumps([valid,invalid]))
                self.assertEqual(run(cli,'import',str(dest),str(json_path)).returncode,1)
                with closing(sqlite3.connect(dest)) as db:
                    self.assertEqual(db.execute('SELECT description FROM animals WHERE id=?',
                                                (second['animal_id'],)).fetchone()[0],'')
            json_path.write_text(json.dumps([valid]))
            self.assertIn('import: 1 animals',run(cli,'import',str(dest),str(json_path)).stdout)
            result=run('-c',exercise)
            self.assertEqual(result.returncode,0,result.stderr)
            with closing(sqlite3.connect(dest)) as db:
                self.assertEqual(dict(db.execute('SELECT id,description FROM animals')),
                                 {**expected,first['animal_id']:'黑白短毛',second['animal_id']:'左耳有白斑'})
        self.assertEqual(hashlib.sha256(SEED.read_bytes()).hexdigest(),source_hash)

if __name__=='__main__':unittest.main()
