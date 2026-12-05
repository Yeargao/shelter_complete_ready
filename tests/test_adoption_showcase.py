"""Actual native model with synthetic reviewed profiles and tracked DB read-only."""
import hashlib,json,os,sqlite3,sys,tempfile,unittest
from contextlib import closing,contextmanager
from pathlib import Path
from unittest.mock import patch
from fastapi import FastAPI,Request
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
sys.path.insert(0,str(ROOT/'scripts'))
from adoption_showcase import ARCHIVE,MODEL_SHA,ShowcaseAdoptionService,load_reviews,fingerprint,SCHEMA,profile
from adoption_speed import AdoptionSpeedPredictor
from adoption_priority_policy import QUESTIONS,VERSION
from adoption_routes import router
from reconcile_showcase_roster import reconcile,id_digest,candidate_age,source_key
class ShowcaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model=AdoptionSpeedPredictor(ARCHIVE,MODEL_SHA)
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.db.row_factory=sqlite3.Row
        self.db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,species TEXT,breed TEXT,age_months INTEGER,sex TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT,sterilized TEXT,intake_date TEXT,is_active INTEGER)')
        self.db.executemany('INSERT INTO animals VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',[
            (1,'Fixture A','dog','Fixture breed',24,'male','healthy','yes','yes','yes','2026-01-01',1),
            (2,'Fixture B','dog','Fixture breed',12,'female','injured','no','yes','yes','2026-01-01',1),
            (3,'Unknown age','dog','Fixture breed',None,'male','healthy','yes','yes','yes','2026-01-01',1),
            (4,'Other','other','Fixture breed',12,'male','healthy','yes','yes','yes','2026-01-01',1),
            (5,'Exited','dog','Fixture breed',12,'male','healthy','yes','yes','yes','2026-01-01',0),
            (6,'Unreviewed','cat','Fixture breed',12,'female','healthy','yes','yes','yes','2026-01-01',1)])
        self.reviews={}
        code=int(next(iter(self.model.encoder['columns']['Breed1'])))
        for row in self.db.execute('SELECT * FROM animals WHERE id<=5'):
            self.reviews[row['id']]={'animal_id':row['id'],'profile_sha256':fingerprint(row),'breed_code':code,'breed_source':'synthetic fixture only',
                                    'adoption_eligible':True,'reviewed_by':1,'eligibility_source':'synthetic fixture only'}
    def tearDown(self):self.db.close()
    def test_native_filter_before_rank(self):
        svc=ShowcaseAdoptionService(self.model,self.reviews)
        before=list(self.db.iterdump())
        with patch.object(self.model,'predict',wraps=self.model.predict) as predict:
            r=svc.recommendations(self.db,dict.fromkeys(QUESTIONS,1))
            self.assertEqual(len(predict.call_args.args[0]),1)
        self.assertEqual([v['animal_id'] for v in r['recommendations']],[1])
        r=svc.recommendations(self.db,dict.fromkeys(QUESTIONS,2))
        self.assertEqual({v['animal_id'] for v in r['recommendations']},{1,2})
        self.assertEqual(r['recommendations'],sorted(r['recommendations'],key=lambda x:(-x['predicted_adoption_speed'],x['animal_id'])))
        self.assertEqual((r['candidate_count'],r['excluded_count'],r['needs_review_count'],r['not_applicable_count']),(5,1,2,1))
        self.assertEqual(before,list(self.db.iterdump()))
    def test_stale_and_unknown(self):
        svc=ShowcaseAdoptionService(self.model,self.reviews)
        self.db.execute("UPDATE animals SET health_status='needs_review' WHERE id=1")
        self.db.execute("UPDATE animals SET vaccinated='unknown' WHERE id=2")
        with patch.object(self.model,'predict',side_effect=AssertionError('must not predict')):
            r=svc.recommendations(self.db,dict.fromkeys(QUESTIONS,2))
        self.assertEqual(r['recommendations'],[])
    def test_unseen_breed_is_blocked(self):
        row=self.db.execute('SELECT * FROM animals WHERE id=1').fetchone()
        with self.assertRaises(ValueError):profile(row,{**self.reviews[1],'breed_code':999999},self.model.encoder)
    def test_manifest_hash_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'review.json';p.write_text(json.dumps({'schema':SCHEMA,'reviews':list(self.reviews.values())}))
            sha=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(load_reviews(p,sha),self.reviews)
            with self.assertRaises(ValueError):load_reviews(p,'0'*64)
            p.write_text(json.dumps({'schema':SCHEMA,'reviews':[self.reviews[1],self.reviews[1]]}))
            with self.assertRaises(ValueError):load_reviews(p,hashlib.sha256(p.read_bytes()).hexdigest())
    def test_actual_80_without_reviews(self):
        with closing(sqlite3.connect((ROOT/'backend/showcase.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            db.row_factory=sqlite3.Row
            with patch.object(self.model,'predict',side_effect=AssertionError('unapproved animal prediction')):
                r=ShowcaseAdoptionService(self.model,{}).recommendations(db,dict.fromkeys(QUESTIONS,2))
            self.assertEqual((r['candidate_count'],r['excluded_count'],r['needs_review_count'],len(r['recommendations'])),(80,8,72,0))
    def test_http_opt_in_and_rbac(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'adoption-showcase-demo-test.sqlite3';path.touch()
            @contextmanager
            def connect():
                with closing(sqlite3.connect((ROOT/'backend/showcase.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
                    db.row_factory=sqlite3.Row;yield db
            app=FastAPI();app.state.adoption_db_path=path;app.state.adoption_connect=connect
            @app.middleware('http')
            async def auth(request:Request,call_next):
                request.state.user_id=int(request.headers.get('x-fixture-user','0'));return await call_next(request)
            app.include_router(router)
            env={'ADOPTION_EXPERIMENTAL_ENABLED':'1','ADOPTION_SHOWCASE_ENABLED':'1','ADOPTION_SHOWCASE_ISOLATED_ACK':'1','SHELTER_DB_PATH':str(path),'ADOPTION_SHOWCASE_REVIEW':'','ADOPTION_SHOWCASE_REVIEW_SHA256':''}
            with patch.dict(os.environ,env),TestClient(app) as c:
                headers={'x-fixture-user':'1'}
                self.assertEqual(c.get('/api/adoption/questionnaire',headers={'x-fixture-user':'2'}).status_code,403)
                self.assertEqual(c.get('/api/adoption/questionnaire',headers=headers).status_code,200)
                r=c.post('/api/adoption/recommendations',headers=headers,json={'questionnaire_version':VERSION,'answers':dict.fromkeys(QUESTIONS,2)})
                self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['needs_review_count'],72)
                with patch.dict(os.environ,{'ADOPTION_SHOWCASE_ISOLATED_ACK':'0'}):self.assertEqual(c.get('/api/adoption/questionnaire',headers=headers).status_code,503)
                with patch.dict(os.environ,{'SHELTER_DB_PATH':str(path.parent/'other.sqlite3')}):self.assertEqual(c.get('/api/adoption/questionnaire',headers=headers).status_code,503)
    def test_source_join_no_row_order_assumption(self):
        rows=[dict(id=i,name='Fixture '+str(i),species='dog',breed='Mixed',sex='male',intake_date='2026-01-01',is_active=1) for i in range(1,81)]
        src=[dict(animal_id='S'+str(i),name_at_intake='Fixture '+str(i),type='Dog',primary_breed='Mixed',sex='Male',source_date='2026-01-01',date_of_birth='2025-01-01') for i in reversed(range(1,81))]
        ids=id_digest(range(1,81));r,c=reconcile(rows,src,ids,ids)
        self.assertEqual(r['active_join_counts'],{'UNIQUE_CANDIDATE':80});self.assertEqual(r['active_valid_age_candidates'],80)
        self.assertFalse(r['identity_verified']);self.assertEqual(len(c),160)
        src[0]['name_at_intake']='Different';r,_=reconcile(rows,src,ids,ids);self.assertEqual(r['active_join_counts']['NO_MATCH'],1)

if __name__=='__main__':unittest.main()
