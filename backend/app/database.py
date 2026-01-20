"""
Database Connection and Session Management

Handles database initialization and provides session management utilities.
Uses SQLModel for ORM with SQLite (dev) or PostgreSQL (production).

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
from sqlmodel import SQLModel, Session, create_engine
from .config import settings

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    echo=False  # Set to True for SQL query logging during development
)

def init_db():
    """Initialize database tables"""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Get database session for dependency injection"""
    with Session(engine) as session:
        yield session

