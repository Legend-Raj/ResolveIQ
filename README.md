# 🎫 AI Helpdesk Ticketing System

A smart IT helpdesk solution powered by AI that automatically resolves simple issues or escalates to specialized human agents.

## 🌟 Features

### Core Functionality
- **AI-Powered Chatbot**: Automatically resolves common IT issues using knowledge base and LLM (Flan-T5)
- **Smart Ticket Routing**: Automatically assigns tickets to specialized agents based on issue category
- **Spam Detection**: AI identifies and filters spam messages automatically
- **Role-Based Access**: Separate interfaces for employees and agents/admins
- **Real-time Dashboard**: Agent dashboard with filtering and ticket management

### AI Capabilities
- Knowledge base retrieval using TF-IDF/embeddings
- Local LLM (Flan-T5) for intelligent responses
- Automatic ticket categorization and severity detection
- Smart agent assignment based on domain expertise

### Agent Specializations
- **IT Agent**: Password resets, email issues, server problems
- **Network Agent**: WiFi, VPN, network connectivity
- **Hardware Agent**: Laptops, printers, physical equipment
- **Software Agent**: Application installs, software issues

## 🏗️ Architecture

```
ai_ticket/
├── backend/               # FastAPI backend
│   ├── app/
│   │   ├── main.py       # API endpoints, routing logic, spam detection
│   │   ├── models.py     # SQLModel database models
│   │   ├── llm.py        # LLM integration (lazy loader)
│   │   └── kb.json       # Knowledge base
│   ├── requirements.txt
│   └── test_client.py    # Integration tests
├── frontend/             # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/
│   │   │   ├── AgentDashboard.tsx
│   │   │   └── TicketModal.tsx
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── login.html        # Unified login page
│   ├── index.html        # Employee chatbot
│   └── package.json
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git

### Backend Setup

```bash
# Clone repository
git clone https://github.com/nadeshwar-swami/ai_ticketing_system.git
cd ai_ticketing_system

# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
# or
source .venv/bin/activate   # Linux/Mac

# Install dependencies
cd backend
pip install -r requirements.txt

# Run backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend Setup

```bash
# In a new terminal
cd frontend
npm install
npm run dev
```

### Access the Application

- **Login Page**: http://localhost:5173/login.html
- **API Docs**: http://127.0.0.1:8000/docs

## 🔐 Demo Credentials

### Employees
- Username: `employee_1`
- Password: `password`

### Agents
- **General Agent**: `agent_john` / `password`
- **IT Specialist**: `agent_it` / `password`
- **Network Specialist**: `agent_network` / `password`
- **Hardware Specialist**: `agent_hardware` / `password`
- **Software Specialist**: `agent_software` / `password`

## 📊 How It Works

### Employee Flow
1. Login → Redirected to chatbot
2. Ask question (e.g., "How do I reset my password?")
3. AI checks knowledge base → Resolves OR creates ticket
4. If ticket created, automatically routed to specialist agent

### Agent Flow
1. Login → Redirected to admin dashboard
2. View tickets (all, unassigned, my tickets, by status)
3. Click ticket to view details and respond
4. Update ticket status (open → pending → solved → closed)

### Spam Detection
- Messages with spam keywords automatically flagged
- Moved to spam folder
- Not assigned to agents

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
python test_client.py
```

### Test Spam Detection
Send a message like:
```
"CLICK HERE NOW!!! FREE MONEY! BUY NOW LIMITED TIME!!!"
```

### Test Smart Routing
- WiFi issue → `agent_network`
- Laptop broken → `agent_hardware`
- Software install → `agent_software`

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLModel**: SQL database ORM
- **SQLite**: Lightweight database
- **Transformers**: Hugging Face LLM (Flan-T5)
- **Sentence-Transformers**: Embeddings (optional)
- **Python-Jose**: JWT authentication

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type-safe JavaScript
- **Vite**: Fast build tool
- **Vanilla HTML/CSS**: Login and chatbot pages

## 📝 API Endpoints

### Authentication
- `POST /login` - Login and get JWT token

### Chat
- `POST /chat` - Send message to AI chatbot

### Tickets
- `GET /tickets` - List tickets (with filters)
  - Query params: `status`, `assignee`, `is_spam`, `my_tickets`
- `GET /tickets/{id}` - Get ticket details
- `PATCH /tickets/{id}` - Update ticket
- `GET /tickets/{id}/messages` - Get ticket messages
- `POST /tickets/{id}/messages` - Add message to ticket

## 🎯 Dashboard Filters

- **All tickets**: Show everything
- **Unassigned tickets**: No agent assigned
- **My open tickets**: Assigned to current agent
- **Status filters**: Open, Pending, Solved, Closed
- **Spam**: Flagged spam messages

## 🔧 Configuration

### Backend (backend/app/main.py)
- `SECRET_KEY`: JWT secret (change for production!)
- `THRESHOLD`: KB similarity threshold (0.65)
- `CORS`: Allowed origins for frontend

### Knowledge Base (backend/app/kb.json)
Add new KB entries:
```json
{
  "id": "kb_4",
  "title": "New Issue",
  "content": "Resolution steps...",
  "tags": ["tag1", "tag2"]
}
```

## 🚀 Production Deployment

1. **Change SECRET_KEY** to environment variable
2. **Use PostgreSQL** instead of SQLite
3. **Enable HTTPS**
4. **Use bcrypt** for password hashing
5. **Add rate limiting**
6. **Deploy LLM** to dedicated GPU server (optional)

## 📄 License

MIT License

## 👤 Author

Nadeshwar Swami
- GitHub: [@nadeshwar-swami](https://github.com/nadeshwar-swami)

## 🙏 Acknowledgments

- Hugging Face for Flan-T5 model
- FastAPI community
- React team
