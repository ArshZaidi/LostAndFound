from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from backend.config import get_settings
from backend.schemas.ocr import OCRResponse
from backend.services.ocr_service import run_ocr
from backend.utils.images import read_and_validate_image

router = APIRouter(prefix="/verification", tags=["verification"])


@router.post("/ocr", response_model=OCRResponse)
async def ocr_endpoint(image: UploadFile = File(..., description="ID image")) -> OCRResponse:
    settings = get_settings()
    try:
        validated = await read_and_validate_image(image, settings)
    finally:
        await image.close()
    # Image stays in memory only; never written to disk.
    return run_ocr(validated.image, settings)