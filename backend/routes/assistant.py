from __future__ import annotations

from fastapi import APIRouter

from backend.config import get_settings
from backend.schemas.assistant import AssistantRequest, AssistantResponse
from backend.services.assistant_service import respond

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/respond", response_model=AssistantResponse)
def respond_endpoint(payload: AssistantRequest) -> AssistantResponse:
    return respond(payload, get_settings())