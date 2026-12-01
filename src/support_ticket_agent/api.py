
from pathlib import Path
from typing import Literal

from fastapi import (
    FastAPI,
    HTTPException,
    Request,
    status,
)
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from .models import TicketStatus
from .ticket_pipeline import process_ticket
from .ticket_store import TicketStore
from .workflow import TicketWorkflow


app = FastAPI(title="Support Ticket Resolver")

BASE_DIR = Path(__file__).resolve().parents[2]

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# -----------------------------
# Request models
# -----------------------------

class TicketRequest(BaseModel):
    description: str = Field(min_length=10)


class ReviewRequest(BaseModel):
    decision: Literal["approve", "reject"]
    reviewer: str = Field(min_length=1)


# -----------------------------
# HTML dashboard
# -----------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


# -----------------------------
# Create ticket
# -----------------------------

@app.post(
    "/tickets",
    status_code=status.HTTP_201_CREATED,
)
async def create_ticket(request: TicketRequest):
    workflow = await process_ticket(request.description)

    return {
        "ticket_id": workflow.ticket.id,
        "status": workflow.ticket.status.value,
        "proposal": workflow.proposal.model_dump(mode="json"),
    }


# -----------------------------
# List all tickets
# IMPORTANT: Must be registered
# before /tickets/{ticket_id}
# -----------------------------

@app.get("/tickets")
def list_tickets():
    store = TicketStore()

    return {
        "tickets": [
            {
                "ticket": ticket.model_dump(mode="json"),
                "proposal": proposal.model_dump(mode="json"),
            }
            for ticket, proposal in store.list_tickets()
        ]
    }


# -----------------------------
# Retrieve one ticket
# -----------------------------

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


# -----------------------------
# Human review
# -----------------------------

@app.post("/tickets/{ticket_id}/review")
def review_ticket(
    ticket_id: str,
    request: ReviewRequest,
):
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

    store.save(
        workflow.ticket,
        workflow.proposal,
    )

    return {
        "ticket_id": workflow.ticket.id,
        "status": workflow.ticket.status.value,
        "reviewed_by": workflow.reviewed_by,
    }
