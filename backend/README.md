# 🎯 ResolveIQ Backend

**FastAPI-based backend for ResolveIQ with intelligent routing, spam detection, and AI integration**

**Author**: Legend-Raj | [GitHub](https://github.com/Legend-Raj)

---

## 🌟 Features

- **🤖 AI Chat Endpoint**: Resolves issues using Knowledge Base + LLM
- **🎯 Smart Routing**: Automatically assigns tickets to specialized agents with workload balancing
- **🛡️ Spam Detection**: Multi-heuristic spam filtering
- **🔐 JWT Authentication**: Secure role-based access control
- **💾 Database**: SQLite (dev) / PostgreSQL (production)
- **📊 Analytics**: Comprehensive ticket metrics and reporting
- **🔄 REST API**: Full CRUD operations for tickets

---

## 🚀 Quick Start

### 1. Create Virtual Environment

```bash
# From project root
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env and set your SECRET_KEY
# Generate with: python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Start Backend Server

```bash
# Make sure you're in backend directory
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Alternative (from project root):**
```bash
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

**Server will start at:** http://127.0.0.1:8000  
**API Documentation:** http://127.0.0.1:8000/docs

---

## 📡 API Endpoints

### Authentication
- `POST /api/login` - Login with username/password, returns JWT token + role

### Chat
- `POST /api/chat` - Send message to AI chatbot
  - Auto-resolves from Knowledge Base
  - Detects spam
  - Creates tickets with smart routing

### Tickets
- `GET /api/tickets` - List tickets with filters
  - Query params: `status`, `assignee`, `is_spam`, `my_tickets`
- `GET /api/tickets/{id}` - Get ticket details
- `PATCH /api/tickets/{id}` - Update ticket
- `GET /api/tickets/{id}/messages` - Get ticket conversation
- `POST /api/tickets/{id}/messages` - Add message to ticket

### Analytics (Agent Only)
- `GET /api/analytics/dashboard` - Comprehensive metrics
- `GET /api/analytics/volume` - Ticket volume statistics
- `GET /api/analytics/agent-performance` - Agent performance metrics
- `GET /api/analytics/trends` - Ticket trends over time

### Agent Workload
- `GET /api/agents/workload` - Current workload for all agents

### Health Check
- `GET /health` - System health status

---

## 💾 Database Schema

### User
```python
username: str (PK)
hashed_password: str
role: str (employee | agent | admin)
full_name: Optional[str]
domain: Optional[str] (IT | Network | Hardware | Software)
```

### Ticket
```python
id: int (PK)
reporter: str
message: str
status: str (open | in_progress | pending | resolved | closed | spam)
category: Optional[str]
severity: Optional[str] (low | medium | high | critical)
priority_score: Optional[float]
assignee: Optional[str]
is_spam: bool
created_at: datetime
updated_at: Optional[datetime]
```

### TicketMessage
```python
id: int (PK)
ticket_id: int (FK)
sender: str
message: str
created_at: datetime
```

---

## 👥 Default Users

All users have password: `password`

**Employees:**
- `employee_1` - Alice Johnson
- `employee_2` - Bob Smith

**Agents:**
- `agent_john` - General agent
- `agent_it` - IT specialist (passwords, email, servers)
- `agent_network` - Network specialist (WiFi, VPN, connectivity)
- `agent_hardware` - Hardware specialist (laptops, printers, devices)
- `agent_software` - Software specialist (applications, installs)

---

## 📚 Knowledge Base

Located in `app/kb.json` - Contains 12 comprehensive support articles.

**Add new entries:**
```json
{
  "id": "kb_new",
  "title": "Issue Title",
  "content": "Resolution steps...",
  "tags": ["tag1", "tag2"]
}
```

---

## 🤖 AI/ML Components

### 1. Knowledge Base Search
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Fallback**: TF-IDF for lightweight deployment
- **Threshold**: 0.65 similarity score

### 2. Ticket Classification
- **Categories**: IT, Network, Hardware, Software
- **Severity Detection**: low, medium, high, critical
- **Priority Scoring**: 0-100 based on multiple factors

### 3. Spam Detection
- 6 heuristic methods
- Keyword matching
- Capitalization analysis
- Pattern detection

### 4. Smart Routing
- Domain-based assignment
- Workload balancing
- Priority-aware distribution

### 5. LLM Integration (Optional)
- Model: Flan-T5-small (Hugging Face)
- Lazy loaded
- Runs on CPU
- Configured in `app/llm.py`

---

## 🧪 Testing

Run integration tests:
```bash
cd backend
python test_client.py
```

---

## ⚙️ Configuration

### Environment Variables

See `.env.example` for all available options.

**Critical settings:**
- `SECRET_KEY` - JWT secret (use env variable in production!)
- `DATABASE_URL` - Database connection string
- `CORS_ORIGINS` - Allowed frontend origins

### CORS Settings

Currently allows:
- `http://localhost:5173` (Vite dev server)
- `http://127.0.0.1:5173`

Add more origins in `.env` file.

---

## 📦 Project Structure

```
backend/
├── app/
│   ├── services/           # Business logic modules
│   │   ├── spam_detector.py
│   │   ├── ticket_classifier.py
│   │   ├── knowledge_base.py
│   │   ├── ticket_router.py
│   │   └── analytics.py
│   ├── main.py            # FastAPI app & routes
│   ├── models.py          # Database models
│   ├── auth.py            # Authentication
│   ├── config.py          # Configuration
│   ├── database.py        # DB connection
│   ├── llm.py             # LLM integration
│   └── kb.json            # Knowledge base
├── .env.example           # Environment template
├── requirements.txt       # Dependencies
├── test_client.py         # Integration tests
└── README.md             # This file
```

---

## 🚀 Production Deployment

### Before deploying:

1. **Security:**
   - [ ] Change `SECRET_KEY` to environment variable
   - [ ] Use bcrypt/Argon2 for password hashing
   - [ ] Enable HTTPS
   - [ ] Add rate limiting
   - [ ] Configure proper CORS

2. **Database:**
   - [ ] Migrate to PostgreSQL
   - [ ] Set up connection pooling
   - [ ] Configure backups
   - [ ] Add database migrations

3. **Performance:**
   - [ ] Use production ASGI server (gunicorn + uvicorn workers)
   - [ ] Set up caching (Redis)
   - [ ] Configure logging
   - [ ] Add monitoring (Sentry, etc.)

4. **LLM:**
   - [ ] Deploy to GPU server (optional)
   - [ ] Use larger models if needed
   - [ ] Add model caching

### Example Production Command:

```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Module Not Found
```bash
# Make sure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Database Locked
- Close any SQLite browser tools
- Restart the backend server

---

## 📖 Documentation

- **Main README**: Project overview
- **ARCHITECTURE.md**: Technical architecture details
- **DEVELOPMENT.md**: Developer guide
- **API Docs**: http://127.0.0.1:8000/docs (when server is running)

---

## 📝 License

MIT License - See LICENSE file in project root

---

<div align="center">

**🎯 ResolveIQ Backend**

*Developed by Legend-Raj*

🔗 [GitHub](https://github.com/Legend-Raj) | 📧 [Project Repository](https://github.com/Legend-Raj/ResolveIQ)

</div>
