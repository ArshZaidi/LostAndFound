from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

MAX_TEXT = 4000
MAX_TAG = 64


def _clean_tags(tags: Optional[List[str]]) -> List[str]:
    if not tags:
        return []
    cleaned: List[str] = []
    for t in tags:
        if not isinstance(t, str):
            continue
        t = t.strip().lower()
        if t and len(t) <= MAX_TAG and t not in cleaned:
            cleaned.append(t)
    return cleaned


class ItemInput(BaseModel):
    description: str = Field(..., min_length=1, max_length=MAX_TEXT)
    category: Optional[str] = Field(default=None, max_length=128)
    tags: List[str] = Field(default_factory=list)
    location: Optional[str] = Field(default=None, max_length=256)

    @field_validator("tags")
    @classmethod
    def _norm_tags(cls, v: List[str]) -> List[str]:
        return _clean_tags(v)

    @field_validator("description")
    @classmethod
    def _strip_description(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("description must not be blank")
        return v


class TextMatchRequest(BaseModel):
    lost_item: ItemInput
    found_item: ItemInput
    max_candidates: int = Field(default=1, ge=1, le=10)


class MatchCandidate(BaseModel):
    score: float = Field(..., ge=0.0, le=1.0, examples=[0.62])
    confidence: str = Field(..., examples=["medium"], description="low|medium|high — heuristic band")
    reasons: List[str] = Field(default_factory=list)
    caveat: str = Field(
        default="Scores indicate textual/visual similarity only and are not proof of ownership."
    )


class TextMatchResponse(BaseModel):
    candidates: List[MatchCandidate]
    breakdown: dict[str, float] = Field(
        default_factory=dict,
        description="Per-signal weighted contributions used to build the score.",
    )
    method: str = Field(default="weighted_local_v1")


class PhotoMatchResponse(BaseModel):
    similarity: float = Field(..., ge=0.0, le=1.0)
    confidence: str
    components: dict[str, float] = Field(default_factory=dict)
    reasons: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    method: str = Field(default="cv_histogram_orb_v1")