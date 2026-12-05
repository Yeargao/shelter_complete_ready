"""Deterministic policy and admission tests; real native memory test is separate."""
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from low_memory_runtime import (MIB,Memory,MemoryUnavailable,choose_batch,admit,
                                BudgetMiddleware,MAX_BODY,manifest,WORKER_LOCK)

class Policy(unittest.TestCase):
    def test_dynamic_batch_shrinks_and_denies(self):
        self.assertEqual(choose_batch(3,3,Memory(100*MIB,512*MIB),96*MIB,24*MIB),3)
        self.assertEqual(choose_batch(3,3,Memory(320*MIB,512*MIB),96*MIB,24*MIB),2)
        with self.assertRaises(MemoryUnavailable):choose_batch(3,3,Memory(350*MIB,512*MIB),96*MIB,24*MIB)
        self.assertEqual(choose_batch(80,32,Memory(100*MIB,512*MIB),12*MIB,64*1024),32)
        admit('bifor',Memory(100*MIB,512*MIB))
        with self.assertRaises(MemoryUnavailable):admit('adoption',Memory(300*MIB,512*MIB))

    def test_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'manifest.json';p.write_text('{}')
            with self.assertRaises(ValueError):manifest(td,'0'*64,'f'*64)

    def test_worker_busy_no_spawn(self):
        from low_memory_runtime import run_worker
        with WORKER_LOCK:
            with patch('low_memory_runtime.subprocess.Popen') as spawn:
                with self.assertRaises(MemoryUnavailable):run_worker('bifor',{})
                spawn.assert_not_called()

class Admission(unittest.IsolatedAsyncioTestCase):
    def scope(self,path,headers=()):
        return {'type':'http','path':path,'method':'POST','headers':[(b'authorization',b'Bearer good'),*headers]}
    async def test_oversized_and_memory_reject_before_app(self):
        calls=[]
        async def app(scope,receive,send):calls.append(scope)
        async def receive():raise AssertionError('Must not read body')
        async def send(msg):messages.append(msg)
        gate=BudgetMiddleware(app,lambda t:t=='good')
        messages=[]
        await gate(self.scope('/api/animals/bifor/check-preview',[(b'content-length',str(MAX_BODY+1).encode())]),receive,send)
        self.assertEqual(messages[0]['status'],413)
        messages=[]
        with patch('low_memory_runtime.memory_sample',return_value=Memory(400*MIB,512*MIB)):
            await gate(self.scope('/api/adoption/recommendations'),receive,send)
        self.assertEqual(messages[0]['status'],503)
        self.assertEqual(calls,[])
    async def test_chunked_limit_and_rbac(self):
        called=[];messages=[]
        async def app(scope,receive,send):called.append(scope)
        async def receive():return {'type':'http.request','body':b'x'*(MAX_BODY+1),'more_body':False}
        async def send(msg):messages.append(msg)
        gate=BudgetMiddleware(app,lambda t:1 if t=='good' else 2)
        with patch('low_memory_runtime.memory_sample',return_value=Memory(100*MIB,512*MIB)):
            await gate(self.scope('/api/animals/bifor/check-preview'),receive,send)
        self.assertEqual(messages[0]['status'],413);self.assertEqual(called,[])
        scope=self.scope('/api/animals/bifor/check-preview');scope['headers']=[(b'authorization',b'Bearer staff')]
        with patch('low_memory_runtime.memory_sample',side_effect=AssertionError('RBAC must precede admission')):
            await gate(scope,receive,send)
        self.assertEqual(called,[scope])
    async def test_serialization_and_bounded_queue(self):
        active=0;peak=0;entered=asyncio.Event();release=asyncio.Event();messages=[]
        async def app(scope,receive,send):
            nonlocal active,peak
            active+=1;peak=max(peak,active);entered.set()
            await release.wait();active-=1
        async def receive():return {'type':'http.request','body':b''}
        async def send(msg):messages.append(msg)
        gate=BudgetMiddleware(app,lambda t:t=='good')
        a=asyncio.create_task(gate(self.scope('/api/tasks'),receive,send))
        await entered.wait()
        with patch('low_memory_runtime.MAX_QUEUE',1):
            b=asyncio.create_task(gate(self.scope('/api/tasks'),receive,send))
            await asyncio.sleep(.01)
            await gate(self.scope('/api/tasks'),receive,send)
            self.assertEqual(messages[0]['status'],503)
            release.set();await asyncio.gather(a,b)
        self.assertEqual(peak,1)
        self.assertFalse(gate.lock.locked());self.assertEqual(gate.waiters,0)

if __name__=='__main__':unittest.main()
