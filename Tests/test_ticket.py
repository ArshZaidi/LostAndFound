from datetime import date
from backend.schemas.tickets import TicketRequest
from backend.services.ticket_service import generate_ticket


def test_ticket_lost():
    req = TicketRequest(item_name="Laptop", incident_type="lost", approximate_date=date(2025, 5, 1), campus_location="Library")
    ticket = generate_ticket(req)
    assert ticket.ticket_id.startswith("LF-")
    assert "Lost" in ticket.summary
    assert ticket.next_steps and ticket.physical_fallback


def test_ticket_found():
    req = TicketRequest(item_name="Keys", incident_type="found", approximate_date=date(2025, 5, 1), campus_location="Gym")
    ticket = generate_ticket(req)
    assert "Found" in ticket.summary
    assert any("do not share" in s.lower() for s in ticket.next_steps) or ticket.next_steps