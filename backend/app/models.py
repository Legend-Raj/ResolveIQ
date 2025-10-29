from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field


class Ticket(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    reporter: str
    message: str
    status: str = "open"
    category: Optional[str] = None
    severity: Optional[str] = None
    assignee: Optional[str] = None  # Agent username assigned to this ticket
    is_spam: bool = False  # Flag for spam tickets
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


class TicketMessage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_id: int = Field(foreign_key="ticket.id")
    sender: str
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class User(SQLModel, table=True):
    username: str = Field(primary_key=True)
    hashed_password: str
    role: str = Field(default="employee")  # employee | agent | admin
    full_name: Optional[str] = None
    disabled: bool = False
    domain: Optional[str] = None  # For agents: IT, Software, Hardware, Network, etc.
