
from fastapi.testclient import TestClient

from support_ticket_agent import api
from support_ticket_agent.models import (
    SupportTicket,
    ResolutionProposal,
    TicketStatus,
)
from support_ticket_agent.ticket_store import TicketStore
from support_ticket_agent.workflow import TicketWorkflow


def test_ticket_review_api(tmp_path, monkeypatch):
    # Isolated test database
    store = TicketStore(str(tmp_path / "test.db"))

    # Make API use the test database
    monkeypatch.setattr(api, "TicketStore", lambda: store)

    # Create a pending ticket
    ticket = SupportTicket(
        description="Power BI refresh failed due to expired credentials"
    )

    proposal = ResolutionProposal(
        ticket_id=ticket.id,
        likely_cause="Expired credentials",
        recommended_steps=["Update credentials"],
    )

    workflow = TicketWorkflow(ticket)
    workflow.submit_proposal(proposal)
    store.save(workflow.ticket, workflow.proposal)

    client = TestClient(api.app)

    # Verify ticket appears in the queue
    response = client.get("/tickets")
    assert response.status_code == 200
    assert len(response.json()["tickets"]) == 1

    # Human approves ticket
    response = client.post(
        f"/tickets/{ticket.id}/review",
        json={
            "decision": "approve",
            "reviewer": "test-reviewer",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Approved"

    # Verify approval persisted in SQLite
    saved_ticket, _ = store.get(ticket.id)
    assert saved_ticket.status == TicketStatus.APPROVED

    # Duplicate approval must fail
    response = client.post(
        f"/tickets/{ticket.id}/review",
        json={
            "decision": "approve",
            "reviewer": "test-reviewer",
        },
    )

    assert response.status_code == 409
