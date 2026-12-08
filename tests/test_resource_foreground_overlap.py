"""ASGI concurrency contract. Native cgroup and latency are tested separately."""
import asyncio
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import low_memory_runtime as rt

def scope(path,method='GET',query=b'',token='manager'):
    return dict(type='http',path=path,method=method,query_string=query,headers=[(b'authorization',f'Bearer {token}'.encode())])

class Overlap(unittest.IsolatedAsyncioTestCase):
    async def test_read_overlaps_but_primary_not_released_until_read_finishes(self):
        preview_enter=asyncio.Event(); preview_exit=asyncio.Event()
        read_enter=asyncio.Event(); read_exit=asyncio.Event()
        other_enter=asyncio.Event()
        async def app(s,receive,send):
            if s['path']=='/api/schedule/preview':
                rt.SCHEDULE_RUNNING.set();preview_enter.set()
                try:await preview_exit.wait()
                finally:rt.SCHEDULE_RUNNING.clear()
            elif s['path']=='/api/stats/summary':
                read_enter.set();await read_exit.wait()
            else:other_enter.set()
        async def receive():return {'type':'http.request','body':b''}
        async def send(msg):pass
        gate=rt.BudgetMiddleware(app,lambda t:1 if t=='manager' else None)
        with patch.dict(os.environ,{'SHELTER_SOLVER_WORKER_ENABLED':'1','SHELTER_FOREGROUND_OVERLAP_ENABLED':'1'}),patch.object(rt,'foreground_headroom',return_value=True),patch.object(rt,'memory_sample',return_value=rt.Memory(80*rt.MIB,512*rt.MIB)):
            a=asyncio.create_task(gate(scope('/api/schedule/preview','POST'),receive,send))
            await asyncio.wait_for(preview_enter.wait(),1)
            b=asyncio.create_task(gate(scope('/api/stats/summary'),receive,send))
            await asyncio.wait_for(read_enter.wait(),1)
            c=asyncio.create_task(gate(scope('/api/adoption/recommendations','POST'),receive,send))
            await asyncio.sleep(0)
            self.assertFalse(other_enter.is_set())
            preview_exit.set();await a
            self.assertTrue(gate.lock.locked());self.assertFalse(other_enter.is_set())
            read_exit.set();await asyncio.gather(b,c)
            self.assertTrue(other_enter.is_set());self.assertFalse(gate.lock.locked())
    def test_allowlist(self):
        self.assertTrue(rt.foreground_read_eligible(scope('/api/animals/page',query=b'page_size=12'),'/api/animals/page',{}))
        for q in (b'page_size=24',b'task=care',b'page_size=1&page_size=2',b'unknown=1'):
            self.assertFalse(rt.foreground_read_eligible(scope('/api/animals/page',query=q),'/api/animals/page',{}))
        self.assertFalse(rt.foreground_read_eligible(scope('/api/schedule/tasks/x/report','POST'),'/api/schedule/tasks/x/report',{}))
    def test_headroom_requires_calibrated_values(self):
        with patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'146','SHELTER_FOREGROUND_RESERVE_MIB':'48'}),patch.object(rt,'memory_sample',return_value=rt.Memory(200*rt.MIB,512*rt.MIB)):
            self.assertTrue(rt.foreground_headroom())
        with patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'146','SHELTER_FOREGROUND_RESERVE_MIB':''}):
            self.assertFalse(rt.foreground_headroom())
        with patch.dict(os.environ,{'SHELTER_SOLVER_RESERVE_MIB':'146','SHELTER_FOREGROUND_RESERVE_MIB':'48'}),patch.object(rt,'memory_sample',return_value=rt.Memory(300*rt.MIB,512*rt.MIB)):
            self.assertFalse(rt.foreground_headroom())
    def test_care_body(self):
        for raw in (b'{"result":"healthy"}',b'{"result":"healthy","photos":[]}'):
            self.assertTrue(rt.photo_free_care_body(raw))
        for raw in (b'{"photos":["x"]}',b'{"photos":null}',b'{"photos":["x"],"photos":[]}',b'{"other":1}',b'[]'):
            self.assertFalse(rt.photo_free_care_body(raw))
        s=scope('/api/schedule/tasks/x/report','POST',token='staff')
        self.assertEqual(rt.foreground_care_length(s,s['path'],{b'content-type':b'application/json',b'content-length':b'20'}),20)
        self.assertIsNone(rt.foreground_care_length(s,s['path'],{b'content-type':b'application/json',b'content-length':b'8193'}))

    async def test_care_marker_and_photo_fallback(self):
        entered=asyncio.Event();release=asyncio.Event();received=[]
        async def app(s,receive,send):
            if s['path']=='/api/schedule/preview':
                rt.SCHEDULE_RUNNING.set();entered.set()
                try:await release.wait()
                finally:rt.SCHEDULE_RUNNING.clear()
            else:received.append((s.get('state',{}).get('resource_overlap_care',False),(await receive())['body']))
        async def empty():return {'type':'http.request','body':b''}
        async def send(msg):pass
        def req(raw):
            s=scope('/api/schedule/tasks/x/report','POST',token='staff')
            s['headers'] += [(b'content-type',b'application/json'),(b'content-length',str(len(raw)).encode())]
            async def receive():return {'type':'http.request','body':raw,'more_body':False}
            return s,receive
        gate=rt.BudgetMiddleware(app,lambda t:{'manager':1,'staff':2}.get(t))
        env={'SHELTER_SOLVER_WORKER_ENABLED':'1','SHELTER_FOREGROUND_OVERLAP_ENABLED':'1','SHELTER_FOREGROUND_CARE_OVERLAP_ENABLED':'1','SHELTER_CLIP_ENABLED':'0'}
        with patch.dict(os.environ,env),patch.object(rt,'foreground_headroom',return_value=True):
            p=asyncio.create_task(gate(scope('/api/schedule/preview','POST'),empty,send))
            await asyncio.wait_for(entered.wait(),1)
            raw=b'{"result":"healthy"}';s,recv=req(raw)
            await gate(s,recv,send)
            self.assertEqual(received,[(True,raw)])
            photo=b'{"result":"healthy","photos":["x"]}';s,recv=req(photo)
            q=asyncio.create_task(gate(s,recv,send))
            await asyncio.sleep(.01)
            self.assertEqual(len(received),1)
            release.set();await asyncio.gather(p,q)
            self.assertEqual(received,[(True,raw),(False,photo)])
            self.assertFalse(gate.lock.locked())
if __name__=='__main__':unittest.main()
