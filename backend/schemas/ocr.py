from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class OCRSignal(BaseModel):
    label: str
    present: bool
    confidence: float = Field(..., ge=0.0, le=1.0)


class OCRResponse(BaseModel):
    demo_verification: bool = True
    engine: str = Field(..., description="Engine used, or 'unavailable'")
    available: bool
    signals: List[OCRSignal] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0)
    notes: List[str] = Field(default_factory=list)
    setup_hint: str | None = Field(
        default=None,
        description="Instructions if OCR engine is unavailable.",
    )