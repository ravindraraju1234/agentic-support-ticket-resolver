
import pytest

from support_ticket_agent.models import (
    SupportTicket,
    ResolutionProposal,
    TicketStatus,
)
from support_ticket_agent.workflow import TicketWorkflow


def test_ticket_cannot_be_approved_without_proposal():
    ticket = SupportTicket(
        description="Power BI refresh failed due to expired credentials"
    )

    workflow = TicketWorkflow(ticket)

    with pytest.raises(ValueError, match="not awaiting review"):
        workflow.review(
            decision=TicketStatus.APPROVED,
            reviewer="reviewer1",
        )

    assert ticket.status == TicketStatus.NEW


def test_ticket_can_be_approved_after_proposal():
    ticket = SupportTicket(
        description="Power BI refresh failed due to expired credentials"
    )

    proposal = ResolutionProposal(
        ticket_id=ticket.id,
        likely_cause="Expired credentials",
        recommended_steps=["Update credentials", "Retry refresh"],
        supporting_sources=["powerbi_refresh_credentials.md"],
    )

    workflow = TicketWorkflow(ticket)
    workflow.submit_proposal(proposal)

    assert ticket.status == TicketStatus.PENDING_REVIEW

    workflow.review(
        decision=TicketStatus.APPROVED,
        reviewer="reviewer1",
    )

    assert ticket.status == TicketStatus.APPROVED
    assert workflow.reviewed_by == "reviewer1"


def test_duplicate_approval_is_blocked():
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
    workflow.review(TicketStatus.APPROVED, reviewer="reviewer1")

    with pytest.raises(ValueError, match="not awaiting review"):
        workflow.review(TicketStatus.APPROVED, reviewer="reviewer2")
