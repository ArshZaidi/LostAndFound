from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.config import get_settings
from backend.schemas.matching import PhotoMatchResponse, TextMatchRequest, TextMatchResponse
from backend.services.photo_matching import get_matcher
from backend.services.text_matching import match_text
from backend.utils.images import read_and_validate_image

router = APIRouter(prefix="/matching", tags=["matching"])


@router.post("/text", response_model=TextMatchResponse)
def match_text_endpoint(payload: TextMatchRequest) -> TextMatchResponse:
    response, _ = match_text(payload.lost_item, payload.found_item)
    return response


@router.post("/photo", response_model=PhotoMatchResponse)
async def match_photo_endpoint(
    image_a: UploadFile = File(..., description="Lost item photo"),
    image_b: UploadFile = File(..., description="Found item photo"),
) -> PhotoMatchResponse:
    settings = get_settings()
    try:
        a = await read_and_validate_image(image_a, settings)
        b = await read_and_validate_image(image_b, settings)
    finally:
        await image_a.close()
        await image_b.close()

    matcher = get_matcher()
    return matcher.compare(a.image, b.image)