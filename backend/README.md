# AI Helpdesk Backend

FastAPI-based backend for the AI Helpdesk Ticketing System with smart routing, spam detection, and LLM integration.

## Features

- **AI Chat Endpoint**: Resolves issues using Knowledge Base + LLM (Flan-T5)
- **Smart Routing**: Automatically assigns tickets to specialized agents
- **Spam Detection**: Filters spam messages automatically
- **JWT Authentication**: Secure role-based access control
- **SQLite Database**: Tickets, messages, and users
- **REST API**: Full CRUD operations for tickets

## Setup

### 1. Create Virtual Environment (from project root)

```powershell
cd C:\Users\Nadeshwar\Desktop\ai_ticket
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 3. Start Backend Server

**Option A: PowerShell (Recommended for Development)**
```powershell
# From project root - starts in new window with auto-reload
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd C:\Users\Nadeshwar\Desktop\ai_ticket\backend; C:\Users\Nadeshwar\Desktop\ai_ticket\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
```

**Option B: Direct Command (from backend directory)**
```powershell
cd C:\Users\Nadeshwar\Desktop\ai_ticket\backend
..\..venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Option C: Linux/Mac**
```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Server will start at: **http://127.0.0.1:8000**

API Documentation: **http://127.0.0.1:8000/docs**

## API Endpoints

### Authentication
- `POST /login` - Login with username/password, returns JWT token + role

### Chat
- `POST /chat` - Send message to AI chatbot
  - Auto-resolves from KB
  - Detects spam
  - Creates tickets with smart routing

### Tickets
- `GET /tickets` - List tickets with filters
  - Query params: `status`, `assignee`, `is_spam`, `my_tickets`
- `GET /tickets/{id}` - Get ticket details
- `PATCH /tickets/{id}` - Update ticket status/assignee
- `GET /tickets/{id}/messages` - Get ticket conversation
- `POST /tickets/{id}/messages` - Add message to ticket

## Database Schema

### User
- `username` (PK)
- `hashed_password`
- `role` (employee | agent | admin)
- `domain` (IT | Network | Hardware | Software)

### Ticket
- `id` (PK)
- `reporter`
- `message`
- `status` (open | pending | solved | closed | spam)
- `category`
- `severity`
- `assignee`
- `is_spam`
- `created_at`, `updated_at`

### TicketMessage
- `id` (PK)
- `ticket_id` (FK)
- `sender`
- `message`
- `created_at`

## Seeded Agents

Default credentials (all use password: `password`):

- **employee_1** - Regular employee
- **agent_john** - General agent
- **agent_it** - IT specialist (passwords, email, servers)
- **agent_network** - Network specialist (wifi, VPN, network)
- **agent_hardware** - Hardware specialist (laptops, printers)
- **agent_software** - Software specialist (apps, installs)

## Knowledge Base

Located in `app/kb.json`. Contains solutions for:
- Password Reset
- VPN Access
- Email Not Syncing

Add more entries:
```json
{
  "id": "kb_4",
  "title": "New Issue Title",
  "content": "Solution steps...",
  "tags": ["tag1", "tag2"]
}
```

## LLM Integration

Uses Hugging Face Flan-T5-small (lazy loaded):
- Runs locally on CPU
- Falls back to ticket creation if unavailable
- Configured in `app/llm.py`

## Testing

Run integration tests:
```powershell
cd backend
..\..venv\Scripts\python.exe test_client.py
```

## Configuration

Edit `app/main.py`:
- `SECRET_KEY` - JWT secret (use env variable in production!)
- `THRESHOLD` - KB similarity threshold (default: 0.65)
- `CORS` - Allowed origins

## CORS Settings

Currently allows:
- `http://localhost:3000` (python http.server)
- `http://localhost:5173-5175` (Vite dev server)
- `http://127.0.0.1:3000`, `http://127.0.0.1:5173-5175`

## Production Notes

Before deploying:
1. Move `SECRET_KEY` to environment variable
2. Use PostgreSQL instead of SQLite
3. Enable HTTPS
4. Use bcrypt/Argon2 for password hashing
5. Add rate limiting
6. Deploy LLM to GPU server (optional)
