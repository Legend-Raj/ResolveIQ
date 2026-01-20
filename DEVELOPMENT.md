# 🛠️ Development Guide

**ResolveIQ - AI-Powered Helpdesk System**  
**Author**: Legend-Raj | [GitHub](https://github.com/Legend-Raj)

This document provides guidelines for developers working on or extending ResolveIQ.

---

## Table of Contents

1. [Development Setup](#development-setup)
2. [Code Style & Standards](#code-style--standards)
3. [Project Structure](#project-structure)
4. [Adding New Features](#adding-new-features)
5. [Testing Guidelines](#testing-guidelines)
6. [Deployment](#deployment)
7. [Troubleshooting](#troubleshooting)

---

## Development Setup

### Initial Setup

```bash
# Clone repository
git clone <repository-url>
cd ai_ticketing_system

# Backend setup
cd backend
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\Activate.ps1 on Windows
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

### Running Development Servers

**Terminal 1 - Backend**:
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev
```

### IDE Setup

#### VS Code Recommended Extensions
- Python (Microsoft)
- Pylance
- ESLint
- Prettier
- TypeScript and JavaScript Language Features

#### VS Code Settings (.vscode/settings.json)
```json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "typescript.tsdk": "node_modules/typescript/lib"
}
```

---

## Code Style & Standards

### Python (Backend)

#### Style Guide
Follow [PEP 8](https://pep8.org/) with these specifics:
- Line length: 100 characters (not 79)
- Use type hints for all functions
- Docstrings for all public functions/classes
- Use f-strings for string formatting

#### Example:
```python
def calculate_priority(
    severity: str,
    confidence: float,
    message: str
) -> float:
    """
    Calculate ticket priority score.
    
    Args:
        severity: Ticket severity level (low, medium, high, critical)
        confidence: Classification confidence (0.0 to 1.0)
        message: Original ticket message
        
    Returns:
        Priority score from 0 to 100
    """
    # Implementation
    pass
```

#### Naming Conventions
- Classes: `PascalCase` (e.g., `TicketClassifier`)
- Functions: `snake_case` (e.g., `get_ticket_by_id`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_RETRIES`)
- Private members: `_leading_underscore` (e.g., `_internal_method`)

### TypeScript (Frontend)

#### Style Guide
- Use functional components with hooks
- Type everything (no `any`)
- Use interfaces for object shapes
- Use enums for fixed sets of values

#### Example:
```typescript
interface TicketProps {
  ticket: Ticket;
  onUpdate: (ticket: Ticket) => void;
}

export function TicketCard({ ticket, onUpdate }: TicketProps) {
  // Implementation
}
```

#### Naming Conventions
- Components: `PascalCase` (e.g., `TicketModal`)
- Functions: `camelCase` (e.g., `handleSubmit`)
- Interfaces: `PascalCase` with `I` prefix optional (e.g., `Ticket` or `ITicket`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `API_BASE`)

---

## Project Structure

### Backend Organization

```
backend/app/
├── services/           # Business logic (pure functions)
│   ├── __init__.py
│   ├── spam_detector.py
│   ├── ticket_classifier.py
│   ├── knowledge_base.py
│   ├── ticket_router.py
│   └── analytics.py
├── main.py            # FastAPI app, routes, request handlers
├── models.py          # Database models (SQLModel)
├── auth.py            # Authentication logic
├── config.py          # Configuration settings
├── database.py        # Database connection
├── llm.py             # LLM integration
└── kb.json            # Knowledge base data
```

**Design Principle**: Services are independent modules that can be imported and used in isolation. They don't depend on FastAPI.

### Frontend Organization

```
frontend/src/
├── components/        # React components
│   ├── AgentDashboard.tsx
│   ├── TicketModal.tsx
│   └── AnalyticsDashboard.tsx
├── api.ts            # API client (all backend calls)
├── types.ts          # TypeScript type definitions
├── utils.ts          # Helper functions
├── styles.css        # Global styles
├── App.tsx           # Root component
└── main.tsx          # Entry point
```

---

## Adding New Features

### Adding a New Service (Backend)

1. **Create service file**: `backend/app/services/my_feature.py`

```python
"""
My Feature Service

Description of what this service does.
"""

class MyFeatureService:
    """Service for my feature"""
    
    def __init__(self):
        # Initialize
        pass
    
    def do_something(self, input: str) -> str:
        """
        Do something useful.
        
        Args:
            input: Description of input
            
        Returns:
            Description of output
        """
        # Implementation
        return result
```

2. **Export from __init__.py**:

```python
from .my_feature import MyFeatureService

__all__ = [
    # ... existing exports
    "MyFeatureService",
]
```

3. **Use in main.py**:

```python
from .services import MyFeatureService

my_service = MyFeatureService()

@app.get("/api/my-endpoint")
def my_endpoint():
    result = my_service.do_something("input")
    return {"result": result}
```

### Adding a New Component (Frontend)

1. **Create component file**: `frontend/src/components/MyComponent.tsx`

```typescript
/**
 * My Component
 * 
 * Description of what this component does
 */

import React, { useState } from 'react';
import type { MyType } from '../types';

interface MyComponentProps {
  data: MyType;
  onAction: () => void;
}

export default function MyComponent({ data, onAction }: MyComponentProps) {
  const [state, setState] = useState<string>('');
  
  return (
    <div className="my-component">
      {/* JSX */}
    </div>
  );
}
```

2. **Add types if needed**: `frontend/src/types.ts`

```typescript
export interface MyType {
  id: number;
  name: string;
}
```

3. **Use in parent component**:

```typescript
import MyComponent from './components/MyComponent';

function ParentComponent() {
  return <MyComponent data={data} onAction={handleAction} />;
}
```

### Adding a New API Endpoint

1. **Define request/response models** in `main.py`:

```python
class MyRequest(BaseModel):
    field: str

class MyResponse(BaseModel):
    result: str
```

2. **Add route**:

```python
@app.post("/api/my-endpoint", response_model=MyResponse, tags=["MyFeature"])
def my_endpoint(
    req: MyRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Endpoint description for API docs.
    """
    # Implementation
    return MyResponse(result="data")
```

3. **Add to API client** in `frontend/src/api.ts`:

```typescript
export const api = {
  // ... existing methods
  
  async myEndpoint(field: string): Promise<string> {
    const response = await fetch(`${API_BASE}/api/my-endpoint`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ field })
    });
    const data = await handleResponse<{ result: string }>(response);
    return data.result;
  }
};
```

### Extending the Knowledge Base

Edit `backend/app/kb.json`:

```json
{
  "id": "kb_new",
  "title": "Issue Title",
  "content": "Resolution steps...",
  "tags": ["tag1", "tag2"]
}
```

**Best Practices**:
- Use clear, concise titles
- Provide step-by-step resolutions
- Add relevant tags for better matching
- Test similarity matching after adding

---

## Testing Guidelines

### Backend Testing

#### Manual Testing with Python
```python
# test_my_feature.py
from app.services import MyFeatureService

def test_my_feature():
    service = MyFeatureService()
    result = service.do_something("input")
    assert result == "expected", f"Got {result}"
    print("✓ Test passed")

if __name__ == "__main__":
    test_my_feature()
```

#### API Testing with curl
```bash
# Test login
curl -X POST http://127.0.0.1:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"employee_1","password":"password"}'

# Test authenticated endpoint
TOKEN="your_jwt_token"
curl -X GET http://127.0.0.1:8000/api/tickets \
  -H "Authorization: Bearer $TOKEN"
```

#### Using the Swagger UI
Navigate to `http://127.0.0.1:8000/docs` for interactive API testing.

### Frontend Testing

#### Manual Testing Checklist
- [ ] Login works for all user types
- [ ] Ticket list loads and displays correctly
- [ ] Filters work as expected
- [ ] Ticket modal opens and closes
- [ ] Message sending works
- [ ] Status updates reflect immediately
- [ ] Analytics dashboard renders without errors
- [ ] Logout clears session

#### Browser Console
Check for:
- No console errors
- API calls return expected data
- Network tab shows correct requests

---

## Deployment

### Production Checklist

#### Security
- [ ] Change `SECRET_KEY` to environment variable
- [ ] Use bcrypt for password hashing
- [ ] Enable HTTPS only
- [ ] Add rate limiting
- [ ] Set secure CORS origins

#### Database
- [ ] Migrate to PostgreSQL
- [ ] Set up connection pooling
- [ ] Configure backups
- [ ] Add database migrations tool

#### Backend
- [ ] Use production ASGI server (gunicorn + uvicorn)
- [ ] Set up logging
- [ ] Configure environment variables
- [ ] Add health checks
- [ ] Set up monitoring

#### Frontend
- [ ] Build for production: `npm run build`
- [ ] Serve with nginx or CDN
- [ ] Configure environment-specific API URLs
- [ ] Enable gzip compression
- [ ] Add error tracking (e.g., Sentry)

### Deployment Options

#### Option 1: Traditional VPS
```bash
# Backend
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Frontend
npm run build
# Serve dist/ folder with nginx
```

#### Option 2: Docker
```dockerfile
# Dockerfile for backend
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

#### Option 3: Cloud Platform
- **Backend**: Railway, Render, AWS Elastic Beanstalk
- **Frontend**: Vercel, Netlify, Cloudflare Pages
- **Database**: AWS RDS, DigitalOcean Managed Database

---

## Troubleshooting

### Common Issues

#### "Module not found" errors
```bash
# Backend
pip install -r requirements.txt

# Frontend
npm install
```

#### Database locked error
```bash
# SQLite is being accessed by another process
# Close any database viewers or other backend instances
```

#### CORS errors
```python
# Check CORS settings in main.py
# Add your frontend URL to allowed_origins
```

#### Port already in use
```bash
# Find and kill process using port
# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

#### Frontend doesn't connect to backend
```typescript
// Check API_BASE in api.ts
const API_BASE = 'http://127.0.0.1:8000';  // Should match backend URL
```

#### LLM model loading fails
```python
# Optional dependency
# System works without it, just won't have LLM generation
# To use: pip install transformers torch
```

### Debug Mode

**Backend verbose logging**:
```python
# In database.py
engine = create_engine(
    settings.DATABASE_URL,
    echo=True  # Prints all SQL queries
)
```

**Frontend debug mode**:
```typescript
// Add console.logs in api.ts
console.log('Request:', url, body);
console.log('Response:', data);
```

---

## Contributing Guidelines

### Before Submitting Changes

1. **Test your changes**: Ensure everything works
2. **Check code style**: Run linter/formatter
3. **Update documentation**: If adding features
4. **Write clear commit messages**:
   ```
   feat: Add ticket priority filtering
   fix: Resolve duplicate ticket bug
   docs: Update API documentation
   refactor: Improve service architecture
   ```

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring

## Testing
- [ ] Manual testing completed
- [ ] No console errors
- [ ] Works with existing features

## Checklist
- [ ] Code follows project style
- [ ] Documentation updated
- [ ] No breaking changes
```

---

## Resources

### Documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [SQLModel Docs](https://sqlmodel.tiangolo.com/)

### Learning Resources
- [Python Type Hints](https://realpython.com/python-type-checking/)
- [React Hooks](https://react.dev/reference/react)
- [REST API Design](https://restfulapi.net/)
- [JWT Authentication](https://jwt.io/introduction)

### Tools
- [Postman](https://www.postman.com/) - API testing
- [DB Browser for SQLite](https://sqlitebrowser.org/) - Database viewer
- [React DevTools](https://react.dev/learn/react-developer-tools) - React debugging

---

## Getting Help

- Check existing documentation first
- Review error messages carefully
- Search for similar issues online
- Check the FastAPI/React documentation
- Look at existing code for patterns

---

**Happy Coding! 🚀**

---

**Developer Guide by Legend-Raj**  
🔗 [GitHub](https://github.com/Legend-Raj) | 📧 [Project Repository](https://github.com/Legend-Raj/ResolveIQ)


