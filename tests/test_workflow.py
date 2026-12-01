
import pytest

from support_ticket_agent.models import (
    SupportTicket,
    ResolutionProposal,
    TicketStatus,
)
from support_ticket_agent.workflow import TicketWorkflow


@pytest.fixture
def workflow():
    ticket = SupportTicket(
        description="Power BI refresh failed due to expired credentials"
    )

    proposal = ResolutionProposal(
        ticket_id=ticket.id,
        likely_cause="Expired credentials",
        recommended_steps=[
            "Update credentials",
            "Retry refresh",
        ],
        supporting_sources=["powerbi_refresh_credentials.md"],
    )

    return TicketWorkflow(ticket), proposal


def test_approval_requires_pending_review(workflow):
    manager, proposal = workflow

    with pytest.raises(ValueError):
        manager.review(
            TicketStatus.APPROVED,
            reviewer="reviewer1",
        )

    manager.submit_proposal(proposal)
    manager.review(
        TicketStatus.APPROVED,
        reviewer="reviewer1",
    )

    assert manager.ticket.status == TicketStatus.APPROVED
    assert manager.reviewed_by == "reviewer1"


def test_duplicate_review_blocked(workflow):
    manager, proposal = workflow
    manager.submit_proposal(proposal)

    manager.review(
        TicketStatus.APPROVED,
        reviewer="reviewer1",
    )

    with pytest.raises(ValueError):
        manager.review(
            TicketStatus.REJECTED,
            reviewer="reviewer2",
        )


def test_wrong_ticket_proposal_rejected(workflow):
    manager, proposal = workflow
    proposal.ticket_id = "another-ticket"

    with pytest.raises(ValueError):
        manager.submit_proposal(proposal)


def test_missing_reviewer_rejected(workflow):
    manager, proposal = workflow
    manager.submit_proposal(proposal)

    with pytest.raises(ValueError):
        manager.review(
            TicketStatus.APPROVED,
            reviewer="",
        )
