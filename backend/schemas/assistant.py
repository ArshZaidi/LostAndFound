from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class SuggestedAction(BaseModel):
    label: str
    endpoint: Optional[str] = None
    payload_hint: Optional[str] = None


class AssistantRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    context: Optional[str] = Field(default=None, max_length=4000)


class AssistantResponse(BaseModel):
    reply: str
    suggested_actions: List[SuggestedAction] = Field(default_factory=list)
    source: str = Field(..., examples=["deterministic", "llm"])