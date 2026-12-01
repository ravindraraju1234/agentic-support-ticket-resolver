
from .models import (
    ResolutionProposal,
    SupportTicket,
    TicketStatus,
)


class TicketWorkflow:
    def __init__(self, ticket: SupportTicket):
        self.ticket = ticket
        self.proposal: ResolutionProposal | None = None
        self.reviewed_by: str | None = None

    def submit_proposal(
        self,
        proposal: ResolutionProposal,
    ) -> None:
        """Move a new ticket into human review."""

        if self.ticket.status != TicketStatus.NEW:
            raise ValueError("Ticket is not New")

        if proposal.ticket_id != self.ticket.id:
            raise ValueError("Proposal belongs to another ticket")

        if proposal.status != TicketStatus.PENDING_REVIEW:
            raise ValueError("Proposal must be Pending Review")

        self.proposal = proposal
        self.ticket.status = TicketStatus.PENDING_REVIEW

    def review(
        self,
        decision: TicketStatus,
        reviewer: str,
    ) -> None:
        """Allow a human to approve or reject a proposal."""

        if self.ticket.status != TicketStatus.PENDING_REVIEW:
            raise ValueError("Ticket is not awaiting review")

        if decision not in (
            TicketStatus.APPROVED,
            TicketStatus.REJECTED,
        ):
            raise ValueError("Invalid review decision")

        if not reviewer.strip():
            raise ValueError("Reviewer identity is required")

        self.ticket.status = decision
        self.proposal.status = decision
        self.reviewed_by = reviewer.strip()
