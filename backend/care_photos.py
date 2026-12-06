
"""Validated private care photos, with interchangeable local and S3 storage."""
import base64
from binascii import Error
from io import BytesIO
import os
import logging
import json
import re
import time
import sqlite3
import stat
from contextlib import contextmanager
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
