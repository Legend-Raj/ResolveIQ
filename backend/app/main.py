import json
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
# using hashlib for simple prototype password hashing
from jose import JWTError, jwt
import hashlib
import numpy as np
import re
import math
from collections import Counter

# Try to use sentence-transformers if available; otherwise fall back to TF-IDF
EMBEDDING_AVAILABLE = False
try:
    from sentence_transformers import SentenceTransformer
    EMBEDDING_AVAILABLE = True
except Exception:
    EMBEDDING_AVAILABLE = False
from sqlmodel import SQLModel, Session, create_engine, select
from .models import Ticket, TicketMessage, User
from .llm import LLM_AVAILABLE, generate_llm_response

# Auth settings
SECRET_KEY = "change-me-please-use-env"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

def _sha256_hash(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()
pwd_context = None
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    resolved: bool
    reply: str
    confidence: float
    ticket_id: int = None


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenData(BaseModel):
    username: Optional[str] = None


app = FastAPI(title="AI Chatbot Ticketing MVP")

# Allow frontend running on localhost:3000 to call API during development
app.add_middleware(
    CORSMiddleware,
    # allow common local dev ports (3000 for python http.server, 5173+ for Vite)
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
import logging

# Load KB (path relative to this file)
kb_path = os.path.join(os.path.dirname(__file__), "kb.json")
with open(kb_path, "r", encoding="utf-8") as f:
    raw_kb = json.load(f)

# Normalize KB: dedupe by title (case-insensitive) and collapse repeated lines inside each entry
KB = []
seen_titles = set()
for item in raw_kb:
    title = (item.get("title") or "").strip()
    if not title:
        continue
    key = title.lower()
    if key in seen_titles:
        continue
    seen_titles.add(key)
    content = (item.get("content") or "").strip()
    # collapse consecutive identical lines in content
    lines = content.splitlines()
    if lines:
        new_lines = [lines[0]]
        for ln in lines[1:]:
            if ln.strip() != new_lines[-1].strip():
                new_lines.append(ln)
        content = "\n".join(new_lines).strip()
    KB.append({"id": item.get("id"), "title": title, "content": content, "tags": item.get("tags", [])})

KB_texts = [item["content"] for item in KB]
KB_titles = [item["title"] for item in KB]


def normalize_repeated_content(text: str) -> str:
    """Collapse obvious repeated chunks and consecutive identical lines to reduce KB echo/repetition.

    This is a lightweight sanitizer used only for dev to avoid the model repeating KB entries
    verbatim multiple times when the KB or user input contains duplicated content.
    """
    if not text:
        return text
    s = text
    
    # First pass: remove "KB:" prefix patterns that the model sometimes echoes from the prompt
    s = re.sub(r'\bKB:\s*', '', s, flags=re.IGNORECASE)
    
    # collapse consecutive identical lines
    lines = s.splitlines()
    if lines:
        new_lines = [lines[0]]
        for ln in lines[1:]:
            if ln.strip() != new_lines[-1].strip():
                new_lines.append(ln)
        s = "\n".join(new_lines)

    # collapse repeated occurrences of full KB snippets and titles (case-insensitive)
    # Check both KB_texts and KB_titles to catch all repetitions
    for kb in KB_texts + KB_titles:
        if not kb or len(kb) < 10:  # skip very short strings
            continue
        try:
            # Match the KB content repeated multiple times with optional whitespace
            # Use word boundaries where possible to avoid partial matches
            escaped = re.escape(kb)
            # Pattern: KB content appears 2+ times consecutively
            pattern = re.compile(r'(' + escaped + r')(?:\s*\1)+', flags=re.IGNORECASE | re.DOTALL)
            s = pattern.sub(r'\1', s)
        except re.error:
            pass

    # Aggressive deduplication: find any sentence/phrase repeated 2+ times in a row
    # Split on sentence boundaries and collapse identical consecutive sentences
    sentences = re.split(r'([.!?]\s+)', s)
    if len(sentences) > 1:
        clean_sents = []
        i = 0
        while i < len(sentences):
            sent = sentences[i]
            # count how many times this sentence repeats
            count = 1
            while i + count < len(sentences) and sentences[i + count].strip() == sent.strip():
                count += 1
            clean_sents.append(sent)
            i += count
        s = ''.join(clean_sents)

    # reduce many blank lines
    s = re.sub(r"\n{3,}", "\n\n", s)
    # trim long repeated whitespace
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()

if EMBEDDING_AVAILABLE:
    try:
        EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
        embed_model = SentenceTransformer(EMBED_MODEL_NAME)
        KB_embeddings = embed_model.encode(KB_texts, convert_to_numpy=True)
        # normalize embeddings
        KB_embeddings = KB_embeddings / np.linalg.norm(KB_embeddings, axis=1, keepdims=True)
    except Exception:
        # if model load fails, fall back to TF-IDF
        EMBEDDING_AVAILABLE = False

if not EMBEDDING_AVAILABLE:
    # build a lightweight TF-IDF implementation for small KB to avoid heavy deps
    def tokenize(text: str):
        return re.findall(r"\w+", text.lower())

    N = len(KB_texts)
    df = Counter()
    kb_tokens = []
    for doc in KB_texts:
        toks = set(tokenize(doc))
        kb_tokens.append(tokenize(doc))
        for t in toks:
            df[t] += 1

    idf = {t: math.log((N + 1) / (df[t] + 1)) + 1 for t in df}

    def tfidf_vector(tokens):
        tf = Counter(tokens)
        vec = {}
        for t, f in tf.items():
            vec[t] = (f / len(tokens)) * idf.get(t, math.log(N + 1))
        return vec

    KB_tfidf = [tfidf_vector(tokens) for tokens in kb_tokens]
    KB_norms = [math.sqrt(sum(v * v for v in vec.values())) if vec else 1.0 for vec in KB_tfidf]

# Simple SQLite DB for tickets (dev)
engine = create_engine("sqlite:///./chatbot_tickets.db")
SQLModel.metadata.create_all(engine)


def verify_password(plain_password, hashed_password):
    return _sha256_hash(plain_password) == hashed_password


def get_password_hash(password):
    return _sha256_hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_user(username: str):
    with Session(engine) as session:
        return session.get(User, username)


def authenticate_user(username: str, password: str):
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_default_users():
    # seed default users and specialized agents if not present
    with Session(engine) as session:
        # Employee
        u = session.get(User, "employee_1")
        if not u:
            user = User(username="employee_1", hashed_password=get_password_hash("password"), role="employee", full_name="Employee One")
            session.add(user)
        
        # General agent (existing)
        a = session.get(User, "agent_john")
        if not a:
            agent = User(username="agent_john", hashed_password=get_password_hash("password"), role="agent", full_name="Agent John", domain="General")
            session.add(agent)
        
        # Specialized agents for different domains
        it_agent = session.get(User, "agent_it")
        if not it_agent:
            session.add(User(username="agent_it", hashed_password=get_password_hash("password"), role="agent", full_name="IT Support Agent", domain="IT"))
        
        sw_agent = session.get(User, "agent_software")
        if not sw_agent:
            session.add(User(username="agent_software", hashed_password=get_password_hash("password"), role="agent", full_name="Software Agent", domain="Software"))
        
        hw_agent = session.get(User, "agent_hardware")
        if not hw_agent:
            session.add(User(username="agent_hardware", hashed_password=get_password_hash("password"), role="agent", full_name="Hardware Agent", domain="Hardware"))
        
        net_agent = session.get(User, "agent_network")
        if not net_agent:
            session.add(User(username="agent_network", hashed_password=get_password_hash("password"), role="agent", full_name="Network Agent", domain="Network"))
        
        session.commit()


create_default_users()

logger = logging.getLogger("backend.main")
logger.addHandler(logging.NullHandler())


def detect_spam(message: str) -> bool:
    """Simple spam detection using keyword matching and heuristics.
    
    Returns True if message appears to be spam.
    """
    msg_lower = message.lower()
    
    # Spam keywords
    spam_keywords = [
        'click here', 'buy now', 'limited time', 'act now', 'winner', 'congratulations',
        'free money', 'nigerian prince', 'inheritance', 'lottery', 'casino',
        'viagra', 'pills', 'weight loss', 'make money fast', 'work from home',
        'investment opportunity', 'bitcoin', 'crypto giveaway', 'double your money',
        'risk free', 'no obligation', 'cancel anytime', 'as seen on',
        'this is not spam', 'click below', 'subscribe now', 'unsubscribe'
    ]
    
    # Check for spam keywords
    spam_count = sum(1 for kw in spam_keywords if kw in msg_lower)
    if spam_count >= 2:
        return True
    
    # Check for excessive caps (more than 50% uppercase)
    if len(message) > 10:
        caps_ratio = sum(1 for c in message if c.isupper()) / len(message)
        if caps_ratio > 0.5:
            return True
    
    # Check for excessive punctuation
    punct_count = sum(1 for c in message if c in '!?')
    if punct_count > 3:
        return True
    
    # Check for very short messages that look like spam
    if len(message.strip()) < 5 and any(kw in msg_lower for kw in ['buy', 'win', 'free']):
        return True
    
    return False


def assign_ticket_to_agent(category: str, severity: str) -> Optional[str]:
    """Smart routing: assign ticket to appropriate agent based on category/domain.
    
    Returns agent username if match found, None otherwise.
    """
    # Domain mapping based on category
    domain_map = {
        'password': 'IT',
        'network': 'Network',
        'vpn': 'Network',
        'wifi': 'Network',
        'hardware': 'Hardware',
        'software': 'Software',
        'email': 'IT',
        'printer': 'Hardware',
        'laptop': 'Hardware',
        'desktop': 'Hardware',
        'server': 'IT',
        'database': 'Software',
        'application': 'Software',
    }
    
    target_domain = domain_map.get(category)
    
    if not target_domain:
        # No specific domain, assign to general agent
        return "agent_john"
    
    # Find agent with matching domain
    with Session(engine) as session:
        statement = select(User).where(User.role == "agent").where(User.domain == target_domain)
        agent = session.exec(statement).first()
        
        if agent:
            return agent.username
        
        # Fallback to general agent if no specialist found
        return "agent_john"


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user(username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


def require_agent(current_user: User = Depends(get_current_user)):
    if current_user.role not in ("agent", "admin"):
        raise HTTPException(status_code=403, detail="Agent access required")
    return current_user


@app.post("/login", response_model=Token)
def login(req: LoginRequest):
    user = authenticate_user(req.username, req.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role, "username": user.username}



@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, current_user: User = Depends(get_current_user)):
    msg = req.message
    
    # Spam detection
    is_spam = detect_spam(msg)
    if is_spam:
        # Create spam ticket immediately without trying to resolve
        reporter = current_user.username if current_user else "anonymous"
        ticket = Ticket(
            reporter=reporter, 
            message=msg, 
            status="spam", 
            category="spam", 
            severity="low",
            is_spam=True,
            assignee=None  # Spam tickets don't get assigned
        )
        with Session(engine) as session:
            session.add(ticket)
            session.commit()
            session.refresh(ticket)
            ticket_id = ticket.id
            
            msg_entry = TicketMessage(ticket_id=ticket_id, sender=reporter, message=msg)
            session.add(msg_entry)
            session.commit()
        
        return ChatResponse(
            resolved=False, 
            reply="This message has been flagged as spam and moved to the spam folder.",
            confidence=0.0,
            ticket_id=ticket_id
        )

    # compute similarity against KB (embeddings if available, otherwise TF-IDF)
    if EMBEDDING_AVAILABLE:
        q_emb = embed_model.encode([msg], convert_to_numpy=True)
        q_emb = q_emb / np.linalg.norm(q_emb, axis=1, keepdims=True)
        sims = (KB_embeddings @ q_emb.T).squeeze()
        best_idx = int(np.argmax(sims))
        best_score = float(sims[best_idx])
    else:
        q_tokens = tokenize(msg)
        q_vec = tfidf_vector(q_tokens)
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) if q_vec else 1.0
        sims = []
        for i, kb_vec in enumerate(KB_tfidf):
            dot = 0.0
            for t, val in q_vec.items():
                dot += val * kb_vec.get(t, 0.0)
            denom = (q_norm * KB_norms[i]) if (q_norm and KB_norms[i]) else 1.0
            sims.append(dot / denom)
        sims = np.array(sims)
        best_idx = int(np.argmax(sims))
        best_score = float(sims[best_idx])

    THRESHOLD = 0.65
    if best_score >= THRESHOLD:
        reply = KB_texts[best_idx]
        return ChatResponse(resolved=True, reply=reply, confidence=best_score)

    # Enhanced category/severity detection for smart routing
    msg_l = msg.lower()
    category = None
    severity = "medium"
    
    # More comprehensive category detection
    if "password" in msg_l or "reset" in msg_l or "login" in msg_l or "account" in msg_l:
        category = "password"
        severity = "low"
    elif "vpn" in msg_l:
        category = "vpn"
        severity = "medium"
    elif "network" in msg_l or "wifi" in msg_l or "internet" in msg_l or "connection" in msg_l:
        category = "network"
        severity = "medium"
    elif "laptop" in msg_l or "desktop" in msg_l or "computer" in msg_l or "mouse" in msg_l or "keyboard" in msg_l:
        category = "hardware"
        severity = "medium"
    elif "printer" in msg_l or "print" in msg_l:
        category = "printer"
        severity = "low"
    elif "smoke" in msg_l or "overheat" in msg_l or "fire" in msg_l or "burning" in msg_l:
        category = "hardware"
        severity = "high"
    elif "software" in msg_l or "application" in msg_l or "app" in msg_l or "install" in msg_l:
        category = "software"
        severity = "medium"
    elif "email" in msg_l or "outlook" in msg_l or "mail" in msg_l:
        category = "email"
        severity = "medium"
    elif "server" in msg_l or "database" in msg_l:
        category = "server"
        severity = "high"

    reporter = current_user.username if current_user else "anonymous"

    # Build a small RAG prompt from top-2 unique KB snippets
    try:
        topk = list(np.argsort(sims)[::-1][:2]) if sims is not None else [best_idx]
    except Exception:
        topk = [best_idx]
    seen = set()
    kb_snips = []
    for i in topk:
        if i in seen:
            continue
        seen.add(i)
        text = KB_texts[i].strip()
        if text and text not in kb_snips:
            kb_snips.append(f"{KB_titles[i]}: {text}")
    kb_context = "\n\n".join(kb_snips)

    # Attempt LLM generation (lazy loader in llm.py handles availability)
    prompt = (
        "You are a helpful IT support assistant. Based on the context below, answer the user's question directly and concisely in 1-2 sentences using plain natural language. "
        "Do NOT copy or repeat the context verbatim. Do NOT echo any 'KB:' labels or formatting. "
        "If you cannot confidently resolve the issue, respond with only the word ESCALATE.\n\n"
        f"Context:\n{kb_context}\n\n"
        f"User question: {msg}\n\n"
        f"Your answer (plain language, 1-2 sentences):"
    )

    gen = None
    try:
        gen = generate_llm_response(prompt, max_length=128)
    except Exception:
        gen = None

    if gen:
        gen_text = gen.strip()
        # Normalize and collapse repeated content (KB echoes, duplicate lines)
        gen_text = normalize_repeated_content(gen_text)

        gup = gen_text.upper()
        if not ("ESCALATE" in gup or "CANNOT" in gup or "UNABLE" in gup or "PLEASE CONTACT" in gup):
            return ChatResponse(resolved=True, reply=gen_text, confidence=0.6)

    # Create ticket since auto-resolve failed - with smart routing
    assignee = assign_ticket_to_agent(category, severity)
    
    ticket = Ticket(
        reporter=reporter, 
        message=msg, 
        status="open", 
        category=category, 
        severity=severity,
        assignee=assignee,
        is_spam=False
    )
    with Session(engine) as session:
        session.add(ticket)
        session.commit()
        session.refresh(ticket)
        ticket_id = ticket.id

        msg_entry = TicketMessage(ticket_id=ticket_id, sender=reporter, message=msg)
        session.add(msg_entry)
        session.commit()

    reply = (
        "I couldn't confidently resolve this automatically. I've created a ticket for a human agent to review. "
        f"Ticket ID: {ticket_id}"
    )
    if assignee:
        reply += f" (Assigned to: {assignee})"
    
    return ChatResponse(resolved=False, reply=reply, confidence=best_score, ticket_id=ticket_id)


@app.get("/tickets")
def list_tickets(
    current_user: User = Depends(get_current_user),
    status: Optional[str] = None,
    assignee: Optional[str] = None,
    is_spam: Optional[bool] = None,
    my_tickets: bool = False
) -> List[Ticket]:
    """List tickets with optional filtering.
    
    Query params:
    - status: Filter by ticket status (open, pending, solved, closed, spam)
    - assignee: Filter by assigned agent username
    - is_spam: Filter spam tickets (true/false)
    - my_tickets: Show only tickets assigned to current user (agents only)
    """
    with Session(engine) as session:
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
                # Show only tickets assigned to current agent
                statement = statement.where(Ticket.assignee == current_user.username)
        else:
            # Employees see only their own tickets
            statement = select(Ticket).where(Ticket.reporter == current_user.username)
            
            # Employees can still filter by status
            if status:
                statement = statement.where(Ticket.status == status)
        
        tickets = session.exec(statement).all()
    return tickets


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int, current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="not found")
        if current_user.role in ("agent", "admin") or ticket.reporter == current_user.username:
            return ticket
        raise HTTPException(status_code=403, detail="forbidden")


@app.get("/tickets/{ticket_id}/messages")
def get_ticket_messages(ticket_id: int, current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="not found")
        if current_user.role in ("agent", "admin") or ticket.reporter == current_user.username:
            statement = select(TicketMessage).where(TicketMessage.ticket_id == ticket_id)
            msgs = session.exec(statement).all()
            return msgs
        raise HTTPException(status_code=403, detail="forbidden")


class MessageCreate(BaseModel):
    message: str


@app.post("/tickets/{ticket_id}/messages")
def post_ticket_message(ticket_id: int, body: MessageCreate, current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="ticket not found")

        # only reporter or agent/admin can post
        if not (current_user.role in ("agent", "admin") or ticket.reporter == current_user.username):
            raise HTTPException(status_code=403, detail="forbidden")

        sender = current_user.username
        msg_entry = TicketMessage(ticket_id=ticket_id, sender=sender, message=body.message)
        session.add(msg_entry)

        # simple status transitions
        if ticket.status in ("open", "new"):
            ticket.status = "in_progress"
        session.add(ticket)
        session.commit()
        session.refresh(msg_entry)
        return msg_entry


@app.patch("/tickets/{ticket_id}")
def update_ticket(ticket_id: int, patch: dict, current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="ticket not found")
        # only agent/admin can change arbitrary fields; reporter can update limited fields
        if current_user.role in ("agent", "admin"):
            allowed = ("status", "category", "severity", "reporter")
        else:
            allowed = ("status",)
        for k in allowed:
            if k in patch:
                setattr(ticket, k, patch[k])
        session.add(ticket)
        session.commit()
        return ticket
