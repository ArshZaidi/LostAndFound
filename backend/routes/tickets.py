from __future__ import annotations

from fastapi import APIRouter

from backend.schemas.tickets import TicketRequest, TicketResponse
from backend.services.ticket_service import generate_ticket

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/generate", response_model=TicketResponse)
def generate_ticket_endpoint(payload: TicketRequest) -> TicketResponse:
    return generate_ticket(payload)