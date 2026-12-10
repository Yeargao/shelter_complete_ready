"""Manager-only read-only adoption API; explicit opt-in + isolated DB required."""
import hashlib
import logging
import os
import sqlite3
from functools import lru_cache
from pathlib import Path
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictBool, StrictStr
from typing import Annotated, Literal
router=APIRouter(prefix="/api/adoption",tags=["adoption"])
from low_memory_runtime import enabled as low_memory_enabled, MemoryUnavailable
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

def service(request,*,metadata_only=False):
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
            from bifor_showcase_seed import SCOPE, validate_showcase
            with connect() as db:validate_showcase(db)
            if metadata_only:return {"data_scope":SCOPE,"offline_browse":True},connect
            from offline_adoption import SavedShowcase
            return SavedShowcase(),connect
        if metadata_only or low_memory_enabled() or os.getenv("SHELTER_OFFLINE_ADOPTION_RESEARCH")!="1":unavailable()
        if Path(db_path).name.startswith("bifor-demo-showcase-"):
            if (os.getenv('ADOPTION_SHOWCASE_ENABLED')!='1' or os.getenv('ADOPTION_SHOWCASE_ISOLATED_ACK')!='1'
                    or os.getenv('SHELTER_BIFOR_SYNTHETIC_ACK')!='1' or Path(db_path).suffix!='.sqlite3'
                    or not os.getenv('SHELTER_DB_PATH') or Path(os.environ['SHELTER_DB_PATH']).resolve()!=Path(db_path).resolve()):unavailable()
            from bifor_showcase_seed import ARCHIVE, MODEL_SHA, SyntheticShowcaseAdoptionService, validate_showcase
            with connect() as db:validate_showcase(db)
            predictor=load_showcase_predictor(str(ARCHIVE),MODEL_SHA)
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
@router.get("/analysis/{animal_id}")
def analysis_detail(animal_id: int, request: Request):
    if getattr(request.state, "user_id", None) != 1:
        raise HTTPException(403, "僅管理者可查看領養分析")
    if os.getenv("ADOPTION_EXPERIMENTAL_ENABLED") != "1":
        unavailable()
    from offline_adoption import saved
    from adoption_showcase import FIELDS
    connect = request.app.state.adoption_connect
    with connect() as db:
        db.execute("BEGIN")
        row = db.execute(f"SELECT {','.join(FIELDS)} FROM animals WHERE id=? AND is_active=1",
                         (animal_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "查無在所動物")
        result = saved(db, row)
        fields = ('status', 'reason', 'score', 'raw_margin', 'base_value', 'model_output',
                  'feature_json', 'contributions_json', 'model_version', 'model_sha256',
                  'analyzed_at', 'explanation_scale')
        from clip_intake import raw_for, preview_photo
        from clip_index import IndexIncomplete
        try:
            preview = preview_photo(raw_for(db, 'primary', str(animal_id)))
        except (HTTPException, IndexIncomplete, ValueError, OSError):
            preview = None
        return {'animal': dict(row), 'photo_preview': preview, **{key: result.get(key) for key in fields}}


@router.get("/questionnaire")
def questionnaire(request:Request):
    instance,_=service(request)
    result=instance.public_questionnaire()
    result['visual_browse']=visual_enabled(request,result)
    from offline_adoption import SavedShowcase
    result['offline_browse']=isinstance(instance, SavedShowcase)
    # Real external proposals are disabled pending reconciled shared budget and privacy approval.
    result['criteria_proposal_available']=False
    return result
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

def visual_enabled(request,config):
    from adoption_only_runtime import enabled,is_path
    return bool(enabled() and os.getenv('SHELTER_CLIP_ENABLED')=='1' and low_memory_enabled()
                and is_path(request.app.state.adoption_db_path)
                and config.get("data_scope")=="bifor_synthetic_showcase")

class BrowseFilters(BaseModel):
    """Explicit mandatory current-care facts, not inferred from pictures."""
    model_config=ConfigDict(extra="forbid")
    dewormed:Literal["yes","no"]|None=None
    vaccinated:Literal["yes","no"]|None=None
    sterilized:Literal["yes","no"]|None=None
    health:Literal["healthy","injured"]|None=None
    species:Literal["dog","cat"]|None=None

from adoption_paging import BrowsePage, present_ranked

from adoption_snapshot import STORE, RevisionWatch, SnapshotExpired, SnapshotCapacity, session_key

class BrowseInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    query:str=Field(default="",max_length=180)
    page:BrowsePage|None=None
    snapshot:StrictBool=False
    required_filters:BrowseFilters=Field(default_factory=BrowseFilters)
    criteria_text:str=Field(default="",max_length=180)
    criteria_rewrite:list[Annotated[StrictStr,Field(min_length=1,max_length=180)]]|None=Field(default=None,max_length=16)

class CriteriaPreviewInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    criteria_text:str=Field(max_length=180)
    required_filters:BrowseFilters=Field(default_factory=BrowseFilters)
    allow_external_proposal:StrictBool=False

def _criteria_proposer(request):
    """Deliberately disabled. Tests inject a bounded adapter, never a real paid request.
    Activation requires a separately authorized, privacy-reviewed one-attempt transport
    and atomically reserved reconciled cross-run budget; the local daily quota is insufficient.
    """
    return None

@router.post("/criteria-preview")
def criteria_preview(body:CriteriaPreviewInput,request:Request):
    instance,_=service(request)
    if not visual_enabled(request,instance.public_questionnaire()):
        raise HTTPException(503,"CLIP 領養搜尋未啟用")
    from adoption_priority_policy import preview_required_criteria
    explicit=body.required_filters.model_dump(exclude_none=True)
    try:
        review=preview_required_criteria(body.criteria_text,explicit)
        if review["status"]=="needs_manual" and body.allow_external_proposal:
            adapter=_criteria_proposer(request)
            if adapter is None:
                raise HTTPException(503,"語意提案尚未啟用；請取消外部提案並手動修正")
            review=preview_required_criteria(body.criteria_text,explicit,propose=adapter)
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    except (TimeoutError,OSError,RuntimeError) as exc:
        raise HTTPException(503,"語意提案未完成；請手動修正，不會自動重試") from exc
    return {**review,"changed":False}

@router.post("/browse")
def browse(body:BrowseInput,request:Request):
    """Read-only eligible catalog; CLIP scores only visible profile/source photos.
    All care restrictions remain deterministic. No care/evidence photos exposed.
    """
    instance,connect=service(request)
    from offline_adoption import SavedShowcase
    offline = isinstance(instance, SavedShowcase)
    if not visual_enabled(request,instance.public_questionnaire()) and (body.query.strip() or not offline):
        raise HTTPException(503,"CLIP 領養搜尋未啟用")
    from adoption_priority_policy import QUESTIONS, CARE_RULES, parse_required_criteria, validate_required_rewrite
    from clip_text import prompt,TEXT_VERSION
    from clip_translate import needs_translation,validate_chinese_query,VERSION as TRANSLATION_VERSION
    from clip_release import assets_dir
    from clip_onnx import SPEC
    from clip_query_cache import embedding
    from clip_index import rank,source_photos,PhotoRef,IndexIncomplete
    from clip_intake import decode_data_url,sha,preview_photo,raw_for
    from low_memory_runtime import run_worker
    try:
        explicit=body.required_filters.model_dump(exclude_none=True)
        verified=(parse_required_criteria(body.criteria_text,explicit) if body.criteria_rewrite is None
                  else validate_required_rewrite(body.criteria_text,body.criteria_rewrite,explicit))
        required=BrowseFilters.model_validate(verified).model_dump(exclude_none=True)
        original=validate_chinese_query(body.query.strip())
    except ValueError as exc:raise HTTPException(422,str(exc)) from exc
    if body.snapshot and body.page is None:raise HTTPException(422,"排名快照需要分頁參數")
    translated=bool(original and needs_translation(original))
    if original and not translated:
        try:q=prompt(original)
        except ValueError as exc:raise HTTPException(422,str(exc)) from exc
    else:q=""
    watch=None
    try:
        if body.snapshot:watch=RevisionWatch(request.app.state.adoption_db_path)
        if translated:
            from resource_translation_cache import translated_prompt
            q=translated_prompt(assets_dir(),original,run_worker)
        with connect() as db:
            # Existing service verifies active status, eligibility, clinical facts and
            # model features; permissive care settings are subsequently filterable.
            answers=dict.fromkeys(QUESTIONS,2)
            for field,acceptable,_,question in CARE_RULES:
                if required.get(field)==acceptable:
                    answers[question]=1
            result=instance.recommendations(db,answers,browse=True,visual=bool(q)) if offline else instance.recommendations(db,answers)
            result["recommendations"]=[row for row in result["recommendations"]
                if all(row.get(field)==value for field,value in required.items())]
            candidates={row["animal_id"]:row for row in result["recommendations"]}
            result["matched_count"]=len(candidates)
            result["required_filters"]=required
            result["search_schema_version"]="adoption-search-v1"
            result["llm_fallback_count"]=0
            refs=[];primary={}
            for photo,raw in source_photos(db):
                if photo.animal_id in candidates:
                    refs.append(photo);primary.setdefault(photo.animal_id,photo)
            for aid,url in db.execute("SELECT id,photo_url FROM animals WHERE is_active=1 AND photo_url IS NOT NULL AND trim(photo_url)!='' ORDER BY id"):
                if aid in candidates:
                    raw=decode_data_url(url);photo=PhotoRef("animal",str(aid),aid,sha(raw))
                    refs.append(photo);primary[aid]=photo
            if q and candidates:
                vector=embedding(request.app.state.adoption_db_path,assets_dir(),q,run_worker)
                ranked=rank(db,refs,SPEC,vector,None)
                scores={r["animal_id"]:r for r in ranked}
                if set(scores)!=set(candidates):raise IndexIncomplete("Missing eligible animal visual index")
                for aid,row in candidates.items():
                    match=scores[aid];row["visual_score"]=match["score"]
                    primary[aid]=PhotoRef(match["source"],match["source_key"],aid,match["photo_sha256"])
                result["recommendations"].sort(key=lambda x:(-x["visual_score"],-(x["predicted_adoption_speed"] if x["predicted_adoption_speed"] is not None else -1),x["animal_id"]))
            result.update(changed=False,query=q,translation_model_version=TRANSLATION_VERSION if translated else None,search_mode="clip_text" if q else "offline_analysis" if offline else "xgboost",text_model_version=TEXT_VERSION if q else None)
            if watch is not None:
                owner=session_key(request.headers.get("Authorization",""))
                token=STORE.publish(owner,watch,result,primary)
                try:return STORE.page(token,owner,request.app.state.adoption_db_path,body.page,lambda p:snapshot_photo(db,p))
                except BaseException:
                    STORE.discard(token,owner)
                    raise
            def photo_for(aid):
                photo=primary.get(aid)
                return preview_photo(raw_for(db,photo.source,photo.key)) if photo else None
            present_ranked(result,body.page,photo_for)
        return result
    except SnapshotExpired as exc:
        raise HTTPException(409,"資料已更新，請重新搜尋") from exc
    except SnapshotCapacity as exc:
        raise HTTPException(503,"排名資料超出暫存容量，請縮小搜尋範圍") from exc
    except (MemoryUnavailable,IndexIncomplete,ValueError,OSError,RuntimeError,sqlite3.Error) as exc:
        logger.warning("Adoption browse unavailable: %s",type(exc).__name__)
        raise HTTPException(503,"搜尋模型或索引未完成，請稍後重試；未使用替代搜尋",headers={"Retry-After":"5"}) from exc
    finally:
        if watch is not None and not watch.retained:watch.close()

class SnapshotPageInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    snapshot_id:str=Field(pattern=r"^[a-f0-9]{48}$")
    page:BrowsePage


def snapshot_photo(db,photo):
    from clip_intake import raw_for,sha,preview_photo
    if photo.source not in ("animal","showcase"):
        raise SnapshotExpired("Invalid photo source")
    raw=raw_for(db,photo.source,photo.key)
    if sha(raw)!=photo.sha256:raise SnapshotExpired("Photo changed")
    return preview_photo(raw)

@router.post("/browse-page")
def browse_page(body:SnapshotPageInput,request:Request):
    config,connect=service(request,metadata_only=True)
    if not config.get("offline_browse") and not visual_enabled(request,config):
        raise HTTPException(503,"CLIP 領養搜尋未啟用")
    try:
        with connect() as db:
            db.execute('BEGIN')
            return STORE.page(body.snapshot_id,session_key(request.headers.get("Authorization","")),request.app.state.adoption_db_path,body.page,lambda p:snapshot_photo(db,p))
    except SnapshotExpired as exc:
        raise HTTPException(409,"搜尋結果已失效，請重新搜尋") from exc
    except (ValueError,OSError,RuntimeError,sqlite3.Error) as exc:
        raise HTTPException(503,"縮圖暫時無法載入，請稍後重試",headers={"Retry-After":"5"}) from exc
