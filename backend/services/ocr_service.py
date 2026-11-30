"""Optional OCR. Fails gracefully if pytesseract/tesseract is unavailable.

Never persists the uploaded image. Never returns the raw ID number.
"""
from __future__ import annotations

import io
import re
from typing import List

from PIL import Image

from backend.config import Settings
from backend.schemas.ocr import OCRResponse, OCRSignal

try:
    import pytesseract  # type: ignore
    _PYTESS_AVAILABLE = True
except Exception:  # pragma: no cover
    _PYTESS_AVAILABLE = False


_SETUP_HINT = (
    "Install Tesseract OCR and the Python wrapper: "
    "`pip install pytesseract` and install the `tesseract-ocr` system package. "
    "On Windows, install from https://github.com/UB-Mannheim/tesseract/wiki."
)

_SIGNALS: List[tuple[str, re.Pattern]] = [
    ("has_name_field", re.compile(r"\bname\b", re.I)),
    ("has_id_number_field", re.compile(r"\b(id|no|number|card)\b", re.I)),
    ("has_expiry_field", re.compile(r"\b(exp|expiry|expires|valid)\b", re.I)),
    ("has_photo_region_hint", re.compile(r"\b(photo|picture)\b", re.I)),
    ("has_institution_keyword", re.compile(r"\b(university|college|institute|student)\b", re.I)),
]


def _available(settings: Settings) -> bool:
    if not settings.ocr_enabled or not _PYTESS_AVAILABLE:
        return False
    try:
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False


def run_ocr(image: Image.Image, settings: Settings) -> OCRResponse:
    if not _available(settings):
        return OCRResponse(
            demo_verification=True,
            engine="unavailable",
            available=False,
            signals=[],
            confidence=0.0,
            notes=[
                "OCR engine is not installed or is disabled.",
                "Demo verification only — no identity verification performed.",
            ],
            setup_hint=_SETUP_HINT,
        )

    try:
        text = pytesseract.image_to_string(image, lang=settings.ocr_language)
    except Exception as exc:  # pragma: no cover
        return OCRResponse(
            demo_verification=True,
            engine="pytesseract",
            available=False,
            signals=[],
            confidence=0.0,
            notes=[f"OCR run failed: {type(exc).__name__}."],
            setup_hint=_SETUP_HINT,
        )

    signals = [
        OCRSignal(label=label, present=bool(pattern.search(text)), confidence=1.0 if pattern.search(text) else 0.0)
        for label, pattern in _SIGNALS
    ]
    present = sum(1 for s in signals if s.present)
    confidence = round(present / len(signals), 4) if signals else 0.0

    return OCRResponse(
        demo_verification=True,
        engine="pytesseract",
        available=True,
        signals=signals,
        confidence=confidence,
        notes=[
            "Text is inspected in-memory and discarded immediately.",
            "No ID number, name, or image is persisted or returned.",
            "This is demo verification, not government-grade identity verification.",
        ],
    )