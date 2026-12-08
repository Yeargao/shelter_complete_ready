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
if __name__=='__main__':unittest.main()
