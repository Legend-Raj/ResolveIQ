"""
Application Configuration Module

This module centralizes all configuration settings for ResolveIQ.
Environment variables should be used in production for sensitive data.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
import os
from typing import List

class Settings:
    """Application settings and configuration"""
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "college-project-secret-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./ai_ticketing.db")
    
    # CORS - Allow frontend origins
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ]
    
    # AI Configuration
    KB_PATH: str = os.path.join(os.path.dirname(__file__), "kb.json")
    SIMILARITY_THRESHOLD: float = 0.65
    EMBED_MODEL_NAME: str = "all-MiniLM-L6-v2"
    LLM_MODEL_NAME: str = "google/flan-t5-small"
    
    # Ticket Configuration
    TICKET_STATUSES: List[str] = ["open", "in_progress", "pending", "resolved", "closed", "spam"]
    SEVERITY_LEVELS: List[str] = ["low", "medium", "high", "critical"]
    
    # Agent Specializations
    AGENT_DOMAINS: List[str] = ["IT", "Network", "Hardware", "Software", "General"]
    
    # Spam Detection
    SPAM_KEYWORD_THRESHOLD: int = 2
    SPAM_CAPS_RATIO: float = 0.5
    SPAM_PUNCTUATION_THRESHOLD: int = 3

settings = Settings()

