# Phase 1: Data Model

**Feature**: Full-Stack Todo Web Application
**Branch**: `001-fullstack-web`
**Date**: 2025-02-09
**Status**: COMPLETED

## Overview

This document defines the database schema for the full-stack todo application. The data model is designed to support multi-user todo management with secure authentication and persistent storage in Neon PostgreSQL.

---

## Entity Relationship Diagram

```
┌─────────────────────────────────────────┐
│               users                     │
├─────────────────────────────────────────┤
│ id (UUID, PK)                           │
│ email (VARCHAR(255), UNIQUE, NOT NULL)  │
│ password_hash (VARCHAR(255), NOT NULL)  │
│ name (VARCHAR(100), NULLABLE)           │
│ created_at (TIMESTAMP, NOT NULL)        │
└─────────────────────────────────────────┘
                    │
                    │ 1:N
                    │
                    ▼
┌─────────────────────────────────────────┐
│            todo_items                   │
├─────────────────────────────────────────┤
│ id (UUID, PK)                           │
│ user_id (UUID, FK→users.id, NOT NULL)   │
│ title (VARCHAR(200), NOT NULL)          │
│ description (TEXT, NULLABLE)            │
│ is_completed (BOOLEAN, NOT NULL)        │
│ created_at (TIMESTAMP, NOT NULL)        │
│ updated_at (TIMESTAMP, NOT NULL)        │
└─────────────────────────────────────────┘
```

---

## Tables

### 1. Users Table

**Purpose**: Store user account information for authentication and authorization.

**Table Name**: `users`

**Schema**:

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Unique user identifier |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL | User email address (login identifier) |
| `password_hash` | VARCHAR(255) | NOT NULL | Bcrypt hash of user password |
| `name` | VARCHAR(100) | NULLABLE | User's display name (optional) |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Account creation timestamp |

**Indexes**:
- `users_email_unique` on `email` (enforced by UNIQUE constraint)

**Constraints**:
- `users_email_key`: UNIQUE constraint on `email` column
- Email format validation handled at application layer (Pydantic schema)

**Rationale**:
- **UUID vs Integer**: UUIDs prevent enumeration attacks and are more secure for user identifiers
- **Email as Login**: Email is unique and memorable, no need for separate username
- **Bcrypt Hash**: Store only password hashes, never plaintext (security best practice)
- **Optional Name**: Display name is optional to minimize registration friction

**Differentiation from Reference**:
- Reference: Uses `notification_preferences` columns (out of scope for MVP)
- Our version: Simpler user model focused on authentication only

---

### 2. Todo Items Table

**Purpose**: Store todo items belonging to users with completion tracking.

**Table Name**: `todo_items`

**Schema**:

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Unique todo identifier |
| `user_id` | UUID | FOREIGN KEY → users.id, NOT NULL, INDEXED | Owner of the todo item |
| `title` | VARCHAR(200) | NOT NULL | Todo title (required) |
| `description` | TEXT | NULLABLE | Optional detailed description |
| `is_completed` | BOOLEAN | NOT NULL, DEFAULT FALSE | Completion status |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last update timestamp |

**Indexes**:
- `idx_todo_items_user_id` on `user_id` (for fast user-scoped queries)

**Constraints**:
- `fk_todo_items_user_id`: FOREIGN KEY constraint linking to `users.id`
- **CASCADE DELETE**: When a user is deleted, all their todos are automatically deleted

**Triggers**:
- `update_updated_at_column`: Automatically update `updated_at` when row is modified

**Rationale**:
- **UUID vs Integer**: UUIDs prevent enumeration and match user IDs for consistency
- **user_id Foreign Key**: Ensures every todo belongs to a valid user (referential integrity)
- **Title Limit (200 chars)**: Balances usability (enough space) with performance (indexable)
- **TEXT for Description**: No length limit for detailed descriptions
- **BOOLEAN for is_completed**: Simpler than status enum (pending/in_progress/done) for MVP

**Differentiation from Reference**:
- Reference: Uses `tasks` table with `status` (enum), `priority`, `due_date`, `reminder_sent`
- Our version: Uses `todo_items` table with `is_completed` (boolean), no priority/due_date (out of scope)

**Naming Decision**:
- **Table Name**: `todo_items` instead of `tasks` for clarity
- **Column Name**: `is_completed` instead of `status` (simpler boolean for MVP)

---

## Relationships

### User → Todo Items (One-to-Many)

**Relationship Type**: One user has many todo items

**Foreign Key**: `todo_items.user_id` → `users.id`

**Cascade Rule**: CASCADE DELETE (deleting a user deletes all their todos)

**Business Rules**:
1. A todo MUST belong to exactly one user
2. A user can have zero or more todos
3. Users can only access their own todos (enforced at application layer)

**Implementation in SQLModel**:

```python
from sqlmodel import Field, SQLModel, Relationship
from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional, List

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    password_hash: str = Field(max_length=255)
    name: Optional[str] = Field(default=None, max_length=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship (optional in SQLModel, can be defined on both sides)
    todos: List["TodoItem"] = Relationship(back_populates="user")

class TodoItem(SQLModel, table=True):
    __tablename__ = "todo_items"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, ondelete="CASCADE")
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None)
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship back to user
    user: Optional["User"] = Relationship(back_populates="todos")
```

---

## Validation Rules

### User Entity

| Field | Validation | Error Message |
|-------|-----------|---------------|
| `email` | Required, valid email format, unique | "Email is required and must be valid" |
| `password` | Required, min 8 characters | "Password must be at least 8 characters" |
| `name` | Optional, max 100 characters | "Name cannot exceed 100 characters" |

**Implementation (Pydantic Schema)**:

```python
from pydantic import BaseModel, EmailStr, Field, field_validator

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    name: Optional[str] = Field(None, max_length=100)

    @field_validator('password')
    def password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v
```

### Todo Item Entity

| Field | Validation | Error Message |
|-------|-----------|---------------|
| `title` | Required, min 1 character, max 200 characters | "Title is required and cannot exceed 200 characters" |
| `description` | Optional, no max length | "Description is optional" |
| `is_completed` | Boolean, defaults to false | N/A |

**Implementation (Pydantic Schema)**:

```python
from pydantic import BaseModel, Field, field_validator
from typing import Optional

class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None

    @field_validator('title')
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Title cannot be empty or whitespace only')
        return v.strip()

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None

    @field_validator('title')
    def title_not_empty_if_provided(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError('Title cannot be empty or whitespace only')
        return v.strip() if v else v
```

---

## State Transitions

### Todo Item Completion State

```
┌──────────────┐
│   Created    │ (is_completed = false)
└──────┬───────┘
       │
       │ User marks complete
       ▼
┌──────────────┐
│  Completed   │ (is_completed = true)
└──────┬───────┘
       │
       │ User marks incomplete (optional toggle)
       ▼
┌──────────────┐
│  Reactivated │ (is_completed = false)
└──────────────┘
```

**Valid Transitions**:
1. **Created → Completed**: User marks todo as complete
2. **Completed → Reactivated**: User unmarks todo (toggles back)
3. **Reactivated → Completed**: User marks complete again

**Invalid Transitions**:
- Created → Deleted (delete operation is separate, not a state transition)
- Direct creation in completed state (always create as incomplete)

**Implementation**:

```python
def toggle_todo_completion(todo: TodoItem) -> TodoItem:
    """Toggle the completion status of a todo item."""
    todo.is_completed = not todo.is_completed
    todo.updated_at = datetime.utcnow()
    return todo
```

---

## Database Migration Strategy

### Migration Tool: Alembic

**Why Alembic**:
1. **Explicit Schema Changes**: All database changes are version-controlled
2. **Rollback Support**: Can undo migrations if needed
3. **Production Safety**: Required for production deployments (no auto-schema creation)

**Migration Workflow**:

```bash
# Install Alembic
uv add alembic

# Initialize Alembic (creates alembic/ directory)
alembic init alembic

# Create first migration (create users and todo_items tables)
alembic revision --autogenerate -m "Initial schema: users and todo_items"

# Apply migration to database
alembic upgrade head

# Rollback migration (if needed)
alembic downgrade -1
```

**Initial Migration Script** (`alembic/versions/001_initial_schema.py`):

```python
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    """Create initial schema: users and todo_items tables."""

    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.UniqueConstraint('email', name='users_email_key')
    )
    op.create_index('ix_users_email', 'users', ['email'])

    # Create todo_items table
    op.create_table(
        'todo_items',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_completed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='fk_todo_items_user_id', ondelete='CASCADE')
    )
    op.create_index('idx_todo_items_user_id', 'todo_items', ['user_id'])

def downgrade() -> None:
    """Drop tables in reverse order (todo_items first, then users)."""

    op.drop_index('idx_todo_items_user_id', table_name='todo_items')
    op.drop_table('todo_items')

    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')
```

---

## Performance Considerations

### Index Strategy

1. **users.email**: UNIQUE index (enforced by constraint, speeds up login queries)
2. **todo_items.user_id**: Non-unique index (speeds up user-scoped todo queries)

**Query Performance**:

```sql
-- FAST: Uses index on user_id
SELECT * FROM todo_items WHERE user_id = '...' ORDER BY created_at DESC;

-- FAST: Uses unique index on email
SELECT * FROM users WHERE email = 'test@example.com';

-- SLOWER: Full table scan on description (no index, but acceptable for MVP)
SELECT * FROM todo_items WHERE description LIKE '%keyword%';
```

### Query Optimization for Large Lists

For users with 500+ todos, implement pagination:

```python
# Efficient paginated query
def get_user_todos(
    session: Session,
    user_id: UUID,
    limit: int = 20,
    offset: int = 0
) -> list[TodoItem]:
    return session.exec(
        select(TodoItem)
        .where(TodoItem.user_id == user_id)
        .order_by(TodoItem.created_at.desc())
        .limit(limit)
        .offset(offset)
    ).all()
```

---

## Security Considerations

### 1. Password Storage

**NEVER store plaintext passwords**. Always store bcrypt hashes:

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# On registration
password_hash = pwd_context.hash(plain_password)

# On login
is_valid = pwd_context.verify(plain_password, stored_hash)
```

### 2. SQL Injection Prevention

**ALWAYS use parameterized queries** (SQLModel/SQLAlchemy handles this automatically):

```python
# SAFE: SQLModel uses parameterized queries
todos = session.exec(
    select(TodoItem).where(TodoItem.user_id == user_id)
).all()

# NEVER DO THIS: String concatenation is vulnerable to SQL injection
# todos = session.exec(f"SELECT * FROM todo_items WHERE user_id = '{user_id}'")
```

### 3. Authorization Enforcement

**ALWAYS enforce user ownership at application layer**:

```python
@router.get("/api/users/{user_id}/todos/{todo_id}")
async def get_todo(
    user_id: UUID,
    todo_id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    todo = session.get(TodoItem, todo_id)

    # CRITICAL SECURITY CHECK
    if not todo or todo.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Todo not found")

    # User can only access their own todos
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    return todo
```

---

## Data Retention

### User Data Retention Policy

- **Active Users**: Data retained indefinitely while account exists
- **Deleted Users**: All todos cascade deleted when user is deleted
- **Soft Delete**: Not implemented in MVP (hard delete only)

**Future Considerations** (out of scope for Phase II):
- Soft delete with `deleted_at` timestamp
- Data anonymization after 30 days
- Export data feature (JSON download)

---

## Next Steps

With the data model defined, proceed to:

1. ✅ **COMPLETED**: Data model definition (this document)
2. **NEXT**: Create API contracts in `contracts/openapi.yaml`
3. **THEN**: Create `quickstart.md` for developer setup
4. **FINALLY**: Run `/sp.tasks` to generate implementation tasks

---

**Data Model Status**: ✅ COMPLETED
**Last Updated**: 2025-02-09
