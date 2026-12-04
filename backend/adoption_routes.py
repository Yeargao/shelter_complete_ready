"""Manager-only read-only adoption API; explicit opt-in + isolated DB required."""
import hashlib
import logging
import os
from functools import lru_cache
from pathlib import Path
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from typing import Annotated
router=APIRouter(prefix="/api/adoption",tags=["adoption"])
logger=logging.getLogger(__name__)
class RecommendationInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    questionnaire_version:str=Field(min_length=1,max_length=100)
    answers:dict[str,Annotated[StrictInt,Field(ge=1,le=5)]]=Field(min_length=1,max_length=300)
def unavailable():
    raise HTTPException(503,"原論文問卷、特徵與相容性映射尚未驗證或研究模型未啟用；暫不提供領養媒合。")
@lru_cache(maxsize=1)
def load_service(path,manifest_digest):
    from adoption_service import AdoptionService
    return AdoptionService(path)
def service(request):
    if getattr(request.state,"user_id",None)!=1:
        raise HTTPException(403,"僅管理者可使用領養媒合")
    path=os.environ.get("ADOPTION_MODEL_DIR")
    db_path=getattr(request.app.state,"adoption_db_path",None)
    connect=getattr(request.app.state,"adoption_connect",None)
    if os.environ.get("ADOPTION_EXPERIMENTAL_ENABLED")!="1" or not path or not db_path or not connect:unavailable()
    if not Path(db_path).name.startswith("manydogs-demo-"):unavailable()
    try:
        with connect() as db:
            if not db.execute("SELECT manifest_sha256 FROM adoption_demo_import").fetchone():unavailable()
        path=Path(path).resolve()
        digest=hashlib.sha256((path/"manifest.json").read_bytes()).hexdigest()
        return load_service(str(path),digest),connect
    except HTTPException:raise
    except Exception:
        logger.exception("Adoption research bundle unavailable");unavailable()
@router.get("/questionnaire")
def questionnaire(request:Request):
    instance,_=service(request)
    return instance.public_questionnaire()
@router.post("/recommendations")
def recommendations(body:RecommendationInput,request:Request):
    instance,connect=service(request)
    if body.questionnaire_version!=instance.questionnaire["version"]:
        raise HTTPException(409,"問卷版本已變更，請重新載入")
    try:
        with connect() as db:return instance.recommendations(db,body.answers)
    except ValueError as exc:
        if str(exc) in ("All 300 answers required; unknown item IDs rejected","人格向量為零，無法計算相似度"):
            raise HTTPException(422,str(exc)) from None
        logger.exception("Adoption recommendation failed");unavailable()
    except Exception:
        logger.exception("Adoption recommendation failed");unavailable()
