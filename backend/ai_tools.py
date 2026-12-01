"""Optional AI tools; no dependency on the shelter's forecasting models."""
from functools import lru_cache
import math
import os
from io import BytesIO
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

MAX_PHOTOS = 80

def cosine(a, b):
    dot = sum(x*y for x,y in zip(a,b))
    norm = math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    return max(-1., min(1., dot/norm)) if norm else 0.

def image_signature(raw):
    from PIL import Image,ImageOps
    import numpy as np
    with Image.open(BytesIO(raw)) as image:
        image=ImageOps.exif_transpose(image).convert('RGB')
        grey=np.asarray(image.convert('L').resize((9,8)),dtype=float)
        bits=(grey[:,1:]>grey[:,:-1]).ravel()
        hsv=np.asarray(image.resize((64,64)).convert('HSV'))
        hist=np.histogramdd(hsv.reshape(-1,3),bins=(12,4,4),range=((0,256),(0,256),(0,256)))[0].ravel()
        hist=(hist/hist.sum()).tolist()
        return bits.tolist(),hist

def visual_score(a,b):
    return .65*(1-sum(x!=y for x,y in zip(a[0],b[0]))/len(a[0]))+.35*cosine(a[1],b[1])

@lru_cache(maxsize=1)
def clip_model(path):
    from transformers import CLIPModel,CLIPProcessor
    model=CLIPModel.from_pretrained(path,local_files_only=True).eval()
    return model,CLIPProcessor.from_pretrained(path,local_files_only=True)

def clip_vector(path,raw):
    import torch
    from PIL import Image
    model,processor=clip_model(path)
    with Image.open(BytesIO(raw)) as image,torch.inference_mode():
        inputs=processor(images=image.convert('RGB'),return_tensors='pt')
        value=model.get_image_features(**inputs)
        if hasattr(value,'pooler_output'):
            value=value.pooler_output
        return value[0].detach().cpu().tolist()

class PhotoInput(BaseModel):
    photo:str=Field(min_length=1,max_length=7000000)

def mount(legacy):
    router=APIRouter(prefix='/api/ai-tools')
    def manager(request):
        if request.state.user_id!=1:
            raise HTTPException(403,'此工具僅管理者可使用')
    @router.get('/quality')
    def quality(request:Request,scope:str='all',animal_id:int|None=None):
        manager(request)
        if scope not in ('all','health','resources'):
            raise HTTPException(422,'無效核對範圍')
        from consistency_audit import refresh,result
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            stats=refresh(db)
            findings=result(db,animal_id) if scope!='resources' else []
        return {'findings':findings,'model_groups':0,'warning':None,**stats}

    @router.post('/photos')
    def photos(body:PhotoInput,request:Request):
        manager(request)
        from care_photos import validate,read
        query=validate(body.photo)
        with legacy.connect() as db:
            stored=[dict(r) for r in db.execute("""SELECT p.photo_id,p.task_id,p.storage_key,p.animal_id,a.name,a.is_active
                FROM task_photos p JOIN animals a ON a.id=p.animal_id ORDER BY p.uploaded_at DESC LIMIT ?""",(MAX_PHOTOS,))]
            animals=[dict(r) for r in db.execute("SELECT id,name,is_active,photo_url FROM animals WHERE photo_url IS NOT NULL AND photo_url!='' ORDER BY id")]
        remote_count=sum(not a['photo_url'].startswith('data:image/') for a in animals)
        path=os.getenv('SHELTER_CLIP_MODEL_DIR','').strip()
        mode='visual_signature'
        warning=None
        signature=image_signature(query)
        vector=None
        if path:
            try:
                vector=clip_vector(path,query)
                mode,warning='clip_embedding',None
            except Exception:
                warning='CLIP 無法使用，已降級為本機影像特徵。'
        results=[]; skipped=0; processed=0
        def compare(raw,item):
            nonlocal processed,skipped
            try:
                # Images are validated and normalized before inference.
                import base64
                raw=validate(base64.b64encode(raw).decode('ascii'))
                score=cosine(vector,clip_vector(path,raw)) if vector is not None else visual_score(signature,image_signature(raw))
                results.append({**item,'score':round(score,4)})
                processed+=1
            except Exception:
                skipped+=1
        for a in animals:
            if processed+skipped>=MAX_PHOTOS:
                break
            url=a['photo_url']
            if not url.startswith('data:image/') or ';base64,' not in url:
                continue
            try:
                raw=validate(url.split(';base64,',1)[1])
            except HTTPException:
                skipped+=1
                continue
            compare(raw,{'animal_id':a['id'],'name':a['name'],'is_active':a['is_active'],'source':'animal','photo_id':None,'task_id':None})
        for row in stored:
            if processed+skipped>=MAX_PHOTOS:
                break
            try:
                raw=read(row.pop('storage_key'))
            except Exception:
                skipped+=1
                continue
            compare(raw,{**row,'source':'task'})
        # Keep the best candidate per animal; score is similarity, not identity probability.
        best={}
        for item in sorted(results,key=lambda r:r['score'],reverse=True):
            best.setdefault(item['animal_id'],item)
        return {'mode':mode,'warning':warning,'results':list(best.values())[:10],
                'processed':processed,'skipped':skipped,'remote_skipped':remote_count,'limit':MAX_PHOTOS}
    return router
