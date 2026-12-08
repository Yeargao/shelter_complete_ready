"""Bounded per-process dedup for the already authorized manager login dispatch.
The caller owns authentication, revision reading, actual preview and CAS apply.
No background thread, no new database mutation or automatic retry.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import threading
import time
import logging

LOG=logging.getLogger(__name__)

class DispatchConflict(RuntimeError):pass
class DispatchCapacity(RuntimeError):pass

@dataclass
class Attempt:
    scope:tuple
    state:str='pending'
    plan:dict|None=None
    applied_revision:str|None=None

class InitialDispatch:
    def __init__(self,*,max_sessions=64,ttl=86400,clock=time.monotonic):
        if max_sessions<1 or ttl<=0:raise ValueError('Invalid dispatch bounds')
        self.max_sessions=max_sessions;self.ttl=ttl;self.clock=clock
        self.sessions={};self.lock=threading.RLock()

    @contextmanager
    def _guard(self):
        with self.lock:yield

    def _persist(self):
        """Durable subclass records transitions before external work."""

    def _prune(self):
        for session,(_,expiry) in list(self.sessions.items()):
            if expiry<=self.clock():del self.sessions[session]

    def _remember(self,session,attempt):
        if len(self.sessions)>=self.max_sessions:raise DispatchCapacity('Too many active dispatch sessions')
        self.sessions[session]=(attempt,self.clock()+self.ttl)
        self._persist()

    def _require_unambiguous_day(self,day):
        if any(a.scope[0]==day and a.state in ('applying','uncertain') for a,_ in self.sessions.values()):
            raise DispatchConflict('Previous apply outcome uncertain; use manual replan')

    @staticmethod
    def _view(attempt):
        if attempt.state=='completed':return {'initial_status':'completed'}
        if attempt.state=='ready':return {'initial_status':'ready','plan':attempt.plan}
        raise DispatchConflict('Login dispatch already attempted; use manual replan')

    def preview(self,session,day,read_revision,build):
        # All auto preview/apply calls share this lock. Existing low-memory ASGI
        # queue bounds foreground contention; non-low-memory calls also coalesce.
        with self._guard():
            self._prune()
            self._require_unambiguous_day(day)
            revision=read_revision();scope=(day,'global','coverage_first',revision)
            if session in self.sessions:
                attempt,_=self.sessions[session]
                if attempt.scope[:3]!=scope[:3] or revision not in (attempt.scope[-1],attempt.applied_revision):
                    raise DispatchConflict('Dispatch data changed; use manual replan')
                LOG.info('initial_dispatch_session_hit state=%s',attempt.state)
                return self._view(attempt)
            # Existing attempts can share a successful result only at the exact
            # source or post-apply revision; no reuse of failed/stale attempts.
            seen=set()
            for attempt,_ in self.sessions.values():
                if id(attempt) in seen:continue
                seen.add(id(attempt))
                if attempt.scope==scope and attempt.state in ('pending','failed'):
                    raise DispatchConflict('Previous dispatch interrupted; use manual replan')
                if attempt.scope[:3]==scope[:3] and ((attempt.state=='ready' and attempt.scope[-1]==revision) or (attempt.state=='completed' and attempt.applied_revision==revision)):
                    self._remember(session,attempt)
                    LOG.info('initial_dispatch_revision_hit state=%s',attempt.state)
                    return self._view(attempt)
            attempt=Attempt(scope)
            self._remember(session,attempt)
            try:
                plan=build()
                if read_revision()!=revision:raise DispatchConflict('Dispatch revision changed')
                if plan['solver_status'] not in ('OPTIMAL','FEASIBLE','NO_CHANGE'):
                    raise DispatchConflict('No feasible dispatch')
                if not plan['changes']:
                    attempt.state='completed';attempt.applied_revision=revision
                else:
                    if not plan.get('plan_id') or plan['solver_status'] not in ('OPTIMAL','FEASIBLE'):
                        raise DispatchConflict('No applicable dispatch plan')
                    attempt.plan={'plan_id':plan['plan_id'],'solver_status':plan['solver_status'],'change_count':len(plan['changes'])};attempt.state='ready'
                self._persist()
                return self._view(attempt)
            except BaseException:
                attempt.state='failed';self._persist();raise

    def apply(self,session,plan_id,read_revision,apply_plan):
        with self._guard():
            self._prune()
            if session not in self.sessions:raise DispatchConflict('No authorized dispatch preview')
            attempt,_=self.sessions[session]
            self._require_unambiguous_day(attempt.scope[0])
            if not attempt.plan or attempt.plan.get('plan_id')!=plan_id:
                raise DispatchConflict('No authorized dispatch plan')
            if attempt.state=='completed':
                # A second client need not send another real business write.
                if read_revision()!=attempt.applied_revision:raise DispatchConflict('Dispatch data changed')
                return {'ok':True,'changed':False}
            if attempt.state!='ready' or read_revision()!=attempt.scope[-1]:
                raise DispatchConflict('Dispatch revision changed')
            attempt.state='applying';self._persist()
            try:
                post_revision=apply_plan(plan_id)
                if not isinstance(post_revision,str) or not post_revision:raise DispatchConflict('Missing applied revision')
                attempt.applied_revision=post_revision;attempt.state='completed'
                self._persist()
                return {'ok':True,'changed':True}
            except BaseException:
                attempt.state='uncertain';self._persist();raise


class DispatchRegistry:
    """One active database context; never share plans across database copies."""
    def __init__(self):
        self.lock=threading.Lock();self.key=None;self.registry=None

    def for_database(self,path,*,durable=False):
        from pathlib import Path
        path=Path(path).resolve()
        try:
            info=path.stat()
            key=(str(path),info.st_dev,info.st_ino,durable)
        except OSError as exc:raise DispatchCapacity('Dispatch database unavailable') from exc
        with self.lock:
            if key!=self.key:
                if durable:
                    from resource_dispatch_ledger import DurableDispatch
                    registry=DurableDispatch(str(path)+'.initial-dispatch.sqlite3',business_identity=list(key[:3]))
                else:registry=InitialDispatch()
                self.key=key;self.registry=registry
            return self.registry
