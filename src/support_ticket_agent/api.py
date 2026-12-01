
from fastapi import FastAPI, status
from pydantic import BaseModel, Field

from .ticket_pipeline import process_ticket

from typing import Literal

from fastapi import HTTPException

from .models import TicketStatus
from .ticket_store import TicketStore
from .workflow import TicketWorkflow


app = FastAPI(title="Support Ticket Resolver")


class TicketRequest(BaseModel):
    description: str = Field(min_length=10)


@app.post("/tickets", status_code=status.HTTP_201_CREATED)
async def create_ticket(request: TicketRequest):
    workflow = await process_ticket(request.description)

    return {
        "ticket_id": workflow.ticket.id,
        "status": workflow.ticket.status.value,
        "proposal": workflow.proposal.model_dump(),
    }


class ReviewRequest(BaseModel):
    decision: Literal["approve", "reject"]
    reviewer: str = Field(min_length=1)


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    saved = TicketStore().get(ticket_id)

    if saved is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    ticket, proposal = saved

    return {
        "ticket": ticket.model_dump(mode="json"),
        "proposal": proposal.model_dump(mode="json"),
    }


@app.post("/tickets/{ticket_id}/review")
def review_ticket(ticket_id: str, request: ReviewRequest):
    store = TicketStore()
    saved = store.get(ticket_id)

    if saved is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    ticket, proposal = saved

    workflow = TicketWorkflow(ticket)
    workflow.proposal = proposal

    decision = (
        TicketStatus.APPROVED
        if request.decision == "approve"
        else TicketStatus.REJECTED
    )

    try:
        workflow.review(
            decision=decision,
            reviewer=request.reviewer,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    store.save(workflow.ticket, workflow.proposal)

    return {
        "ticket_id": workflow.ticket.id,
        "status": workflow.ticket.status.value,
        "reviewed_by": workflow.reviewed_by,
    }
