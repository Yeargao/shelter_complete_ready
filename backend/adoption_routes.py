"""Isolated research-readiness boundary; no database or model side effects."""
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from typing import Annotated

router = APIRouter(prefix="/api/adoption", tags=["adoption"])

class RecommendationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    questionnaire_version: str = Field(min_length=1, max_length=100)
    answers: dict[str, Annotated[StrictInt, Field(ge=1, le=5)]] = Field(min_length=1, max_length=300)

def require_manager(request: Request):
    if getattr(request.state, "user_id", None) != 1:
        raise HTTPException(403, "僅管理者可使用領養媒合")

def unavailable():
    # Never present a substitute model as a reproduction.
    raise HTTPException(503, "原論文問卷、特徵與相容性映射尚未驗證；暫不提供領養媒合。")

@router.get("/questionnaire")
def questionnaire(request: Request):
    require_manager(request)
    unavailable()

@router.post("/recommendations")
def recommendations(body: RecommendationInput, request: Request):
    require_manager(request)
    unavailable()
