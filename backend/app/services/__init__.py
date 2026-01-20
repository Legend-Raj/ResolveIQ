"""
Services Package

Contains business logic and domain services for ResolveIQ.
Services are independent, reusable modules that handle specific functionality.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
from .spam_detector import SpamDetector
from .ticket_classifier import TicketClassifier, ClassificationResult
from .knowledge_base import KnowledgeBaseService, KBMatch
from .ticket_router import TicketRouter
from .analytics import AnalyticsService

__all__ = [
    "SpamDetector",
    "TicketClassifier",
    "ClassificationResult",
    "KnowledgeBaseService",
    "KBMatch",
    "TicketRouter",
    "AnalyticsService",
]

