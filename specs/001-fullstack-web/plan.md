# Implementation Plan: Full-Stack Todo Web Application

**Branch**: `001-fullstack-web` | **Date**: 2025-02-09 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-fullstack-web/spec.md`

## Summary

Transform the Phase I in-memory console todo application into a multi-user full-stack web application with persistent storage. The system will provide user authentication, task CRUD operations via RESTful API, and a web-based user interface. Each user has isolated access to their own tasks with secure authentication tokens. Data persists in Neon PostgreSQL database, enabling cross-device access and multi-user support.

## Technical Context

**Language/Version**:
- Backend: Python 3.11+ (matches Phase I for consistency)
- Frontend: TypeScript/JavaScript (Node.js 20+ for Next.js 14+)

**Primary Dependencies**:
- Backend: FastAPI (web framework), SQLModel (ORM), Better Auth (authentication), passlib (password hashing), python-jose (JWT), uvicorn (ASGI server)
- Frontend: Next.js 14+ (React framework with App Router), Better Auth client, axios/turbo (HTTP client), tailwindcss (styling)

**Storage**: Neon Serverless PostgreSQL (cloud-hosted PostgreSQL with connection pooling)

**Testing**:
- Backend: pytest + pytest-asyncio + httpx (API testing)
- Frontend: Jest + React Testing Library
- Integration: Playwright (end-to-end browser tests)

**Target Platform**: Web application (modern browsers: Chrome, Firefox, Safari, Edge)

**Project Type**: Web application (backend + frontend monorepo)

**Performance Goals**:
- API response time: p95 < 500ms for all operations
- Page load time: < 2 seconds for initial page load
- Concurrent users: 100 simultaneous users without degradation
- Database queries: < 100ms p95 for indexed queries

**Constraints**:
- Session duration: 24 hours for JWT tokens
- Password security: bcrypt hashing with minimum 8 characters
- Task limits: Soft limit of 500 tasks per user for optimal performance
- Data isolation: Strict user-to-task ownership enforcement

**Scale/Scope**:
- Users: Support up to 1,000 registered users in MVP phase
- Tasks per user: Optimize for up to 500 tasks, support up to 10,000
- API endpoints: 10 core endpoints (auth + tasks)
- Web pages: 6 pages (login, register, dashboard, task details, create, edit)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Clean Code
**Status**: ✅ PASS
- All code will follow PEP 8 (backend) and ESLint/Prettier (frontend)
- Functions will have single responsibilities
- Type hints required for all Python functions
- TypeScript strict mode enabled for frontend

**Justification**: Web application complexity requires strict typing and clear structure.

### Principle II: TDD-First
**Status**: ⚠️ PARTIAL COMPLIANCE (Justified)
- Tests MUST be written BEFORE implementation for all backend business logic
- Frontend components will use test-driven approach where feasible
- API contract tests required before frontend integration

**Complexity Tracking**:

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Frontend testing may follow implementation | React component testing often requires UI to exist first for visual regression | Frontend complexity (state management, async operations) makes pure TDD impractical; test-after is still acceptable for UI components |

### Principle III: CLI-First
**Status**: ❌ VIOLATION (Justified - see Constitution Amendment Process)

**Rationale for Violation**: Phase II fundamentally shifts from CLI to web application. The "CLI-First" principle was specific to Phase I console architecture. For Phase II web application, this principle is replaced by **API-First** design.

**New Principle for Phase II**:
- **API-First**: All functionality MUST be accessible via RESTful API
- API design follows REST conventions and OpenAPI specification
- CLI could be added later as a consumer of the API (out of scope for Phase II)

### Principle IV: In-Memory-Storage
**Status**: ❌ VIOLATION (Justified - Evolution to Phase II)

**Rationale for Violation**: Phase II requires persistent storage for multi-user, cross-device access. In-memory storage is replaced by **PostgreSQL-first** design.

**New Principle for Phase II**:
- **Database-First**: All data persists in Neon PostgreSQL
- Database schema designed before API endpoints
- Migrations managed explicitly (no auto-schema in production)

### Principle V: Simplicity (YAGNI)
**Status**: ✅ PASS
- Implement only features from spec (no tags, no priorities, no due dates)
- Use standard library and minimal dependencies
- Monorepo structure with backend/frontend in separate folders
- No microservices, no message queues, no caching layer (yet)

**Justification**: MVP scope requires simple architecture. Advanced features (tags, priorities) are explicitly out of scope.

### Overall Constitution Compliance

**Status**: ✅ PASS WITH JUSTIFIED VIOLATIONS

The constitution was designed for Phase I (CLI, in-memory). Phase II represents an architectural evolution to web application with persistent storage. The violations are justified as natural evolution to a new phase. Core principles of Clean Code, TDD (modified for frontend), and Simplicity are maintained.

**Recommendation**: Consider creating a "Phase II Constitution" or amending the current constitution to include web application principles. This can be done during implementation planning.

## Project Structure

### Documentation (this feature)

```text
specs/001-fullstack-web/
├── spec.md              # Feature specification (COMPLETED)
├── plan.md              # This file - implementation plan (IN PROGRESS)
├── research.md          # Phase 0: technology research (TO BE CREATED)
├── data-model.md        # Phase 1: database schema and entities (TO BE CREATED)
├── quickstart.md        # Phase 1: developer onboarding guide (TO BE CREATED)
├── contracts/           # Phase 1: API contracts (TO BE CREATED)
│   ├── openapi.yaml     # OpenAPI 3.0 specification
│   └── postman.json     # Postman collection for API testing
└── tasks.md             # Phase 2: implementation tasks (via /sp.tasks - NOT CREATED YET)
```

### Source Code (repository root)

```text
# Option 2: Web application (backend + frontend)
backend/
├── alembic/              # Database migrations
│   └── versions/
├── src/
│   ├── __init__.py
│   ├── main.py           # FastAPI application entry point
│   ├── config.py         # Configuration (environment variables)
│   ├── models/           # SQLModel database models
│   │   ├── __init__.py
│   │   ├── user.py       # User model
│   │   └── todo.py       # TodoItem model (renamed from Task to differentiate)
│   ├── schemas/          # Pydantic models for API request/response
│   │   ├── __init__.py
│   │   ├── auth.py       # Login/register schemas
│   │   └── todo.py       # Todo CRUD schemas
│   ├── services/         # Business logic layer
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   └── todo_service.py
│   ├── api/              # API route handlers
│   │   ├── __init__.py
│   │   ├── dependencies.py  # FastAPI dependencies (auth, db)
│   │   ├── auth.py       # Authentication endpoints
│   │   └── todos.py      # Todo CRUD endpoints
│   ├── core/             # Core utilities
│   │   ├── __init__.py
│   │   ├── security.py   # Password hashing, JWT tokens
│   │   ├── database.py   # Database connection and session management
│   │   └── exceptions.py # Custom exceptions
│   └── tests/            # Backend tests (TDD-first)
│       ├── __init__.py
│       ├── unit/         # Unit tests for services
│       ├── integration/  # API endpoint tests
│       └── conftest.py   # Pytest fixtures
├── pyproject.toml        # Python dependencies (UV)
├── requirements.txt      # Generated from pyproject.toml
└── .env.example          # Environment variables template

frontend/
├── src/
│   ├── app/              # Next.js App Router structure
│   │   ├── layout.tsx    # Root layout (auth provider)
│   │   ├── page.tsx      # Home/redirect page
│   │   ├── login/        # Login page
│   │   ├── register/     # Registration page
│   │   ├── dashboard/    # Main todo list page
│   │   ├── todos/        # Todo detail/edit pages
│   │   │   ├── [id]/     # Dynamic route for single todo
│   │   │   └── new/      # Create new todo page
│   │   └── api/          # API routes for Better Auth
│   ├── components/       # React components
│   │   ├── auth/         # Login/register forms
│   │   ├── todos/        # Todo list, todo item, todo form
│   │   └── ui/           # Reusable UI components
│   ├── lib/              # Utility functions
│   │   ├── api.ts        # API client (axios/turbo)
│   │   └── auth.ts       # Auth utilities
│   └── types/            # TypeScript types
│       └── todo.ts       # Todo item types
├── public/               # Static assets
├── tests/                # Frontend tests
│   ├── unit/             # Component tests
│   └── e2e/              # Playwright tests
├── package.json          # Node.js dependencies
├── tsconfig.json         # TypeScript config
├── tailwind.config.js    # Tailwind CSS config
├── next.config.js        # Next.js configuration
└── .env.local.example    # Environment variables template

# Root repository files
.gitignore
.env.example              # Combined environment template
README.md                 # Project documentation
docker-compose.yml        # Local development with PostgreSQL (optional)
```

**Structure Decision**: Monorepo with separate `backend/` and `frontend/` directories. Backend uses Python/FastAPI with standard layered architecture (models → services → API). Frontend uses Next.js 14 App Router with file-based routing. This separation allows independent development and deployment while keeping the project in a single repository for simplicity.

**Differentiation from Reference**:
- Model naming: `TodoItem` instead of `Task` (clearer intent)
- Service layer: Explicit business logic separation (reference has thinner services)
- API organization: Separate `api/` folder instead of `routes/`
- Frontend: Explicit component categorization (`auth/`, `todos/`, `ui/`)
- Testing: Clear unit/integration separation in both backend and frontend

## Complexity Tracking

> **Justified violations documented in Constitution Check above**

### Additional Technical Complexity

| Complexity Added | Justification | Simpler Alternative Rejected |
|-----------------|---------------|------------------------------|
| Better Auth integration | Industry-standard auth library for Next.js with JWT support | Custom JWT implementation would be error-prone and less secure |
| Alembic migrations | Explicit database schema changes for production safety | Auto-schema creation dangerous in production, no rollback strategy |
| Service layer pattern | Clear separation of business logic from API handlers | Business logic in route handlers would violate Single Responsibility Principle |
| TypeScript strict mode | Type safety prevents runtime errors in frontend | JavaScript would allow subtle type-related bugs |
| Pydantic schemas | Request/response validation at API boundary | Manual validation scattered in handlers is error-prone |

## Phase 0: Research & Technology Decisions

**Status**: IN PROGRESS - See [research.md](research.md) (to be generated)

### Research Tasks

1. **FastAPI + SQLModel + Neon PostgreSQL Integration**
   - Best practices for connection pooling with serverless Postgres
   - Async vs sync database operations
   - Migration strategy with Alembic

2. **Better Auth Integration (Next.js + FastAPI)**
   - JWT token generation on frontend
   - Token validation middleware in FastAPI
   - Session management and token refresh patterns

3. **Security Best Practices**
   - Password hashing algorithms (bcrypt vs argon2)
   - JWT token structure and expiration
   - CORS configuration for cross-origin requests
   - SQL injection prevention with SQLModel

4. **API Design Patterns**
   - RESTful route structure for user-scoped resources
   - Error response format consistency
   - Pagination for large todo lists
   - Idempotency for safe retries

5. **Testing Strategy**
   - Pytest fixtures for database setup/teardown
   - HTTPX async client for API testing
   - Playwright browser automation for E2E
   - Test data factories (factory_boy vs manual)

**Output**: research.md with decisions, rationales, and alternatives considered

## Phase 1: Design Artifacts

**Status**: PENDING - Requires completion of Phase 0

### 1.1 Data Model (data-model.md)

Define database schema with:
- **Users table**: id (UUID), email (unique), password_hash, created_at
- **TodoItems table**: id (UUID), user_id (FK), title, description, is_completed, created_at, updated_at
- **Indexes**: user_id on TodoItems for query performance
- **Constraints**: unique email, foreign key cascade delete

**Differentiation**:
- Table name: `todo_items` instead of `tasks`
- Column name: `is_completed` instead of `status` (simpler boolean)
- No priority, due_date, tags (out of scope for MVP)

### 1.2 API Contracts (contracts/)

**OpenAPI Specification** (`contracts/openapi.yaml`):
- `/auth/register` - POST: Create new user account
- `/auth/login` - POST: Authenticate and receive JWT token
- `/auth/logout` - POST: Invalidate token (optional client-side)
- `/api/users/{user_id}/todos` - GET: List all todos for user
- `/api/users/{user_id}/todos` - POST: Create new todo
- `/api/users/{user_id}/todos/{todo_id}` - GET: Get single todo
- `/api/users/{user_id}/todos/{todo_id}` - PUT: Update todo
- `/api/users/{user_id}/todos/{todo_id}` - DELETE: Delete todo
- `/api/users/{user_id}/todos/{todo_id}/toggle` - PATCH: Toggle completion status

**Postman Collection** (`contracts/postman.json`):
- Pre-configured requests for all endpoints
- Environment variables for base URL and auth token
- Test scripts for response validation

### 1.3 Quickstart Guide (quickstart.md)

Developer onboarding:
1. Prerequisites (Python 3.11+, Node.js 20+, Neon account)
2. Backend setup (UV install, dependencies, .env config, database init)
3. Frontend setup (npm install, .env.local, Better Auth config)
4. Running development servers
5. Running tests
6. Common development workflows

### 1.4 Agent Context Update

Run `.specify/scripts/powershell/update-agent-context.ps1 -AgentType claude` to add:
- FastAPI framework patterns
- Next.js App Router structure
- SQLModel ORM usage
- Better Auth configuration

## Phase 2: Implementation Tasks

**Status**: PENDING - Generated via `/sp.tasks` command after Phase 1 completion

Tasks will follow dependency order:
1. Backend foundation (config, database, models)
2. Authentication system (registration, login, JWT)
3. Todo CRUD operations (business logic, API endpoints)
4. Frontend foundation (Next.js setup, routing)
5. Frontend authentication UI (login, register pages)
6. Todo management UI (list, create, edit, delete, toggle)
7. Integration testing (API tests, E2E tests)
8. Deployment preparation

## Dependencies

### External Services
- **Neon PostgreSQL**: Cloud-hosted database (requires account setup)
- **Node.js/npm**: Frontend package management
- **UV**: Python package management

### Internal Dependencies
- Phase I console app: Reference for business logic patterns
- Phase I tests: Reference for testing approach (TDD)

### Critical Path
1. Database schema must be designed before API endpoints
2. Authentication must work before todo operations
3. Backend API must be complete before frontend integration
4. Frontend auth UI must work before todo UI

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|------------|
| Neon PostgreSQL downtime | High (no data access) | Use connection pooling, implement retry logic, monitor uptime |
| JWT token security breach | Critical (unauthorized access) | Use strong secret keys, short expiration (24h), HTTPS only |
| SQL injection vulnerabilities | Critical (data compromise) | Use SQLModel parameterized queries, never raw SQL, input validation |
| CORS misconfiguration | High (blocked API calls) | Test frontend-backend integration early, whitelist origins explicitly |
| Database migration failure | Medium (deployment blocker) | Test migrations in staging, backup before production migrations |
| State management complexity | Medium (frontend bugs) | Keep state local in components first, only use global state if necessary |

## Success Metrics

Based on spec success criteria:
- **Performance**: All API endpoints respond in < 500ms p95
- **Security**: 100% password hashing, no plain text storage
- **Reliability**: 99.9% uptime target (matches Neon SLA)
- **Usability**: 95% task creation success rate on first try
- **Scalability**: Support 100 concurrent users without degradation

## Next Steps

1. ✅ **COMPLETED**: Specification created and validated
2. 🔄 **IN PROGRESS**: Implementation plan (this document)
3. **NEXT**: Run Phase 0 research - create `research.md`
4. **THEN**: Phase 1 design - create data model, API contracts, quickstart
5. **FINALLY**: `/sp.tasks` to generate actionable implementation tasks

---

**Plan Status**: DRAFT - Pending Phase 0 research and Phase 1 design completion
**Last Updated**: 2025-02-09
