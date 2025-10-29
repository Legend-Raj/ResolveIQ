# AI Helpdesk Frontend# Frontend (React + TypeScript)



React + TypeScript frontend for the AI Helpdesk Ticketing System with role-based interfaces.This folder contains a minimal React + TypeScript admin UI scaffold for the agent dashboard.



## FeaturesTo run locally:



- **Unified Login Page**: Single login for all users with role-based routing1. From `frontend/` install dependencies (npm or yarn):

- **Employee Chatbot**: Simple chat interface for issue resolution

- **Agent Dashboard**: Advanced ticket management with filters```bash

- **Role-Based Access**: Automatic redirection based on user rolenpm install

- **Real-time Updates**: Live ticket status and messaging# or

# yarn

## Tech Stack```



- **React 18**: UI framework2. Start the dev server:

- **TypeScript**: Type safety

- **Vite**: Fast build tool and dev server```bash

- **Static HTML/CSS**: Login and chatbot pagesnpm run dev

```

## Setup

The app expects the backend API at `http://127.0.0.1:8000` (same as the existing prototype). It uses `localStorage.access_token` for auth the same way the previous admin HTML demo did.

### 1. Install Dependencies

Notes:

```powershell- UI structure and layout were migrated from the legacy `agent_example.html` but the color theme was intentionally changed.

cd C:\Users\Nadeshwar\Desktop\ai_ticket\frontend- This is a minimal scaffold (Vite). If you want me to add routing, state management, or to wire live sockets, tell me which pieces to add next.

npm installFrontend (Static) for Chatbot MVP

```

This folder contains a minimal static frontend to interact with the backend chatbot and an agent dashboard. It now lives at the repository root (`./frontend`).

### 2. Start Development Server

How to run locally:

```powershell

npm run dev1. Start the backend (if not already running):

```

```bash

The frontend will be available at: **http://localhost:5173** (or 5174/5175 if port is in use)cd c:/Users/Nadeshwar/Desktop/ai_ticket/backend

C:/Users/Nadeshwar/Desktop/ai_ticket/.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Vite will automatically open a new browser tab and provide hot reload during development.```



## Project Structure2. Serve the frontend directory on port 3000 (so CORS allows requests):



``````bash

frontend/cd c:/Users/Nadeshwar/Desktop/ai_ticket/frontend

├── src/python -m http.server 3000

│   ├── components/```

│   │   ├── AgentDashboard.tsx    # Main agent dashboard

│   │   └── TicketModal.tsx       # Ticket detail modal3. Open the user chat widget:

│   ├── App.tsx                   # Root React component   http://localhost:3000/index.html

│   ├── main.tsx                  # React entry point

│   └── styles.css                # Component styles4. Open the agent dashboard:

├── login.html                    # Unified login page (entry point)   http://localhost:3000/agent.html

├── index.html                    # Employee chatbot interface

├── agent.html                    # React admin dashboard mountNotes:

├── style.css                     # Chatbot styles- This is a simple static JS UI for demo purposes. For production, move to React/TypeScript and add authentication (SSO) and WebSocket real-time updates.

├── agent.css                     # Dashboard styles
└── package.json                  # Dependencies
```

## Pages

### 1. Login Page (`login.html`)
- **URL**: http://localhost:5173/login.html
- **Purpose**: Entry point for all users
- **Features**:
  - Username/password authentication
  - Calls `/login` API endpoint
  - Role-based redirect:
    - Employee → `index.html` (chatbot)
    - Agent/Admin → `agent.html` (dashboard)
  - Stores JWT token in localStorage

### 2. Employee Chatbot (`index.html`)
- **URL**: http://localhost:5173/index.html
- **Access**: Employees only (auto-redirected from login)
- **Features**:
  - Chat with AI assistant
  - Auto-resolves common issues
  - Creates tickets when needed
  - View ticket links
  - Session management

### 3. Agent Dashboard (`agent.html`)
- **URL**: http://localhost:5173/agent.html
- **Access**: Agents/Admins only
- **Features**:
  - View all tickets with filters
  - Click to open ticket details
  - Add messages/replies
  - Update ticket status
  - Sidebar filters:
    - All tickets
    - Unassigned
    - My open tickets
    - By status (Open, Pending, Solved, Closed)
    - Spam folder

## Authentication Flow

1. User opens **login.html**
2. Enters credentials
3. Backend returns:
   ```json
   {
     "access_token": "jwt_token",
     "token_type": "bearer",
     "role": "employee|agent|admin",
     "username": "user123"
   }
   ```
4. Frontend stores in localStorage
5. Redirects based on role
6. Protected pages check token on load

## API Integration

Backend URL: `http://127.0.0.1:8000`

### Endpoints Used
- `POST /login` - Authentication
- `POST /chat` - Send chat messages
- `GET /tickets` - List tickets (with filters)
- `GET /tickets/{id}` - Get ticket details
- `GET /tickets/{id}/messages` - Get conversation
- `POST /tickets/{id}/messages` - Reply to ticket
- `PATCH /tickets/{id}` - Update ticket

### Query Parameters (Tickets)
```
?status=open              # Filter by status
?assignee=agent_john      # Filter by agent
?assignee=unassigned      # Show unassigned
?my_tickets=true          # Show my tickets (agent)
?is_spam=true             # Show spam
```

## Demo Credentials

### Employees
- `employee_1` / `password`

### Agents
- `agent_john` / `password` (General)
- `agent_it` / `password` (IT Specialist)
- `agent_network` / `password` (Network)
- `agent_hardware` / `password` (Hardware)
- `agent_software` / `password` (Software)

## Development

### Hot Reload
Vite provides instant hot module replacement (HMR). Changes to `.tsx`, `.ts`, `.html`, and `.css` files will update instantly in the browser.

### TypeScript Compilation
```powershell
npm run build
```

### Type Checking
TypeScript errors will show in the terminal and browser console.

## Building for Production

```powershell
npm run build
```

Outputs to `dist/` folder. Serve with any static file server.

## CORS Configuration

Backend must allow frontend origin. Current allowed origins:
- `http://localhost:5173`
- `http://localhost:5174`
- `http://localhost:5175`
- `http://127.0.0.1:5173-5175`

## Troubleshooting

### Port Already in Use
Vite will automatically try ports 5174, 5175 if 5173 is busy.

### Login Fails with "Failed to fetch"
- Ensure backend is running at `http://127.0.0.1:8000`
- Check CORS settings in backend
- Verify browser console for errors

### Token Expired
Logout and login again. Tokens expire after 24 hours (configurable in backend).

### React Components Not Updating
- Clear browser cache
- Check browser console for errors
- Restart Vite dev server

## Testing the Application

### Test Employee Flow
1. Open http://localhost:5173/login.html
2. Login as `employee_1` / `password`
3. Should redirect to chatbot
4. Try asking: "How do I reset my password?"

### Test Agent Flow
1. Logout from chatbot
2. Login as `agent_john` / `password`
3. Should redirect to admin dashboard
4. Try clicking sidebar filters

### Test Spam Detection
As employee, send message:
```
CLICK HERE NOW!!! FREE MONEY! BUY NOW LIMITED TIME!!!
```
Should be flagged as spam.

## Contributing

When making changes:
1. Edit `.tsx` files in `src/`
2. Vite will hot-reload automatically
3. Check for TypeScript errors
4. Test in browser before committing
