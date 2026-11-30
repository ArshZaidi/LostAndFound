"""Image validation helpers — used by photo matching and OCR."""
from __future__ import annotations

import io
from dataclasses import dataclass

from fastapi import HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from backend.config import Settings


@dataclass
class ValidatedImage:
    content: bytes
    image: Image.Image
    width: int
    height: int
    fmt: str


async def read_and_validate_image(upload: UploadFile, settings: Settings) -> ValidatedImage:
    if not upload or not upload.filename:
        raise HTTPException(status_code=400, detail={
            "code": "missing_file", "message": "An image file is required.",
        })

    content = await upload.read()
    if not content:
        raise HTTPException(status_code=400, detail={
            "code": "empty_file", "message": "Uploaded image is empty.",
        })
    if len(content) > settings.max_image_bytes:
        raise HTTPException(status_code=413, detail={
            "code": "file_too_large",
            "message": f"Image exceeds {settings.max_image_bytes} bytes.",
        })

    try:
        img = Image.open(io.BytesIO(content))
        img.load()
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail={
            "code": "invalid_image", "message": "File is not a recognised image.",
        })

    if img.format not in settings.allowed_image_formats:
        raise HTTPException(status_code=415, detail={
            "code": "unsupported_format",
            "message": f"Format {img.format} not allowed. Allowed: {settings.allowed_image_formats}",
        })

    w, h = img.size
    if w < settings.min_image_dimension or h < settings.min_image_dimension:
        raise HTTPException(status_code=400, detail={
            "code": "image_too_small",
            "message": f"Image must be at least {settings.min_image_dimension}px per side.",
        })
    if w > settings.max_image_dimension or h > settings.max_image_dimension:
        raise HTTPException(status_code=400, detail={
            "code": "image_too_large",
            "message": f"Image must be at most {settings.max_image_dimension}px per side.",
        })

    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    return ValidatedImage(content=content, image=img, width=w, height=h, fmt=str(img.format))