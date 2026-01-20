# 🎯 ResolveIQ - AI-Powered Helpdesk System

**A College Development Project by Legend-Raj**

> ResolveIQ is an intelligent IT helpdesk solution that leverages artificial intelligence to automatically resolve common issues or intelligently route tickets to specialized support agents. Built with modern technologies and smart automation.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2+-61DAFB.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg)](https://www.typescriptlang.org/)
[![GitHub](https://img.shields.io/badge/GitHub-Legend--Raj-181717.svg?logo=github)](https://github.com/Legend-Raj)

---

## 📚 Project Overview

This project was developed as part of a comprehensive college development initiative to demonstrate full-stack development capabilities, AI integration, and system design principles. It combines modern web technologies with machine learning to create a practical solution for IT support management.

### What Makes This Project Unique

- **🤖 Intelligent AI Classification**: Advanced ticket categorization with priority scoring algorithm
- **⚖️ Smart Load Balancing**: Workload-aware agent routing for optimal ticket distribution
- **📊 Real-time Analytics**: Comprehensive dashboards showing ticket metrics and agent performance
- **🛡️ Spam Detection**: Multi-heuristic spam filtering system
- **🔄 Ticket Lifecycle Management**: Complete workflow from creation to resolution
- **🎨 Modern UI/UX**: Clean, responsive interface designed from scratch

---

## 🏗️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                          │
│  React + TypeScript │ Modern Dashboard │ Real-time Updates     │
└───────────────────────────┬─────────────────────────────────────┘
                            │ REST API
┌───────────────────────────▼─────────────────────────────────────┐
│                        Backend Layer                            │
│  FastAPI │ Service-Oriented Architecture │ JWT Auth            │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Business Logic Services                     │  │
│  │  • Knowledge Base Search (TF-IDF / Embeddings)          │  │
│  │  • Ticket Classification (Priority Scoring)             │  │
│  │  • Smart Routing (Workload Balancing)                   │  │
│  │  • Spam Detection (Multi-heuristic)                     │  │
│  │  • Analytics Engine (Metrics & Reporting)               │  │
│  └─────────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      Data Layer                                 │
│  SQLite (Dev) / PostgreSQL (Prod) │ SQLModel ORM               │
└─────────────────────────────────────────────────────────────────┘
```

### Key Design Decisions

#### 1. Service-Oriented Architecture
Instead of a monolithic approach, the backend is organized into independent service modules:
- **Separation of Concerns**: Each service handles a specific domain (auth, tickets, AI, analytics)
- **Testability**: Services can be tested independently
- **Maintainability**: Easy to update or replace individual components
- **Scalability**: Services can be extracted into microservices if needed

#### 2. Hybrid Knowledge Base Search
The system uses a dual-strategy approach for KB search:
- **Semantic Embeddings** (Primary): sentence-transformers for understanding query meaning
- **TF-IDF Fallback**: Lightweight lexical matching when embeddings unavailable
- **Rationale**: Ensures the system works in resource-constrained environments

#### 3. Intelligent Ticket Routing
Three-factor routing algorithm:
- **Domain Matching**: Category → Agent specialization mapping
- **Workload Balancing**: Distributes tickets based on current agent load
- **Priority Awareness**: High-priority tickets routed to least busy agents
- **Rationale**: Optimizes resolution time and prevents agent burnout

#### 4. Priority Scoring System
Composite scoring algorithm (0-100 scale):
```
Priority = Base_Severity * (0.7 + 0.3 * Confidence) * Urgency_Multiplier
```
- **Base Severity**: Critical=100, High=75, Medium=50, Low=25
- **Confidence**: Classification confidence factor
- **Urgency Multiplier**: 1.3x for urgent keywords, 1.0x otherwise

---

## 🚀 Features

### For Employees
- **💬 AI Chatbot Interface**: Natural language ticket submission
- **⚡ Instant Resolutions**: Common issues resolved automatically via KB
- **📍 Ticket Tracking**: Real-time status updates on submitted tickets
- **🔒 Secure Authentication**: JWT-based session management

### For Agents
- **📊 Comprehensive Dashboard**: View all tickets with advanced filtering
- **🎯 Smart Assignment**: Tickets automatically routed based on expertise
- **📈 Analytics**: Volume trends, resolution times, performance metrics
- **💬 Message Threading**: Full conversation history with context
- **⚙️ Status Management**: Update ticket lifecycle (open → resolved)

### AI Capabilities
- **📚 Knowledge Base Search**: Semantic similarity matching
- **🧠 LLM Integration**: Optional Flan-T5 for enhanced responses
- **🏷️ Auto-Classification**: Category, severity, and priority detection
- **🚫 Spam Filtering**: Multi-criteria spam detection
- **📊 Priority Scoring**: Intelligent urgency calculation

---

## 💻 Technology Stack

### Backend
| Technology | Purpose | Why? |
|------------|---------|------|
| **FastAPI** | Web framework | Modern, fast, auto-generated API docs |
| **SQLModel** | ORM | Type-safe, combines SQLAlchemy + Pydantic |
| **Python-JOSE** | JWT tokens | Standard library for secure authentication |
| **Sentence-Transformers** | Embeddings | State-of-the-art semantic search |
| **Transformers** | LLM | Optional Flan-T5 for generation |

### Frontend
| Technology | Purpose | Why? |
|------------|---------|------|
| **React 18** | UI framework | Component-based, excellent ecosystem |
| **TypeScript** | Type safety | Catch errors early, better IDE support |
| **Vite** | Build tool | Lightning-fast HMR, modern bundler |
| **CSS3** | Styling | Custom design, no framework dependencies |

### Database
| Technology | Purpose | Why? |
|------------|---------|------|
| **SQLite** | Development | Zero-config, perfect for prototyping |
| **PostgreSQL** | Production | Robust, scalable, full SQL features |

---

## 📦 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- Git

### Backend Setup

```bash
# Clone the repository
git clone <repository-url>
cd ai_ticketing_system

# Create and activate virtual environment
python -m venv .venv

# Windows
.venv\Scripts\Activate.ps1

# Linux/Mac
source .venv/bin/activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Run the backend server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend will be available at `http://127.0.0.1:8000`
- API Documentation: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`

### Frontend Setup

```bash
# In a new terminal
cd frontend
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

---

## 🔐 Default Credentials

### Employees
```
Username: employee_1
Password: password
```

### Agents (By Specialization)
```
IT Agent:       agent_it       / password
Network Agent:  agent_network  / password
Hardware Agent: agent_hardware / password
Software Agent: agent_software / password
General Agent:  agent_john     / password
```

⚠️ **Security Note**: These are development credentials. In production:
- Use environment variables for secrets
- Implement proper password hashing (bcrypt/argon2)
- Add rate limiting
- Enable HTTPS

---

## 📊 How It Works

### Ticket Resolution Flow

```
┌─────────────┐
│ User Query  │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Spam Detection?     │───Yes──▶ Mark as Spam
└──────┬──────────────┘
       │ No
       ▼
┌─────────────────────┐
│ Search Knowledge    │
│ Base (Similarity)   │
└──────┬──────────────┘
       │
       ├──High Match (≥0.65)──▶ Return KB Answer ✅
       │
       ▼ Low Match
┌─────────────────────┐
│ Try LLM Generation  │
│ with KB Context     │
└──────┬──────────────┘
       │
       ├──Good Answer──▶ Return LLM Answer ✅
       │
       ▼ Escalate
┌─────────────────────┐
│ Classify Ticket     │
│ (Category/Severity) │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Route to Agent      │
│ (Smart Assignment)  │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Create Ticket 🎫    │
│ Notify User         │
└─────────────────────┘
```

### Smart Routing Algorithm

```python
def assign_ticket(category, severity, priority_score):
    # 1. Map category to domain
    domain = category_to_domain_map[category]
    
    # 2. Get available agents for domain
    agents = get_agents_by_domain(domain)
    
    # 3. Calculate workload scores
    for agent in agents:
        score = (open_tickets * 2.0) + (recent_tickets * 0.5)
    
    # 4. For high priority, choose least busy
    if priority_score > 75:
        return min_workload_agent
    
    # 5. For normal priority, distribute among top 3
    return round_robin(top_3_least_busy)
```

---

## 📈 Analytics & Metrics

The system tracks comprehensive metrics:

### Ticket Metrics
- **Volume Over Time**: Daily/weekly ticket counts
- **Category Distribution**: Breakdown by issue type
- **Severity Distribution**: Low, Medium, High, Critical counts
- **Status Distribution**: Open, In Progress, Resolved, etc.
- **Resolution Time**: Average, min, max resolution times

### Agent Metrics
- **Workload**: Current open tickets per agent
- **Performance**: Total tickets handled
- **Resolution Rate**: Percentage of resolved tickets
- **Average Resolution Time**: Per-agent efficiency metric

### System Health
- **Spam Detection Rate**: Percentage of spam filtered
- **Auto-Resolution Rate**: KB/LLM resolution percentage
- **Response Time**: Average first response time

---

## 🧪 Testing

### Manual Testing

1. **Test Spam Detection**
   ```
   Message: "CLICK HERE NOW!!! FREE MONEY! BUY NOW!!!"
   Expected: Flagged as spam
   ```

2. **Test KB Resolution**
   ```
   Message: "How do I reset my password?"
   Expected: Auto-resolved with KB answer
   ```

3. **Test Smart Routing**
   ```
   Message: "WiFi is not working"
   Expected: Routed to Network Agent
   
   Message: "Laptop screen broken"
   Expected: Routed to Hardware Agent
   ```

4. **Test Priority Scoring**
   ```
   Message: "Server on fire!"
   Expected: Critical severity, priority score ~100
   ```

### Automated Testing

```bash
# Run backend tests
cd backend
python test_client.py
```

---

## 🎯 Challenges & Solutions

### Challenge 1: Context Preservation in LLM Responses
**Problem**: LLM sometimes repeats KB content verbatim or loses context
**Solution**: 
- Implemented `normalize_repeated_content()` to deduplicate text
- Crafted specific prompts with "plain language" instructions
- Added pattern matching to detect and prevent repetition

### Challenge 2: Load Balancing Without Database Overload
**Problem**: Calculating workload for each agent on every assignment
**Solution**:
- Implemented caching strategy with recent ticket counts
- Used efficient SQL queries with `func.count()` aggregation
- Limited query scope to open/active tickets only

### Challenge 3: Frontend State Management
**Problem**: Keeping ticket list, filters, and modal state synchronized
**Solution**:
- Centralized API calls in `api.ts` module
- Reload ticket list after any mutation
- React state management with proper dependency arrays

### Challenge 4: Spam Detection False Positives
**Problem**: Legitimate urgent messages flagged as spam
**Solution**:
- Multi-criteria detection (not just keywords)
- Threshold-based scoring system
- Excludes legitimate urgency words from spam keywords

---

## 🚀 Future Enhancements

### Short-term
- [ ] Email notifications for ticket updates
- [ ] File attachment support
- [ ] Ticket priority manual override
- [ ] Agent availability status
- [ ] SLA (Service Level Agreement) tracking

### Long-term
- [ ] Machine learning-based classification (replace rules)
- [ ] Multi-language support
- [ ] Mobile app (React Native)
- [ ] Integration with Slack/Teams
- [ ] Advanced analytics with charts library
- [ ] Knowledge base admin interface

---

## 📝 API Documentation

### Authentication

**POST** `/api/login`
```json
Request:
{
  "username": "agent_it",
  "password": "password"
}

Response:
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "role": "agent",
  "username": "agent_it"
}
```

### Chat

**POST** `/api/chat`
```json
Request:
{
  "message": "How do I reset my password?"
}

Response:
{
  "resolved": true,
  "reply": "To reset your password, go to...",
  "confidence": 0.89,
  "ticket_id": null
}
```

### Tickets

**GET** `/api/tickets?status=open&my_tickets=true`

**GET** `/api/tickets/{id}`

**PATCH** `/api/tickets/{id}`

**POST** `/api/tickets/{id}/messages`

### Analytics

**GET** `/api/analytics/dashboard` - Comprehensive metrics

**GET** `/api/analytics/volume?days=7` - Ticket volume stats

**GET** `/api/analytics/agent-performance` - Per-agent metrics

**GET** `/api/analytics/trends?days=30` - Trend analysis

Full API documentation available at `/docs` when server is running.

---

## 📂 Project Structure

```
ai_ticketing_system/
├── backend/
│   ├── app/
│   │   ├── services/           # Business logic layer
│   │   │   ├── spam_detector.py
│   │   │   ├── ticket_classifier.py
│   │   │   ├── knowledge_base.py
│   │   │   ├── ticket_router.py
│   │   │   └── analytics.py
│   │   ├── main.py            # FastAPI app & routes
│   │   ├── models.py          # Database models
│   │   ├── auth.py            # Authentication logic
│   │   ├── config.py          # Configuration
│   │   ├── database.py        # DB connection
│   │   ├── llm.py             # LLM integration
│   │   └── kb.json            # Knowledge base
│   ├── requirements.txt
│   └── test_client.py
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── AgentDashboard.tsx
│   │   │   ├── TicketModal.tsx
│   │   │   └── AnalyticsDashboard.tsx
│   │   ├── api.ts            # API client
│   │   ├── types.ts          # TypeScript types
│   │   ├── utils.ts          # Helper functions
│   │   ├── styles.css        # Custom styles
│   │   ├── App.tsx           # Root component
│   │   └── main.tsx          # Entry point
│   ├── index.html            # Employee chatbot
│   ├── login.html            # Login page
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
└── README.md
```

---

## 👨‍💻 Author

**Legend-Raj**

- GitHub: [@Legend-Raj](https://github.com/Legend-Raj)
- Project: **ResolveIQ** - AI-Powered Helpdesk System
- Year: 2026

---

## 🤝 Contributing

This is a college project, but suggestions and feedback are welcome! Key areas for contribution:
- Additional test cases
- UI/UX improvements
- Documentation enhancements
- Bug reports

---

## 📄 License

MIT License - This project is open-source and available for educational purposes.

---

## 👨‍💻 About This Project

This system was developed as a comprehensive college project to demonstrate:

- **Full-Stack Development**: Modern frontend and backend integration
- **AI Integration**: Practical application of ML models
- **System Design**: Service-oriented architecture principles
- **Problem Solving**: Real-world IT helpdesk challenges
- **Clean Code**: Maintainable, documented, type-safe code

### Learning Outcomes
- Designed and implemented a multi-tier web application
- Integrated AI/ML models for practical automation
- Built RESTful APIs with proper authentication
- Created responsive, user-friendly interfaces
- Applied software engineering best practices
- Gained experience with modern development tools

---

## 🙏 Acknowledgments

- **FastAPI Community** - Excellent framework and documentation
- **Hugging Face** - Pre-trained models and transformers library
- **React Team** - Powerful UI framework
- **Open Source Community** - Inspiration and learning resources

---

<div align="center">

**Built with ❤️ by Legend-Raj**

*A College Development Project - 2026*

🔗 [GitHub Profile](https://github.com/Legend-Raj) | 📧 [Report Issues](https://github.com/Legend-Raj/ResolveIQ/issues)

---

© 2026 Legend-Raj. All rights reserved.

</div>
