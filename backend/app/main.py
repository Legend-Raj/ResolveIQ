"""
ResolveIQ - Main Application

A smart IT helpdesk solution powered by AI that automatically resolves simple issues
or escalates to specialized human agents with intelligent routing.

Key Features:
- AI-powered chatbot with knowledge base search
- Intelligent ticket classification and priority scoring
- Smart agent routing with workload balancing
- Spam detection and filtering
- Analytics and reporting
- Role-based access control

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
Date: 2026
"""
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session, select

from .config import settings
from .database import init_db, get_session, engine
from .models import Ticket, TicketMessage, User
from .auth import (
    get_current_user,
    require_agent,
    authenticate_user,
    create_access_token,
    seed_default_users,
    LoginRequest,
    Token
)
from .services import (
    SpamDetector,
    TicketClassifier,
    KnowledgeBaseService,
    TicketRouter,
    AnalyticsService
)
from .llm import LLM_AVAILABLE, generate_llm_response

# Initialize FastAPI app
app = FastAPI(
    title="ResolveIQ",
    description="AI-Powered Helpdesk System - Smart ticket management and resolution",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services (lazy loading)
spam_detector = SpamDetector()
ticket_classifier = TicketClassifier()
kb_service = KnowledgeBaseService()


# ============================================================================
# Request/Response Models
# ============================================================================

class ChatRequest(BaseModel):
    """Chat message from employee"""
    message: str


class ChatResponse(BaseModel):
    """Chat response with resolution status"""
    resolved: bool
    reply: str
    confidence: float
    ticket_id: Optional[int] = None
    category: Optional[str] = None
    severity: Optional[str] = None


class TicketUpdate(BaseModel):
    """Ticket update request"""
    status: Optional[str] = None
    category: Optional[str] = None
    severity: Optional[str] = None
    assignee: Optional[str] = None


class MessageCreate(BaseModel):
    """New message for ticket"""
    message: str


# ============================================================================
# Startup Event
# ============================================================================

@app.on_event("startup")
def on_startup():
    """Initialize database and seed default users"""
    init_db()
    with Session(engine) as session:
        seed_default_users(session)
    print("✓ ResolveIQ initialized successfully")
    print(f"✓ Knowledge base loaded: {len(kb_service.kb_entries)} entries")
    print(f"✓ LLM available: {LLM_AVAILABLE}")


# ============================================================================
# Authentication Endpoints
# ============================================================================

@app.post("/api/login", response_model=Token, tags=["Authentication"])
def login(req: LoginRequest, session: Session = Depends(get_session)):
    """
    Authenticate user and return JWT token
    
    Returns token with user role for frontend routing
    """
    user = authenticate_user(session, req.username, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return Token(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        username=user.username
    )


# ============================================================================
# Chat Endpoint (AI-Powered Resolution)
# ============================================================================

@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
def chat(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Process chat message with AI
    
    Flow:
    1. Check for spam
    2. Search knowledge base
    3. Try LLM generation if KB match is weak
    4. Create ticket if cannot auto-resolve
    5. Route ticket to appropriate agent
    """
    message = req.message.strip()
    
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    # Step 1: Spam Detection
    spam_result = spam_detector.detect(message)
    if spam_result["is_spam"]:
        ticket = Ticket(
            reporter=current_user.username,
            message=message,
            status="spam",
            category="spam",
            severity="low",
            is_spam=True,
            assignee=None,
            priority_score=0.0
        )
        session.add(ticket)
        session.commit()
        session.refresh(ticket)
        
        # Add message
        msg_entry = TicketMessage(
            ticket_id=ticket.id,
            sender=current_user.username,
            message=message
        )
        session.add(msg_entry)
        session.commit()
        
        return ChatResponse(
            resolved=False,
            reply="This message has been flagged as spam and moved to the spam folder.",
            confidence=spam_result["confidence"],
            ticket_id=ticket.id,
            category="spam",
            severity="low"
        )
    
    # Step 2: Knowledge Base Search
    kb_match = kb_service.get_best_match(message, threshold=settings.SIMILARITY_THRESHOLD)
    
    if kb_match:
        # High confidence KB match - resolve immediately
        return ChatResponse(
            resolved=True,
            reply=kb_match.content,
            confidence=kb_match.similarity_score,
            category="resolved",
            severity="low"
        )
    
    # Step 3: Try LLM generation with KB context
    kb_results = kb_service.search(message, top_k=2)
    kb_context = "\n\n".join([
        f"{r.title}: {r.content}" for r in kb_results
    ])
    
    llm_response = None
    if LLM_AVAILABLE and kb_context:
        prompt = (
            "You are a helpful IT support assistant. Based on the context below, "
            "answer the user's question directly and concisely in 1-2 sentences. "
            "Use plain natural language. If you cannot confidently resolve the issue, "
            "respond with only the word ESCALATE.\n\n"
            f"Context:\n{kb_context}\n\n"
            f"User question: {message}\n\n"
            f"Your answer (plain language, 1-2 sentences):"
        )
        
        try:
            llm_response = generate_llm_response(prompt, max_length=128)
        except Exception as e:
            print(f"LLM generation failed: {e}")
            llm_response = None
    
    # Check if LLM provided a good answer
    if llm_response:
        llm_upper = llm_response.upper()
        if not any(word in llm_upper for word in ["ESCALATE", "CANNOT", "UNABLE"]):
            return ChatResponse(
                resolved=True,
                reply=llm_response,
                confidence=0.6,
                category="resolved",
                severity="low"
            )
    
    # Step 4: Cannot auto-resolve - Create Ticket
    classification = ticket_classifier.classify(message)
    
    # Step 5: Route to appropriate agent
    router = TicketRouter(session)
    assigned_agent = router.assign_ticket(
        category=classification.category,
        severity=classification.severity,
        priority_score=classification.priority_score
    )
    
    ticket = Ticket(
        reporter=current_user.username,
        message=message,
        status="open",
        category=classification.category,
        severity=classification.severity,
        priority_score=classification.priority_score,
        assignee=assigned_agent,
        is_spam=False
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    
    # Add initial message
    msg_entry = TicketMessage(
        ticket_id=ticket.id,
        sender=current_user.username,
        message=message
    )
    session.add(msg_entry)
    session.commit()
    
    reply = (
        f"I've created a ticket for a human agent to review. "
        f"Ticket ID: {ticket.id}"
    )
    if assigned_agent:
        reply += f" (Assigned to: {assigned_agent})"
    
    return ChatResponse(
        resolved=False,
        reply=reply,
        confidence=classification.confidence,
        ticket_id=ticket.id,
        category=classification.category,
        severity=classification.severity
    )


# ============================================================================
# Ticket Management Endpoints
# ============================================================================

@app.get("/api/tickets", response_model=List[Ticket], tags=["Tickets"])
def list_tickets(
    status: Optional[str] = None,
    assignee: Optional[str] = None,
    is_spam: Optional[bool] = None,
    my_tickets: bool = False,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    List tickets with optional filtering
    
    Agents see all tickets (with filters)
    Employees see only their own tickets
    """
    if current_user.role in ("agent", "admin"):
        statement = select(Ticket)
        
        # Apply filters
        if status:
            statement = statement.where(Ticket.status == status)
        
        if assignee:
            if assignee == "unassigned":
                statement = statement.where(Ticket.assignee == None)
            else:
                statement = statement.where(Ticket.assignee == assignee)
        
        if is_spam is not None:
            statement = statement.where(Ticket.is_spam == is_spam)
        
        if my_tickets:
            statement = statement.where(Ticket.assignee == current_user.username)
    else:
        # Employees see only their tickets
        statement = select(Ticket).where(Ticket.reporter == current_user.username)
        
        if status:
            statement = statement.where(Ticket.status == status)
    
    tickets = session.exec(statement).all()
    return list(tickets)


@app.get("/api/tickets/{ticket_id}", response_model=Ticket, tags=["Tickets"])
def get_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get ticket by ID"""
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Authorization: agents/admins can see all, employees only their own
    if current_user.role not in ("agent", "admin"):
        if ticket.reporter != current_user.username:
            raise HTTPException(status_code=403, detail="Access denied")
    
    return ticket


@app.patch("/api/tickets/{ticket_id}", response_model=Ticket, tags=["Tickets"])
def update_ticket(
    ticket_id: int,
    update_data: TicketUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update ticket (status, category, severity, assignee)
    
    Agents can update all fields
    Employees can only update status of their own tickets
    """
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Authorization
    if current_user.role not in ("agent", "admin"):
        if ticket.reporter != current_user.username:
            raise HTTPException(status_code=403, detail="Access denied")
        # Employees can only update status
        if update_data.status:
            ticket.status = update_data.status
    else:
        # Agents can update everything
        if update_data.status:
            ticket.status = update_data.status
        if update_data.category:
            ticket.category = update_data.category
        if update_data.severity:
            ticket.severity = update_data.severity
        if update_data.assignee is not None:
            ticket.assignee = update_data.assignee
    
    ticket.updated_at = datetime.utcnow()
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    
    return ticket


@app.get("/api/tickets/{ticket_id}/messages", response_model=List[TicketMessage], tags=["Tickets"])
def get_ticket_messages(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get all messages for a ticket"""
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Authorization
    if current_user.role not in ("agent", "admin"):
        if ticket.reporter != current_user.username:
            raise HTTPException(status_code=403, detail="Access denied")
    
    messages = session.exec(
        select(TicketMessage).where(TicketMessage.ticket_id == ticket_id)
    ).all()
    
    return list(messages)


@app.post("/api/tickets/{ticket_id}/messages", response_model=TicketMessage, tags=["Tickets"])
def add_ticket_message(
    ticket_id: int,
    msg_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Add a message to a ticket"""
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Authorization: only reporter or agents can post
    if current_user.role not in ("agent", "admin"):
        if ticket.reporter != current_user.username:
            raise HTTPException(status_code=403, detail="Access denied")
    
    # Create message
    msg = TicketMessage(
        ticket_id=ticket_id,
        sender=current_user.username,
        message=msg_data.message
    )
    session.add(msg)
    
    # Update ticket status
    if ticket.status == "open":
        ticket.status = "in_progress"
    ticket.updated_at = datetime.utcnow()
    session.add(ticket)
    
    session.commit()
    session.refresh(msg)
    
    return msg


# ============================================================================
# Analytics Endpoints
# ============================================================================

@app.get("/api/analytics/dashboard", tags=["Analytics"])
def get_dashboard_analytics(
    current_user: User = Depends(require_agent),
    session: Session = Depends(get_session)
):
    """Get comprehensive dashboard analytics (agents only)"""
    analytics = AnalyticsService(session)
    return analytics.get_dashboard_summary()


@app.get("/api/analytics/volume", tags=["Analytics"])
def get_volume_stats(
    days: int = 7,
    current_user: User = Depends(require_agent),
    session: Session = Depends(get_session)
):
    """Get ticket volume statistics (agents only)"""
    analytics = AnalyticsService(session)
    return analytics.get_ticket_volume_stats(days)


@app.get("/api/analytics/agent-performance", tags=["Analytics"])
def get_agent_performance(
    current_user: User = Depends(require_agent),
    session: Session = Depends(get_session)
):
    """Get agent performance statistics (agents only)"""
    analytics = AnalyticsService(session)
    return analytics.get_agent_performance_stats()


@app.get("/api/analytics/trends", tags=["Analytics"])
def get_trends(
    days: int = 30,
    current_user: User = Depends(require_agent),
    session: Session = Depends(get_session)
):
    """Get ticket trends over time (agents only)"""
    analytics = AnalyticsService(session)
    return analytics.get_ticket_trends(days)


# ============================================================================
# Agent Workload Endpoints
# ============================================================================

@app.get("/api/agents/workload", tags=["Agents"])
def get_agent_workload(
    current_user: User = Depends(require_agent),
    session: Session = Depends(get_session)
):
    """Get current workload for all agents"""
    router = TicketRouter(session)
    return router.get_agent_workload_stats()


# ============================================================================
# Health Check
# ============================================================================

@app.get("/health", tags=["System"])
def health_check():
    """System health check"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "kb_entries": len(kb_service.kb_entries),
        "llm_available": LLM_AVAILABLE
    }


# ============================================================================
# Legacy Endpoints (for backwards compatibility)
# ============================================================================

@app.post("/login", response_model=Token, include_in_schema=False)
def login_legacy(req: LoginRequest, session: Session = Depends(get_session)):
    """Legacy login endpoint (redirects to /api/login)"""
    return login(req, session)


@app.post("/chat", response_model=ChatResponse, include_in_schema=False)
def chat_legacy(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Legacy chat endpoint (redirects to /api/chat)"""
    return chat(req, current_user, session)


@app.get("/tickets", include_in_schema=False)
def list_tickets_legacy(
    status: Optional[str] = None,
    assignee: Optional[str] = None,
    is_spam: Optional[bool] = None,
    my_tickets: bool = False,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Legacy tickets endpoint"""
    return list_tickets(status, assignee, is_spam, my_tickets, current_user, session)


@app.get("/tickets/{ticket_id}", include_in_schema=False)
def get_ticket_legacy(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Legacy get ticket endpoint"""
    return get_ticket(ticket_id, current_user, session)


@app.patch("/tickets/{ticket_id}", include_in_schema=False)
def update_ticket_legacy(
    ticket_id: int,
    patch: dict,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Legacy update ticket endpoint"""
    update_data = TicketUpdate(
        status=patch.get("status"),
        category=patch.get("category"),
        severity=patch.get("severity"),
        assignee=patch.get("assignee")
    )
    return update_ticket(ticket_id, update_data, current_user, session)


@app.get("/tickets/{ticket_id}/messages", include_in_schema=False)
def get_ticket_messages_legacy(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Legacy get messages endpoint"""
    return get_ticket_messages(ticket_id, current_user, session)


@app.post("/tickets/{ticket_id}/messages", include_in_schema=False)
def add_ticket_message_legacy(
    ticket_id: int,
    body: MessageCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Legacy add message endpoint"""
    return add_ticket_message(ticket_id, body, current_user, session)
