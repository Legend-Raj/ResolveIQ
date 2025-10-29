# Frontend (React + TypeScript)

This folder contains a minimal React + TypeScript admin UI scaffold for the agent dashboard.

To run locally:

1. From `frontend/` install dependencies (npm or yarn):

```bash
npm install
# or
# yarn
```

2. Start the dev server:

```bash
npm run dev
```

The app expects the backend API at `http://127.0.0.1:8000` (same as the existing prototype). It uses `localStorage.access_token` for auth the same way the previous admin HTML demo did.

Notes:
- UI structure and layout were migrated from the legacy `agent_example.html` but the color theme was intentionally changed.
- This is a minimal scaffold (Vite). If you want me to add routing, state management, or to wire live sockets, tell me which pieces to add next.
Frontend (Static) for Chatbot MVP

This folder contains a minimal static frontend to interact with the backend chatbot and an agent dashboard. It now lives at the repository root (`./frontend`).

How to run locally:

1. Start the backend (if not already running):

```bash
cd c:/Users/Nadeshwar/Desktop/ai_ticket/backend
C:/Users/Nadeshwar/Desktop/ai_ticket/.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

2. Serve the frontend directory on port 3000 (so CORS allows requests):

```bash
cd c:/Users/Nadeshwar/Desktop/ai_ticket/frontend
python -m http.server 3000
```

3. Open the user chat widget:
   http://localhost:3000/index.html

4. Open the agent dashboard:
   http://localhost:3000/agent.html

Notes:
- This is a simple static JS UI for demo purposes. For production, move to React/TypeScript and add authentication (SSO) and WebSocket real-time updates.
