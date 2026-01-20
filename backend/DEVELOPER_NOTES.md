Developer Notes — AI Chatbot Ticketing MVP
=================================================

Purpose
-------
This file documents what was implemented in the repository, how to run and test the prototype, and where to find key pieces of code. Keep this file in the repo so you don't have to rely on chat history.

High-level summary
------------------
- Backend: FastAPI application at `backend/app/main.py`.
- Data models (SQLModel) at `backend/app/models.py` (Ticket, TicketMessage, User).
- Knowledge Base: `backend/app/kb.json` (small KB used by TF-IDF prototype).
- Frontend: static HTML/JS in `backend/frontend/` (index.html for employees, agent.html for agents, user_ticket.html for reporters).
 - Frontend: static HTML/JS located at `frontend/` in the repository root (index.html for employees, agent.html for agents, user_ticket.html for reporters).
- Auth: simple JWT-based login `/login` issuing HS256 tokens. Default seeded users: `employee_1` and `agent_john` (password: `password`).
- Storage: SQLite DB `backend/chatbot_tickets.db` (created automatically).

What I implemented (detailed)
-----------------------------
1. Chatbot behavior
   - `/chat` endpoint takes message and attempts TF-IDF similarity against `kb.json`.
   - If similarity >= THRESHOLD (0.50), an automatic KB reply is returned (resolved=true).
   - Otherwise a Ticket is created and the initial user message stored in `TicketMessage`.

2. Ticketing & agent workflow
   - Tickets stored in SQLite via SQLModel (`Ticket` table).
   - Ticket messages are stored in `TicketMessage` and represent a message thread.
   - Agents can view all tickets; employees can only see their own tickets.
   - Endpoints added: GET `/tickets`, GET `/tickets/{id}`, GET `/tickets/{id}/messages`, POST `/tickets/{id}/messages`, PATCH `/tickets/{id}`.

3. Authentication & roles
   - Simple JWT-based login at POST `/login` (body: {username, password}).
   - Tokens are required for user-facing operations: `/chat`, `/tickets`, message posting, etc.
   - Roles: `employee` (reporter) and `agent` (can view and act on all tickets).
   - Default seeded users: `employee_1` / `password`, `agent_john` / `password`.

4. Frontend
   - `index.html` — employee chat widget + login/logout. After login it calls `/chat` with Bearer token.
   - `agent.html` — agent dashboard to list tickets, open a simple ticket window, send replies, and resolve tickets. Uses Bearer tokens.
   - `user_ticket.html` — allows a reporter to view a ticket thread and post replies.
   - CORS enabled for `http://localhost:3000` in `app.main` for local dev.

Files added or changed (important)
---------------------------------
- backend/app/main.py — main FastAPI app, auth, endpoints, KB usage.
- backend/app/models.py — SQLModel models (Ticket, TicketMessage, User).
- backend/app/kb.json — knowledge base used by TF-IDF.
- backend/requirements.txt — dependencies (fastapi, uvicorn, scikit-learn, sqlmodel, python-jose, etc.).
- backend/test_client.py — a scripted TestClient-based test harness that logs in and exercises the chat and ticket flows.
- backend/frontend/* — static frontend UI files.
- backend/DEVELOPER_NOTES.md — this file (you are reading it).

How to run (development)
------------------------
Prerequisite: Python 3.10+ and a virtual environment (a venv has already been configured in this workspace).

1) Install dependencies (from backend directory):

```bash
cd c:/Users/Legend-Raj/Desktop/ai_ticket/backend
C:/Users/Legend-Raj/Desktop/ai_ticket/.venv/Scripts/python.exe -m pip install -r requirements.txt
```

2) Start the backend API (FastAPI/uvicorn):

```bash
C:/Users/Legend-Raj/Desktop/ai_ticket/.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

3) Serve the static frontend (from `frontend/` at the repository root) on port 3000 so CORS is allowed:

```bash
cd c:/Users/Legend-Raj/Desktop/ai_ticket/frontend
python -m http.server 3000
```

4) Open UIs in the browser:
- Employee chat: http://localhost:3000/index.html (login as `employee_1/password`)
- Agent dashboard: http://localhost:3000/agent.html (login as `agent_john/password`)
- Employee ticket view (opening links from chat): `user_ticket.html` (opens when you click the link that is shown after ticket creation)

How to run automated tests
--------------------------
There's a small test harness that uses FastAPI's TestClient and performs a login and full flow:

```bash
C:/Users/Legend-Raj/Desktop/ai_ticket/.venv/Scripts/python.exe C:/Users/Legend-Raj/Desktop/ai_ticket/backend/test_client.py
```

This script creates tickets and simulates an agent replying and resolving them.

Default credentials (dev only)
----------------------------
- employee_1 / password  (role: employee)
- agent_john / password  (role: agent)

Important variables & tuning
---------------------------
- `THRESHOLD` in `backend/app/main.py` controls the TF-IDF similarity required for auto-resolution (default 0.50).
- `SECRET_KEY` in `app.main` is hard-coded for the prototype; set it via environment variables in production.

Where data is stored
--------------------
- SQLite DB file: `backend/chatbot_tickets.db` (auto-created by SQLModel on first run).
- KB JSON: `backend/app/kb.json` — edit to add or tweak articles.

How to reset the DB
-------------------
Remove the SQLite file and restart the backend to recreate tables and seed default users:

```bash
rm backend/chatbot_tickets.db
# then restart the backend
```

Security notes
--------------
- The current auth is a minimal JWT implementation for prototyping. For production use:
  - Use proper password hashing (bcrypt or Argon2). The prototype used SHA-256 for simplicity.
  - Protect SECRET_KEY and do not hard-code it.
  - Integrate with corporate SSO/AD (OIDC/SAML) for authentication and role mapping.
  - Use HTTPS/TLS in production and tighten CORS policies.

Next recommended improvements
---------------------------
1. Replace TF-IDF KB retrieval with embeddings (sentence-transformers or cloud embeddings) + vector DB (Weaviate/Redis/Milvus).
2. Add real-time WebSocket chat for agent-user live conversations instead of opening a new window.
3. Add email/SMS notifications when an agent posts a message to a ticket.
4. Replace SHA-256 password hashing with bcrypt/Argon2 and enable proper user management.
5. Add CI (GitHub Actions) for tests and linting.

Troubleshooting
---------------
- If the frontend reports CORS errors, ensure backend is running and that you served the frontend on port 3000.
- If login fails, check the backend logs for errors; you can reset the DB and let the default users be re-seeded.
- If `passlib`/`bcrypt` issues appear during installs, the prototype now uses SHA256 hashing; you can remove `passlib` from requirements when moving to production-ready hashing.

Optional local LLM (Flan-T5) support
-----------------------------------
- This prototype can optionally use a local Flan-T5 model (e.g. `google/flan-t5-small`) to attempt generation before creating a ticket.
- This is optional because `transformers` and `torch` are fairly large and may fail to load in constrained environments.
- To enable local generation, install the optional dependencies in the backend venv:

```bash
# from backend directory
C:/Users/Legend-Raj/Desktop/ai_ticket/.venv/Scripts/python.exe -m pip install transformers torch --upgrade
```

- The module `backend/app/llm.py` implements a lazy loader and `generate_llm_response(prompt)` helper. The main `/chat` handler will use the model if available and will fall back to the TF-IDF behavior if loading/generation fails.


Contact / next steps
--------------------
If you want me to continue, tell me which of the recommended improvements to implement next (e.g., embeddings, WebSocket chat, email notifications, SSO). I'll update the todo list and start implementing.
