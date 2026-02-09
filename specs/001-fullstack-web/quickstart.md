# Quickstart Guide: Full-Stack Todo Web Application

**Feature**: Full-Stack Todo Web Application
**Branch**: `001-fullstack-web`
**Last Updated**: 2025-02-09

## Overview

This guide will help you set up the development environment for the full-stack todo web application, including the FastAPI backend, Next.js frontend, and Neon PostgreSQL database.

---

## Prerequisites

Before you begin, ensure you have the following installed:

### Required Software

1. **Python 3.11+**
   - Download from [python.org](https://www.python.org/downloads/)
   - Verify installation: `python --version`

2. **Node.js 20+**
   - Download from [nodejs.org](https://nodejs.org/)
   - Verify installation: `node --version` and `npm --version`

3. **UV (Python Package Manager)**
   - Install with: `pip install uv` (or `pipx install uv` for system-wide installation)
   - Verify installation: `uv --version`

4. **Git**
   - Download from [git-scm.com](https://git-scm.com/)
   - Verify installation: `git --version`

### Required Accounts

1. **Neon PostgreSQL Account**
   - Sign up at [neon.tech](https://neon.tech/)
   - Free tier includes 0.5 GB storage and 300 hours of compute per month
   - Create a new project and save the connection string

---

## Repository Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd todo-app
```

### 2. Create Feature Branch

```bash
git checkout 001-fullstack-web
```

---

## Backend Setup (FastAPI)

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment and Install Dependencies

```bash
# Create virtual environment with UV
uv venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` with your values:

```env
# Database Connection (Neon PostgreSQL)
DATABASE_URL=postgresql://username:password@host-neon-db-name.region.aws.neon.tech/dbname?sslmode=require

# JWT Secret (IMPORTANT: Generate a secure key!)
# Run: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY=your-generated-secret-key-here

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000

# Environment
ENVIRONMENT=development
```

**Generate JWT Secret**:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the output and paste it as `SECRET_KEY` in `.env`.

### 4. Initialize Database

```bash
# Run database migrations
alembic upgrade head
```

This creates the `users` and `todo_items` tables in your Neon database.

### 5. Run Backend Server

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

**View API Documentation**: Open `http://localhost:8000/docs` in your browser (FastAPI auto-generates Swagger UI)

---

## Frontend Setup (Next.js)

### 1. Navigate to Frontend Directory

Open a new terminal:

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Configure Environment Variables

Create a `.env.local` file in the `frontend/` directory:

```bash
# Copy the example file
cp .env.local.example .env.local
```

Edit `.env.local`:

```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Configuration (optional for Phase II)
# NEXT_PUBLIC_AUTH_URL=http://localhost:3000
```

### 4. Run Frontend Development Server

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

---

## Verify Setup

### 1. Test Backend API

Open `http://localhost:8000/docs` in your browser. You should see the Swagger UI with all available endpoints.

**Test Registration**:

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"TestPass123","name":"Test User"}'
```

Expected response (201 Created):

```json
{
  "id": "uuid-here",
  "email": "test@example.com",
  "name": "Test User",
  "created_at": "2025-02-09T12:00:00Z"
}
```

**Test Login**:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"TestPass123"}'
```

Expected response (200 OK):

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid-here",
    "email": "test@example.com",
    "name": "Test User",
    "created_at": "2025-02-09T12:00:00Z"
  }
}
```

### 2. Test Frontend

Open `http://localhost:3000` in your browser. You should see the login page.

**Register a New User**:
1. Navigate to `/register`
2. Fill in email, password, and name
3. Click "Register"
4. You should be redirected to the dashboard

**Create a Todo**:
1. From the dashboard, click "New Todo"
2. Enter a title (e.g., "Test Todo")
3. Optionally add a description
4. Click "Create"
5. The todo should appear in your list

---

## Running Tests

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_todo_service.py

# Run with verbose output
pytest -v
```

### Frontend Tests

```bash
cd frontend

# Run unit tests
npm test

# Run E2E tests with Playwright
npm run test:e2e

# Run tests in watch mode
npm test -- --watch
```

---

## Common Development Workflows

### 1. Add a New Backend API Endpoint

```bash
# 1. Create Pydantic schema in src/schemas/
# 2. Add route handler in src/api/
# 3. Add business logic in src/services/
# 4. Write tests in src/tests/
# 5. Run tests: pytest
```

### 2. Add a New Frontend Page

```bash
# 1. Create page in src/app/[page-name]/page.tsx
# 2. Add components in src/components/
# 3. Add TypeScript types in src/types/
# 4. Write tests in tests/unit/
# 5. Test in browser: npm run dev
```

### 3. Database Migration

```bash
cd backend

# 1. Modify models in src/models/
# 2. Generate migration
alembic revision --autogenerate -m "Description of changes"

# 3. Review migration file in alembic/versions/
# 4. Apply migration
alembic upgrade head

# 5. Rollback if needed (development only)
alembic downgrade -1
```

### 4. Debug Backend API

```bash
# Run with verbose logging
uvicorn src.main:app --reload --log-level debug

# Use Python debugger (add breakpoint() in code)
pytest --pdb
```

### 5. Debug Frontend

```bash
# Run with verbose output
npm run dev -- --verbose

# Use React DevTools browser extension
# Add debugger; statement in code
```

---

## Troubleshooting

### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'sqlmodel'`

**Solution**:
```bash
# Ensure virtual environment is activated
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Reinstall dependencies
uv pip install -r requirements.txt
```

**Issue**: `connection to server at "host..." failed`

**Solution**:
- Verify `DATABASE_URL` in `.env` is correct
- Check Neon database is active (not paused)
- Ensure your IP is allowed in Neon console (should allow all for dev)

**Issue**: JWT validation error

**Solution**:
- Ensure `SECRET_KEY` is set in `.env`
- Regenerate secret if needed: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- Clear browser localStorage if frontend has old token

### Frontend Issues

**Issue**: `Cannot connect to backend API`

**Solution**:
- Ensure backend is running: `http://localhost:8000/docs` should load
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Verify CORS origins in backend `.env` include `http://localhost:3000`

**Issue**: Page not found (404)

**Solution**:
- Ensure you're on the correct branch: `git checkout 001-fullstack-web`
- Check file is in `src/app/` directory (Next.js App Router)
- Restart dev server: `npm run dev`

### Database Issues

**Issue**: Migration fails with "table already exists"

**Solution**:
```bash
# Drop all tables (development only!)
alembic downgrade base

# Re-run migrations
alembic upgrade head
```

**Issue**: Foreign key constraint error

**Solution**:
- Ensure user exists before creating todos
- Check `user_id` in API request matches authenticated user ID

---

## Project Structure Reference

```
todo-app/
├── backend/
│   ├── src/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Configuration settings
│   │   ├── models/              # Database models (User, TodoItem)
│   │   ├── schemas/             # Pydantic schemas for API
│   │   ├── services/            # Business logic
│   │   ├── api/                 # Route handlers
│   │   ├── core/                # Utilities (security, database)
│   │   └── tests/               # Backend tests
│   ├── alembic/                 # Database migrations
│   ├── .env                     # Environment variables (create this)
│   └── requirements.txt         # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js App Router pages
│   │   ├── components/          # React components
│   │   ├── lib/                 # Utilities (API client)
│   │   └── types/               # TypeScript types
│   ├── tests/                   # Frontend tests
│   ├── .env.local               # Environment variables (create this)
│   └── package.json             # Node.js dependencies
│
└── README.md
```

---

## Next Steps

Once setup is complete:

1. ✅ **Review the API docs**: `http://localhost:8000/docs`
2. ✅ **Explore the data model**: [data-model.md](data-model.md)
3. ✅ **Check API contracts**: [contracts/openapi.yaml](contracts/openapi.yaml)
4. **Start building**: Follow tasks in `tasks.md` (generated by `/sp.tasks`)

---

## Getting Help

- **Backend issues**: Check FastAPI logs in terminal
- **Frontend issues**: Check browser console and Next.js logs
- **Database issues**: Check Neon dashboard for database status
- **API testing**: Use Swagger UI at `http://localhost:8000/docs`

---

**Quickstart Status**: ✅ COMPLETED
**Last Updated**: 2025-02-09
