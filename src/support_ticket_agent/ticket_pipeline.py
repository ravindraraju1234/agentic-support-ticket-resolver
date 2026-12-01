
import asyncio
import json

from agent_framework import workflow

from .models import SupportTicket, ResolutionProposal, TicketStatus
from .resolution_agent import propose_resolution
from .workflow import TicketWorkflow
from .ticket_store import TicketStore


async def process_ticket(description: str) -> TicketWorkflow:
    """Investigate a ticket and submit a proposal for human review."""

    # 1. Create a new support ticket
    ticket = SupportTicket(description=description)

    # 2. Ask the agent to investigate using MCP and Qdrant
    agent_response = await propose_resolution(ticket.description)

    # 3. Parse and validate the AI-generated JSON
    data = json.loads(agent_response)

    proposal = ResolutionProposal.model_validate({
        **data,
        "ticket_id": ticket.id,
        "status": "Pending Review",
    })

    # 4. Submit the proposal to our human-review workflow
    workflow = TicketWorkflow(ticket)
    workflow.submit_proposal(proposal)
    TicketStore().save(workflow.ticket, workflow.proposal)

    return workflow


async def main():
    workflow = await process_ticket(
        "Power BI refresh failed because credentials expired."
    )

    print("Ticket ID:", workflow.ticket.id)
    # Simulate a human approving the proposal
    # Wait for a human decision
    print("Status:", workflow.ticket.status.value)
    print("Proposal saved. Awaiting human review.")
    
    TicketStore().save(workflow.ticket, workflow.proposal)


if __name__ == "__main__":
    asyncio.run(main())
