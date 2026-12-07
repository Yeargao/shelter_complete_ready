"""Opt-in CLIP intake review on the isolated showcase.

No identity verdict, automatic merge, fallback or external URL fetch. The
manager confirms a specific check. The database owns the transaction and CAS.
"""
import argparse
import base64
from binascii import Error
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time
import unicodedata
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field
from PIL import Image
from clip_index import (PhotoRef, IndexIncomplete, initialize as initialize_index,
                        cached, store, rank, source_photos, normalize)
from clip_onnx import SPEC, MAX_PIXELS, MAX_BYTES
from low_memory_runtime import MemoryUnavailable, run_worker

TTL = 600
MAX_REFRESH = 8
TOP = 10
MAX_DATA_URL = 4_900_000


def enabled():
    return os.getenv("SHELTER_CLIP_ENABLED") == "1"


def weights():
    from clip_release import assets_dir
    path = os.getenv("SHELTER_CLIP_ONNX_PATH") or str(assets_dir()/"clip.onnx")
    if not path or not Path(path).is_file():
        raise MemoryUnavailable("CLIP weights unavailable")
    return str(Path(path).resolve())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",",":"), allow_nan=False)


def description_text(value):
    return (value or "").strip()


def description_snapshot(db):
    # Old source-only seed files have no description column; never mutate them here.
    columns = {row[1] for row in db.execute("PRAGMA table_info(animals)")}
    sql = "SELECT id,description FROM animals ORDER BY id" if "description" in columns else "SELECT id,'' FROM animals ORDER BY id"
    texts = {aid: description_text(value) for aid, value in db.execute(sql)}
    return texts, sha(canonical(list(texts.items())).encode())


def description_tokens(value):
    # Unicode character bigrams handle Chinese and Latin without a tokenizer/model call.
    normalized = unicodedata.normalize("NFKC", description_text(value)).casefold()
    # Keep individual words and character pairs; ignore punctuation and whitespace.
    words = re.findall(r"[^\W_]+", normalized, flags=re.UNICODE)
    compact = "".join(words)
    return set(words) | {compact[i:i+2] for i in range(len(compact)-1)}


def description_similarity(left, right):
    a, b = description_tokens(left), description_tokens(right)
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else None


def add_description_evidence(ranked, query, descriptions, *, exact):
    # Evidence boost only; no identity threshold, automatic merge, or replacement of image score.
    # Exact-byte match candidates and ordering stay authoritative as before.
    for row in ranked:
        text = descriptions.get(row["animal_id"], "")
        row["description"] = text
        row["description_score"] = description_similarity(query, text)
    if not exact and description_text(query):
        ranked.sort(key=lambda row: (-(row["score"] + 0.15 * (row["description_score"] or 0)), row["animal_id"]))
    return ranked


def validate_raw(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("Invalid photo size")
    with Image.open(BytesIO(raw)) as im:
        if im.format not in ("JPEG","PNG","WEBP") or im.width*im.height > MAX_PIXELS or getattr(im,"n_frames",1)!=1:
            raise ValueError("Invalid photo format or dimensions")
        im.verify()
    return raw


def decode_data_url(value):
    if not isinstance(value,str) or len(value)>MAX_DATA_URL:
        raise ValueError("Invalid photo data URL")
    header,sep,encoded=value.partition(",")
    if not sep or header not in ("data:image/jpeg;base64","data:image/png;base64","data:image/webp;base64"):
        raise ValueError("Use a local photo upload; remote URLs are not fetched")
    raw=validate_raw(base64.b64decode(encoded,validate=True))
    with Image.open(BytesIO(raw)) as im:
        if header!="data:image/"+im.format.lower()+";base64":
            raise ValueError("Image MIME mismatch")
    return raw


def initialize(db):
    initialize_index(db)
    db.execute("""CREATE TABLE IF NOT EXISTS clip_intake_checks(
        check_id TEXT PRIMARY KEY, actor INTEGER NOT NULL,
        session_sha TEXT NOT NULL, expires REAL NOT NULL,
        photo_sha TEXT NOT NULL, gallery_sha TEXT NOT NULL,
        model_version TEXT NOT NULL, preprocess_version TEXT NOT NULL,
        vector_json TEXT NOT NULL, candidates_json TEXT NOT NULL,
        confirmation_sha TEXT, result_id INTEGER REFERENCES animals(id),
        decision TEXT, reason TEXT, confirmed_at REAL
    )""")
    cols={r[1] for r in db.execute("PRAGMA table_info(clip_intake_checks)")}
    for name,kind in (("decision","TEXT"),("reason","TEXT"),("confirmed_at","REAL"),("check_mode","TEXT NOT NULL DEFAULT 'clip_embedding'"),("description_sha","TEXT"),("description_revision","TEXT")):
        if name not in cols:db.execute(f"ALTER TABLE clip_intake_checks ADD COLUMN {name} {kind}")


def has_table(db,name):
    return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(name,)).fetchone())


def task_raw(key):
    # Only the storage system's generated opaque key, never a filesystem path or URL.
    if not isinstance(key,str) or not re.fullmatch(r"[0-9a-f]{32}\.jpg",key):
        raise IndexIncomplete("Unrecognized task photo storage key")
    from care_photos import read
    return validate_raw(read(key))


def inventory(db):
    """All photo sources, all animal statuses; no limit or external fetch."""
    for photo,raw in source_photos(db):
        yield photo,validate_raw(raw)
    for aid,url in db.execute("SELECT id,photo_url FROM animals WHERE photo_url IS NOT NULL AND trim(photo_url)!='' ORDER BY id"):
        raw=decode_data_url(url)
        yield PhotoRef("animal",str(aid),aid,sha(raw)),raw
    if has_table(db,"task_photos"):
        for pid,aid,key in db.execute("SELECT photo_id,animal_id,storage_key FROM task_photos ORDER BY photo_id"):
            raw=task_raw(key)
            yield PhotoRef("task",pid,aid,sha(raw)),raw
    if has_table(db,"weekly_amendment_photos"):
        for pid,aid,key,digest in db.execute("SELECT p.photo_id,a.animal_id,p.storage_key,p.sha256 FROM weekly_amendment_photos p LEFT JOIN weekly_report_amendments a ON a.request_id=p.request_id ORDER BY p.photo_id"):
            raw=task_raw(key)
            if sha(raw)!=digest:raise IndexIncomplete("Amendment photo digest mismatch")
            yield PhotoRef("task","amendment:"+pid,aid,sha(raw)),raw


@dataclass(frozen=True)
class ClipImage:
    content:bytes


def embed(images):
    if not 1<=len(images)<=4:
        raise ValueError("Invalid CLIP worker batch")
    values=run_worker("clip",{"weights":weights()},[ClipImage(validate_raw(raw)) for raw in images])
    if len(values)!=len(images):
        raise ValueError("Incomplete CLIP inference")
    return [normalize(v,SPEC) for v in values]


def snapshot(db,refresh=False):
    refs=[];missing=[]
    for photo,raw in inventory(db):
        refs.append(photo)
        if cached(db,photo,SPEC) is None:
            if not refresh or len(missing)>=MAX_REFRESH:
                raise IndexIncomplete("CLIP gallery incomplete; run offline index preparation")
            missing.append((photo,raw))
    for offset in range(0,len(missing),4):
        batch=missing[offset:offset+4]
        for (photo,raw),vector in zip(batch,embed([raw for photo,raw in batch])):
            store(db,photo,raw,SPEC,vector)
    digest=hashlib.sha256()
    digest.update(canonical([SPEC.model_version,SPEC.preprocess_version,SPEC.dimension]).encode())
    for row in db.execute("SELECT id,name,is_active,intake_date,exit_date FROM animals ORDER BY id"):
        digest.update(canonical(tuple(row)).encode())
    for photo in refs:
        digest.update(canonical([photo.source,photo.key,photo.animal_id,photo.sha256]).encode())
        data=db.execute("SELECT vector FROM clip_photo_embeddings WHERE source=? AND source_key=?",(photo.source,photo.key)).fetchone()
        digest.update(hashlib.sha256(data[0]).digest())
    return refs,digest.hexdigest()


def hash_gallery(db, digest):
    """Fingerprint live photo identities without fetching or loading any model."""
    animals = {row[0]: tuple(row) for row in db.execute(
        "SELECT id,name,is_active,intake_date,exit_date FROM animals ORDER BY id")}
    revision = hashlib.sha256(canonical(list(animals.values())).encode())
    matches = {}
    owners = set()
    count = 0
    for photo, _ in inventory(db):
        revision.update(canonical([photo.source, photo.key, photo.animal_id, photo.sha256]).encode())
        count += 1
        owners.add(photo.animal_id)
        if photo.sha256 == digest:
            matches.setdefault(photo.animal_id, photo)
    candidates = []
    for aid, photo in sorted(matches.items()):
        candidates.append({"animal_id": aid, "name": animals[aid][1], "is_active": bool(animals[aid][2]),
                           "score": None, "source": photo.source, "source_key": photo.key,
                           "photo_sha256": digest, "exact_sha256_match": True})
    return revision.hexdigest(), count, len(owners), candidates


def raw_for(db,source,key):
    if source=="primary":
        row=db.execute("SELECT photo_url FROM animals WHERE id=?",(key,)).fetchone()
        if not row:raise HTTPException(404,"找不到動物")
        if row[0]:return decode_data_url(row[0])
        if has_table(db,"bifor_showcase_photos"):
            p=db.execute("SELECT id FROM bifor_showcase_photos WHERE animal_id=? ORDER BY id LIMIT 1",(key,)).fetchone()
            if p:return raw_for(db,"showcase",str(p[0]))
        raise HTTPException(404,"找不到動物照片")
    if source=="showcase":
        if not has_table(db,"bifor_showcase_photos"):raise HTTPException(404,"找不到來源照片")
        row=db.execute("SELECT content,sha256 FROM bifor_showcase_photos WHERE id=?",(key,)).fetchone()
        if not row:raise HTTPException(404,"找不到來源照片")
        if sha(row[0])!=row[1]:raise IndexIncomplete("Source digest mismatch")
        return validate_raw(row[0])
    if source=="animal":
        row=db.execute("SELECT photo_url FROM animals WHERE id=?",(key,)).fetchone()
        if not row or not row[0]:raise HTTPException(404,"找不到動物照片")
        return decode_data_url(row[0])
    if source=="task" and key.startswith("amendment:") and has_table(db,"weekly_amendment_photos"):
        row=db.execute("SELECT storage_key,sha256 FROM weekly_amendment_photos WHERE photo_id=?",(key.split(":",1)[1],)).fetchone()
        if row:
            raw=task_raw(row[0])
            if sha(raw)!=row[1]:raise IndexIncomplete("Amendment photo digest mismatch")
            return raw
    if source=="task" and has_table(db,"task_photos"):
        row=db.execute("SELECT storage_key FROM task_photos WHERE photo_id=?",(key,)).fetchone()
        if row:return task_raw(row[0])
    raise HTTPException(404,"找不到照片")


def preview_photo(raw):
    with Image.open(BytesIO(raw)) as im:
        from PIL import ImageOps
        image=ImageOps.exif_transpose(im).convert("RGB")
        image.thumbnail((240,240))
        out=BytesIO();image.save(out,format="JPEG",quality=75)
    return "data:image/jpeg;base64,"+base64.b64encode(out.getvalue()).decode()


def update_photo(db,aid,url):
    if not url:
        db.execute("DELETE FROM clip_photo_embeddings WHERE source='animal' AND source_key=?",(str(aid),))
        return
    raw=decode_data_url(url)
    photo=PhotoRef("animal",str(aid),aid,sha(raw))
    if cached(db,photo,SPEC) is None:
        store(db,photo,raw,SPEC,embed([raw])[0])


def task_vectors(images):
    """Precompute before any new local/S3 photo side effect; no writes here."""
    if not enabled():return [None]*len(images)
    if not images:return []
    try:return embed(images)
    except (ValueError,OSError,RuntimeError,Error) as exc:raise unavailable(exc) from exc


def store_task_photo(db,pid,aid,raw,vector):
    if vector is not None:
        store(db,PhotoRef("task",pid,aid,sha(raw)),raw,SPEC,vector)


def manager(request):
    if getattr(request.state,"user_id",None)!=1:
        raise HTTPException(403,"僅管理者可檢查重複建檔")
    if not enabled():
        raise HTTPException(503,"CLIP 未啟用，未完成模型檢查")


def unavailable(exc):
    return HTTPException(503,"CLIP 尚未完成模型檢查：模型、圖片或索引無法使用，請重新檢查；未完成本次檢查或資料寫入")


class CheckInput(BaseModel):
    photo_url:str=Field(min_length=1,max_length=MAX_DATA_URL)
    description:str=Field(default="",max_length=1000)


def mount(legacy):
    router=APIRouter(prefix="/api/animals/clip")

    class ConfirmInput(BaseModel):
        check_id:str=Field(pattern=r"^[a-f0-9]{32}$")
        animal:legacy.AnimalInput
        decision:str=Field(pattern="^(new|existing|readmit)$")
        existing_id:int|None=Field(default=None,ge=1)
        reason:str=Field(min_length=1,max_length=500)

    @router.get("/status")
    def status(request:Request):
        if getattr(request.state,"user_id",None)!=1:raise HTTPException(403,"僅管理者可查詢")
        return {"enabled":enabled(),"required":enabled(),
                "model_version":SPEC.model_version if enabled() else None,
                "reason":"研究展示；相似度非個體身分機率，必須人工確認" if enabled() else "CLIP 未啟用"}

    @router.get("/original/{source}/{key}")
    def original(source:str,key:str,request:Request):
        manager(request)
        try:
            with legacy.connect() as db:raw=raw_for(db,source,key)
            with Image.open(BytesIO(raw)) as im:media="image/"+im.format.lower()
            return Response(raw,media_type=media,headers={"Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff"})
        except (ValueError,OSError,IndexIncomplete,Error) as exc:raise unavailable(exc) from exc

    @router.post("/check-preview")
    def check(body:CheckInput,request:Request):
        manager(request)
        try:raw=decode_data_url(body.photo_url)
        except (ValueError,OSError,Error) as exc:raise HTTPException(422,"請上傳有效的本機 JPEG、PNG 或 WebP 圖片；未完成 CLIP 檢查") from exc
        try:
            digest = sha(raw)
            with legacy.connect() as db:
                db.execute("BEGIN")
                revision, photo_count, animal_count, matches = hash_gallery(db, digest)
            mode = "sha256" if matches else "clip_embedding"
            vector = None if matches else embed([raw])[0]
            with legacy.lock,legacy.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                if matches:
                    current, _, _, ranked = hash_gallery(db, digest)
                    if current != revision:
                        raise IndexIncomplete("Gallery changed during check")
                else:
                    refs, revision = snapshot(db,refresh=True)
                    ranked = rank(db,refs,SPEC,vector,digest)
                    photo_count, animal_count = len(refs), len(ranked)
                descriptions, description_revision = description_snapshot(db)
                ranked = add_description_evidence(ranked, body.description, descriptions, exact=bool(matches))
                candidates=[dict(row,photo_preview=preview_photo(raw_for(db,row["source"],row["source_key"]))) for row in ranked[:TOP]]
                cid=uuid4().hex
                db.execute("""INSERT INTO clip_intake_checks(check_id,actor,session_sha,expires,photo_sha,gallery_sha,
                    model_version,preprocess_version,vector_json,candidates_json,check_mode,description_sha,description_revision) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (cid,1,sha(request.headers.get("Authorization","").encode()),time.time()+TTL,digest,revision,
                     SPEC.model_version,SPEC.preprocess_version,canonical(vector),canonical([x["animal_id"] for x in candidates]),mode,
                     sha(description_text(body.description).encode()),description_revision))
            return {"mode":mode,"check_id":cid,"model_version":SPEC.model_version,
                "preprocess_version":SPEC.preprocess_version,"gallery_photos":photo_count,
                "gallery_animals":animal_count,"candidates":candidates,
                "confirmation_required":True,"threshold_validated":False,"changed":False,
                "warning":"找到完全相同的圖片，請人工確認是否為同一隻動物。" if matches else
                          "請人工確認疑似重複候選；相似度不是同一個體的機率。"}
        except (IndexIncomplete,MemoryUnavailable,ValueError,OSError,sqlite3.Error,HTTPException,Error) as exc:
            raise unavailable(exc) from exc

    @router.post("/confirm")
    def confirm(body:ConfirmInput,request:Request):
        manager(request)
        if not body.reason.strip():raise HTTPException(422,"請填寫人工確認理由")
        if body.animal.intake_date>datetime.now(ZoneInfo("Asia/Taipei")).date():raise HTTPException(422,"入所日期不能晚於今日")
        try:raw=decode_data_url(body.animal.photo_url)
        except (ValueError,OSError,Error) as exc:raise HTTPException(422,"確認的照片無效") from exc
        payload=body.model_dump(mode="json")
        # Preserve completed receipts created by old clients without the optional field.
        if payload["animal"].get("description") is None:payload["animal"].pop("description",None)
        receipt=sha(canonical(payload).encode())
        session=sha(request.headers.get("Authorization","").encode())
        try:
            with legacy.lock,legacy.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                row=db.execute("SELECT * FROM clip_intake_checks WHERE check_id=?",(body.check_id,)).fetchone()
                if not row or row["actor"]!=1 or row["session_sha"]!=session:raise HTTPException(409,"檢查不存在或不屬於目前登入，請重新檢查")
                if row["confirmation_sha"]:
                    if row["confirmation_sha"]!=receipt:raise HTTPException(409,"此檢查已被其他決定使用")
                    aid=row["result_id"];changed=False
                else:
                    if row["expires"]<time.time() or row["photo_sha"]!=sha(raw) or row["model_version"]!=SPEC.model_version or row["preprocess_version"]!=SPEC.preprocess_version:
                        raise HTTPException(409,"照片、模型或檢查已變更，請重新檢查")
                    _, current_description_revision = description_snapshot(db)
                    if (row["description_sha"] != sha(description_text(getattr(body.animal,"description",None)).encode())
                            or row["description_revision"] != current_description_revision):
                        raise HTTPException(409,"文字描述或候選資料已變更，請重新檢查")
                    vector = json.loads(row["vector_json"])
                    if row["check_mode"] == "sha256":
                        revision, _, _, matches = hash_gallery(db, row["photo_sha"])
                        if matches and body.decision == "new":
                            match = matches[0]
                            ref = PhotoRef(match["source"], match["source_key"], match["animal_id"], row["photo_sha"])
                            vector = cached(db, ref, SPEC)
                    else:
                        from clip_onnx import WEIGHT_SHA256,digest_file
                        if digest_file(weights())!=WEIGHT_SHA256:raise MemoryUnavailable("CLIP weights changed after review")
                        _,revision=snapshot(db)
                    if revision!=row["gallery_sha"]:raise HTTPException(409,"動物或索引已變更，請重新檢查")
                    if body.decision=="new":
                        if body.existing_id is not None:raise HTTPException(422,"新建不得同時指定既有編號")
                        aid=legacy.insert_animal_in_transaction(db,body.animal)
                        if vector is not None:
                            store(db,PhotoRef("animal",str(aid),aid,sha(raw)),raw,SPEC,vector)
                        changed=True
                    else:
                        aid=body.existing_id
                        if aid not in json.loads(row["candidates_json"]):raise HTTPException(422,"請選擇本次候選動物")
                        animal=db.execute("SELECT is_active FROM animals WHERE id=?",(aid,)).fetchone()
                        if not animal:raise HTTPException(409,"既有動物已變更")
                        if body.decision=="readmit":
                            if animal[0]:raise HTTPException(409,"動物已在所內")
                            legacy.readmit_in_transaction(db,aid,legacy.AnimalReadmitInput(intake_date=body.animal.intake_date))
                            changed=True
                        else:
                            if not animal[0]:raise HTTPException(409,"離所動物應選擇重新入所")
                            changed=False
                    db.execute("UPDATE clip_intake_checks SET confirmation_sha=?,result_id=?,decision=?,reason=?,confirmed_at=? WHERE check_id=?",(receipt,aid,body.decision,body.reason.strip(),time.time(),body.check_id))
            return {"animal_id":aid,"animal":legacy.get_animal(aid),"changed":changed}
        except (IndexIncomplete,MemoryUnavailable,ValueError,OSError,sqlite3.Error,Error) as exc:
            raise unavailable(exc) from exc
    return router


def prepare(destination,model_path):
    """Offline, fresh isolated copy only. Never overwrite or open the live DB."""
    from adoption_only_runtime import provision, is_path, SEED
    from tempfile import TemporaryDirectory
    from clip_onnx import ClipOnnx
    dest=Path(destination).resolve()
    if not is_path(dest) or dest.exists() or dest==SEED.resolve() or dest==Path(os.getenv("SHELTER_DB_PATH","/nonexistent")).resolve():
        raise ValueError("Fresh offline isolated destination required")
    model=ClipOnnx(model_path)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix=".clip-index-",dir=dest.parent) as td:
        tmp=Path(td)/"adoption-only-demo-preparation.sqlite3"
        provision(tmp)
        prepare_index(tmp,model)
        os.link(tmp,dest)  # publish fully committed index only; never overwrite


def prepare_index(dest,model):
    with closing(sqlite3.connect(dest)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE")
            initialize(db)
            batch=[]
            def flush():
                if batch:
                    for (p,raw),v in zip(batch,model.embed([raw for p,raw in batch])):store(db,p,raw,SPEC,v)
                    batch.clear()
            for p,raw in inventory(db):
                batch.append((p,raw))
                if len(batch)==4:flush()
            flush()
            refs,revision=snapshot(db)
            if len(refs)!=240 or db.execute("PRAGMA foreign_key_check").fetchall():raise ValueError("Incomplete initial index")
    print(canonical({"gallery_photos":len(refs),"gallery_sha":revision,"model_version":SPEC.model_version,"preprocess_version":SPEC.preprocess_version}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare",required=True)
    parser.add_argument("--weights",required=True)
    args=parser.parse_args();prepare(args.prepare,args.weights)
