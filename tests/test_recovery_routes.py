"""Exercise the actual mounted request/notification HTTP endpoints against SQLite.
Authentication and production scheduling adapters are fixture substitutes.
"""
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import unittest
from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import care_recovery as recovery
import report_history as history
from recovery_routes import mount_recovery_routes


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'test.sqlite'; path=self.path
        class Legacy:
            lock=threading.RLock()
            @contextmanager
            def connect(self):
                db=sqlite3.connect(path);db.row_factory=sqlite3.Row
                try:
                    with db: yield db
                finally: db.close()
        self.legacy=Legacy()
        with self.legacy.connect() as db:
            db.executescript('''CREATE TABLE weekly_tasks(task_id TEXT PRIMARY KEY, animal_id INTEGER,label TEXT,state TEXT,staff_id INTEGER,quarters INTEGER,day TEXT);
            CREATE TABLE weekly_reports(task_id TEXT PRIMARY KEY,staff_id INTEGER,result TEXT,note TEXT,reported_at TEXT);
            INSERT INTO weekly_tasks VALUES ('t',1,'健康狀態待確認','done',7,2,'2026-11-29');
            INSERT INTO weekly_tasks VALUES ('c',1,'健康問題追蹤','pending',8,2,'2026-11-29');''')
            self.migrate(db)
            db.execute("INSERT INTO weekly_reports VALUES ('t',7,'injured','','2026-11-29')")
            self.rid=history.record_submission(db,'t',1,'2026-11-20',42)
        app=FastAPI();router=APIRouter(prefix='/api/schedule')
        @app.middleware('http')
        async def fixture_auth(request,call_next):
            request.state.user_id=int(request.headers.get('X-Test-Uid','0'))
            return await call_next(request)
        def staff_identity(db,request):
            uid=request.state.user_id
            if uid==1: return None
            if uid in (42,43): return {42:7,43:8}[uid]
            raise HTTPException(403,'未驗證')
        mount_recovery_routes(router,self.legacy,staff_identity,self.migrate,recovery)
        app.include_router(router)
        self.client=TestClient(app); self.addCleanup(self.client.close)

    @staticmethod
    def migrate(db):
        import report_amendment
        history.migrate(db)
        recovery.migrate(db)
        report_amendment.migrate(db)
    def request(self,method,path,uid=42,**kw):
        return self.client.request(method,'/api/schedule'+path,headers={'X-Test-Uid':str(uid)},**kw)
    def submit(self,uid=42): return self.request('POST','/tasks/t/corrections',uid,json={'mode':'correction','reason':'核對'})
    def seed_historical_request(self):
        with self.legacy.connect() as db:
            return recovery.request_correction(db,'t',42,7,'correction','historical request')['request_id']
    def test_http_submit_and_owner_filter(self):
        self.assertEqual(self.submit(43).status_code,409)
        self.assertEqual(self.submit(0).status_code,403)
        self.assertEqual(self.submit(1).status_code,409)
        self.assertEqual(self.submit().status_code,409)
        self.seed_historical_request()
        self.assertEqual(self.request('GET','/corrections',43).json(),[])
        self.assertEqual(len(self.request('GET','/corrections',1).json()),1)
    def test_http_cannot_approve_without_compensation(self):
        q=self.seed_historical_request(); path='/corrections/'+q+'/decision'
        self.assertEqual(self.request('POST',path,1,json={'decision':'approved','reason':'yes'}).status_code,422)
        self.assertEqual(self.request('POST',path,42,json={'decision':'rejected','reason':'no'}).status_code,403)
        self.assertEqual(self.request('POST',path,1,json={'decision':'rejected','reason':'no'}).status_code,200)
        self.assertEqual(self.request('GET','/corrections').json()[0]['status'],'rejected')
    def test_http_withdraw_and_reject_other(self):
        q=self.seed_historical_request();path='/corrections/'+q+'/decision'
        self.assertEqual(self.request('POST',path,43,json={'decision':'withdrawn'}).status_code,403)
        self.assertEqual(self.request('POST',path,42,json={'decision':'withdrawn'}).status_code,200)
        self.assertEqual(self.request('GET','/corrections').json()[0]['status'],'withdrawn')
    def test_http_notification_scope_and_ack(self):
        with self.legacy.connect() as db: recovery.notify_cancel(db,self.rid,db.execute("SELECT * FROM weekly_tasks WHERE task_id='c'").fetchone())
        self.assertEqual(self.request('GET','/reversal-notifications',42).json(),[])
        n=self.request('GET','/reversal-notifications',43).json()[0]['notification_id']
        path='/reversal-notifications/'+n+'/read'
        self.assertEqual(self.request('POST',path,42).status_code,403)
        self.assertEqual(self.request('POST',path,43).status_code,200)
        self.assertEqual(self.request('POST',path,43).status_code,200)
        self.assertEqual(self.request('GET','/reversal-notifications',43).json(),[])

if __name__=='__main__': unittest.main()
