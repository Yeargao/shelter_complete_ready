"""Coalesce identical automatic/manual *solver results*, never plan IDs.

Opt-in integration: operational rolling/global/default-budget previews only.
The caller still constructs its own proposal and performs independent validation
and CAS. No DB mutation, no solver retries, no cross-host guarantee.
"""
from collections import OrderedDict
from concurrent.futures import Future, TimeoutError
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import logging
import os
from pathlib import Path
import threading
import time

from resource_solver_transport import encode_inputs

LOG = logging.getLogger(__name__)

class SolveBusy(RuntimeError):
    pass

@dataclass
class Entry:
    future: Future
    intent: str
    expires: float = 0


def scope_key(path, revision, tasks, workers, shifts, days, *, today, windows, daily_limit,
              policy, time_limit, diagnostics):
    """Bind all pure solver inputs and execution configuration; hash only."""
    path = Path(path).resolve()
    info = path.stat()
    payload = encode_inputs(tasks, workers, shifts, days, policy, time_limit, diagnostics,
                            today=today, windows=windows, daily_limit=daily_limit)
    config = [os.getenv(k) for k in ('SHELTER_SOLVER_PHASE_SECONDS','SHELTER_SOLVER_TOTAL_SECONDS',
                                      'SHELTER_LOW_MEMORY_MODE','SHELTER_SOLVER_WORKER_ENABLED',
                                      'SHELTER_SOLVER_RESERVE_MIB')]
    return hashlib.sha256(json.dumps([str(path),info.st_dev,info.st_ino,revision,config,payload],
                                     sort_keys=True,allow_nan=False,separators=(',', ':')).encode()).hexdigest()


class SolveCoalescer:
    def __init__(self, *, capacity=2, ttl=30, max_bytes=128*1024, wait_seconds=180,
                 max_waiters=8, clock=time.monotonic):
        if min(capacity,ttl,max_bytes,wait_seconds,max_waiters)<=0:raise ValueError('Invalid solve bounds')
        self.capacity=capacity;self.ttl=ttl;self.max_bytes=max_bytes
        self.wait_seconds=wait_seconds;self.max_waiters=max_waiters;self.clock=clock
        self.entries=OrderedDict();self.lock=threading.Lock();self.waiters=0

    def _fits(self,result):
        # Count incrementally rather than materializing an unbounded JSON body.
        size=0
        try:
            for chunk in json.JSONEncoder(allow_nan=False).iterencode(result):
                size+=len(chunk.encode())
                if size>self.max_bytes:return False
        except (TypeError,ValueError,OverflowError):return False
        return True

    def get(self,key,intent,compute):
        if intent not in ('manual','automatic'):raise ValueError('Invalid solve intent')
        with self.lock:
            now=self.clock()
            for k,e in list(self.entries.items()):
                if e.future.done() and e.expires<=now:del self.entries[k]
            entry=self.entries.get(key)
            # Concurrent exact work can share either intent. A finished result
            # is shared only across intents, once; explicit repeated manual
            # previews remain explicit recomputations.
            hit=entry is not None and (not entry.future.done() or entry.intent!=intent)
            if hit:
                if self.waiters>=self.max_waiters:raise SolveBusy('Solve waiters full')
                self.waiters+=1
                if entry.future.done():self.entries.pop(key)
            else:
                if entry is not None:del self.entries[key]
                while len(self.entries)>=self.capacity:
                    victim=next((k for k,e in self.entries.items() if e.future.done()),None)
                    if victim is None:raise SolveBusy('Solve cache busy')
                    del self.entries[victim]
                entry=Entry(Future(),intent);self.entries[key]=entry
        if hit:
            try:
                try:result=entry.future.result(timeout=self.wait_seconds)
                except TimeoutError as exc:raise SolveBusy('Solve wait timeout') from exc
                LOG.info('schedule_solve_coalesced intent=%s',intent)
                return deepcopy(result)
            finally:
                with self.lock:self.waiters-=1
        try:
            result=compute()
            # Always deliver the original result to its caller. Only a bounded
            # feasible result may be kept for a subsequent cross-intent request.
            cacheable=result[1] in ('FEASIBLE','OPTIMAL') and self._fits(result)
            shared=deepcopy(result)
        except BaseException as exc:
            with self.lock:
                if self.entries.get(key) is entry:del self.entries[key]
                entry.future.set_exception(exc)
            raise
        with self.lock:
            entry.expires=self.clock()+self.ttl if cacheable else 0
            entry.future.set_result(shared)
            if not cacheable and self.entries.get(key) is entry:del self.entries[key]
        return result

COALESCER=SolveCoalescer()
