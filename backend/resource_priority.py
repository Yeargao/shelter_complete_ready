"""Bounded, cancellation-safe priority admission for the existing serial HTTP gate.

All work remains single-flight at the middleware level. Aging affects only the
order of waiting requests; it never bypasses native worker memory admission.
"""
import asyncio
from dataclasses import dataclass
import logging
import time

LOG = logging.getLogger('uvicorn.error')


class QueueFull(RuntimeError):
    pass


def request_priority(path, method, headers):
    """The client hint can only lower the priority of a schedule preview.

    This does not confer authorization. Existing auth and business transactions
    remain authoritative. Unknown routes retain normal foreground priority.
    """
    if method == 'POST' and path == '/api/schedule/initial-preview':
        return 2
    if method == 'POST' and path in ('/api/schedule/preview', '/api/schedule/optimize'):
        return 2 if headers.get(b'x-shelter-background') == b'login-schedule' else 1
    if method == 'POST' and path in ('/api/adoption/browse', '/api/adoption/recommendations',
                                     '/api/animals/clip/check-preview', '/api/animals/bifor/check-preview'):
        return 1
    return 0


def effective_priority(priority, queued_at, now, aging_seconds=10.0):
    return max(0, priority - int(max(0, now - queued_at) / aging_seconds))


@dataclass(eq=False)
class _Waiter:
    priority: int
    queued_at: float
    future: asyncio.Future


class PriorityGate:
    """Single event-loop admission gate; no unbounded tasks or queue workers."""
    def __init__(self, *, aging_seconds=10.0, foreground_slots=2, clock=time.monotonic):
        if aging_seconds <= 0 or foreground_slots < 0:
            raise ValueError('Invalid admission policy')
        self._aging = aging_seconds
        self._reserve = foreground_slots
        self._clock = clock
        self._queue = []
        self._locked = False

    @property
    def waiters(self):
        return len(self._queue)

    def locked(self):
        return self._locked

    async def acquire(self, priority, *, max_waiters, timeout):
        if priority not in (0, 1, 2, 3) or max_waiters < 1 or timeout <= 0:
            raise ValueError('Invalid admission request')
        if not self._locked and not self._queue:
            self._locked = True
            return
        # Keep at least one slot available for non-foreground work in tiny test
        # configurations; reserve the other slots for basic API / care writes.
        reserve = min(self._reserve, max_waiters - 1)
        capacity = max_waiters if priority == 0 else max_waiters - reserve
        if len(self._queue) >= capacity:
            LOG.info('resource_queue_full priority=%d waiters=%d', priority, len(self._queue))
            raise QueueFull('Resource queue full')
        waiter = _Waiter(priority, self._clock(), asyncio.get_running_loop().create_future())
        self._queue.append(waiter)
        try:
            async with asyncio.timeout(timeout):
                await waiter.future
        except BaseException:
            if waiter in self._queue:
                self._queue.remove(waiter)
            elif waiter.future.done() and not waiter.future.cancelled():
                # A grant raced cancellation; return the token to the next waiter.
                self.release()
            raise
        LOG.info('resource_admitted priority=%d wait_ms=%d waiters=%d', priority,
                 int((self._clock() - waiter.queued_at) * 1000), len(self._queue))

    def release(self):
        if not self._locked:
            raise RuntimeError('Resource gate is not acquired')
        # A cancelled waiter may still be waiting to resume its cleanup.
        self._queue[:] = [w for w in self._queue if not w.future.done()]
        if not self._queue:
            self._locked = False
            return
        now = self._clock()
        # min is stable: FIFO within equal effective priority, including aged jobs.
        waiter = min(self._queue, key=lambda w: effective_priority(w.priority, w.queued_at, now, self._aging))
        self._queue.remove(waiter)
        waiter.future.set_result(None)
