"""Deterministic recovery-ticket generation. No LLM required."""
from __future__ import annotations

import secrets
from datetime import datetime, timezone

from backend.schemas.tickets import TicketRequest, TicketResponse


def _ticket_id() -> str:
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"LF-{today}-{secrets.token_hex(3).upper()}"


def generate_ticket(req: TicketRequest) -> TicketResponse:
    tid = _ticket_id()
    created = datetime.now(timezone.utc).isoformat()

    if req.incident_type == "lost":
        summary = (
            f"Lost '{req.item_name}' near {req.campus_location}, "
            f"around {req.approximate_date.isoformat()}."
        )
        next_steps = [
            "Use the photo and text matching endpoints to search for potential found items.",
            "Post a notice on the campus bulletin or student portal referencing this ticket ID.",
            "Check the campus Lost & Found desk within 48 hours.",
            "If the item is valuable, notify campus security for extra awareness.",
        ]
    else:
        summary = (
            f"Found '{req.item_name}' near {req.campus_location}, "
            f"around {req.approximate_date.isoformat()}."
        )
        next_steps = [
            "Hand the item to the campus Lost & Found desk unless it must be secured first.",
            "Do not share photos of sensitive contents publicly.",
            "Ask claimants to describe distinguishing features (do not rely on photos alone).",
            "Record the handover using this ticket ID for accountability.",
        ]

    physical_fallback = [
        "Visit the campus Lost & Found desk during opening hours.",
        "Bring a photo of the item and any proof of ownership (e.g. receipt).",
        f"Reference ticket ID {tid} when speaking with staff.",
        "If the desk is closed, contact campus security.",
    ]

    return TicketResponse(
        ticket_id=tid,
        incident_type=req.incident_type,
        summary=summary,
        next_steps=next_steps,
        physical_fallback=physical_fallback,
        created_at=created,
    )