"""Small process-local ranked snapshots; no image bytes, inference or DB writes.

A dedicated read-only SQLite connection observes data_version (connection-local).
Any committed business DB change invalidates the snapshot conservatively. The
native score/text sidecars are separate. No read transaction is kept open.
"""
from collections import OrderedDict
from dataclasses import dataclass
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import sqlite3
import threading
import time
import logging
from adoption_paging import present_ranked

LOG = logging.getLogger(__name__)

class SnapshotExpired(RuntimeError):
    pass

class SnapshotCapacity(RuntimeError):
    pass


def session_key(authorization):
    return hashlib.sha256(authorization.encode('utf-8')).hexdigest()


class RevisionWatch:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.identity = self._identity()
        self.db = sqlite3.connect(self.path.as_uri() + '?mode=ro', uri=True,
                                  check_same_thread=False, timeout=5)
        self.retained = False
        try:
            self.version = self._version()
        except BaseException:
            self.close()
            raise

    def _identity(self):
        s = self.path.stat()
        return (s.st_dev, s.st_ino)

    def _version(self):
        return self.db.execute('PRAGMA data_version').fetchone()[0]

    def check(self, path):
        try:
            if Path(path).resolve() != self.path or self._identity() != self.identity or self._version() != self.version:
                raise SnapshotExpired('Catalog changed')
        except (OSError, sqlite3.Error) as exc:
            raise SnapshotExpired('Catalog version unavailable') from exc

    def close(self):
        self.db.close()


@dataclass
class _Entry:
    owner: str
    watch: RevisionWatch
    metadata: str
    photos: dict
    expires: float


class SnapshotStore:
    def __init__(self, *, capacity=2, ttl=300, max_rows=1000, max_bytes=512*1024, clock=time.monotonic):
        if min(capacity, ttl, max_rows, max_bytes) <= 0:
            raise ValueError('Invalid snapshot bounds')
        self.capacity, self.ttl, self.max_rows, self.max_bytes = capacity, ttl, max_rows, max_bytes
        self.clock = clock
        self.entries = OrderedDict()
        self.lock = threading.RLock()

    def _drop(self, token):
        self.entries.pop(token).watch.close()

    def _prune(self):
        now = self.clock()
        for token in list(self.entries):
            if self.entries[token].expires <= now:
                self._drop(token)

    def publish(self, owner, watch, result, primary):
        rows = result['recommendations']
        if len(rows) > self.max_rows:
            raise SnapshotCapacity('Ranked catalog exceeds snapshot capacity')
        if any('photo_preview' in row for row in rows):
            raise ValueError('Snapshot must not store image previews')
        photos = {r['animal_id']: primary[r['animal_id']] for r in rows if r['animal_id'] in primary}
        if any(p.source not in ('animal', 'showcase') or p.animal_id != aid for aid,p in photos.items()):
            raise ValueError('Invalid adoption photo reference')
        metadata = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
        refs_bytes = sum(len(p.key.encode()) + len(p.sha256) + 64 for p in photos.values())
        if len(metadata.encode()) + refs_bytes > self.max_bytes:
            raise SnapshotCapacity('Ranked catalog exceeds snapshot byte capacity')
        with self.lock:
            watch.check(watch.path)
            self._prune()
            while len(self.entries) >= self.capacity:
                self._drop(next(iter(self.entries)))
            token = secrets.token_hex(24)
            self.entries[token] = _Entry(owner, watch, metadata, photos, self.clock()+self.ttl)
            watch.retained = True
            LOG.info('adoption_snapshot_created rows=%d entries=%d', len(rows), len(self.entries))
            return token

    def page(self, token, owner, path, page, photo_for):
        with self.lock:
            self._prune()
            entry = self.entries.get(token)
            if entry is None or not hmac.compare_digest(entry.owner, owner):
                raise SnapshotExpired('Snapshot unavailable')
            try:
                entry.watch.check(path)
                result = json.loads(entry.metadata)
                present_ranked(result, page, lambda aid: photo_for(entry.photos[aid]) if aid in entry.photos else None)
                entry.watch.check(path)
            except SnapshotExpired:
                self._drop(token)
                raise
            except Exception:
                try:entry.watch.check(path)
                except SnapshotExpired:
                    self._drop(token)
                    raise
                raise
            self.entries.move_to_end(token)
            result['snapshot_id'] = token
            LOG.info('adoption_snapshot_hit page_rows=%d', len(result['recommendations']))
            return result

    def discard(self,token,owner):
        with self.lock:
            entry=self.entries.get(token)
            if entry is not None and hmac.compare_digest(entry.owner,owner):self._drop(token)

    def close(self):
        with self.lock:
            for token in list(self.entries):
                self._drop(token)


STORE = SnapshotStore()
