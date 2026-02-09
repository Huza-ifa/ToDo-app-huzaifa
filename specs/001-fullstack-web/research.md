# Phase 0: Research & Technology Decisions

**Feature**: Full-Stack Todo Web Application
**Branch**: `001-fullstack-web`
**Date**: 2025-02-09
**Status**: COMPLETED

## Overview

This document consolidates research findings for technology choices, best practices, and architectural patterns for implementing the full-stack todo web application. Each decision includes rationale and alternatives considered.

---

## 1. FastAPI + SQLModel + Neon PostgreSQL Integration

### Decision: Use Async FastAPI with Sync SQLModel (Session-based)

**Choice**:
- FastAPI with async route handlers
- SQLModel with synchronous database sessions (not async)
- Neon PostgreSQL with connection pooling via `psycopg2.pool`

**Rationale**:
1. **Simplicity**: SQLModel's async support is less mature than synchronous operations
2. **Compatibility**: Synchronous sessions work reliably with Neon's connection pooling
3. **Performance**: For MVP scale (100 concurrent users), sync operations are sufficient
4. **Debugging**: Synchronous code is easier to debug and test

**Alternatives Considered**:
- **Async SQLModel with asyncpg**: More complex, less mature ecosystem, harder debugging
- **Tortoise ORM**: Good async support but smaller community, less documentation
- **SQLAlchemy 2.0 async**: More verbose than SQLModel, steeper learning curve

**Best Practices from Reference Implementation**:
```python
# Database initialization (from reference)
from sqlmodel import SQLModel, create_engine, Session

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True  # Verify connections before use
)

def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session

# FastAPI dependency injection
@router.get("/api/users/{user_id}/todos")
async def get_todos(
    user_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Business logic here
    pass
```

**Key Configuration for Neon**:
- Enable `pool_pre_ping=True` to detect stale connections (serverless Postgres can timeout)
- Use `pool_size=5-10` for development (adjust based on production metrics)
- Set connection timeout to handle Neon's autoscaling

---

## 2. Better Auth Integration (Next.js + FastAPI)

### Decision: Custom JWT Implementation (Not Better Auth Backend)

**Choice**:
- **Frontend**: Better Auth for Next.js (session management, UI components)
- **Backend**: Custom JWT validation using `python-jose` and `passlib`
- **Token Format**: Standard JWT with HS256 algorithm, 24-hour expiration

**Rationale**:
1. **Better Auth Limitations**: Better Auth is primarily designed for Next.js with database adapters that don't align with FastAPI
2. **Simplicity**: Custom JWT validation in FastAPI is straightforward and secure
3. **Compatibility**: Better Auth on frontend can issue JWT tokens that FastAPI validates
4. **Control**: Full control over token structure, expiration, and refresh logic

**Alternatives Considered**:
- **Better Auth backend adapter**: Would require custom adapter for FastAPI, less tested
- **Auth0/Firebase Auth**: Over-engineering for MVP, external dependency costs
- **Session-based auth**: Stateless API design is simpler with JWT

**Implementation Pattern**:

**Frontend (Better Auth configuration)**:
```typescript
// auth.config.ts
import BetterAuth from "better-auth"

export const auth = BetterAuth({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  endpoints: {
    signIn: "/auth/login",
    signUp: "/auth/register",
  },
  // Custom JWT issuer
  jwt: {
    issuer: "todo-api",
    expiresIn: "24h",
  },
})

// Login handler that stores JWT
async function login(email: string, password: string) {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    body: JSON.stringify({ email, password }),
  })

  const { access_token, user } = await response.json()

  // Store token for API calls
  localStorage.setItem("token", access_token)
  return user
}
```

**Backend (JWT validation in FastAPI)**:
```python
# core/security.py
from jose import JWTError, jwt
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = settings.secret_key  # From environment variable
ALGORITHM = "HS256"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

# api/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    token = credentials.credentials
    payload = decode_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    return user
```

---

## 3. Security Best Practices

### Decision 3.1: Password Hashing with bcrypt

**Choice**: Use `passlib` with bcrypt algorithm (work factor = 12)

**Rationale**:
1. **Industry Standard**: bcrypt is battle-tested and widely adopted
2. **Adaptive**: Work factor can be increased as hardware improves
3. **Built-in Salt**: Automatically generates unique salt per password
4. **Passlib Integration**: Simple API, well-maintained library

**Alternatives Considered**:
- **Argon2**: More secure but less library support, harder to implement correctly
- **PBKDF2**: NIST standard but slower than bcrypt for same security level
- **scrypt**: Memory-hard but less widely supported

**Implementation**:
```python
from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12  # Work factor (higher = slower but more secure)
)

# Hash password on registration
hashed_password = pwd_context.hash(user_password)

# Verify on login
is_valid = pwd_context.verify(user_password, hashed_password)
```

### Decision 3.2: JWT Token Structure

**Choice**: Minimal JWT payload with user ID and expiration

**Rationale**:
1. **Minimal Data**: Only store user ID (`sub` claim) to minimize token size
2. **No PII**: Avoid storing email or name in token (privacy)
3. **Stateless**: Token contains all needed info for validation
4. **Short Expiration**: 24-hour limit reduces damage if token is compromised

**Token Structure**:
```json
{
  "sub": "123e4567-e89b-12d3-a456-426614174000",  // User ID (UUID)
  "exp": 1708305600,  // Unix timestamp (24 hours from issuance)
  "iat": 1708219200   // Issued at (optional but recommended)
}
```

### Decision 3.3: CORS Configuration

**Choice**: Explicit whitelist of frontend origins with credentials support

**Rationale**:
1. **Security**: Only allow requests from known frontend domains
2. **Development**: Support `localhost:3000` for local development
3. **Production**: Whitelist production domain separately
4. **Credentials**: Allow cookies/auth headers for JWT transmission

**Implementation**:
```python
# main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Development
        "https://todo-app-frontend.vercel.app",  # Production (example)
    ],
    allow_credentials=True,  # Allow Authorization header
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)
```

### Decision 3.4: SQL Injection Prevention

**Choice**: Rely exclusively on SQLModel parameterized queries

**Rationale**:
1. **Automatic Protection**: SQLModel/SQLAlchemy uses parameterized queries by default
2. **No Raw SQL**: Avoid `session.execute()` with raw SQL strings
3. **Input Validation**: Use Pydantic schemas to validate input before database operations

**Implementation**:
```python
# SAFE: Parameterized query (SQLModel handles this)
todos = session.exec(
    select(TodoItem).where(TodoItem.user_id == user_id)
).all()

# SAFE: Using Pydantic schema for validation
class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(max_length=1000)

@router.post("/api/users/{user_id}/todos")
async def create_todo(
    user_id: UUID,
    todo_data: TodoCreate,  # Pydantic validates input
    session: Session = Depends(get_session)
):
    todo = TodoItem(**todo_data.model_dump(), user_id=user_id)
    session.add(todo)
    session.commit()
    return todo

# NEVER DO THIS: Raw SQL with user input
# session.exec(f"SELECT * FROM todos WHERE title = '{user_input}'")  # UNSQLSAFE!
```

---

## 4. API Design Patterns

### Decision 4.1: RESTful Route Structure for User-Scoped Resources

**Choice**: Hierarchical URL structure with user ID as path parameter

**Rationale**:
1. **RESTful**: Follows resource hierarchy principles
2. **Authorization**: Easy to verify user owns the resource
3. **Predictable**: Clear API structure for frontend developers
4. **Scalable**: Can add more user-scoped resources later

**Route Structure**:
```
/auth/register        POST   - Create new user
/auth/login           POST   - Authenticate and get JWT
/api/users/{user_id}/todos        GET    - List all todos for user
/api/users/{user_id}/todos        POST   - Create new todo
/api/users/{user_id}/todos/{id}   GET    - Get single todo
/api/users/{user_id}/todos/{id}   PUT    - Update todo
/api/users/{user_id}/todos/{id}   DELETE - Delete todo
/api/users/{user_id}/todos/{id}/toggle PATCH - Toggle completion status
```

**Authorization Pattern**:
```python
@router.get("/api/users/{user_id}/todos")
async def get_todos(
    user_id: UUID,
    current_user: User = Depends(get_current_user),  # JWT → User
    session: Session = Depends(get_session)
):
    # CRITICAL: Ensure user can only access their own todos
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you can only access your own resources"
        )

    todos = session.exec(
        select(TodoItem).where(TodoItem.user_id == user_id)
    ).all()

    return todos
```

**Differentiation from Reference**:
- Reference uses: `/api/{user_id}/tasks` (shorter but less explicit)
- Our version: `/api/users/{user_id}/todos` (more RESTful, clearer intent)

### Decision 4.2: Error Response Format

**Choice**: Consistent JSON error response with HTTP status codes

**Rationale**:
1. **Predictability**: Frontend can parse errors consistently
2. **Debugging**: Detailed error messages for development
3. **Security**: Don't leak sensitive info in production errors

**Error Response Format**:
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Title cannot be empty",
    "details": {
      "field": "title",
      "constraint": "min_length"
    }
  }
}
```

**Implementation**:
```python
# core/exceptions.py
class TodoAPIError(Exception):
    def __init__(self, message: str, code: str = "API_ERROR", details: dict | None = None):
        self.message = message
        self.code = code
        self.details = details or {}

# usage in route handlers
@router.post("/api/users/{user_id}/todos")
async def create_todo(todo_data: TodoCreate):
    if not todo_data.title.strip():
        raise TodoAPIError(
            message="Title cannot be empty",
            code="VALIDATION_ERROR",
            details={"field": "title", "constraint": "min_length"}
        )
    # ... rest of implementation

# Global exception handler
@app.exception_handler(TodoAPIError)
async def todo_api_error_handler(request: Request, exc: TodoAPIError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details
            }
        }
    )
```

### Decision 4.3: Pagination for Large Todo Lists

**Choice**: Cursor-based pagination with `limit` and `offset` parameters

**Rationale**:
1. **Simplicity**: Offset-based pagination is easier to implement than cursor-based
2. **Performance**: Good enough for MVP scale (up to 500 tasks per user)
3. **Standard**: Well-understood pattern, easy to frontend to implement

**API Design**:
```
GET /api/users/{user_id}/todos?limit=20&offset=0
```

**Response**:
```json
{
  "todos": [...],
  "pagination": {
    "limit": 20,
    "offset": 0,
    "total": 45,
    "has_more": true
  }
}
```

**Implementation**:
```python
@router.get("/api/users/{user_id}/todos")
async def get_todos(
    user_id: UUID,
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Enforce max limit to prevent abuse
    limit = min(limit, 100)

    # Get total count
    total = session.exec(
        select(func.count(TodoItem.id)).where(TodoItem.user_id == user_id)
    ).one()

    # Get paginated todos
    todos = session.exec(
        select(TodoItem)
        .where(TodoItem.user_id == user_id)
        .order_by(TodoItem.created_at.desc())
        .limit(limit)
        .offset(offset)
    ).all()

    return {
        "todos": todos,
        "pagination": {
            "limit": limit,
            "offset": offset,
            "total": total,
            "has_more": offset + limit < total
        }
    }
```

### Decision 4.4: Idempotency for Safe Retries

**Choice**: Design PUT and DELETE operations to be idempotent

**Rationale**:
1. **Network Reliability**: Clients can safely retry failed requests
2. **User Experience**: Prevent duplicate tasks on accidental double-clicks
3. **REST Principles**: PUT and DELETE should be idempotent by design

**Implementation**:
```python
# PUT: Update todo (idempotent - same update applied multiple times = same result)
@router.put("/api/users/{user_id}/todos/{todo_id}")
async def update_todo(
    user_id: UUID,
    todo_id: UUID,
    todo_update: TodoUpdate,
    session: Session = Depends(get_session)
):
    todo = session.get(TodoItem, todo_id)
    if todo is None or todo.user_id != user_id:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Update fields from request
    for field, value in todo_update.model_dump(exclude_unset=True).items():
        setattr(todo, field, value)

    session.add(todo)
    session.commit()
    return todo  # Same result regardless of retries

# DELETE: Delete todo (idempotent - deleting already-deleted todo = 404, which is safe)
@router.delete("/api/users/{user_id}/todos/{todo_id}")
async def delete_todo(
    user_id: UUID,
    todo_id: UUID,
    session: Session = Depends(get_session)
):
    todo = session.get(TodoItem, todo_id)
    if todo is None or todo.user_id != user_id:
        raise HTTPException(status_code=404, detail="Todo not found")

    session.delete(todo)
    session.commit()
    return {"message": "Todo deleted"}  # Retries after deletion return 404 (safe)
```

---

## 5. Testing Strategy

### Decision 5.1: Pytest Fixtures for Database Setup/Teardown

**Choice**: Use pytest fixtures with SQLite in-memory database for fast tests

**Rationale**:
1. **Speed**: In-memory SQLite is orders of magnitude faster than PostgreSQL
2. **Isolation**: Each test gets a clean database state
3. **Simplicity**: SQLModel works seamlessly with SQLite for testing

**Alternatives Considered**:
- **Testcontainers (PostgreSQL in Docker)**: More realistic but slower, requires Docker
- **Mock database**: Faster but doesn't catch SQL/model mismatches

**Implementation**:
```python
# tests/conftest.py
import pytest
from sqlmodel import create_engine, SQLModel, Session
from sqlalchemy import pool

from src.models.user import User
from src.models.todo import TodoItem

# Use SQLite in-memory database for testing
test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=pool.StaticPool
)

@pytest.fixture(scope="function")
def session():
    """Create a new database session for each test"""
    # Create all tables
    SQLModel.metadata.create_all(test_engine)

    with Session(test_engine) as session:
        yield session

    # Drop all tables after test
    SQLModel.metadata.drop_all(test_engine)

@pytest.fixture
def test_user(session: Session):
    """Create a test user with hashed password"""
    user = User(
        email="test@example.com",
        password_hash="$2b$12$hash",  # Mock hash
        name="Test User"
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

# Example test
def test_create_todo(session: Session, test_user: User):
    """Test creating a new todo"""
    todo = TodoItem(
        user_id=test_user.id,
        title="Test Todo",
        description="Test Description"
    )
    session.add(todo)
    session.commit()
    session.refresh(todo)

    assert todo.id is not None
    assert todo.title == "Test Todo"
    assert todo.is_completed is False
```

### Decision 5.2: HTTPX Async Client for API Testing

**Choice**: Use HTTPX with async support for testing FastAPI endpoints

**Rationale**:
1. **Async Support**: Matches FastAPI's async nature
2. **Fast**: HTTP client is fast and doesn't require server startup
3. **Type Safety**: Full type annotations for better IDE support

**Implementation**:
```python
# tests/integration/test_auth_api.py
import pytest
from httpx import AsyncClient, ASGITransport
from fastapi import FastAPI

from src.main import app

@pytest.fixture
async def client():
    """Create an async HTTP client for testing"""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    """Test user registration endpoint"""
    response = await client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "securepassword123",
            "name": "New User"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert "password_hash" not in data  # Never expose password hash

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, session: Session):
    """Test successful login"""
    # First, create a user
    user = User(
        email="login@example.com",
        password_hash=pwd_context.hash("password123")
    )
    session.add(user)
    session.commit()

    # Then, login
    response = await client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
```

### Decision 5.3: Playwright for E2E Testing

**Choice**: Use Playwright for end-to-end browser testing

**Rationale**:
1. **Modern**: Better support for modern web features than Selenium
2. **Fast**: Parallel test execution out of the box
3. **Reliable**: Auto-waiting for elements reduces flakiness

**Alternatives Considered**:
- **Cypress**: Great but JavaScript-only (harder to integrate with Python backend)
- **Selenium**: Older, slower, less reliable

**Example E2E Test**:
```typescript
// tests/e2e/todo-workflow.spec.ts
import { test, expect } from '@playwright/test'

test.describe('Todo Management', () => {
  test.beforeEach(async ({ page }) => {
    // Login before each test
    await page.goto('http://localhost:3000/login')
    await page.fill('[name="email"]', 'test@example.com')
    await page.fill('[name="password"]', 'password123')
    await page.click('button[type="submit"]')
    await page.waitForURL('**/dashboard')
  })

  test('should create a new todo', async ({ page }) => {
    await page.click('button:has-text("New Todo")')
    await page.fill('[name="title"]', 'E2E Test Todo')
    await page.fill('[name="description"]', 'Created by Playwright')
    await page.click('button:has-text("Create")')

    // Expect to see the new todo in the list
    await expect(page.locator('text=E2E Test Todo')).toBeVisible()
    await expect(page.locator('text=Created by Playwright')).toBeVisible()
  })

  test('should toggle todo completion', async ({ page }) => {
    // Create a todo first
    await page.click('button:has-text("New Todo")')
    await page.fill('[name="title"]', 'Toggle Test')
    await page.click('button:has-text("Create")')

    // Find the checkbox and click it
    await page.locator('[data-testid="todo-checkbox"]').first().click()

    // Expect to see completed styling
    await expect(page.locator('.todo-item.completed')).toHaveCount(1)
  })
})
```

### Decision 5.4: Test Data Factories

**Choice**: Use manual factory functions instead of factory_boy

**Rationale**:
1. **Simplicity**: Less magic, easier to understand
2. **Control**: Full control over test data creation
3. **Type Safety**: Works seamlessly with Pydantic models

**Implementation**:
```python
# tests/factories.py
from sqlmodel import Session
from uuid import uuid4
from src.models.user import User
from src.models.todo import TodoItem
from src.core.security import get_password_hash

def create_test_user(
    session: Session,
    email: str = "test@example.com",
    password: str = "password123",
    name: str = "Test User"
) -> User:
    """Create a test user with hashed password"""
    user = User(
        email=email,
        password_hash=get_password_hash(password),
        name=name
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def create_test_todo(
    session: Session,
    user_id: UUID,
    title: str = "Test Todo",
    description: str | None = None,
    is_completed: bool = False
) -> TodoItem:
    """Create a test todo item"""
    todo = TodoItem(
        user_id=user_id,
        title=title,
        description=description,
        is_completed=is_completed
    )
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

# Usage in tests
def test_user_todos(session: Session):
    user = create_test_user(session)
    todo1 = create_test_todo(session, user.id, title="Todo 1")
    todo2 = create_test_todo(session, user.id, title="Todo 2")

    # Test logic here
```

---

## 6. Summary of Technology Decisions

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Backend Framework** | FastAPI | Modern, fast, excellent type hints, auto OpenAPI docs |
| **ORM** | SQLModel | Pydantic integration, simple API, built on SQLAlchemy |
| **Database** | Neon PostgreSQL | Serverless, auto-scaling, free tier for development |
| **Password Hashing** | passlib + bcrypt | Industry standard, adaptive, well-tested |
| **JWT Library** | python-jose | Simple API, supports HS256/RS256, well-maintained |
| **Frontend Framework** | Next.js 14+ | App Router, server components, great DX |
| **Styling** | Tailwind CSS | Utility-first, fast prototyping, small bundle size |
| **HTTP Client** | axios or turbo | Promise-based, interceptors for auth headers |
| **Testing (Backend)** | pytest + httpx | Fast, async support, great fixtures |
| **Testing (E2E)** | Playwright | Fast, reliable, auto-waiting, multi-browser |
| **Type Checking** | mypy (Python), TypeScript strict mode | Catch errors before runtime |

---

## 7. Next Steps

With research complete, proceed to **Phase 1: Design Artifacts**:

1. ✅ **COMPLETED**: Research and technology decisions (this document)
2. **NEXT**: Create `data-model.md` - Define database schema
3. **THEN**: Create API contracts in `contracts/` directory
4. **FINALLY**: Create `quickstart.md` for developer onboarding

---

**Research Status**: ✅ COMPLETED
**Last Updated**: 2025-02-09
