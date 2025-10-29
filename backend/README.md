AI Chatbot Ticketing MVP

This is a minimal prototype for the Smart Helpdesk Chatbot MVP.

Goals for this sprint:
- Provide an AI chat endpoint that attempts to resolve common issues using a small Knowledge Base (KB).
- If the bot cannot resolve an issue (low confidence), create a ticket that a human agent can view and resolve.
- Categorize tickets roughly by severity for routing.

How to run (dev):

1. From the workspace root run the Python environment setup (see note below) and install packages.
2. Start the app (run from `backend`):

```bash
# from workspace root
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Endpoints:
- POST /chat  -> {"user": "alice", "message": "..."}
- GET  /tickets -> list tickets (created when bot cannot resolve)

Frontend (static)
------------------
The static frontend has been moved to the repository root under `frontend/`.

To serve the frontend locally (CORS is enabled for port 3000 in development):

```bash
cd frontend
python -m http.server 3000
```

Then open:
- http://localhost:3000/index.html (employee chat)
- http://localhost:3000/agent.html (agent dashboard)

Notes:
- This prototype uses TF-IDF similarity against a small KB for quick, dependency-light POC.
- For production we will replace TF-IDF with semantic embeddings and add SSO, RBAC and persistent DB like Postgres.
