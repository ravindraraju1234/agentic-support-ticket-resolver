from support_ticket_agent.models import (
    SupportTicket,
    ResolutionProposal,
    TicketStatus,
)
from support_ticket_agent.ticket_store import TicketStore
from support_ticket_agent.workflow import TicketWorkflow


def test_ticket_persistence(tmp_path):
    # Use an isolated database for testing
    store = TicketStore(str(tmp_path / "test_tickets.db"))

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

    # Save pending ticket
    store.save(workflow.ticket, workflow.proposal)

    saved_ticket, saved_proposal = store.get(ticket.id)

    assert saved_ticket.status == TicketStatus.PENDING_REVIEW
    assert saved_proposal.likely_cause == "Expired credentials"

    # Simulate review in another session
    restored_workflow = TicketWorkflow(saved_ticket)
    restored_workflow.proposal = saved_proposal

    restored_workflow.review(
        TicketStatus.APPROVED,
        reviewer="reviewer1",
    )

    store.save(restored_workflow.ticket, restored_workflow.proposal)

    # Reload the approved ticket
    final_ticket, final_proposal = store.get(ticket.id)

    assert final_ticket.status == TicketStatus.APPROVED
    assert final_proposal.status == TicketStatus.APPROVED