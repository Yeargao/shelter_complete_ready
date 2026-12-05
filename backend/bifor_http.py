"""Manager-only, explicitly isolated BIFOR intake research API.

A normal deployment remains unchanged. No automatic identity classification.
Legacy immutable mode requires a rebuild; the synthetic showcase mode writes
photos and vectors transactionally. No production activation.
"""
import base64
import binascii
import hashlib
import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal, Annotated
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, ValidationError
from bifor_gallery import load_gallery, snapshot
from bifor_inference import BiforInference, VerifiedCrop, MAX_IMAGE_BYTES, decode_crop
from bifor_retrieval import retrieve_candidates
from bifor_intake import initialize, record_check, confirm, CheckConflict
from bifor_showcase_index import is_showcase_path, load_index, append_confirmed_photos, preview

from low_memory_runtime import enabled as low_memory_enabled, SegmentedBifor, MemoryUnavailable, validate_crop_budget

log=logging.getLogger(__name__)

def model_for(core,path,digest):
    if low_memory_enabled() and is_showcase_path(core.DB):return SegmentedBifor(digest)
    return load_model(path,digest)

def isolated_enabled(db_path):
    return (os.getenv('SHELTER_BIFOR_ENABLED')=='1'
            and os.getenv('SHELTER_BIFOR_ISOLATED_ACK')=='1'
            and Path(db_path).name.startswith('bifor-demo-')
            and Path(db_path).suffix=='.sqlite3'
            and bool(os.getenv('SHELTER_DB_PATH'))
            and Path(os.environ['SHELTER_DB_PATH']).resolve()==Path(db_path).resolve())

@lru_cache(maxsize=1)
def load_model(path,digest):
    return BiforInference(path,digest)

class CheckInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    request_key: str=Field(min_length=1,max_length=128)
    animal: dict
    photos: list[Annotated[str,Field(min_length=1,max_length=4*((MAX_IMAGE_BYTES+2)//3))]]=Field(min_length=1,max_length=3)
    verified_single_dog: StrictBool
    source_and_permission: str=Field(min_length=1,max_length=1000)

class ConfirmInput(CheckInput):
    check_id: str=Field(min_length=1,max_length=100)
    decision: Literal['new','existing']
    existing_id: StrictInt|None=None
    reason: str=Field(min_length=1,max_length=1000)

def manager(request):
    if getattr(request.state,'user_id',None)!=1:
        raise HTTPException(403,'僅管理者可使用犬隻重複建檔檢查')

def settings(core):
    if not isolated_enabled(core.DB):
        raise HTTPException(503,'犬隻辨識尚未啟用：僅供明確授權的隔離研究資料庫使用')
    if is_showcase_path(core.DB):
        if os.getenv('SHELTER_BIFOR_SYNTHETIC_ACK')!='1':raise HTTPException(503,'合成展示模式尚未確認')
        ckpt=os.getenv('SHELTER_BIFOR_CHECKPOINT');sha=os.getenv('SHELTER_BIFOR_CHECKPOINT_SHA256')
        if not sha or (not ckpt and not low_memory_enabled()):raise HTTPException(503,'尚未設定已驗證權重')
        if low_memory_enabled() and not (os.getenv('SHELTER_BIFOR_ONNX_DIR') and os.getenv('SHELTER_BIFOR_ONNX_MANIFEST_SHA256')):
            raise HTTPException(503,'尚未設定已驗證分段權重')
        return ckpt,sha,None,None
    keys=('SHELTER_BIFOR_CHECKPOINT','SHELTER_BIFOR_CHECKPOINT_SHA256','SHELTER_BIFOR_GALLERY','SHELTER_BIFOR_GALLERY_SHA256')
    values=tuple(os.getenv(k) for k in keys)
    if not all(values):raise HTTPException(503,'尚未設定已驗證權重及犬隻照片索引')
    return values

def material(core,body,user_id):
    if not body.verified_single_dog or not body.source_and_permission.strip():
        raise HTTPException(422,'須由管理者確認每張照片為單犬裁切且有使用權')
    try:
        if set(body.animal)-set(core.AnimalInput.model_fields):
            raise ValueError('unknown animal field')
        animal=core.AnimalInput.model_validate(body.animal)
        if animal.species!='dog' or not animal.name.strip():
            raise ValueError('dog with name required')
        crops=[]; hashes=[]
        for encoded in body.photos:
            raw=base64.b64decode(encoded,validate=True)
            if low_memory_enabled() and is_showcase_path(core.DB):validate_crop_budget(raw)
            crop=VerifiedCrop(raw,user_id)
            decode_crop(crop)
            crops.append(crop);hashes.append(hashlib.sha256(raw).hexdigest())
        if len(set(hashes))!=len(hashes):raise ValueError('duplicate query crops')
        payload={'animal':animal.model_dump(mode='json'),'photo_sha256':hashes,
                 'source_and_permission':body.source_and_permission.strip(),'verified_by':user_id}
        return animal,crops,payload
    except MemoryUnavailable as exc:raise HTTPException(503,'目前記憶體不足，請稍後重試',headers={'Retry-After':'5'}) from exc
    except (ValueError, OSError, binascii.Error, ValidationError) as exc:
        raise HTTPException(422,'犬隻資料或照片格式無效') from exc

def mount(core):
    router=APIRouter(prefix='/api/animals/bifor',tags=['bifor-isolated'])
    @router.get('/status')
    def status(request:Request):
        manager(request)
        try:settings(core)
        except HTTPException as exc:return {'enabled':False,'required':isolated_enabled(core.DB) or is_showcase_path(core.DB),'reason':exc.detail}
        return {'enabled':True,'required':True,'reason':'隔離研究模式；仍須成功執行權重及索引檢查','research_only':True}

    @router.post('/check-preview')
    def check(body:CheckInput,request:Request):
        manager(request)
        ckpt,model_sha,manifest,gallery_sha=settings(core)
        _,crops,payload=material(core,body,request.state.user_id)
        try:
            model=model_for(core,ckpt,model_sha)
            queries=model.embed(crops)
            dynamic=is_showcase_path(core.DB)
            with core.lock,core.connect() as db:
                # A consistent read snapshot; confirmation rechecks this version.
                db.execute('BEGIN')
                gallery=load_index(db,model.spec) if dynamic else load_gallery(manifest,gallery_sha,model_sha)
                if model.spec!=gallery.spec:raise ValueError('model/gallery version mismatch')
                revision,dogs=snapshot(db,gallery)
                candidates=retrieve_candidates(queries,gallery.embeddings,gallery.spec)
                items=[{'animal_id':c.animal_id,'image_id':c.image_id,'photo_sha256':gallery.photo_hashes[c.image_id],
                        'similarity':c.similarity,'name':dogs[c.animal_id]['name'],
                        'is_active':bool(dogs[c.animal_id]['is_active'])} for c in candidates]
                evidence_items=[dict(i) for i in items]
                if dynamic:
                    for i in items:i.update(preview(db,i['image_id'],i['animal_id'],i['photo_sha256']))
                db.commit()
                initialize(db)
                db.commit()
                check_id=record_check(db,user_id=request.state.user_id,request_key=body.request_key,
                    payload=payload,gallery_revision=revision,model_version=gallery.spec.model_version,
                    candidate_ids=[i['animal_id'] for i in items],
                    evidence={'candidates':evidence_items,'query_sha256':payload['photo_sha256'],
                              'source_and_permission':payload['source_and_permission'],
                              'verified_by':request.state.user_id,'gallery_sha256':gallery.digest})
            return {'check_id':check_id,'state':'NEEDS_REVIEW','candidates':items,
                    'model_version':gallery.spec.model_version,'changed':False,'can_confirm_active_existing':dynamic,
                    'warning':'相似度不是同一犬隻機率；必須人工確認，無候選也不代表新個體。'}
        except MemoryUnavailable as exc:raise HTTPException(503,'模型記憶體不足或繁忙，請稍後重試',headers={'Retry-After':'5'}) from exc
        except CheckConflict as exc:raise HTTPException(409,'檢查資料已變更，請重新檢查') from exc
        except Exception as exc:
            log.exception('Isolated BIFOR check unavailable')
            raise HTTPException(503,'重複建檔檢查未完成：權重、照片索引或推論不可用') from exc

    @router.post('/confirm')
    def confirm_check(body:ConfirmInput,request:Request):
        manager(request)
        ckpt,model_sha,manifest,gallery_sha=settings(core)
        animal,crops,payload=material(core,body,request.state.user_id)
        try:
            dynamic=is_showcase_path(core.DB)
            if dynamic:
                model=model_for(core,ckpt,model_sha)
                vectors=model.embed(crops)
                spec=model.spec
            else:
                gallery=load_gallery(manifest,gallery_sha,model_sha)
                spec=gallery.spec
            def revision(db):return snapshot(db,load_index(db,spec) if dynamic else gallery)[0]
            def writer(db,_,existing_id):
                if existing_id is None:
                    animal_id=core.insert_animal_in_transaction(db,animal.model_copy(update={'photo_url':None}) if dynamic else animal)
                else:
                    row=db.execute('SELECT species,is_active FROM animals WHERE id=?',(existing_id,)).fetchone()
                    if not row or row[0]!='dog':raise CheckConflict('Reviewed dog no longer exists')
                    if not (dynamic and row[1]):
                        core.readmit_in_transaction(db,existing_id,core.AnimalReadmitInput(intake_date=animal.intake_date))
                    animal_id=existing_id
                if dynamic:
                    append_confirmed_photos(db,animal_id,crops,vectors,spec,payload['source_and_permission'],request.state.user_id)
                    load_index(db,spec)
                return animal_id
            with core.lock,core.connect() as db:
                initialize(db);db.commit()
                animal_id=confirm(db,user_id=request.state.user_id,check_id=body.check_id,
                    payload=payload,decision=body.decision,existing_id=body.existing_id,reason=body.reason,
                    current_revision=revision,current_model=spec.model_version,write_intake=writer)
            return {'animal_id':animal_id,'state':'CONFIRMED_NEW' if body.decision=='new' else 'CONFIRMED_EXISTING',
                    'animal':core.get_animal(animal_id),
                    'warning':'照片及索引已於同一交易更新。' if dynamic else '新增犬隻後必須重新建立並驗證照片索引，才能繼續檢查。'}
        except HTTPException:raise
        except MemoryUnavailable as exc:raise HTTPException(503,'模型記憶體不足或繁忙，請稍後重試',headers={'Retry-After':'5'}) from exc
        except CheckConflict as exc:raise HTTPException(409,'檢查已失效或候選不符，請重新檢查') from exc
        except ValueError as exc:raise HTTPException(409,'檢查資料、人工確認或索引不符') from exc
        except Exception as exc:
            log.exception('Isolated BIFOR confirmation unavailable')
            raise HTTPException(503,'重複建檔確認未完成') from exc
    return router
