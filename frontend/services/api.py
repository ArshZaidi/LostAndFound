"""Thin async client for Kanish's FastAPI backend. Stateless. No DB assumptions."""
from __future__ import annotations

from typing import Any

import httpx

from config import BACKEND_BASE_URL, API_TIMEOUT


class APIError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


async def _post(path: str, payload: dict) -> dict:
    url = f"{BACKEND_BASE_URL}{path}"
    try:
        async with httpx.AsyncClient(timeout=API_TIMEOUT) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            return r.json()
    except httpx.TimeoutException as e:
        raise APIError("Backend timed out. Try again.") from e
    except httpx.HTTPStatusError as e:
        body = e.response.text[:200] if e.response is not None else ""
        raise APIError(f"Backend error {e.response.status_code}. {body}".strip(),
                       status=e.response.status_code) from e
    except httpx.HTTPError as e:
        raise APIError("Cannot reach the backend service.") from e


async def health() -> bool:
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{BACKEND_BASE_URL}/api/health")
            return 200 <= r.status_code < 300
    except Exception:
        return False


async def text_match(query: str, listing: dict) -> dict:
    return await _post("/api/matching/text", {"query": query, "listing": listing})


async def photo_match(image_a: str, image_b: str) -> dict:
    return await _post("/api/matching/photo", {"image_a": image_a, "image_b": image_b})


async def ocr_verify(image: str, kind: str = "student_id") -> dict:
    return await _post("/api/verification/ocr", {"image": image, "kind": kind})


async def generate_ticket(payload: dict) -> dict:
    return await _post("/api/tickets/generate", payload)


async def assistant_respond(messages: list[dict], context: dict) -> dict:
    return await _post("/api/assistant/respond", {"messages": messages, "context": context})