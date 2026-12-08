import asyncio
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from resource_priority import PriorityGate, QueueFull, request_priority


class PriorityTests(unittest.IsolatedAsyncioTestCase):
    async def setup_gate(self, **kwargs):
        gate = PriorityGate(**kwargs)
        await gate.acquire(0, max_waiters=8, timeout=1)
        return gate

    async def queue(self, gate, priority, order, name, timeout=1):
        await gate.acquire(priority, max_waiters=8, timeout=timeout)
        try:
            order.append(name)
        finally:
            gate.release()

    async def test_foreground_overtakes_queued_heavy_work(self):
        gate = await self.setup_gate(); order = []
        tasks = [asyncio.create_task(self.queue(gate, p, order, n)) for p,n in [(2,'auto'),(1,'model'),(0,'care'),(0,'list')]]
        await asyncio.sleep(0)
        gate.release()
        await asyncio.gather(*tasks)
        self.assertEqual(order, ['care','list','model','auto'])
        self.assertFalse(gate.locked())

    async def test_aging_preserves_fifo_at_equal_priority(self):
        now = [0.0]
        gate = await self.setup_gate(clock=lambda: now[0]); order = []
        old = asyncio.create_task(self.queue(gate, 3, order, 'old'))
        await asyncio.sleep(0); now[0] = 31.0
        new = asyncio.create_task(self.queue(gate, 0, order, 'new'))
        await asyncio.sleep(0); gate.release()
        await asyncio.gather(old,new)
        self.assertEqual(order, ['old','new'])

    async def test_reserved_slots(self):
        gate = await self.setup_gate(); order = []
        tasks = [asyncio.create_task(self.queue(gate, 1, order, str(i))) for i in range(6)]
        await asyncio.sleep(0)
        with self.assertRaises(QueueFull):
            await gate.acquire(1,max_waiters=8,timeout=1)
        front = asyncio.create_task(self.queue(gate,0,order,'care'))
        await asyncio.sleep(0)
        self.assertEqual(gate.waiters,7)
        gate.release(); await asyncio.gather(*tasks,front)
        self.assertEqual(order[0],'care')

    async def test_cancel_before_grant(self):
        gate = await self.setup_gate(); order=[]
        task=asyncio.create_task(self.queue(gate,1,order,'cancel'))
        await asyncio.sleep(0); task.cancel()
        with self.assertRaises(asyncio.CancelledError): await task
        self.assertEqual(gate.waiters,0)
        gate.release(); self.assertFalse(gate.locked())

    async def test_cancel_after_grant_handoff(self):
        gate=await self.setup_gate(); order=[]
        first=asyncio.create_task(self.queue(gate,0,order,'cancel'))
        second=asyncio.create_task(self.queue(gate,1,order,'next'))
        await asyncio.sleep(0); gate.release(); first.cancel()
        with self.assertRaises(asyncio.CancelledError): await first
        await second
        self.assertEqual(order,['next']);self.assertFalse(gate.locked())

    async def test_timeout_does_not_leak(self):
        gate=await self.setup_gate()
        with self.assertRaises(TimeoutError):
            await gate.acquire(2,max_waiters=8,timeout=.001)
        self.assertEqual(gate.waiters,0);gate.release();self.assertFalse(gate.locked())

    async def test_serialization(self):
        gate=PriorityGate(); active=0; peak=0
        async def work(p):
            nonlocal active,peak
            await gate.acquire(p,max_waiters=32,timeout=1)
            try:
                active+=1;peak=max(peak,active);await asyncio.sleep(0);active-=1
            finally:gate.release()
        await asyncio.gather(*(work(i%4) for i in range(20)))
        self.assertEqual(peak,1);self.assertFalse(gate.locked())

    def test_route_priorities(self):
        hint={b'x-shelter-background':b'login-schedule'}
        self.assertEqual(request_priority('/api/schedule/preview','POST',hint),2)
        self.assertEqual(request_priority('/api/schedule/preview','POST',{}),1)
        self.assertEqual(request_priority('/api/adoption/browse','POST',hint),1)
        self.assertEqual(request_priority('/api/auth/login','POST',hint),0)
        self.assertEqual(request_priority('/api/schedule/tasks/x/report','POST',hint),0)
        self.assertEqual(request_priority('/api/animals','GET',hint),0)
        self.assertEqual(request_priority('/api/schedule/apply/x','POST',hint),0)

if __name__=='__main__':unittest.main()
