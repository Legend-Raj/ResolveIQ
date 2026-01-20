# 🎯 ResolveIQ Frontend

**Modern React + TypeScript dashboard for ResolveIQ with real-time updates and analytics**

**Author**: Legend-Raj | [GitHub](https://github.com/Legend-Raj)

---

## 🌟 Features

- **🎨 Modern UI**: Clean, custom-designed interface
- **📊 Analytics Dashboard**: Real-time metrics and charts
- **🎫 Ticket Management**: Full CRUD with filtering and search
- **💬 Message Threading**: Complete conversation history
- **🔐 Secure Authentication**: JWT-based with role management
- **📱 Responsive Design**: Works on all devices
- **⚡ Fast Performance**: Vite build tool, optimized assets
- **🎯 Type-Safe**: Full TypeScript coverage

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env if needed (default backend URL: http://127.0.0.1:8000)
```

### 3. Start Development Server

```bash
npm run dev
```

**Frontend will start at:** http://localhost:5173

---

## 📦 Available Scripts

```bash
# Development server with hot reload
npm run dev

# Type checking
npm run type-check

# Build for production
npm run build

# Preview production build
npm run preview
```

---

## 🎨 Project Structure

```
frontend/
├── src/
│   ├── components/           # React components
│   │   ├── AgentDashboard.tsx      # Main dashboard
│   │   ├── TicketModal.tsx         # Ticket details modal
│   │   └── AnalyticsDashboard.tsx  # Analytics interface
│   ├── api.ts               # API client with error handling
│   ├── types.ts             # TypeScript type definitions
│   ├── utils.ts             # Helper functions
│   ├── styles.css           # Custom CSS with modern design
│   ├── App.tsx              # Root component
│   └── main.tsx             # Entry point
├── index.html               # Employee chatbot interface
├── login.html               # Login page
├── package.json             # Dependencies
├── tsconfig.json            # TypeScript configuration
├── vite.config.ts           # Vite configuration
├── .env.example             # Environment template
└── README.md               # This file
```

---

## 🔐 User Interfaces

### 1. Login Page (`/login.html`)
- Unified authentication
- Role-based redirection
- Clean, modern design

### 2. Employee Interface (`/index.html`)
- AI-powered chat
- Instant issue resolution
- Ticket creation
- Real-time responses

### 3. Agent Dashboard (`/agent.html` → React App)
- Ticket list with filters
- Advanced search
- Analytics dashboard
- Ticket details modal
- Message threading
- Status management

---

## 📊 Features Breakdown

### Agent Dashboard
- **Sidebar Filters:**
  - All tickets
  - Unassigned tickets
  - My tickets
  - Filter by status (open, in_progress, pending, resolved, closed)
  - Spam folder

- **Ticket Cards:**
  - Priority badges
  - Status indicators
  - Category tags
  - Severity levels
  - Assignee information
  - Time stamps

- **Search:**
  - Real-time search
  - Search by message, reporter, category

### Analytics Dashboard
- **Metrics:**
  - Total tickets
  - Open tickets
  - Resolved tickets
  - Resolution rate
  - Average resolution time

- **Charts:**
  - Ticket volume trends (7/30 days)
  - Category distribution
  - Severity breakdown
  - Agent performance table

### Ticket Modal
- Full ticket details
- Complete message thread
- Status management
- Priority scoring
- Reply functionality
- Real-time updates

---

## 🎨 Design System

### Color Palette
```css
Primary:   #6366F1 (Indigo)
Accent:    #EC4899 (Pink)
Success:   #22C55E (Green)
Warning:   #F59E0B (Amber)
Danger:    #EF4444 (Red)
```

### Typography
- Font: Inter (modern, clean)
- Gradient text for headings
- Professional hierarchy

### Components
- Custom shadows (6 levels)
- Smooth animations
- Glassmorphism effects
- Modern badges
- Gradient backgrounds

---

## 🔧 Configuration

### Environment Variables

Create `.env` file:

```env
# Backend API URL
VITE_API_BASE_URL=http://127.0.0.1:8000

# API Timeout (ms)
VITE_API_TIMEOUT=30000

# App Configuration
VITE_APP_NAME=ResolveIQ
VITE_APP_VERSION=2.0.0
VITE_ENVIRONMENT=development
```

### Vite Configuration

See `vite.config.ts` for:
- Build optimization
- Dev server settings
- Plugin configuration

### TypeScript Configuration

See `tsconfig.json` for:
- Strict type checking
- Path aliases
- JSX configuration

---

## 📡 API Integration

### API Client (`src/api.ts`)

Centralized API calls with:
- Type-safe requests/responses
- Automatic error handling
- Token management
- Session validation
- Request interceptors

**Example usage:**
```typescript
import { api } from './api';

// Get all tickets
const tickets = await api.getTickets();

// Filter tickets
const openTickets = await api.getTickets({ status: 'open' });

// Send chat message
const response = await api.sendMessage('How do I reset my password?');

// Get analytics
const metrics = await api.getDashboardAnalytics();
```

---

## 🎯 Authentication Flow

1. User logs in at `/login.html`
2. Backend validates credentials
3. JWT token returned with user role
4. Token stored in localStorage
5. User redirected based on role:
   - **Employees** → `/index.html` (chatbot)
   - **Agents/Admins** → `/agent.html` (dashboard)
6. Token sent with all API requests
7. Auto-logout on token expiration

---

## 🚀 Production Build

### Build for Production

```bash
npm run build
```

Output directory: `dist/`

### Preview Production Build

```bash
npm run preview
```

### Deploy

**Static Hosting (Vercel, Netlify, etc.):**
1. Build the project: `npm run build`
2. Deploy `dist/` folder
3. Configure environment variables
4. Set up redirects for SPA

**Example `_redirects` (Netlify):**
```
/agent.html /agent.html 200
/index.html /index.html 200
/login.html /login.html 200
/* /index.html 404
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5173
# Windows
netstat -ano | findstr :5173
taskkill /PID <pid> /F

# Linux/Mac
lsof -ti:5173 | xargs kill -9
```

### Module Not Found
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Backend Connection Error
- Verify backend is running on `http://127.0.0.1:8000`
- Check CORS settings in backend
- Verify `VITE_API_BASE_URL` in `.env`

### TypeScript Errors
```bash
# Run type checking
npm run type-check

# Clear TypeScript cache
rm -rf node_modules/.cache
```

---

## 📱 Browser Support

- Chrome/Edge: Latest 2 versions
- Firefox: Latest 2 versions
- Safari: Latest 2 versions
- Mobile browsers: iOS Safari 12+, Chrome Android

---

## 🎓 Development Tips

### Hot Module Replacement (HMR)
Vite provides instant HMR - changes reflect immediately without full page reload.

### TypeScript
- All components are fully typed
- Use types from `src/types.ts`
- Add new types as needed

### State Management
- Local component state (useState)
- No global state library (keep it simple)
- API calls on-demand

### Code Style
- Use functional components
- TypeScript strict mode
- ESLint/Prettier recommended

---

## 📖 Documentation

- **Main README**: Project overview
- **ARCHITECTURE.md**: Technical architecture
- **DEVELOPMENT.md**: Developer guide
- **API Docs**: Backend API documentation

---

## 🔄 Updates & Maintenance

### Update Dependencies
```bash
# Check for updates
npm outdated

# Update packages
npm update

# Update to latest (careful!)
npm install <package>@latest
```

### Security Audits
```bash
# Check for vulnerabilities
npm audit

# Fix automatically
npm audit fix
```

---

## 📝 License

MIT License - See LICENSE file in project root

---

<div align="center">

**🎯 ResolveIQ Frontend**

*Developed by Legend-Raj*

🔗 [GitHub](https://github.com/Legend-Raj) | 📧 [Project Repository](https://github.com/Legend-Raj/ResolveIQ)

</div>
