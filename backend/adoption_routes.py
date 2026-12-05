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
from low_memory_runtime import enabled as low_memory_enabled, EvictingAdoptionPredictor, MemoryUnavailable
logger=logging.getLogger(__name__)
class RecommendationInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    questionnaire_version:str=Field(min_length=1,max_length=100)
    answers:dict[str,Annotated[StrictInt,Field(ge=1,le=5)]]=Field(min_length=1,max_length=300)
def unavailable():
    raise HTTPException(503,"領養速度問卷或研究模型尚未驗證／啟用；暫不提供領養推薦。")
@lru_cache(maxsize=1)
def load_service(path,manifest_digest):
    from petmatch import PetMatchModel
    return PetMatchModel(path)
@lru_cache(maxsize=1)
def load_speed_service(path,manifest_digest,archive=None,archive_digest=None):
    from adoption_speed import AdoptionSpeedModel
    return AdoptionSpeedModel(path,manifest_digest,archive,archive_digest)
@lru_cache(maxsize=1)
def load_showcase_predictor(archive,digest):
    from adoption_speed import AdoptionSpeedPredictor
    return AdoptionSpeedPredictor(archive,digest)

def service(request):
    if getattr(request.state,"user_id",None)!=1:
        raise HTTPException(403,"僅管理者可使用領養推薦")
    path=os.environ.get("ADOPTION_MODEL_DIR")
    db_path=getattr(request.app.state,"adoption_db_path",None)
    connect=getattr(request.app.state,"adoption_connect",None)
    if os.environ.get("ADOPTION_EXPERIMENTAL_ENABLED")!="1" or not db_path or not connect:unavailable()
    try:
        from adoption_only_runtime import enabled as adoption_only_enabled,is_path as adoption_only_path
        if adoption_only_path(db_path):
            if (not adoption_only_enabled() or os.getenv('ADOPTION_SHOWCASE_ENABLED')!='1'
                    or os.getenv('ADOPTION_SHOWCASE_ISOLATED_ACK')!='1' or not os.getenv('SHELTER_DB_PATH')
                    or Path(os.environ['SHELTER_DB_PATH']).resolve()!=Path(db_path).resolve()):unavailable()
            from bifor_showcase_seed import ARCHIVE, MODEL_SHA, SyntheticShowcaseAdoptionService, validate_showcase
            with connect() as db:validate_showcase(db)
            predictor=EvictingAdoptionPredictor(ARCHIVE,MODEL_SHA) if low_memory_enabled() else load_showcase_predictor(str(ARCHIVE),MODEL_SHA)
            return SyntheticShowcaseAdoptionService(predictor),connect
        if Path(db_path).name.startswith("bifor-demo-showcase-"):
            if (os.getenv('ADOPTION_SHOWCASE_ENABLED')!='1' or os.getenv('ADOPTION_SHOWCASE_ISOLATED_ACK')!='1'
                    or os.getenv('SHELTER_BIFOR_SYNTHETIC_ACK')!='1' or Path(db_path).suffix!='.sqlite3'
                    or not os.getenv('SHELTER_DB_PATH') or Path(os.environ['SHELTER_DB_PATH']).resolve()!=Path(db_path).resolve()):unavailable()
            from bifor_showcase_seed import ARCHIVE, MODEL_SHA, SyntheticShowcaseAdoptionService, validate_showcase
            with connect() as db:validate_showcase(db)
            predictor=EvictingAdoptionPredictor(ARCHIVE,MODEL_SHA) if low_memory_enabled() else load_showcase_predictor(str(ARCHIVE),MODEL_SHA)
            return SyntheticShowcaseAdoptionService(predictor),connect
        if Path(db_path).name.startswith("adoption-showcase-demo-"):
            # Separate opt-in, never a fallback for the historical bundle or normal DB.
            if (os.getenv('ADOPTION_SHOWCASE_ENABLED')!='1' or os.getenv('ADOPTION_SHOWCASE_ISOLATED_ACK')!='1'
                    or Path(db_path).suffix!='.sqlite3' or not os.getenv('SHELTER_DB_PATH')
                    or Path(os.environ['SHELTER_DB_PATH']).resolve()!=Path(db_path).resolve()):unavailable()
            from adoption_showcase import ARCHIVE, MODEL_SHA, ShowcaseAdoptionService, load_reviews
            predictor=load_showcase_predictor(str(ARCHIVE),MODEL_SHA)
            reviews=load_reviews(os.getenv('ADOPTION_SHOWCASE_REVIEW'),os.getenv('ADOPTION_SHOWCASE_REVIEW_SHA256'))
            return ShowcaseAdoptionService(predictor,reviews),connect
        if not path:unavailable()
        path=Path(path).resolve()
        if Path(db_path).name.startswith("adoption-speed-demo-"):
            digest=os.environ.get("ADOPTION_SPEED_MANIFEST_SHA256")
            archive=os.environ.get('ADOPTION_SPEED_MODEL_ARCHIVE')
            archive_digest=os.environ.get('ADOPTION_SPEED_MODEL_ARCHIVE_SHA256')
            instance=load_speed_service(str(path),digest,archive,archive_digest)
            with connect() as db:
                marker=db.execute("SELECT manifest_sha256 FROM adoption_speed_import").fetchone()
                if not marker or marker[0]!=instance.demo_digest:unavailable()
            return instance,connect
        # Legacy isolated PetMatch replay only; never a production fallback.
        if not Path(db_path).name.startswith("petmatch-demo-"):unavailable()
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
    if body.questionnaire_version!=instance.public_questionnaire()["questionnaire_version"]:
        raise HTTPException(409,"問卷版本已變更，請重新載入")
    try:
        with connect() as db:return instance.recommendations(db,body.answers)
    except MemoryUnavailable as exc:
        raise HTTPException(503,'模型記憶體不足或繁忙，請稍後重試',headers={'Retry-After':'5'}) from exc
    except ValueError as exc:
        if str(exc) in ("請回答全部六題","問卷選項無效","Invalid questionnaire"):
            raise HTTPException(422,"問卷答案無效") from None
        logger.exception("Adoption recommendation failed");unavailable()
    except Exception:
        logger.exception("Adoption recommendation failed");unavailable()
