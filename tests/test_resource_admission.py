"""ASGI admission regressions; use patched real low_memory_runtime module."""
import asyncio
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from low_memory_runtime import BudgetMiddleware, Memory, MIB, MemoryUnavailable, admit


def scope(path, method='POST', uid='manager', headers=()):
    return {'type':'http','path':path,'method':method,'headers':[(b'authorization',f'Bearer {uid}'.encode()),*headers]}


class ResourceAdmission(unittest.IsolatedAsyncioTestCase):
    def make_gate(self, app):
        return BudgetMiddleware(app,lambda token: {'manager':1,'staff':2}.get(token))

    async def test_cached_browse_needs_no_native_model_reserve(self):
        calls=[]; messages=[]
        async def app(scope,receive,send):
            calls.append(await receive())
            await send({'type':'http.response.start','status':200,'headers':[]})
        async def receive(): return {'type':'http.request','body':b'{}','more_body':False}
        async def send(msg): messages.append(msg)
        with patch('low_memory_runtime.memory_sample',return_value=Memory(400*MIB,512*MIB)):
            await self.make_gate(app)(scope('/api/adoption/browse'),receive,send)
            # Native cache-miss admission remains closed at the same memory.
            with self.assertRaises(MemoryUnavailable): admit('adoption')
            with self.assertRaises(MemoryUnavailable): admit('clip_text')
        self.assertEqual(messages[0]['status'],200)
        self.assertEqual(calls[0]['body'],b'{}')

    async def test_browse_waits_before_reading_body_when_base_reserve_exhausted(self):
        await self._assert_wait_for_base_reserve('/api/adoption/browse')

    async def _assert_wait_for_base_reserve(self, path):
        messages=[]
        async def app(scope,receive,send):
            self.assertEqual((await receive())['body'],b'{}')
            await send({'type':'http.response.start','status':200,'headers':[]})
        async def receive():
            self.assertGreaterEqual(probe.call_count,2)
            return {'type':'http.request','body':b'{}','more_body':False}
        async def send(msg): messages.append(msg)
        with patch('low_memory_runtime.memory_sample',side_effect=[Memory(480*MIB,512*MIB),
                                                                    Memory(400*MIB,512*MIB)]) as probe:
            await self.make_gate(app)(scope(path),receive,send)
        self.assertEqual(messages[0]['status'],200)

    async def test_browse_still_bounds_body(self):
        messages=[]
        async def app(*args): self.fail('Must not reach app')
        async def receive(): return {'type':'http.request','body':b'x'*4097,'more_body':False}
        async def send(msg): messages.append(msg)
        with patch('low_memory_runtime.memory_sample',return_value=Memory(400*MIB,512*MIB)):
            await self.make_gate(app)(scope('/api/adoption/browse'),receive,send)
        self.assertEqual(messages[0]['status'],413)

    async def test_snapshot_page_needs_only_base_reserve_and_bounds_body(self):
        messages=[];calls=[]
        async def app(s,receive,send):
            calls.append(await receive());await send({'type':'http.response.start','status':200,'headers':[]})
        async def receive():return {'type':'http.request','body':b'{}','more_body':False}
        async def send(msg):messages.append(msg)
        with patch('low_memory_runtime.memory_sample',return_value=Memory(400*MIB,512*MIB)):
            await self.make_gate(app)(scope('/api/adoption/browse-page'),receive,send)
            self.assertEqual(messages[0]['status'],200);self.assertEqual(calls[0]['body'],b'{}')
            messages.clear()
            async def oversize():return {'type':'http.request','body':b'x'*4097,'more_body':False}
            await self.make_gate(app)(scope('/api/adoption/browse-page'),oversize,send)
            self.assertEqual(messages[0]['status'],413);self.assertEqual(len(calls),1)
    async def test_snapshot_page_waits_for_base_reserve(self):
        await self._assert_wait_for_base_reserve('/api/adoption/browse-page')

    async def test_foreground_precedes_login_preview(self):
        order=[]; entered=asyncio.Event(); release=asyncio.Event()
        async def app(s,receive,send):
            order.append(s['path'])
            if s['path']=='/api/tasks': entered.set(); await release.wait()
        async def receive(): return {'type':'http.request','body':b''}
        async def send(msg): pass
        gate=self.make_gate(app)
        active=asyncio.create_task(gate(scope('/api/tasks','GET'),receive,send))
        await entered.wait()
        auto=asyncio.create_task(gate(scope('/api/schedule/preview',headers=[(b'x-shelter-background',b'login-schedule')]),receive,send))
        await asyncio.sleep(0)
        care=asyncio.create_task(gate(scope('/api/schedule/tasks/task1/report',uid='staff'),receive,send))
        await asyncio.sleep(0); release.set()
        await asyncio.gather(active,auto,care)
        self.assertEqual(order,['/api/tasks','/api/schedule/tasks/task1/report','/api/schedule/preview'])
        self.assertFalse(gate.lock.locked()); self.assertEqual(gate.waiters,0)

    async def test_rbac_precedes_memory_probe(self):
        calls=[]
        async def app(s,receive,send): calls.append(s['path'])
        async def receive(): self.fail('Unauthorized browse body read')
        async def send(msg): pass
        with patch('low_memory_runtime.memory_sample',side_effect=AssertionError('Unexpected memory probe')):
            await self.make_gate(app)(scope('/api/adoption/browse',uid='staff'),receive,send)
        self.assertEqual(calls,['/api/adoption/browse'])  # existing auth guard remains responsible for 403

if __name__=='__main__': unittest.main()
