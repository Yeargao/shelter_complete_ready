
"""Validated private care photos, with interchangeable local and S3 storage."""
import base64
from binascii import Error
from io import BytesIO
import os
import logging
import json
import hashlib
import re
import time
import sqlite3
import stat
import threading
from contextlib import contextmanager, closing
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, ImageOps

MAX_BYTES = 5 * 1024 * 1024
FORMATS = {'JPEG', 'PNG', 'WEBP'}


def validate(encoded):
    if len(encoded) > 4 * ((MAX_BYTES + 2) // 3):
        raise HTTPException(413, '每張圖片最多 5 MB')
    try:
        content = base64.b64decode(encoded, validate=True)
        if len(content) > MAX_BYTES:
            raise HTTPException(413, '每張圖片最多 5 MB')
        with Image.open(BytesIO(content)) as image:
            if image.format not in FORMATS or image.width * image.height > 8_000_000:
                raise ValueError('unsupported image')
            image.verify()
        with Image.open(BytesIO(content)) as image:
            image.load()
            result = BytesIO()
            ImageOps.exif_transpose(image).convert('RGB').save(result, format='JPEG', quality=86)
        return result.getvalue()
    except (Error, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise HTTPException(422, '僅接受有效的 JPEG、PNG 或 WebP 圖片') from exc


def backend():
    bucket = os.getenv('SHELTER_PHOTO_BUCKET')
    if bucket:
        import boto3
        region = os.getenv('AWS_REGION') or os.getenv('AWS_DEFAULT_REGION') or None
        return boto3.client('s3', endpoint_url=os.getenv('SHELTER_PHOTO_ENDPOINT') or None, region_name=region), bucket
    if os.getenv('VERCEL') == '1' or os.getenv('SHELTER_REQUIRE_OBJECT_STORAGE') == '1':
        raise HTTPException(503, '尚未設定持久化照片物件儲存')
    return Path(os.getenv('SHELTER_UPLOAD_DIR') or Path(__file__).parent / 'uploads'), None


def save(content, *, _local_created=None):
    key = f'{uuid4().hex}.jpg'
    store, bucket = backend()
    if bucket:
        store.put_object(Bucket=bucket, Key=key, Body=content, ContentType='image/jpeg')
    else:
        store.mkdir(parents=True, exist_ok=True)
        path=(store / key).absolute()
        with path.open('xb') as destination:
            if _local_created is not None:
                _local_created(path,os.fstat(destination.fileno()))
            destination.write(content)
    return key


@contextmanager
def new_local_photo_writes(db, *, commit_on_success=False):
    """Compensate only this operation's new local files after a proven rollback.

    Caller owns an already-open transaction; body must not commit or start
    another transaction. Photo-bearing routes opt in to the final commit here,
    under the same compensation boundary. An exception after a completed or
    ambiguous commit never authorizes deletion. Never delete remote objects or
    existing local files. Process crash remains outside this synchronous scope.
    """
    if not db.in_transaction:
        raise ValueError('photo writer requires an active transaction')
    created=[]
    log=logging.getLogger(__name__)
    def track(path,identity):
        created.append((path,identity.st_dev,identity.st_ino))
    def write(content):
        return save(content,_local_created=track)
    try:
        yield write
        if commit_on_success:
            db.commit()
    except BaseException:
        if created:
            if not db.in_transaction:
                log.warning('Local photo compensation skipped: transaction outcome unknown; count=%d',len(created))
                raise
            try:
                db.rollback()
            except sqlite3.Error:
                log.warning('Local photo compensation skipped: rollback not confirmed; count=%d',len(created))
                raise
            if db.in_transaction:
                log.warning('Local photo compensation skipped: transaction still active; count=%d',len(created))
                raise
            # No cleanup of arbitrary storage keys: exclusive creation and
            # original file identity must both be established.
            for path,device,inode in reversed(created):
                try:
                    identity=path.lstat()
                    if (inode and stat.S_ISREG(identity.st_mode)
                            and (identity.st_dev,identity.st_ino)==(device,inode)):
                        path.unlink()
                    else:
                        log.warning('Local photo compensation skipped: file identity changed or unavailable')
                except FileNotFoundError:
                    pass
                except OSError:
                    log.warning('Local photo compensation incomplete: filesystem error')
        raise


def read(key):
    store, bucket = backend()
    try:
        if bucket:
            with store.get_object(Bucket=bucket, Key=key)['Body'] as body:
                return body.read()
        return (store / key).read_bytes()
    except FileNotFoundError as exc:
        raise HTTPException(404, '找不到照片內容') from exc


_LOCAL_PHOTO_KEY = re.compile(r"[0-9a-f]{32}\.jpg")
_PHOTO_REFERENCE = re.compile(r"[0-9a-f]{32}\.jpg", re.IGNORECASE)
_DIRECT_PHOTO_TABLES = {"task_photos", "weekly_amendment_photos"}


def inventory_local_photos(db, root, *, grace_seconds=86400, max_entries=10000,
                           max_cells=200000, max_text_chars=65536,
                           max_total_text_bytes=33554432, now=None):
    """Bounded read-only diagnostic for an explicitly approved local namespace.

    Caller supplies a dedicated SQLite read snapshot with query_only enabled.
    The DB must belong to the root, not another tenant. No file content is
    opened, no directories are traversed, and no file/DB mutation is attempted.
    Text matches are conservative retention signals, not proof of ownership.
    An unobserved key is NEVER deletion authorization: external references,
    encoded references, concurrent writers and namespace ownership still need
    independent verification. This API intentionally has no delete mode.
    """
    if (os.getenv("SHELTER_PHOTO_BUCKET") or os.getenv("VERCEL") == "1"
            or os.getenv("SHELTER_REQUIRE_OBJECT_STORAGE") == "1"):
        raise ValueError("local inventory unavailable with remote storage")
    for value, minimum, maximum in ((grace_seconds, 1, 31536000),
                                    (max_entries, 1, 100000),
                                    (max_cells, 1, 1000000),
                                    (max_text_chars, 1, 262144),
                                    (max_total_text_bytes, 1, 134217728)):
        if type(value) is not int or not minimum <= value <= maximum:
            raise ValueError("invalid inventory bound")
    if not db.in_transaction or db.execute("PRAGMA query_only").fetchone()[0] != 1:
        raise ValueError("dedicated read-only DB transaction required")
    root = Path(root).absolute()
    if root != root.resolve(strict=True) or not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY"):
        raise ValueError("real local directory and no-follow support required")
    observed = {}
    incomplete = set()
    seen_entries = 0
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with os.scandir(fd) as entries:
            for entry in entries:
                seen_entries += 1
                if seen_entries > max_entries:
                    incomplete.add("entry_limit")
                    break
                if not _LOCAL_PHOTO_KEY.fullmatch(entry.name):
                    continue
                try:
                    info = entry.stat(follow_symlinks=False)
                    if stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                        observed[entry.name] = (info.st_size, info.st_mtime, info.st_dev, info.st_ino)
                    else:
                        observed[entry.name] = None
                except OSError:
                    observed[entry.name] = None
                    incomplete.add("entry_stat_error")
    finally:
        os.close(fd)

    def quote(identifier):
        return '"' + identifier.replace('"', '""') + '"'

    direct, retained = set(), set()
    cells = 0
    scanned_bytes = 0
    # Scan stored text, including history and nested JSON, without returning
    # business data. Unsupported formats or truncated scans protect all unknowns.
    def visit(value):
        pending = [value]
        while pending:
            item = pending.pop()
            if isinstance(item, str):
                retained.update(key for m in _PHOTO_REFERENCE.finditer(item)
                                if (key := m.group().lower()) in observed)
                if item.lstrip().startswith(("{", "[", '\"')):
                    try:
                        decoded = json.loads(item)
                    except (ValueError, RecursionError):
                        incomplete.add("unparsed_json_like_text")
                    else:
                        if decoded != item:
                            pending.append(decoded)
            elif isinstance(item, dict):
                pending.extend(item.keys())
                pending.extend(item.values())
            elif isinstance(item, list):
                pending.extend(item)

    try:
        tables = list(db.execute("PRAGMA main.table_list"))
        ordinary = {row[1] for row in tables if row[2] == "table" and not row[1].startswith("sqlite_")}
        if not _DIRECT_PHOTO_TABLES <= ordinary:
            incomplete.add("missing_photo_table")
        if any(row[2] in ("virtual", "shadow") for row in tables):
            incomplete.add("unsupported_table")
        for table in sorted(ordinary):
            columns = [row[1] for row in db.execute(f"PRAGMA main.table_xinfo({quote(table)})") if row[6] == 0]
            if table in _DIRECT_PHOTO_TABLES and "storage_key" not in columns:
                incomplete.add("missing_storage_key")
            if not columns:
                continue
            for column in columns:
                field = quote(column)
                # Bound individual values before transferring them to Python.
                sql = (f"SELECT typeof({field}), CASE WHEN typeof({field})='text' "
                       f"AND length(CAST({field} AS BLOB))<=? THEN {field} END FROM main.{quote(table)}")
                for kind, value in db.execute(sql, (max_text_chars,)):
                    cells += 1
                    if cells > max_cells:
                        incomplete.add("cell_limit")
                        break
                    if kind == "blob" or (kind == "text" and value is None):
                        incomplete.add("unscanned_value")
                    elif kind == "text":
                        scanned_bytes += len(value.encode("utf-8"))
                        if scanned_bytes > max_total_text_bytes:
                            incomplete.add("text_byte_limit")
                            break
                        visit(value)
                        if table in _DIRECT_PHOTO_TABLES and column == "storage_key":
                            if _LOCAL_PHOTO_KEY.fullmatch(value):
                                if value in direct or len(direct) < max_entries:
                                    direct.add(value)
                                else:
                                    incomplete.add("direct_reference_limit")
                            else:
                                incomplete.add("unknown_storage_key")
                if incomplete.intersection({"cell_limit", "text_byte_limit", "direct_reference_limit"}):
                    break
            if incomplete.intersection({"cell_limit", "text_byte_limit", "direct_reference_limit"}):
                break
    except (sqlite3.Error, UnicodeError, RecursionError):
        incomplete.add("database_scan_error")
    timestamp = time.time() if now is None else now
    entries = []
    for key, info in sorted(observed.items()):
        if info is None:
            status = "unsupported_entry"
        elif key in direct:
            status = "direct_reference"
        elif key in retained:
            status = "retained_reference"
        elif incomplete:
            status = "unknown"
        elif timestamp - info[1] < grace_seconds:
            status = "recent"
        else:
            status = "not_observed_in_scan"
        entries.append({"key": key, "status": status, "size_bytes": info[0] if info else None})
    return {"mode": "read_only", "delete_authorized": False,
            "incomplete_reasons": sorted(incomplete), "entries": entries,
            "missing_direct_keys": sorted(direct - observed.keys()) if not incomplete else [],
            "scanned_cells": min(cells, max_cells), "scanned_entries": min(seen_entries, max_entries)}


class LocalPhotoInventoryMonitor:
    """Opt-in, demand-triggered daily diagnostic, never a recovery executor.

    One attempt per 24h per process, including failed attempts. No timer,
    background worker, model, report file, image read, move or delete.
    The caller uses the existing serialized API admission in low-memory mode.
    Report only counts/bytes; no keys, paths or business records in logs.
    """

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._last_attempt = None

    def maybe_scan(self, db_path):
        if os.getenv("SHELTER_PHOTO_INVENTORY_ENABLED") != "1":
            return None
        if (os.getenv("SHELTER_PHOTO_BUCKET") or os.getenv("VERCEL") == "1"
                or os.getenv("SHELTER_REQUIRE_OBJECT_STORAGE") == "1"):
            return None
        configured_db, configured_root = os.getenv("SHELTER_DB_PATH"), os.getenv("SHELTER_UPLOAD_DIR")
        # Require an explicit local DB/root pair; never guess a namespace.
        if not configured_db or not configured_root or not self._lock.acquire(blocking=False):
            return None
        try:
            now = self._clock()
            if self._last_attempt is not None and now - self._last_attempt < 86400:
                return None
            self._last_attempt = now
            try:
                path = Path(db_path).absolute()
                root = Path(configured_root).absolute()
                if (not path.is_file() or path != path.resolve(strict=True)
                        or path != Path(configured_db).absolute()
                        or not root.is_dir() or root != root.resolve(strict=True)):
                    raise ValueError("unverified local inventory namespace")
                with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.25)) as db:
                    deadline = time.monotonic() + 1.0
                    db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
                    db.execute("PRAGMA query_only=ON")
                    db.execute("BEGIN")
                    result = inventory_local_photos(db, root, max_entries=2000,
                        max_cells=100000, max_total_text_bytes=8388608)
                counts, sizes = {}, {}
                for item in result["entries"]:
                    state = item["status"]
                    counts[state] = counts.get(state, 0) + 1
                    sizes[state] = sizes.get(state, 0) + (item["size_bytes"] or 0)
                summary = {"mode": "read_only", "delete_authorized": False,
                    "status": "incomplete" if result["incomplete_reasons"] else "observed",
                    "counts": counts, "bytes": sizes,
                    "incomplete_reasons": result["incomplete_reasons"],
                    "missing_direct_count": len(result["missing_direct_keys"]),
                    "scanned_entries": result["scanned_entries"], "scanned_cells": result["scanned_cells"]}
            except (OSError, ValueError, sqlite3.Error, RuntimeError):
                summary = {"mode": "read_only", "delete_authorized": False,
                    "status": "unavailable", "reason": "local_inventory_unavailable"}
            logging.getLogger(__name__).info("Local photo inventory: %s", json.dumps(summary, sort_keys=True))
            return summary
        finally:
            self._lock.release()


local_inventory_monitor = LocalPhotoInventoryMonitor()


# Historical manual, opt-in, reversible recovery. No API, scheduler, or permanent purge.
# The existing report and amendment routes take BEGIN IMMEDIATE on the same
# database before any photo save and hold it until commit/rollback. Recovery
# shares that cross-process writer gate; no second lock with inverted ordering.
_RECOVERY_DIR = '.photo-quarantine'
_RECOVERY_VERSION = 'local-photo-quarantine-v1'


def _identity(info):
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]


def _directory_identity(info):
    return [info.st_dev, info.st_ino]


def _private_directory(info):
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) & 0o077):
        raise ValueError('recovery requires an owner-only local directory')


def _stat_at(fd, name):
    try:
        return os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return None


def _regular_identity(info, *, links=(1,)):
    if (info is None or not stat.S_ISREG(info.st_mode) or not info.st_ino
            or info.st_uid != os.geteuid() or info.st_nlink not in links):
        raise ValueError('photo identity or link count is unsafe')
    return _identity(info)


@contextmanager
def _recovery_transaction(db_path, root):
    """Exclusive local namespace explicitly approved by its operator.

    No write to the business DB: BEGIN IMMEDIATE only serializes maintenance
    against cooperative SQLite writers. The service must be offline/quiesced:
    WAL readers or earlier DB snapshots are not excluded by this writer gate.
    Shared roots, direct file writers, multiple DBs and untrusted same-UID
    processes are excluded; the offline acknowledgment is not proof of quiescence.
    """
    if (os.getenv('SHELTER_PHOTO_RECOVERY_ENABLED') != '1'
            or os.getenv('SHELTER_PHOTO_RECOVERY_OFFLINE_ACK') != '1'
            or os.getenv('SHELTER_PHOTO_BUCKET') or os.getenv('VERCEL') == '1'
            or os.getenv('SHELTER_REQUIRE_OBJECT_STORAGE') == '1'
            or not hasattr(os, 'O_NOFOLLOW') or not hasattr(os, 'O_DIRECTORY')):
        raise ValueError('local photo recovery is not explicitly enabled')
    db_path, root = Path(db_path).absolute(), Path(root).absolute()
    # Never infer ownership from a filename or from an inventory match.
    for name, expected in (('SHELTER_PHOTO_RECOVERY_DB', db_path),
                           ('SHELTER_DB_PATH', db_path), ('SHELTER_UPLOAD_DIR', root)):
        configured = os.getenv(name)
        if not configured or Path(configured).absolute() != expected:
            raise ValueError('recovery namespace does not match configured database and storage')
    if db_path != db_path.resolve(strict=True) or root != root.resolve(strict=True):
        raise ValueError('recovery paths must not traverse symbolic links')
    database_info = db_path.stat()
    if (not stat.S_ISREG(database_info.st_mode) or database_info.st_uid != os.geteuid()
            or database_info.st_nlink != 1 or stat.S_IMODE(database_info.st_mode) & 0o022):
        raise ValueError('unsafe database identity')
    database_identity = _directory_identity(database_info)
    root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        _private_directory(os.fstat(root_fd))
        root_identity = _directory_identity(os.fstat(root_fd))
        db = sqlite3.connect(db_path.as_uri() + '?mode=rw', uri=True, timeout=0.2,
                             isolation_level=None)
        try:
            # A busy writer is a blocker, not permission to use a stale snapshot.
            db.execute('BEGIN IMMEDIATE')
            db.execute('PRAGMA query_only=ON')
            if (_directory_identity(db_path.stat()) != database_identity
                    or _directory_identity(root.stat()) != root_identity):
                raise ValueError('recovery namespace identity changed')
            yield db, root_fd, database_identity, root_identity
        finally:
            db.rollback()
            db.close()
    finally:
        os.close(root_fd)


def _bounded_photo_digest(fd, name, expected, *, links=(1,)):
    """Verify exact bytes and identity; cap I/O, never follow a symbolic link."""
    file_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(file_fd, 'rb') as handle:
        if _regular_identity(os.fstat(handle.fileno()), links=links) != expected:
            raise ValueError('photo identity changed')
        maximum = 16 * 1024 * 1024
        if not 0 < expected[2] <= maximum:
            raise ValueError('photo exceeds recovery digest bound')
        digest = hashlib.sha256()
        count = 0
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            count += len(chunk)
            if count > maximum:
                raise ValueError('photo exceeds recovery digest bound')
            digest.update(chunk)
        if count != expected[2] or _regular_identity(os.fstat(handle.fileno()), links=links) != expected:
            raise ValueError('photo changed while hashing')
        return digest.hexdigest()


def _quarantine_plan(db, root, root_fd, db_identity, root_identity, key):
    if type(key) is not str or not _LOCAL_PHOTO_KEY.fullmatch(key):
        raise ValueError('invalid photo recovery key')
    scan = inventory_local_photos(db, root)
    entry = next((e for e in scan['entries'] if e['key'] == key), None)
    if (scan['incomplete_reasons'] or scan['missing_direct_keys']
            or not entry or entry['status'] != 'not_observed_in_scan'):
        raise ValueError('complete unreferenced, aged photo evidence required')
    identity = _regular_identity(_stat_at(root_fd, key))
    if time.time_ns() - identity[3] < 86400 * 1_000_000_000:
        raise ValueError('photo has changed or is too recent')
    return {'version': _RECOVERY_VERSION, 'key': key, 'database_identity': db_identity,
            'root_identity': root_identity, 'photo_identity': identity,
            'photo_sha256': _bounded_photo_digest(root_fd, key, identity)}


def plan_local_photo_quarantine(db_path, root, key):
    """Return a fresh candidate receipt; it does not authorize a move or delete."""
    with _recovery_transaction(db_path, root) as (db, fd, did, rid):
        return _quarantine_plan(db, root, fd, did, rid, key)


@contextmanager
def _journal_directory(root_fd, key, *, create=False):
    if create:
        try:
            os.mkdir(_RECOVERY_DIR, mode=0o700, dir_fd=root_fd)
            os.fsync(root_fd)
        except FileExistsError:
            pass
    parent = os.open(_RECOVERY_DIR, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root_fd)
    try:
        _private_directory(os.fstat(parent))
        if create:
            # Exclusive receipt directory; do not overwrite interrupted work.
            os.mkdir(key, mode=0o700, dir_fd=parent)
            os.fsync(parent)
        directory = os.open(key, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            _private_directory(os.fstat(directory))
            yield directory
        finally:
            os.close(directory)
    finally:
        os.close(parent)


def _write_receipt(directory, plan):
    with os.fdopen(os.open('receipt.json', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                           0o600, dir_fd=directory), 'wb') as handle:
        handle.write(json.dumps(plan, sort_keys=True, separators=(',', ':')).encode('utf-8'))
        handle.flush()
        os.fsync(handle.fileno())
    # Persist the intent before moving the file. A crash leaves enough to restore.
    os.fsync(directory)


def _read_receipt(directory):
    fd = os.open('receipt.json', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, 'rb') as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_nlink != 1 or info.st_size > 4096:
            raise ValueError('invalid quarantine receipt')
        data = handle.read(4097)
        if len(data) > 4096:
            raise ValueError('invalid quarantine receipt')
        return json.loads(data)


def quarantine_local_photo(db_path, root, plan, *, approved_exclusive_namespace=False):
    """Move one independently approved receipt into reversible local quarantine.

    The operator must attest exclusive namespace ownership and no external
    references; a text scan alone cannot establish these facts. Re-scan after
    acquiring the DB writer lock, check identity, journal+fsync, then rename.
    Never purge bytes, automatically schedule this, or overwrite prior work.
    """
    if approved_exclusive_namespace is not True or type(plan) is not dict:
        raise ValueError('explicit exclusive namespace approval required')
    key = plan.get('key')
    with _recovery_transaction(db_path, root) as (db, fd, did, rid):
        current = _quarantine_plan(db, root, fd, did, rid, key)
        if current != plan:
            raise ValueError('quarantine plan is stale; review a fresh plan')
        with _journal_directory(fd, key, create=True) as directory:
            _write_receipt(directory, current)
            if (_bounded_photo_digest(fd, key, current['photo_identity']) != current['photo_sha256']
                    or _stat_at(directory, 'payload.jpg') is not None):
                raise ValueError('photo changed before quarantine')
            # Same filesystem; destination is a new private, exclusively created
            # directory. Cooperative writers are blocked until fsync completes.
            os.rename(key, 'payload.jpg', src_dir_fd=fd, dst_dir_fd=directory)
            if _bounded_photo_digest(directory, 'payload.jpg', current['photo_identity']) != current['photo_sha256']:
                raise ValueError('quarantine payload differs; manual recovery required')
            os.fsync(directory)
            os.fsync(fd)
        return {'status': 'quarantined', 'key': key, 'delete_authorized': False}


def restore_local_photo(db_path, root, key, *, approved_exclusive_namespace=False):
    """Restore a journaled photo, without overwrite, even after interrupted rename.

    A crash between link and unlink can leave both names pointing to the same
    inode. Retrying is safe; only the redundant verified quarantine link is
    removed after fsync of the restored live name. The receipt is retained.
    """
    if (approved_exclusive_namespace is not True or type(key) is not str
            or not _LOCAL_PHOTO_KEY.fullmatch(key)):
        raise ValueError('explicit approved recovery key required')
    with _recovery_transaction(db_path, root) as (_, fd, did, rid):
        with _journal_directory(fd, key) as directory:
            receipt = _read_receipt(directory)
            if (type(receipt) is not dict or set(receipt) != {'version', 'key', 'database_identity', 'root_identity', 'photo_identity', 'photo_sha256'}
                    or receipt['version'] != _RECOVERY_VERSION or receipt['key'] != key
                    or receipt['database_identity'] != did or receipt['root_identity'] != rid
                    or type(receipt['photo_identity']) is not list or len(receipt['photo_identity']) != 4
                    or any(type(v) is not int for v in receipt['photo_identity'])
                    or type(receipt['photo_sha256']) is not str
                    or not re.fullmatch(r'[0-9a-f]{64}', receipt['photo_sha256'])):
                raise ValueError('quarantine receipt identity mismatch')
            expected = receipt['photo_identity']
            live, payload = _stat_at(fd, key), _stat_at(directory, 'payload.jpg')
            if payload is None:
                if _bounded_photo_digest(fd, key, expected) != receipt['photo_sha256']:
                    raise ValueError('original payload cannot be located')
                return {'status': 'already_restored', 'key': key}
            if _bounded_photo_digest(directory, 'payload.jpg', expected, links=(1, 2)) != receipt['photo_sha256']:
                raise ValueError('quarantine payload identity mismatch')
            if live is None:
                if payload.st_nlink != 1:
                    raise ValueError('unexpected quarantine hardlink')
                # link fails if another name already exists; never overwrite.
                os.link('payload.jpg', key, src_dir_fd=directory, dst_dir_fd=fd,
                        follow_symlinks=False)
            # Validate both names before releasing the duplicate link.
            live, payload = _stat_at(fd, key), _stat_at(directory, 'payload.jpg')
            if (_regular_identity(live, links=(2,)) != expected
                    or _regular_identity(payload, links=(2,)) != expected
                    or _bounded_photo_digest(fd, key, expected, links=(2,)) != receipt['photo_sha256']):
                raise ValueError('restore conflict; keep all bytes')
            os.fsync(fd)
            os.unlink('payload.jpg', dir_fd=directory)
            os.fsync(directory)
            return {'status': 'restored', 'key': key}
