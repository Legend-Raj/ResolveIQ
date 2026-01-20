"""
Database Models

SQLModel-based models for ResolveIQ.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field


class Ticket(SQLModel, table=True):
    """
    Ticket model representing a support request
    
    Lifecycle: open -> in_progress -> pending -> resolved -> closed
    Special status: spam (flagged spam tickets)
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    reporter: str
    message: str
    status: str = "open"  # open, in_progress, pending, resolved, closed, spam
    category: Optional[str] = None  # IT, Network, Hardware, Software
    severity: Optional[str] = None  # low, medium, high, critical
    priority_score: Optional[float] = Field(default=50.0)  # Priority score (0-100)
    assignee: Optional[str] = None  # Agent username assigned to this ticket
    is_spam: bool = False  # Flag for spam tickets
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default=None)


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
