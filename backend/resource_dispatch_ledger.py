"""Optional crash-conservative single-host dispatch ledger in a derived sidecar.

Only hashed session identifiers, bounded plan IDs/counts and revisions are kept.
No business data, schema migration, native model, credential or background task.
The existing business CAS is still authoritative; no exactly-once claim across
an ambiguous crash between sidecar and business commits.
"""
from contextlib import closing, contextmanager
import json
import math
import stat
import os
from pathlib import Path
import sqlite3
import time

from resource_initial_dispatch import InitialDispatch, Attempt, DispatchCapacity, DispatchConflict

MAX_BYTES=128*1024
STATES={'pending','ready','applying','completed','failed','uncertain'}

def _unsafe_path(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return (not stat.S_ISREG(info.st_mode)
            or bool(getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


class DurableDispatch(InitialDispatch):
    def __init__(self, path, *, clock=time.time, business_identity=None, **kwargs):
        super().__init__(clock=clock, **kwargs)
        self.path=Path(path)
        self.business_identity=business_identity
        self.lock_path=Path(str(self.path)+'.lock')
        self._db=None

    @contextmanager
    def _guard(self):
        # Same process + filesystem lock; nonblocking on a competing process.
        # Crash releases flock. The committed pending/applying record remains.
        with self.lock:
            if any(_unsafe_path(p) for p in (self.path,self.lock_path)):
                raise DispatchCapacity('Unsafe dispatch sidecar')
            try:
                fd=os.open(self.lock_path,os.O_CREAT|os.O_RDWR|getattr(os,"O_NOFOLLOW",0),0o600)
            except OSError as exc:raise DispatchCapacity('Dispatch lock unavailable') from exc
            with os.fdopen(fd,'r+b') as lock:
                try:
                    if os.name=='nt':
                        import msvcrt
                        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
                    else:
                        import fcntl
                        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except OSError as exc:raise DispatchCapacity('Dispatch busy') from exc
                try:
                    # Create only this derived file with restricted permissions.
                    fd=os.open(self.path,os.O_CREAT|os.O_RDWR|getattr(os,"O_NOFOLLOW",0),0o600)
                    try:
                        if not stat.S_ISREG(os.fstat(fd).st_mode):raise OSError('Invalid sidecar')
                    finally:os.close(fd)
                    db=sqlite3.connect(self.path,timeout=2)
                except (OSError,sqlite3.Error) as exc:raise DispatchCapacity('Dispatch ledger unavailable') from exc
                with closing(db):
                    self._db=db
                    try:
                        try:
                            with db:db.execute('CREATE TABLE IF NOT EXISTS dispatch_state (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)')
                            self._load()
                        except (sqlite3.Error,ValueError,TypeError,KeyError,IndexError) as exc:
                            raise DispatchCapacity('Dispatch ledger invalid') from exc
                        yield
                    finally:
                        self._db=None

    def _load(self):
        row=self._db.execute('SELECT payload FROM dispatch_state WHERE id=1').fetchone()
        self.sessions={}
        if row is None:return
        if len(row[0].encode())>MAX_BYTES:raise ValueError('Ledger too large')
        payload=json.loads(row[0]);attempts=[]
        if (payload['schema']!=1 or payload.get('business_identity')!=self.business_identity
                or len(payload['attempts'])>self.max_sessions or len(payload['sessions'])>self.max_sessions):
            raise ValueError('Invalid ledger bounds')
        for a in payload['attempts']:
            if (a['state'] not in STATES or not isinstance(a['scope'],list) or len(a['scope'])!=4
                    or any(not isinstance(v,str) or not v or len(v)>128 for v in a['scope'])):
                raise ValueError('Invalid attempt')
            if a['applied_revision'] is not None and (not isinstance(a['applied_revision'],str) or not a['applied_revision'] or len(a['applied_revision'])>128):
                raise ValueError('Invalid applied revision')
            plan=a['plan']
            if plan is not None and (not isinstance(plan,dict) or set(plan)!={'plan_id','solver_status','change_count'}
                    or not isinstance(plan['plan_id'],str) or not 1<=len(plan['plan_id'])<=128
                    or plan['solver_status'] not in ('OPTIMAL','FEASIBLE')
                    or type(plan['change_count']) is not int or plan['change_count']<1):raise ValueError('Invalid plan')
            if a['state'] in ('ready','applying','uncertain') and plan is None:raise ValueError('Missing plan')
            if a['state']=='completed' and not a['applied_revision']:raise ValueError('Missing applied revision')
            attempts.append(Attempt(tuple(a['scope']),a['state'],plan,a['applied_revision']))
        for owner,ref in payload['sessions'].items():
            i,expiry=ref
            if (type(i) is not int or not 0<=i<len(attempts) or type(expiry) not in (int,float)
                    or not math.isfinite(expiry) or not isinstance(owner,str) or not 1<=len(owner)<=128):
                raise ValueError('Invalid attempt reference')
            self.sessions[owner]=(attempts[i],expiry)

    def _persist(self):
        ids={};attempts=[];sessions={}
        for owner,(attempt,expiry) in self.sessions.items():
            if id(attempt) not in ids:
                ids[id(attempt)]=len(attempts)
                attempts.append(dict(scope=attempt.scope,state=attempt.state,plan=attempt.plan,
                                     applied_revision=attempt.applied_revision))
            sessions[owner]=[ids[id(attempt)],expiry]
        data=json.dumps(dict(schema=1,business_identity=self.business_identity,attempts=attempts,sessions=sessions),allow_nan=False,separators=(',',':'))
        if len(data.encode())>MAX_BYTES:raise DispatchCapacity('Dispatch ledger exceeds bound')
        try:
            with self._db:self._db.execute('INSERT OR REPLACE INTO dispatch_state VALUES (1,?)',(data,))
        except sqlite3.Error as exc:raise DispatchCapacity('Dispatch ledger write failed') from exc
