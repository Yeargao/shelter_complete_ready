"""Opt-in, Linux cgroup-aware execution of the two showcase models.
The web process holds no native model. One bounded request at a time; workers
are reaped on success, failure, pressure or timeout. No fallback predictions.
"""
import asyncio
from dataclasses import dataclass
from contextvars import ContextVar
import hashlib
import json
import logging
import os
from pathlib import Path
from uuid import uuid4
import subprocess
import sqlite3
import sys
import tempfile
import threading
import time
from functools import lru_cache
from resource_worker_queue import DurableWorkerQueue, QueueUnavailable
from resource_priority import PriorityGate, QueueFull, request_priority

MIB=1024*1024
LOG=logging.getLogger('uvicorn.error')
ROOT=Path(__file__).resolve().parent
MAX_BODY=5*MIB
MAX_CROP_PIXELS=4_000_000
MAX_QUEUE=8
QUEUE_SECONDS=90
WORKER_SECONDS=180
RESERVE=48*MIB
STOP_MARGIN=16*MIB
WORKER_RESERVE={'bifor':160*MIB,'clip':210*MIB,'clip_text':210*MIB,'translate':240*MIB}
MAX_SEGMENT=32*MIB
MANIFEST_SCHEMA='bifor-onnx-fp32-segments-v1'
WORKER_LOCK=threading.Lock()
SCHEDULE_RUNNING=threading.Event()
QUEUE_INIT=threading.Lock()
JOB_PRIORITY=ContextVar("native_job_priority",default=1)

class MemoryUnavailable(RuntimeError):
    pass

class TemporaryPressure(MemoryUnavailable):
    pass


def enabled():
    return os.getenv('SHELTER_LOW_MEMORY_MODE')=='1'

def file_hash(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        while chunk:=f.read(MIB):h.update(chunk)
    return h.hexdigest()

@dataclass(frozen=True)
class Memory:
    used:int
    limit:int

def memory_sample():
    """Container working set, including the HTTP process and all child workers.
    Inactive file pages are reclaimable; do not subtract active anonymous memory.
    Fail closed if cgroup accounting is unavailable.
    """
    try:
        cap=int(os.getenv('SHELTER_MEMORY_LIMIT_MIB','512'))*MIB
        if not 128*MIB<=cap<=16*1024*MIB:raise ValueError('memory cap')
        entries=Path('/proc/self/cgroup').read_text().splitlines()
        root=Path('/sys/fs/cgroup')
        v2=[r.split(':',2)[2] for r in entries if r.startswith('0::')]
        if v2:
            dirs=[root/v2[0].lstrip('/'),root]
            for d in dirs:
                if not (d/'memory.current').is_file():continue
                raw=(d/'memory.max').read_text().strip()
                limit=min(cap,int(raw)) if raw!='max' else cap
                stat=dict(line.split() for line in (d/'memory.stat').read_text().splitlines())
                used=max(0,int((d/'memory.current').read_text())-int(stat.get('inactive_file','0')))
                return Memory(used,limit)
        for row in entries:
            _,controllers,relative=row.split(':',2)
            if 'memory' not in controllers.split(','):continue
            for d in (root/'memory'/relative.lstrip('/'),root/'memory'):
                if not (d/'memory.usage_in_bytes').is_file():continue
                stat=dict(line.split() for line in (d/'memory.stat').read_text().splitlines())
                limit=min(cap,int((d/'memory.limit_in_bytes').read_text()))
                used=max(0,int((d/'memory.usage_in_bytes').read_text())-int(stat.get('total_inactive_file','0')))
                return Memory(used,limit)
    except (OSError,ValueError,IndexError) as exc:
        raise MemoryUnavailable('Memory accounting unavailable') from exc
    raise MemoryUnavailable('Linux memory cgroup required')

def choose_batch(remaining,maximum,memory,fixed,per_item,reserve=RESERVE):
    if remaining<1 or maximum<1 or per_item<1 or fixed<0:raise ValueError('Invalid batch constraints')
    n=min(remaining,maximum,(memory.limit-memory.used-reserve-fixed)//per_item)
    if memory.limit<reserve+fixed+per_item:
        raise MemoryUnavailable('Batch reserve exceeds container limit')
    if n<1:raise TemporaryPressure('Insufficient memory for one item')
    return n

def admit(kind, sample=None):
    m=memory_sample() if sample is None else sample
    if kind=='schedule':
        from resource_solver_bridge import reserve_bytes
        try:required=reserve_bytes(os.getenv('SHELTER_SOLVER_RESERVE_MIB'),MIB)
        except ValueError as exc:raise MemoryUnavailable('Measured solver reserve required') from exc
    else:
        if kind not in WORKER_RESERVE:
            raise MemoryUnavailable('Unsupported production worker')
        required=WORKER_RESERVE[kind]
    if m.limit < RESERVE+required:
        raise MemoryUnavailable('Worker reserve exceeds container limit')
    if m.limit-m.used < RESERVE+required:
        raise TemporaryPressure('Insufficient container memory to start model')

def manifest(directory,expected_sha,checkpoint_sha):
    from bifor_inference import DIMENSION, PREPROCESS
    directory=Path(directory).resolve()
    p=directory/'manifest.json'
    if not expected_sha or p.stat().st_size>64*1024 or file_hash(p)!=expected_sha:
        raise ValueError('Untrusted segmented model manifest')
    doc=json.loads(p.read_text())
    if (doc.get('schema')!=MANIFEST_SCHEMA or doc.get('checkpoint_sha256')!=checkpoint_sha
            or doc.get('preprocess')!=PREPROCESS or doc.get('dimension')!=DIMENSION
            or not 1<=len(doc.get('segments',[]))<=64):
        raise ValueError('Incompatible segmented model manifest')
    for i,s in enumerate(doc['segments']):
        if s.get('name')!=f'part-{i:03d}.onnx' or type(s.get('bytes')) is not int or not 0<s['bytes']<=MAX_SEGMENT:
            raise ValueError('Invalid segment metadata')
        if len(s.get('sha256',''))!=64:raise ValueError('Invalid segment hash')
    return doc

def validate_crop_budget(raw):
    from PIL import Image
    from io import BytesIO
    with Image.open(BytesIO(raw)) as im:
        if im.width*im.height>MAX_CROP_PIXELS:
            raise ValueError('Low-memory mode: crop exceeds 4 megapixels')
    m=memory_sample()
    if m.limit<RESERVE+32*MIB:
        raise MemoryUnavailable('Image reserve exceeds container limit')
    while m.limit-m.used<RESERVE+32*MIB:
        time.sleep(.25)
        m=memory_sample()

def _execute_worker(kind,request,crops=()):
    # Route-level ASGI admission owns the whole request; this lock also protects
    # non-HTTP callers in the same process. Never run two native runtimes together.
    if not WORKER_LOCK.acquire(blocking=False):raise TemporaryPressure('Model worker busy')
    # Flock the deployed module inode. All Linux workers see the same inode,
    # including workers whose private temporary directories differ.
    lock_file = None
    try:
        import fcntl
        lock_file = open(__file__, "rb")
        try:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise TemporaryPressure("Model worker busy") from exc
        admit(kind)
        with tempfile.TemporaryDirectory(prefix='shelter-model-') as td:
            work=Path(td)
            if crops:
                for i,crop in enumerate(crops):
                    (work/f'crop-{i}.img').write_bytes(crop.content)
                request={**request,'crop_count':len(crops)}
            request_path=work/'request.json'
            request_path.write_text(json.dumps(request,allow_nan=False))
            env={k:os.environ[k] for k in ('PATH','SYSTEMROOT','LANG','LC_ALL','TMPDIR','SHELTER_MEMORY_LIMIT_MIB') if k in os.environ}
            env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
                       NUMEXPR_NUM_THREADS='1',PYTHONUNBUFFERED='1')
            if kind=='schedule':
                # Preserve solver budgets, never forward credentials.
                env.update({k:os.environ[k] for k in ('SHELTER_SOLVER_PHASE_SECONDS','SHELTER_SOLVER_TOTAL_SECONDS','SHELTER_SOLVER_THREADS') if k in os.environ})
            started=time.monotonic()
            proc=subprocess.Popen([sys.executable,str(ROOT/'low_memory_worker.py'),kind,str(work)],
                                  stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL,env=env,cwd=ROOT,pass_fds=(lock_file.fileno(),))
            peak=0
            try:
                if kind=='schedule':SCHEDULE_RUNNING.set()
                while proc.poll() is None:
                    m=memory_sample();peak=max(peak,m.used)
                    if m.used>=m.limit-STOP_MARGIN:
                        raise TemporaryPressure('Worker stopped before memory ceiling')
                    if time.monotonic()-started>WORKER_SECONDS:
                        raise MemoryUnavailable('Model worker timeout')
                    time.sleep(.05)
                out=work/'result.json'
                if proc.returncode!=0:
                    category='ProcessExit'
                    if out.is_file() and out.stat().st_size<4096:
                        category=json.loads(out.read_text()).get('error','ProcessExit')
                    LOG.warning('model_worker_failed kind=%s category=%s exit=%d',kind,category,proc.returncode)
                    if category == 'TemporaryPressure':
                        raise TemporaryPressure('Native worker needs additional headroom')
                    raise MemoryUnavailable('Model worker failed')
                if not out.is_file() or out.stat().st_size>2*MIB:
                    raise MemoryUnavailable('Invalid worker response')
                result=json.loads(out.read_text())
                LOG.info('model_evicted kind=%s worker_pid=%d peak_working_mib=%.1f batches=%s elapsed_ms=%d',
                         kind,proc.pid,peak/MIB,result['batches'],int((time.monotonic()-started)*1000))
                return result['values']
            finally:
                if proc.poll() is None:proc.kill()
                try:proc.wait()
                finally:
                    if kind=='schedule':SCHEDULE_RUNNING.clear()
    finally:
        if lock_file is not None:
            lock_file.close()
        WORKER_LOCK.release()

@lru_cache(maxsize=4)
def _worker_queue(path):
    return DurableWorkerQueue(path)


def native_queue():
    database = os.getenv('SHELTER_DB_PATH')
    if database:
        path = Path(database).resolve().with_suffix('.resource-jobs.sqlite3')
    else:
        # Standalone benchmark calls have no application database.
        path = Path(tempfile.gettempdir()) / f'shelter-resource-jobs-{os.getpid()}.sqlite3'
    with QUEUE_INIT:
        return _worker_queue(path)


def run_worker(kind, request, crops=(), *, pause=time.sleep):
    if kind not in (*WORKER_RESERVE, 'schedule'):
        raise MemoryUnavailable('Unsupported production worker')
    try:
        revision = _queue_revision()
        if not os.getenv("SHELTER_DB_PATH"):
            revision += uuid4().hex  # Every standalone benchmark trial measures a real run.
        return native_queue().run(kind, request, tuple(crops), _execute_worker,
                                  TemporaryPressure, revision=revision, priority=JOB_PRIORITY.get(), pause=pause)
    except (QueueUnavailable, OSError, sqlite3.Error) as exc:
        raise MemoryUnavailable('Worker ledger unavailable') from exc


def _queue_revision():
    return _worker_source_revision() + repr(tuple(os.getenv(k) for k in (
        'SHELTER_SOLVER_PHASE_SECONDS','SHELTER_SOLVER_TOTAL_SECONDS','SHELTER_SOLVER_THREADS')))


@lru_cache(maxsize=1)
def _worker_source_revision():
    return ''.join(file_hash(ROOT / p) for p in (
        'low_memory_worker.py','resource_solver_core.py','resource_solver_transport.py'))


def recover_native_jobs(stop):
    # Resume only the solver's pure calculation. Its previous HTTP/apply
    # transaction is never reconstructed; the normal CAS remains required.
    def pause(seconds):
        if stop.wait(seconds):
            raise QueueUnavailable('Worker recovery stopped')

    while not stop.is_set():
        try:
            queue = native_queue()
            for identity, payload in queue.recoverable():
                if stop.is_set():
                    return
                request = json.loads(payload)
                if identity != DurableWorkerQueue.identity('schedule', payload, (), _queue_revision()):
                    queue.discard_obsolete_recovery(identity)
                    continue
                run_worker('schedule', request, pause=pause)
        except (MemoryUnavailable, QueueUnavailable, OSError, sqlite3.Error, ValueError):
            LOG.warning('resource_recovery_unavailable')
        stop.wait(2)


class SegmentedBifor:
    def __init__(self,checkpoint_sha):
        from bifor_inference import DIMENSION, PREPROCESS
        from bifor_retrieval import EmbeddingSpec
        self.directory=Path(os.environ['SHELTER_BIFOR_ONNX_DIR']).resolve()
        self.digest=os.environ['SHELTER_BIFOR_ONNX_MANIFEST_SHA256']
        manifest(self.directory,self.digest,checkpoint_sha)
        self.spec=EmbeddingSpec('bifor-f2:'+checkpoint_sha,PREPROCESS,DIMENSION)
        self.checkpoint_sha=checkpoint_sha

    def embed(self,crops):
        from bifor_retrieval import normalize
        if not 1<=len(crops)<=3:raise ValueError('Invalid online crop count')
        values=run_worker('bifor',{'directory':str(self.directory),'manifest_sha':self.digest,
                                  'checkpoint_sha':self.checkpoint_sha},crops)
        if len(values)!=len(crops):raise ValueError('Incomplete worker embeddings')
        return [normalize(v,self.spec) for v in values]

def foreground_read_eligible(scope, path, headers):
    """Narrow read-only overlap; no model, write, unbounded catalog or photo upload."""
    if scope.get('method')!='GET' or headers.get(b'content-length',b'0')!=b'0' or b'transfer-encoding' in headers:
        return False
    query=scope.get('query_string',b'')
    if path=='/api/stats/summary':
        return not query
    if path!='/api/animals/page' or len(query)>256:
        return False
    from urllib.parse import parse_qs
    try:
        args=parse_qs(query.decode('ascii'),keep_blank_values=True,max_num_fields=8)
        if set(args)-{'q','species','health','stay','sort','skip','page_size','task'} or any(len(v)!=1 for v in args.values()):
            return False
        return not args.get('task',[''])[0] and 1<=int(args.get('page_size',['12'])[0])<=12
    except (UnicodeError,ValueError):
        return False


def foreground_care_length(scope,path,headers):
    """Only small JSON requests to the existing staff report route."""
    parts=path.split('/')
    if (scope.get('method')!='POST' or len(parts)!=6 or parts[:4]!=['','api','schedule','tasks']
            or not 1<=len(parts[4])<=128 or parts[5]!='report' or scope.get('query_string',b'')
            or headers.get(b'content-type',b'').split(b';',1)[0].strip().lower()!=b'application/json'
            or b'transfer-encoding' in headers):
        return None
    raw=headers.get(b'content-length',b'')
    if not raw.isdigit() or len(raw)>4:return None
    length=int(raw)
    return length if 1<=length<=8192 else None


async def bounded_care_body(receive,length):
    body=bytearray()
    async with asyncio.timeout(15):
        while True:
            msg=await receive()
            if msg['type']=='http.disconnect':return None
            if msg['type']!='http.request':raise ValueError('Unexpected body event')
            chunk=msg.get('body',b'')
            if len(body)+len(chunk)>length:raise ValueError('Content length mismatch')
            body.extend(chunk)
            if not msg.get('more_body',False):break
    if len(body)!=length:raise ValueError('Content length mismatch')
    return bytes(body)


def photo_free_care_body(raw):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise ValueError('Duplicate key')
            result[k]=v
        return result
    try:
        value=json.loads(raw,object_pairs_hook=unique)
        return (type(value) is dict and not set(value)-{'result','note','administered_date','photos','expected_day','expected_preview'}
                and value.get('photos',[])==[])
    except (ValueError,UnicodeError,RecursionError):
        return False


def replay_body(raw,original):
    async def receive():
        nonlocal raw
        if raw is not None:
            data=raw;raw=None
            return {'type':'http.request','body':data,'more_body':False}
        return await original()
    return receive


def foreground_headroom():
    """Require explicit calibrated reserve; include full solver reserve conservatively."""
    from resource_solver_bridge import reserve_bytes
    try:
        foreground=reserve_bytes(os.getenv('SHELTER_FOREGROUND_RESERVE_MIB'),MIB)
        solver=reserve_bytes(os.getenv('SHELTER_SOLVER_RESERVE_MIB'),MIB)
        m=memory_sample()
        return m.limit-m.used>=RESERVE+STOP_MARGIN+solver+foreground
    except (ValueError,MemoryUnavailable):
        return False


class BudgetMiddleware:
    """Serial by default; optional single foreground lane during supervised
    preview. Photo-free staff reports require separate opt-in. Native calls
    remain serial. Keep primary token until both active operations finish.
    """
    def __init__(self,app,verify_token):
        self.app=app;self.verify_token=verify_token
        self.lock=PriorityGate()
        self._preview_active=False
        self._read_active=False
        self._release_pending=False
        self._read_lane=asyncio.Lock()
        self._read_waiters=0

    @property
    def waiters(self):
        return self.lock.waiters

    async def reject(self,scope,receive,send,status,detail):
        body=json.dumps({'detail':detail},ensure_ascii=False).encode('utf-8')
        headers=[(b'content-type',b'application/json'),(b'content-length',str(len(body)).encode())]
        if status==503:headers.append((b'retry-after',b'5'))
        await send({'type':'http.response.start','status':status,'headers':headers})
        await send({'type':'http.response.body','body':body})

    async def __call__(self,scope,receive,send):
        path=scope.get('path','').rstrip('/')
        if scope['type']!='http' or not path.startswith('/api/') or scope.get('method')=='OPTIONS':
            return await self.app(scope,receive,send)
        headers=dict(scope.get('headers',[]))
        uid=None
        if path!='/api/auth/login':
            token=headers.get(b'authorization',b'').decode('latin1').removeprefix('Bearer ').strip()
            uid=self.verify_token(token)
            if not uid or (uid!=1 and path.startswith(('/api/animals/bifor/','/api/animals/clip/','/api/adoption/','/api/schedule/initial-'))):
                return await self.app(scope,receive,send) # existing RBAC rejects before model work
        care_length=None
        if (uid and uid!=1 and self._preview_active and SCHEDULE_RUNNING.is_set()
                and os.getenv('SHELTER_FOREGROUND_CARE_OVERLAP_ENABLED')=='1'):
            care_length=foreground_care_length(scope,path,headers)
        read_allowed=foreground_read_eligible(scope,path,headers)
        if (uid and self._preview_active and SCHEDULE_RUNNING.is_set()
                and (read_allowed or care_length is not None)
                and self._read_waiters<2):
            self._read_waiters+=1
            acquired=False
            try:
                try:
                    async with asyncio.timeout(QUEUE_SECONDS):
                        await self._read_lane.acquire()
                        acquired=True
                except TimeoutError:
                    return await self.reject(scope,receive,send,503,'系統繁忙，請稍後重試。')
                if self._preview_active and SCHEDULE_RUNNING.is_set() and foreground_headroom():
                    self._read_active=True
                    try:
                        if read_allowed:
                            return await self.app(scope,receive,send)
                        try:
                            raw=await bounded_care_body(receive,care_length)
                        except TimeoutError:
                            return await self.reject(scope,receive,send,408,'回報上傳逾時，請重新送出。')
                        except ValueError:
                            return await self.reject(scope,receive,send,400,'回報請求長度不符。')
                        if raw is None:return
                        receive=replay_body(raw,receive)
                        if photo_free_care_body(raw):
                            scope.setdefault('state',{})['resource_overlap_care']=True
                            return await self.app(scope,receive,send)
                        # Photo-bearing or ambiguous requests keep serial admission
                        # and the same original body and framework validation.
                    finally:
                        self._read_active=False
                        if self._release_pending:
                            self._release_pending=False
                            self.lock.release()
            finally:
                if acquired:self._read_lane.release()
                self._read_waiters-=1
        priority=request_priority(path,scope.get('method'),headers)
        while True:
            try:
                await self.lock.acquire(priority,max_waiters=MAX_QUEUE,timeout=QUEUE_SECONDS)
                break
            except QueueFull:
                return await self.reject(scope,receive,send,503,'系統記憶體排隊已滿，請稍後重試。')
            except TimeoutError:
                if priority == 0:
                    return await self.reject(scope,receive,send,503,'系統繁忙，請稍後重試。')
        priority_token = JOB_PRIORITY.set(priority)
        self._preview_active=(uid==1 and scope.get('method')=='POST'
            and path in ('/api/schedule/initial-preview','/api/schedule/preview')
            and os.getenv('SHELTER_SOLVER_WORKER_ENABLED')=='1'
            and os.getenv('SHELTER_FOREGROUND_OVERLAP_ENABLED')=='1')
        try:
            method=scope.get('method')
            clip_photo_write=(os.getenv('SHELTER_CLIP_ENABLED')=='1' and (
                (method=='PATCH' and path.startswith('/api/animals/')) or
                (method=='POST' and (path=='/api/animals' or (path.startswith('/api/schedule/tasks/') and path.endswith(('/report','/amendments')))))))
            if path in ('/api/animals/bifor/check-preview','/api/animals/bifor/confirm','/api/animals/clip/check-preview','/api/animals/clip/confirm') or clip_photo_write or path in ('/api/adoption/browse','/api/adoption/browse-page'):
                body_limit=4096 if path in ('/api/adoption/browse','/api/adoption/browse-page') else MAX_BODY
                try:
                    if int(headers.get(b'content-length',b'0'))>body_limit:
                        return await self.reject(scope,receive,send,413,'低記憶體模式：照片請求不可超過 5 MiB。')
                    if path in ('/api/adoption/browse','/api/adoption/browse-page'):
                        while True:
                            sample = memory_sample()
                            if sample.limit < RESERVE:
                                raise MemoryUnavailable('Base reserve exceeds container limit')
                            if sample.limit-sample.used >= RESERVE:
                                break
                            await asyncio.sleep(.25)
                except MemoryUnavailable:
                    return await self.reject(scope,receive,send,503,'無法驗證記憶體容量。')
                except ValueError:
                    return await self.reject(scope,receive,send,400,'無效的請求長度。')
                # Count streamed bytes, including chunked requests. Limit the
                # buffered body before the framework allocates/parses JSON.
                body=bytearray()
                try:
                    async with asyncio.timeout(15):
                        while True:
                            msg=await receive()
                            if msg['type']=='http.disconnect':return
                            chunk=msg.get('body',b'')
                            if len(body)+len(chunk)>body_limit:
                                return await self.reject(scope,receive,send,413,'低記憶體模式：照片請求不可超過 5 MiB。')
                            body.extend(chunk)
                            if not msg.get('more_body',False):break
                except TimeoutError:
                    return await self.reject(scope,receive,send,408,'照片上傳逾時，請重新送出。')
                raw=bytes(body);del body
                original=receive
                async def replay():
                    nonlocal raw
                    if raw is not None:
                        data=raw;raw=None
                        return {'type':'http.request','body':data,'more_body':False}
                    return await original()
                receive=replay
            await self.app(scope,receive,send)
        finally:
            JOB_PRIORITY.reset(priority_token)
            self._preview_active=False
            if self._read_active:self._release_pending=True
            else:self.lock.release()
