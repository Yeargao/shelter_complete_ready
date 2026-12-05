"""Native model and SQLite/HTTP tests using independently generated fixture-only records."""
import itertools,json,os,sqlite3,sys,tempfile,unittest
from contextlib import closing,contextmanager
from datetime import date
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch
import numpy as np
from scipy.sparse import csr_matrix
import xgboost as xgb
from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT/'research/adoption')]
from adoption_speed import FEATURES,CAT,SCHEMA,SOURCE,QUESTIONS,VERSION,project,sha,AdoptionSpeedModel,AdoptionSpeedPredictor,MODEL_ONLY_SCHEMA,MODEL_FILES
from adoption_routes import router,load_speed_service
from import_adoption_speed import import_demo

def build_fixture(d):
    d.mkdir()
    def dump(n,v):(d/n).write_text(json.dumps(v,sort_keys=True,ensure_ascii=False))
    # No original listing, breed table, score, or source-derived model.
    cols={k:{'1':1+i*3,'2':2+i*3,'3':3+i*3} for i,k in enumerate(CAT)}
    width=1+len(CAT)*3
    enc={'width':width,'age_mean':0.,'age_scale':1.,'columns':cols}
    records=[];vectors=[]
    for i in range(80):
        f=dict(Type=1+i%2,Age=i+1,Breed1=1,Gender=1+i%2,Vaccinated=1+(i//2)%3,Dewormed=1+(i//3)%3,Sterilized=1+(i//5)%3,Health=1+i%3)
        records.append({'source_id':'fixture-'+str(i),'features':f,'projection':project(f,'Fixture breed')})
        v=np.zeros(width);v[0]=f['Age']
        for k in CAT:v[cols[k][str(f[k])]]=1
        vectors.append(v)
    matrix=xgb.DMatrix(csr_matrix(vectors),label=np.linspace(0,4,80))
    model=xgb.train({'objective':'reg:squarederror','nthread':1,'seed':42,'max_depth':2},matrix,num_boost_round=5)
    model.save_model(str(d/'model.ubj'))
    dump('encoder.json',enc);dump('demo.json',{'schema':SCHEMA,'source':SOURCE,'records':records,'seed':42})
    dump('golden.json',[{'features':r['features'],'score':float(p)} for r,p in zip(records[:10],np.clip(model.predict(matrix)[:10],0,4))])
    dump('manifest.json',{'schema':SCHEMA,'features':list(FEATURES),'target':'AdoptionSpeed','model_version':'fixture-only','xgboost_version':xgb.__version__,'sha256':{n:sha(d/n) for n in ('model.ubj','encoder.json','golden.json','demo.json')}})

class SpeedIntegration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);root=Path(self.temp.name);self.bundle=root/'bundle';build_fixture(self.bundle)
        self.db=root/'adoption-speed-demo-fixture.sqlite3';self.digest=sha(self.bundle/'manifest.json')
        self.assertTrue(import_demo(self.bundle/'demo.json',self.db,date(2026,12,5)))
        env=patch.dict(os.environ,{'ADOPTION_EXPERIMENTAL_ENABLED':'1','ADOPTION_MODEL_DIR':str(self.bundle),'ADOPTION_SPEED_MANIFEST_SHA256':self.digest});env.start();self.addCleanup(env.stop)
        self.addCleanup(load_speed_service.cache_clear)
        app=FastAPI();app.state.adoption_db_path=self.db
        @contextmanager
        def connect():
            with closing(sqlite3.connect(self.db)) as c:
                c.row_factory=sqlite3.Row
                with c:yield c
        app.state.adoption_connect=connect
        @app.middleware('http')
        async def auth_fixture(request:Request,call_next):
            role=request.headers.get('x-fixture-role')
            if not role:return JSONResponse(status_code=401,content={'detail':'login required'})
            request.state.user_id=int(role);return await call_next(request)
        app.include_router(router);self.client=TestClient(app);self.addCleanup(self.client.close);self.header={'x-fixture-role':'1'}
    def recommend(self,answers,version=VERSION):
        return self.client.post('/api/adoption/recommendations',json={'questionnaire_version':version,'answers':answers},headers=self.header)
    def test_all_16_and_read_only(self):
        before=sha(self.db)
        for combo in itertools.product((1,2),repeat=4):
            answers=dict(zip(QUESTIONS,combo));r=self.recommend(answers);self.assertEqual(r.status_code,200,r.text);d=r.json();rec=d['recommendations']
            self.assertEqual(len(rec)+d['excluded_count']+d['needs_review_count'],80)
            self.assertEqual(rec,sorted(rec,key=lambda v:(-v['predicted_adoption_speed'],v['animal_id'])))
            self.assertEqual(rec,self.recommend(answers).json()['recommendations'])
            for item in rec:
                for field,q,val in [('dewormed','accept_not_dewormed','yes'),('vaccinated','accept_unvaccinated','yes'),('sterilized','accept_unsterilized','yes'),('health','accept_injured','healthy')]:
                    if answers[q]==1:self.assertEqual(item[field],val)
        self.assertEqual(before,sha(self.db))
    def test_eligibility_and_invalid_input(self):
        a=dict.fromkeys(QUESTIONS,2);q=self.client.get('/api/adoption/questionnaire',headers=self.header)
        self.assertEqual(q.status_code,200);self.assertEqual(len(q.json()['items']),4)
        self.assertEqual(self.client.get('/api/adoption/questionnaire').status_code,401)
        self.assertEqual(self.client.get('/api/adoption/questionnaire',headers={'x-fixture-role':'2'}).status_code,403)
        self.assertEqual(self.client.post('/api/adoption/recommendations',headers={'x-fixture-role':'2'},json={'questionnaire_version':VERSION,'answers':a}).status_code,403)
        for invalid in ({},dict(a,extra=1),dict(a,accept_injured=3),dict(a,accept_injured=True)):
            self.assertEqual(self.recommend(invalid).status_code,422)
        self.assertEqual(self.recommend(a,'stale').status_code,409)
        original=self.recommend(a).json()['recommendations'];self.assertGreater(len(original),0)
        ident=original[0]['animal_id']
        with closing(sqlite3.connect(self.db)) as c,c:c.execute('UPDATE animals SET age_months=age_months+1 WHERE id=?',(ident,))
        self.assertNotIn(ident,[r['animal_id'] for r in self.recommend(a).json()['recommendations']])
    def test_bundle_and_import_guards(self):
        self.assertFalse(import_demo(self.bundle/'demo.json',self.db,date(2026,12,5)))
        with closing(sqlite3.connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM animals').fetchone()[0],80)
            self.assertFalse(c.execute('PRAGMA foreign_key_check').fetchall())
        with self.assertRaises(ValueError):AdoptionSpeedModel(self.bundle,'incorrect')
        with patch.dict(os.environ,{'ADOPTION_SPEED_MANIFEST_SHA256':'incorrect'}):
            self.assertEqual(self.client.get('/api/adoption/questionnaire',headers=self.header).status_code,503)
        with self.assertRaises(FileExistsError):import_demo(self.bundle/'demo.json',self.db,date(2026,12,4))
        with self.assertRaises(ValueError):import_demo(self.bundle/'demo.json',self.db.parent/'production.sqlite3',date(2026,12,5))

    def test_separate_archive_retains_private_provenance(self):
        answers=dict.fromkeys(QUESTIONS,2)
        original=self.recommend(answers).json()
        archive=self.db.parent/'fixture-model-only.zip'
        m=json.loads((self.bundle/'manifest.json').read_text())
        with ZipFile(archive,'w') as z:
            for name in MODEL_FILES:z.write(self.bundle/name,name)
            z.writestr('model-manifest.json',json.dumps(dict(m,schema=MODEL_ONLY_SCHEMA,sha256={k:m['sha256'][k] for k in MODEL_FILES})))
        for name in MODEL_FILES:(self.bundle/name).unlink()
        before=sha(self.db)
        with patch.dict(os.environ,{'ADOPTION_SPEED_MODEL_ARCHIVE':str(archive),'ADOPTION_SPEED_MODEL_ARCHIVE_SHA256':sha(archive)}):
            actual=self.recommend(answers)
            self.assertEqual(actual.status_code,200,actual.text)
            self.assertEqual(actual.json(),original)
            with patch.dict(os.environ,{'ADOPTION_SPEED_MODEL_ARCHIVE_SHA256':'incorrect'}):
                self.assertEqual(self.recommend(answers).status_code,503)
            with patch.dict(os.environ,{'ADOPTION_SPEED_MODEL_ARCHIVE_SHA256':''}):
                self.assertEqual(self.recommend(answers).status_code,503)
            self.assertEqual(self.client.post('/api/adoption/recommendations',headers={'x-fixture-role':'2'},json={'questionnaire_version':VERSION,'answers':answers}).status_code,403)
            # A model-only file cannot activate the API without the private manifest.
            with patch.dict(os.environ,{'ADOPTION_MODEL_DIR':str(self.db.parent)}):
                self.assertEqual(self.recommend(answers).status_code,503)
        self.assertEqual(before,sha(self.db))

class PublishedModelOnlyTests(unittest.TestCase):
    ARCHIVE=ROOT/'backend/adoption_assets/adoption_speed_model_only.zip'
    DIGEST='d0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49'

    def test_actual_model_no_source_data_needed(self):
        with ZipFile(self.ARCHIVE) as z:
            self.assertEqual(set(z.namelist()),MODEL_FILES|{'model-manifest.json'})
            self.assertEqual(len(z.namelist()),3)
        model=AdoptionSpeedPredictor(self.ARCHIVE,self.DIGEST)
        # Independently specified software probes, not training or held-out rows.
        profiles=[
            dict(Type=1,Age=0,Breed1=0,Gender=1,Vaccinated=1,Dewormed=1,Sterilized=1,Health=1),
            dict(Type=2,Age=300,Breed1=999999,Gender=2,Vaccinated=2,Dewormed=2,Sterilized=2,Health=3),
            dict(Type=1,Age=67,Breed1=999999,Gender=2,Vaccinated=3,Dewormed=3,Sterilized=3,Health=2)]
        np.testing.assert_allclose(model.predict(profiles),[2.40126895904541,2.915806770324707,2.475745439529419],rtol=0,atol=1e-6)
        self.assertEqual(model.predict([]),[])
        with self.assertRaises(ValueError):model.predict([dict(profiles[0],Age=-1)])
        with self.assertRaises(ValueError):AdoptionSpeedPredictor(self.ARCHIVE,'incorrect')

    def test_model_archive_tamper_and_extra_member(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'test.zip'
            for extra in (True,False):
                with ZipFile(self.ARCHIVE) as src,ZipFile(p,'w') as dst:
                    for name in src.namelist():
                        dst.writestr(name,src.read(name) if extra or name!='encoder.json' else b'{}')
                    if extra:dst.writestr('unexpected.txt','not allowed')
                with self.assertRaises(ValueError):AdoptionSpeedPredictor(p,sha(p))

if __name__=='__main__':unittest.main()
