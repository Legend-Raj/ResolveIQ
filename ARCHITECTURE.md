# 🏗️ System Architecture Documentation

**ResolveIQ - AI-Powered Helpdesk System**  
**Author**: Legend-Raj | [GitHub](https://github.com/Legend-Raj)

This document provides an in-depth technical overview of ResolveIQ's architecture, design patterns, and implementation decisions.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Backend Architecture](#backend-architecture)
3. [Frontend Architecture](#frontend-architecture)
4. [Data Models](#data-models)
5. [AI & ML Components](#ai--ml-components)
6. [API Design](#api-design)
7. [Security](#security)
8. [Performance Optimizations](#performance-optimizations)

---

## System Overview

### Architecture Pattern

The system follows a **Service-Oriented Architecture (SOA)** with clear separation between:
- **Presentation Layer** (React frontend)
- **Application Layer** (FastAPI backend)
- **Business Logic Layer** (Service modules)
- **Data Layer** (SQLModel + SQLite/PostgreSQL)

### Design Principles

1. **Single Responsibility**: Each module/service handles one concern
2. **Dependency Injection**: Services receive dependencies (session, config)
3. **Interface Segregation**: Clear API contracts between layers
4. **Don't Repeat Yourself**: Shared utilities and base classes
5. **SOLID Principles**: Applied throughout the codebase

---

## Backend Architecture

### Layer Structure

```
┌─────────────────────────────────────────────────┐
│            FastAPI Application (main.py)        │
│  • Route definitions                            │
│  • Request/response models                      │
│  • Dependency injection                         │
└─────────────────┬───────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────┐
│              Service Layer                      │
│  • SpamDetector      • TicketClassifier        │
│  • KnowledgeBase     • TicketRouter            │
│  • AnalyticsService  • LLM Integration         │
└─────────────────┬───────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────┐
│           Data Access Layer                     │
│  • SQLModel ORM                                 │
│  • Database connection management               │
│  • Transaction handling                         │
└─────────────────────────────────────────────────┘
```

### Service Modules

#### 1. SpamDetector Service
**Location**: `backend/app/services/spam_detector.py`

**Purpose**: Multi-heuristic spam detection

**Algorithm**:
```python
spam_score = 0.0

# Keyword matching (40% weight)
if keyword_count >= threshold:
    spam_score += 0.4

# Capitalization analysis (30% weight)
if caps_ratio > 0.5:
    spam_score += 0.3

# Excessive punctuation (20% weight)
if punctuation_count > 3:
    spam_score += 0.2

# Suspicious URLs (30% weight)
if urls_found and keyword_count > 0:
    spam_score += 0.3

# Final verdict
is_spam = spam_score >= 0.5
```

**Design Decision**: Rule-based vs ML
- **Choice**: Rule-based
- **Rationale**: 
  - No training data required
  - Explainable decisions
  - Low latency
  - Easy to tune
- **Future**: Can be replaced with ML model as data accumulates

#### 2. TicketClassifier Service
**Location**: `backend/app/services/ticket_classifier.py`

**Purpose**: Classify tickets into categories and calculate priority

**Category Classification**:
```python
# Weighted keyword matching
for category in categories:
    score = 0.0
    for keyword, weight in category.keywords:
        if keyword in message:
            score += weight
    
    # Urgency boost
    if urgency_detected:
        score *= 1.3
    
    category_scores[category] = score

# Select highest scoring category
primary_category = max(category_scores, key=score)
```

**Priority Scoring**:
```python
# Severity base scores
severity_scores = {
    'critical': 100,
    'high': 75,
    'medium': 50,
    'low': 25
}

base = severity_scores[severity]
confidence_factor = 0.7 + 0.3 * classification_confidence
urgency_multiplier = 1.3 if urgent else 1.0

priority = base * confidence_factor * urgency_multiplier
```

#### 3. KnowledgeBase Service
**Location**: `backend/app/services/knowledge_base.py`

**Purpose**: Semantic search over knowledge base

**Search Strategy**:
```
┌─────────────────────┐
│ Embeddings Available?
└────┬────────────────┘
     │
     ├─Yes─▶ Sentence-Transformers (all-MiniLM-L6-v2)
     │        • Semantic similarity
     │        • Context-aware matching
     │        • Cosine similarity
     │
     └─No──▶ TF-IDF Fallback
              • Lexical matching
              • Lightweight
              • No dependencies
```

**Implementation**:
```python
# Embeddings approach
query_embedding = model.encode(query)
similarities = cosine_similarity(query_embedding, kb_embeddings)
top_k = argsort(similarities)[-k:]

# TF-IDF approach
query_vector = tfidf_vectorizer(query)
similarities = [
    dot_product(query_vector, doc_vector) / 
    (norm(query_vector) * norm(doc_vector))
    for doc_vector in kb_vectors
]
top_k = argsort(similarities)[-k:]
```

#### 4. TicketRouter Service
**Location**: `backend/app/services/ticket_router.py`

**Purpose**: Intelligent agent assignment with load balancing

**Routing Algorithm**:
```python
def assign_ticket(category, severity, priority_score):
    # Step 1: Map category to domain
    domain = CATEGORY_TO_DOMAIN[category]
    
    # Step 2: Get available agents
    agents = get_agents_for_domain(domain)
    
    # Step 3: Calculate workload scores
    for agent in agents:
        open_tickets = count_open_tickets(agent)
        recent_tickets = count_recent_tickets(agent, 24h)
        workload_score = (open_tickets * 2.0) + (recent_tickets * 0.5)
    
    # Step 4: Sort by workload (ascending)
    agents.sort(key=lambda a: a.workload_score)
    
    # Step 5: Assignment logic
    if priority_score > 75:  # High priority
        return agents[0]  # Least busy
    else:
        # Round-robin among top 3
        top_3 = agents[:3]
        return select_by_least_recent_assignment(top_3)
```

**Design Decision**: Why workload balancing?
- Prevents agent burnout
- Reduces resolution time
- Better resource utilization
- Scalable to more agents

#### 5. Analytics Service
**Location**: `backend/app/services/analytics.py`

**Purpose**: Generate metrics and reports

**Metrics Computed**:
- **Volume Metrics**: Daily/weekly ticket counts
- **Distribution Metrics**: Category, status, severity breakdowns
- **Time Metrics**: Average resolution time, response time
- **Agent Metrics**: Per-agent performance statistics

**Optimization**:
```python
# Efficient SQL aggregation
open_count = session.exec(
    select(func.count(Ticket.id))
    .where(Ticket.status.in_(['open', 'in_progress']))
).one()

# Batch queries instead of N+1
all_tickets = session.exec(select(Ticket)).all()
# Process in memory instead of multiple DB calls
```

---

## Frontend Architecture

### Component Structure

```
App.tsx (Root)
    │
    ├─ AgentDashboard.tsx (Main Container)
    │   │
    │   ├─ FiltersSidebar (Inline)
    │   │   └─ Filter buttons
    │   │
    │   ├─ TicketsPanel (Inline)
    │   │   ├─ Search input
    │   │   └─ TicketCard[] (list)
    │   │
    │   └─ AnalyticsDashboard.tsx (Tab)
    │       ├─ MetricsGrid
    │       ├─ Charts
    │       └─ AgentPerformanceTable
    │
    └─ TicketModal.tsx (Overlay)
        ├─ Ticket details
        ├─ Message thread
        └─ Reply input
```

### State Management

**Local State** (useState):
- Component-specific UI state
- Form inputs
- Loading flags

**No Global State Management**:
- **Rationale**: Simple app, no deeply nested components
- **Data Flow**: Parent → Child props, Child → Parent callbacks
- **Server State**: Fetched on-demand, not cached client-side

### API Client Design

**Location**: `frontend/src/api.ts`

**Pattern**: Centralized API module with error handling

```typescript
// Centralized error handling
async function handleResponse<T>(response: Response): Promise<T> {
    if (response.status === 401) {
        // Auto-logout on auth failure
        localStorage.clear();
        window.location.href = '/login.html';
    }
    
    if (!response.ok) {
        throw new APIError(response.status, await response.text());
    }
    
    return response.json();
}

// Type-safe API methods
export const api = {
    async getTickets(filters?: Filters): Promise<Ticket[]> {
        const params = new URLSearchParams(filters);
        const response = await fetch(`${API_BASE}/tickets?${params}`);
        return handleResponse<Ticket[]>(response);
    }
};
```

**Benefits**:
- Single source of truth for API endpoints
- Type safety with TypeScript
- Consistent error handling
- Easy to mock for testing

---

## Data Models

### Entity Relationship Diagram

```
┌─────────────────┐
│      User       │
│─────────────────│
│ username (PK)   │
│ hashed_password │
│ role            │
│ full_name       │
│ domain          │
└────────┬────────┘
         │ 1
         │
         │ * (assigned)
         │
┌────────▼────────┐      1     *  ┌──────────────────┐
│     Ticket      │◄──────────────┤  TicketMessage   │
│─────────────────│                │──────────────────│
│ id (PK)         │                │ id (PK)          │
│ reporter (FK)   │                │ ticket_id (FK)   │
│ message         │                │ sender (FK)      │
│ status          │                │ message          │
│ category        │                │ created_at       │
│ severity        │                └──────────────────┘
│ priority_score  │
│ assignee (FK)   │
│ is_spam         │
│ created_at      │
│ updated_at      │
└─────────────────┘
```

### Model Design Decisions

#### Ticket Model
```python
class Ticket(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    reporter: str  # Username, not FK (flexibility)
    message: str
    status: str = "open"
    category: Optional[str] = None
    severity: Optional[str] = None
    priority_score: Optional[float] = Field(default=50.0)
    assignee: Optional[str] = None  # Username, not FK
    is_spam: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default=None)
```

**Design Choices**:
1. **No Foreign Keys for users**: Simplifies schema, prevents cascade issues
2. **Optional category/severity**: Allows unclassified tickets
3. **priority_score**: Numeric for sorting and filtering
4. **is_spam flag**: Quick filtering without status comparison
5. **Timestamps**: Track creation and last update

---

## AI & ML Components

### LLM Integration

**Location**: `backend/app/llm.py`

**Pattern**: Lazy Loading

```python
# Model loaded only when first used
def _ensure_model_loaded():
    global _model, _tokenizer, _pipeline
    
    if LLM_AVAILABLE:
        return True
    
    try:
        _tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-small")
        _model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-small")
        _pipeline = pipeline("text2text-generation", model=_model)
        LLM_AVAILABLE = True
    except Exception:
        LLM_AVAILABLE = False
    
    return LLM_AVAILABLE
```

**Benefits**:
- Doesn't block startup if model unavailable
- Graceful degradation
- Lower memory footprint initially

### Prompt Engineering

**Template**:
```python
prompt = (
    "You are a helpful IT support assistant. "
    "Based on the context below, answer the user's question directly "
    "and concisely in 1-2 sentences. Use plain natural language. "
    "If you cannot confidently resolve the issue, respond with ESCALATE.\n\n"
    f"Context:\n{kb_context}\n\n"
    f"User question: {message}\n\n"
    f"Your answer (plain language, 1-2 sentences):"
)
```

**Design Decisions**:
- Clear role definition
- Context injection from KB
- Explicit format requirements
- Escalation keyword for uncertainty

---

## API Design

### RESTful Principles

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/api/login` | POST | Authenticate | JWT token |
| `/api/tickets` | GET | List tickets | Ticket[] |
| `/api/tickets/{id}` | GET | Get ticket | Ticket |
| `/api/tickets/{id}` | PATCH | Update ticket | Ticket |
| `/api/tickets/{id}/messages` | GET | Get messages | Message[] |
| `/api/tickets/{id}/messages` | POST | Add message | Message |
| `/api/chat` | POST | Submit message | ChatResponse |
| `/api/analytics/*` | GET | Analytics | Metrics |

### Authentication Flow

```
Client                                  Server
  │                                       │
  ├─ POST /api/login ───────────────────▶│
  │  { username, password }               │
  │                                       ├─ Verify credentials
  │                                       ├─ Generate JWT
  │◀─────────────────────────── Return ──┤
  │  { access_token, role, username }    │
  │                                       │
  ├─ Store token in localStorage         │
  │                                       │
  ├─ GET /api/tickets ──────────────────▶│
  │  Authorization: Bearer <token>       │
  │                                       ├─ Verify JWT
  │                                       ├─ Check expiration
  │◀─────────────────────── Return data ─┤
```

### Error Handling

**HTTP Status Codes**:
- `200 OK`: Successful request
- `400 Bad Request`: Invalid input
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource doesn't exist
- `500 Internal Server Error`: Server error

**Error Response Format**:
```json
{
    "detail": "Human-readable error message"
}
```

---

## Security

### Authentication
- **JWT tokens**: Stateless, scalable
- **Token expiration**: 24 hours
- **Password hashing**: SHA-256 (dev), bcrypt recommended for production

### Authorization
- **Role-based access control** (RBAC)
- Agents can view all tickets
- Employees can view only their tickets
- Endpoint-level authorization checks

### CORS
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Best Practices Implemented
✅ No sensitive data in responses  
✅ Input validation with Pydantic  
✅ SQL injection prevention (ORM)  
✅ XSS prevention (React auto-escaping)  

### Production Recommendations
- [ ] Use HTTPS only
- [ ] Implement rate limiting
- [ ] Add request logging
- [ ] Use bcrypt for passwords
- [ ] Store secrets in environment variables
- [ ] Enable CSRF protection
- [ ] Add input sanitization

---

## Performance Optimizations

### Backend Optimizations

1. **Database Query Optimization**
   ```python
   # Bad: N+1 query problem
   for ticket in tickets:
       assignee = get_user(ticket.assignee)
   
   # Good: Batch query
   tickets = session.exec(select(Ticket)).all()
   assignees = {t.assignee for t in tickets if t.assignee}
   users = session.exec(select(User).where(User.username.in_(assignees))).all()
   ```

2. **Lazy Loading**
   - LLM model loaded only when needed
   - Embeddings computed once at startup

3. **Efficient Similarity Search**
   - Pre-computed KB embeddings
   - Normalized vectors for fast cosine similarity
   - TF-IDF fallback for lightweight operation

### Frontend Optimizations

1. **Code Splitting**
   - Vite automatically splits code
   - Lazy load heavy components

2. **Efficient Re-renders**
   - Use `key` prop for lists
   - Proper dependency arrays in `useEffect`

3. **API Call Optimization**
   - Batch related requests with `Promise.all()`
   - Avoid unnecessary re-fetches

---

## Scalability Considerations

### Current Limitations
- Single database connection
- In-memory KB storage
- No caching layer
- Synchronous request processing

### Future Scaling Strategies

**Horizontal Scaling**:
1. Deploy backend as multiple instances
2. Add load balancer (nginx, AWS ALB)
3. Use PostgreSQL with connection pooling
4. Add Redis for session storage and caching

**Vertical Scaling**:
1. Upgrade to GPU server for LLM
2. Use larger embedding models
3. Add more RAM for KB caching

**Microservices Migration**:
```
Current:     Monolithic FastAPI app
Future:      
    ├─ API Gateway
    ├─ Auth Service
    ├─ Ticket Service
    ├─ AI Service (with GPU)
    └─ Analytics Service
```

---

## Conclusion

This architecture balances:
- **Simplicity**: Easy to understand and modify
- **Modularity**: Clear separation of concerns
- **Scalability**: Can grow with demand
- **Maintainability**: Well-documented and tested
- **Performance**: Optimized for common operations

The service-oriented design allows individual components to be improved, replaced, or scaled independently while maintaining a clean interface between layers.

---

**Documentation by Legend-Raj**  
🔗 [GitHub](https://github.com/Legend-Raj) | 📧 [Project Repository](https://github.com/Legend-Raj/ResolveIQ)


