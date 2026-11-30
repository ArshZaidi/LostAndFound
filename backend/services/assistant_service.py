"""Deterministic assistant with optional LLM augmentation.

Never hardcodes secrets. Falls back deterministically when no provider is configured.
"""
from __future__ import annotations

import logging
from typing import List, Optional

from backend.config import Settings
from backend.schemas.assistant import AssistantRequest, AssistantResponse, SuggestedAction

logger = logging.getLogger(__name__)

_BASE_ACTIONS = [
    SuggestedAction(label="Match lost & found text", endpoint="/api/matching/text"),
    SuggestedAction(label="Compare photos", endpoint="/api/matching/photo"),
    SuggestedAction(label="Generate recovery ticket", endpoint="/api/tickets/generate"),
    SuggestedAction(label="Run demo ID check", endpoint="/api/verification/ocr"),
]


def _deterministic(req: AssistantRequest) -> AssistantResponse:
    msg = req.message.lower()
    reply_parts: List[str] = []
    actions: List[SuggestedAction] = []

    if any(k in msg for k in ("lost", "missing", "misplaced")):
        reply_parts.append(
            "Sorry to hear that. Start by describing your item and comparing it against "
            "recent found listings using the text and photo matching endpoints."
        )
        actions.extend([_BASE_ACTIONS[0], _BASE_ACTIONS[1]])
    if any(k in msg for k in ("found", "picked up")):
        reply_parts.append(
            "Thanks for turning it in. Please avoid posting sensitive contents. "
            "Use the ticket generator to log the handover to the Lost & Found desk."
        )
        actions.append(_BASE_ACTIONS[2])
    if any(k in msg for k in ("verify", "id", "proof", "owner")):
        reply_parts.append(
            "We offer a demo verification check, but final ownership verification "
            "must happen physically at the Lost & Found desk."
        )
        actions.append(_BASE_ACTIONS[3])

    if not reply_parts:
        reply_parts.append(
            "I can help you report a lost or found item, compare photos, generate a "
            "recovery ticket, or run a demo verification check. What would you like to do?"
        )
        actions = _BASE_ACTIONS[:]

    return AssistantResponse(
        reply=" ".join(reply_parts),
        suggested_actions=actions,
        source="deterministic",
    )


def _llm_available(settings: Settings) -> bool:
    return bool(settings.llm_provider and settings.llm_api_key and settings.llm_model)


def _call_llm(req: AssistantRequest, settings: Settings) -> Optional[AssistantResponse]:
    """Optional OpenAI-compatible call. Uses only env-provided secrets."""
    try:
        import httpx

        base = settings.llm_base_url or "https://api.openai.com/v1"
        url = f"{base.rstrip('/')}/chat/completions"
        system = (
            "You are the campus Lost & Found assistant. Be concise, never claim identity "
            "verification, and never ask for full ID numbers. Suggest using the API's "
            "matching, ticket, and verification endpoints."
        )
        messages = [{"role": "system", "content": system}]
        if req.context:
            messages.append({"role": "system", "content": f"Context: {req.context}"})
        messages.append({"role": "user", "content": req.message})

        resp = httpx.post(
            url,
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            json={"model": settings.llm_model, "messages": messages, "temperature": 0.2},
            timeout=settings.llm_timeout_seconds,
        )
        resp.raise_for_status()
        data = resp.json()
        text = data["choices"][0]["message"]["content"].strip()
        return AssistantResponse(
            reply=text,
            suggested_actions=_BASE_ACTIONS[:],
            source="llm",
        )
    except Exception as exc:  # pragma: no cover
        logger.warning("LLM call failed: %s", type(exc).__name__, extra={"extra_fields": {"error": str(exc)}})
        return None


def respond(req: AssistantRequest, settings: Settings) -> AssistantResponse:
    if _llm_available(settings):
        result = _call_llm(req, settings)
        if result is not None:
            return result
    return _deterministic(req)