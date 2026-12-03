
"""Validated private care photos, with interchangeable local and S3 storage."""
import base64
from binascii import Error
from io import BytesIO
import os
import logging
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
