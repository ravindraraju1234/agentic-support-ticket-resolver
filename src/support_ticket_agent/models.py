
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class TicketStatus(str, Enum):
    NEW = "New"
    PENDING_REVIEW = "Pending Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    ESCALATED = "Escalated"


class SupportTicket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    description: str = Field(min_length=10)
    status: TicketStatus = TicketStatus.NEW
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ResolutionProposal(BaseModel):
    ticket_id: str
    likely_cause: str
    recommended_steps: list[str]
    supporting_sources: list[str] = Field(default_factory=list)
    requires_escalation: bool = False
    status: TicketStatus = TicketStatus.PENDING_REVIEW
