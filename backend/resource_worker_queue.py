"""SQLite admission and fenced completion for pure native worker jobs."""
from contextlib import closing, contextmanager
import hashlib
import json
import logging
import os
from pathlib import Path
import sqlite3
import stat
import threading
import time
from concurrent.futures import Future
from uuid import uuid4

from resource_priority import effective_priority

LOG = logging.getLogger('uvicorn.error')
MEASURED_KINDS = frozenset(('schedule', 'clip', 'clip_text', 'translate', 'bifor'))

LEASE_SECONDS = 240
RETENTION_SECONDS = 600
ACTIVE_SECONDS = 5
MAX_JOBS = 32
MAX_RESULT = 2 * 1024 * 1024


class QueueUnavailable(RuntimeError):
    pass


class DurableWorkerQueue:
    def __init__(self, path, clock=time.time):
        self.path = Path(path)
        self.clock = clock
        self.lock = threading.Lock()
        self.inflight = {}
        with self.transaction() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS worker_jobs (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, priority INTEGER NOT NULL,
                created REAL NOT NULL, touched REAL NOT NULL, state TEXT NOT NULL,
                lease TEXT, expires REAL, payload TEXT, result TEXT
            )""")

    @contextmanager
    def transaction(self):
        try:
            entry = self.path.lstat()
        except FileNotFoundError:
            entry = None
        if entry and (not stat.S_ISREG(entry.st_mode)
                      or getattr(entry, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise QueueUnavailable('Unsafe worker ledger path')
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        os.close(fd)
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            yield db

    def enqueue(self, key, kind, priority, payload):
        now = self.clock()
        with self.transaction() as db:
            self.prune(db, now)
            existing = db.execute('SELECT state,result FROM worker_jobs WHERE id=?', (key,)).fetchone()
            if existing is not None:
                if existing[0] == 'done':
                    return json.loads(existing[1]) if existing[1] is not None else None
                db.execute('UPDATE worker_jobs SET touched=? WHERE id=?', (now, key))
                return None
            if db.execute("SELECT count(*) FROM worker_jobs WHERE state IN ('waiting','running')").fetchone()[0] >= MAX_JOBS:
                raise QueueUnavailable('Worker ledger capacity reached')
            db.execute('INSERT INTO worker_jobs VALUES (?,?,?,?,?,?,NULL,NULL,?,NULL)',
                       (key, kind, priority, now, now, 'waiting', payload))
            return None

    @staticmethod
    def prune(db, now):
        db.execute("""DELETE FROM worker_jobs WHERE touched<?
                      AND (state!='running' OR expires<=?)""", (now - RETENTION_SECONDS, now))
        db.execute("""DELETE FROM worker_jobs WHERE id IN (
                      SELECT id FROM worker_jobs WHERE state IN ('failed','done')
                      ORDER BY touched DESC,id LIMIT -1 OFFSET 16)""")

    def claim(self, key):
        now = self.clock()
        lease = uuid4().hex
        with self.transaction() as db:
            db.execute("UPDATE worker_jobs SET state='waiting',lease=NULL,expires=NULL WHERE state='running' AND expires<=?", (now,))
            db.execute("UPDATE worker_jobs SET touched=? WHERE id=? AND state='waiting'", (now, key))
            candidates = db.execute("""SELECT id,priority,created FROM worker_jobs WHERE state='waiting'
                                       AND touched>=? ORDER BY created,id""", (now - ACTIVE_SECONDS,)).fetchall()
            if not candidates or min(candidates, key=lambda row: effective_priority(row[1], row[2], now))[0] != key:
                return None
            if db.execute("SELECT 1 FROM worker_jobs WHERE state='running'").fetchone():
                return None
            db.execute("UPDATE worker_jobs SET state='running',lease=?,expires=? WHERE id=?",
                       (lease, now + LEASE_SECONDS, key))
            return lease

    def settle(self, key, lease, state, result=None):
        with self.transaction() as db:
            if not db.execute("""UPDATE worker_jobs SET state=?,touched=?,lease=NULL,expires=NULL,
                              result=?,payload=CASE WHEN ?='waiting' THEN payload ELSE NULL END
                              WHERE id=? AND state='running' AND lease=? AND expires>?""",
                              (state, self.clock(), result, state, key, lease, self.clock())).rowcount:
                raise QueueUnavailable('Worker lease lost')

    def recoverable(self):
        now = self.clock()
        with self.transaction() as db:
            self.prune(db, now)
            return db.execute("""SELECT id,payload FROM worker_jobs WHERE kind='schedule' AND payload IS NOT NULL
                              AND touched>=? AND (state='waiting' OR (state='running' AND expires<=?))
                              ORDER BY created LIMIT 1""", (now-RETENTION_SECONDS, now)).fetchall()

    def discard_obsolete_recovery(self, key):
        with self.transaction() as db:
            db.execute("""UPDATE worker_jobs SET state='failed',touched=?,payload=NULL,
                          lease=NULL,expires=NULL
                          WHERE id=? AND (state='waiting' OR (state='running' AND expires<=?))""",
                       (self.clock(), key, self.clock()))

    @staticmethod
    def identity(kind, encoded, crops, revision):
        return hashlib.sha256(json.dumps([kind, encoded, revision,
                              [hashlib.sha256(c.content).hexdigest() for c in crops]]).encode()).hexdigest()

    def run(self, kind, request, crops, execute, retryable, *, pause=time.sleep, revision='', priority=1):
        encoded = json.dumps(request, sort_keys=True, separators=(',', ':'), allow_nan=False)
        digest = self.identity(kind, encoded, crops, revision)
        with self.lock:
            shared = self.inflight.get(digest)
            if shared is None:
                future = Future()
                self.inflight[digest] = future
        if shared is not None:
            return shared.result()
        try:
            result = self.drive(digest, kind, request, crops, execute, retryable, pause, encoded, priority)
        except BaseException as exc:
            future.set_exception(exc)
            raise
        else:
            future.set_result(result)
            return result
        finally:
            with self.lock:
                self.inflight.pop(digest, None)

    def drive(self, key, kind, request, crops, execute, retryable, pause, encoded, priority):
        # Only the solver's reduced, internal transport can be replayed. Never persist
        # image bytes, user queries, or translations in SQLite.
        replay = encoded if kind == 'schedule' else None
        wait_started = time.monotonic()
        wait_seconds = 0.0
        attempts = 0
        while True:
            saved = self.enqueue(key, kind, priority, replay)
            if saved is not None:
                return saved
            lease = self.claim(key)
            if lease is None:
                # Private jobs can reattach with the original input after process
                # loss. A completed private result is only shared in-process.
                if replay is None:
                    with self.transaction() as db:
                        db.execute("DELETE FROM worker_jobs WHERE id=? AND state IN ('done','failed')", (key,))
                else:
                    with self.transaction() as db:
                        failed = db.execute("DELETE FROM worker_jobs WHERE id=? AND state='failed'", (key,)).rowcount
                    if failed:
                        raise QueueUnavailable('Scheduling worker did not finish')
                pause(.25)
                continue
            wait_seconds += time.monotonic() - wait_started
            attempts += 1
            try:
                result = execute(kind, request, crops)
                data = json.dumps(result, separators=(',', ':'), allow_nan=False) if replay is not None else None
                if data is not None and len(data.encode()) > MAX_RESULT:
                    raise QueueUnavailable('Worker result exceeds ledger bound')
            except retryable:
                wait_started = time.monotonic()
                self.settle(key, lease, 'waiting')
                pause(.25)
                continue
            except BaseException:
                self.settle(key, lease, 'failed')
                raise
            self.settle(key, lease, 'done', data)
            # A completed execution only: no cached/coalesced receipt, key, input,
            # result or lease in telemetry. Exclude time inside execute (including
            # failed attempts); include claim polling and pressure retry backoff.
            if kind in MEASURED_KINDS:
                LOG.info('native_queue_completed kind=%s wait_ms=%d attempts=%d',
                         kind, round(wait_seconds * 1000), attempts)
            return result
