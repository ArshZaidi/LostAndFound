from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter

from backend.config import get_settings
from backend.schemas.common import HealthResponse
from backend.services.ocr_service import _available as ocr_available  # internal probe

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    s = get_settings()
    return HealthResponse(
        status="ok",
        service=s.app_name,
        version=s.app_version,
        timestamp=datetime.now(timezone.utc).isoformat(),
        features={
            "text_matching": True,
            "photo_matching": True,
            "ocr": ocr_available(s),
            "llm_assistant": bool(s.llm_provider and s.llm_api_key and s.llm_model),
        },
    )