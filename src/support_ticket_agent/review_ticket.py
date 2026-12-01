
import sys

from .models import TicketStatus
from .ticket_store import TicketStore
from .workflow import TicketWorkflow


def main():
    if len(sys.argv) != 2:
        print("Usage: python -m support_ticket_agent.review_ticket <ticket_id>")
        return

    ticket_id = sys.argv[1]
    store = TicketStore()

    saved = store.get(ticket_id)

    if saved is None:
        print("Ticket not found.")
        return

    ticket, proposal = saved

    print("\nTicket:", ticket.id)
    print("Description:", ticket.description)
    print("Status:", ticket.status.value)
    print("Likely cause:", proposal.likely_cause)
    print("Recommended steps:", proposal.recommended_steps)
    print("Sources:", proposal.supporting_sources)

    if ticket.status != TicketStatus.PENDING_REVIEW:
        print("Ticket is not pending review.")
        return

    decision = input("\nApprove this resolution? (yes/no): ").strip().lower()

    if decision not in ("yes", "no"):
        print("Invalid decision. Ticket remains Pending Review.")
        return

    workflow = TicketWorkflow(ticket)
    workflow.proposal = proposal

    status = (
        TicketStatus.APPROVED
        if decision == "yes"
        else TicketStatus.REJECTED
    )

    workflow.review(status, reviewer="human-reviewer")

    store.save(workflow.ticket, workflow.proposal)

    print("Final status:", workflow.ticket.status.value)


if __name__ == "__main__":
    main()
