# Tasks: Full-Stack Todo Web Application

**Input**: Design documents from `/specs/001-fullstack-web/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/openapi.yaml

**Tests**: Backend tests follow TDD approach (Constitution Principle II). Write tests FIRST, ensure they FAIL, then implement.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`, `backend/alembic/`
- **Frontend**: `frontend/src/` (YOU will create this - not included in tasks)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure for backend only (frontend is your responsibility)

- [ ] T001 Create backend directory structure (backend/src/{models,schemas,services,api,core}, backend/tests/{unit,integration}, backend/alembic/versions)
- [ ] T002 Initialize Python project with UV and create virtual environment
- [ ] T003 [P] Create backend/pyproject.toml with FastAPI, SQLModel, passlib, python-jose, uvicorn, pytest, httpx, alembic dependencies
- [ ] T004 [P] Create backend/.env.example with DATABASE_URL, SECRET_KEY, CORS_ORIGINS, ENVIRONMENT variables
- [ ] T005 [P] Create backend/.gitignore for Python (.venv/, __pycache__/, .env, *.pyc)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Configuration & Database Setup

- [ ] T006 Create backend/src/config.py with Settings class loading environment variables
- [ ] T007 [P] Create backend/src/core/database.py with engine, session management, get_session dependency
- [ ] T008 [P] Initialize Alembic in backend/ with alembic init alembic
- [ ] T009 [P] Configure Alembic to use DATABASE_URL from environment in alembic.ini
- [ ] T010 Create initial Alembic migration for users and todo_items tables in alembic/versions/001_initial_schema.py

### Core Utilities

- [ ] T011 [P] Create backend/src/core/security.py with password hashing (passlib/bcrypt) and JWT functions (create_token, decode_token)
- [ ] T012 [P] Create backend/src/core/exceptions.py with custom exception classes (TodoAPIError, AuthError, ConflictError)
- [ ] T013 [P] Create backend/src/api/dependencies.py with get_current_user dependency for JWT validation

### Base Models & Schemas

- [ ] T014 [P] Create backend/src/models/__init__.py
- [ ] T015 [P] Create backend/src/models/user.py with User SQLModel class (id, email, password_hash, name, created_at)
- [ ] T016 [P] Create backend/src/models/todo.py with TodoItem SQLModel class (id, user_id FK, title, description, is_completed, created_at, updated_at)
- [ ] T017 [P] Create backend/src/schemas/__init__.py
- [ ] T018 [P] Create backend/src/schemas/auth.py with UserRegister, UserLogin, TokenResponse, UserPublic Pydantic schemas
- [ ] T019 [P] Create backend/src/schemas/todo.py with TodoCreate, TodoUpdate, TodoItem, TodoListResponse Pydantic schemas

### Test Infrastructure

- [ ] T020 [P] Create backend/tests/conftest.py with pytest fixtures (session with SQLite in-memory DB, test_user factory)
- [ ] T021 [P] Create backend/tests/__init__.py
- [ ] T022 [P] Create backend/tests/unit/__init__.py
- [ ] T023 [P] Create backend/tests/integration/__init__.py

### FastAPI Application Setup

- [ ] T024 Create backend/src/main.py with FastAPI app, CORS middleware, global exception handlers, lifespan context manager
- [ ] T025 Create backend/src/api/__init__.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - User Registration and Authentication (Priority: P1) 🎯 MVP

**Goal**: Enable users to register accounts and securely authenticate with JWT tokens

**Independent Test**: Register a new user, receive JWT token, use token to access protected endpoint, verify authentication works

### Tests for User Story 1 (TDD - Write FIRST, ensure FAIL) ⚠️

- [ ] T026 [P] [US1] Write test_register_user_success in tests/integration/test_auth_api.py (POST /auth/register with valid data returns 201)
- [ ] T027 [P] [US1] Write test_register_user_duplicate_email in tests/integration/test_auth_api.py (POST /auth/register with existing email returns 409)
- [ ] T028 [P] [US1] Write test_register_user_validation_error in tests/integration/test_auth_api.py (POST /auth/register with invalid data returns 400)
- [ ] T029 [P] [US1] Write test_login_success in tests/integration/test_auth_api.py (POST /auth/login with correct credentials returns token)
- [ ] T030 [P] [US1] Write test_login_invalid_credentials in tests/integration/test_auth_api.py (POST /auth/login with wrong password returns 401)
- [ ] T031 [P] [US1] Write test_password_hashing in tests/unit/test_security.py (verify passlib hashes passwords correctly)
- [ ] T032 [P] [US1] Write test_jwt_creation_and_validation in tests/unit/test_security.py (verify JWT tokens encode/decode correctly)
- [ ] T033 [P] [US1] Write test_get_current_user_dependency in tests/integration/test_auth_api.py (verify JWT dependency extracts user correctly)

⚠️ **VERIFY ALL TESTS FAIL** before proceeding to implementation

### Implementation for User Story 1

- [ ] T034 [P] [US1] Create backend/src/services/auth_service.py with create_user function (hash password, create User, check email uniqueness)
- [ ] T035 [P] [US1] Implement authenticate_user function in backend/src/services/auth_service.py (verify password, return User or raise AuthError)
- [ ] T036 [P] [US1] Implement create_access_token function in backend/src/core/security.py (generate JWT with 24h expiration)
- [ ] T037 [P] [US1] Implement verify_password function in backend/src/core/security.py (use passlib to verify hash)
- [ ] T038 [US1] Create backend/src/api/auth.py with /auth/register POST endpoint (UserRegister schema, create_user, return UserPublic)
- [ ] T039 [US1] Create /auth/login POST endpoint in backend/src/api/auth.py (UserLogin schema, authenticate_user, create_access_token, return TokenResponse)
- [ ] T040 [US1] Add validation error handling for email format and password strength in backend/src/schemas/auth.py
- [ ] T041 [US1] Add conflict error handling for duplicate email in backend/src/api/auth.py
- [ ] T042 [US1] Implement get_current_user dependency in backend/src/api/dependencies.py (decode JWT, query User, raise HTTPException if invalid)
- [ ] T043 [US1] Register auth router in backend/src/main.py (app.include_router(auth.router))
- [ ] T044 [US1] Run pytest and verify all US1 tests now PASS

**Checkpoint**: User registration and authentication fully functional. Users can register, login, receive JWT tokens, and access protected endpoints.

---

## Phase 4: User Story 2 - Task Creation and Viewing (Priority: P2)

**Goal**: Enable authenticated users to create todo items and view their todo list

**Independent Test**: Login as user, create multiple todos (with/without descriptions), view list, verify only user's own todos appear

### Tests for User Story 2 (TDD - Write FIRST, ensure FAIL) ⚠️

- [ ] T045 [P] [US2] Write test_create_todo_success in tests/integration/test_todos_api.py (POST /api/users/{user_id}/todos with valid data returns 201)
- [ ] T046 [P] [US2] Write test_create_todo_validation_error in tests/integration/test_todos_api.py (POST with empty title returns 400)
- [ ] T047 [P] [US2] Write test_list_todos in tests/integration/test_todos_api.py (GET /api/users/{user_id}/todos returns user's todos only)
- [ ] T048 [P] [US2] Write test_list_todos_pagination in tests/integration/test_todos_api.py (GET with limit/offset params works correctly)
- [ ] T049 [P] [US2] Write test_get_todo_by_id in tests/integration/test_todos_api.py (GET /api/users/{user_id}/todos/{id} returns single todo)
- [ ] T050 [P] [US2] Write test_user_cannot_access_other_users_todos in tests/integration/test_todos_api.py (GET another user's todo returns 403/404)
- [ ] T051 [P] [US2] Write test_todo_service in tests/unit/test_todo_service.py (verify business logic for create/get)

⚠️ **VERIFY ALL TESTS FAIL** before proceeding to implementation

### Implementation for User Story 2

- [ ] T052 [P] [US2] Create backend/src/services/todo_service.py with create_todo function (validate title, create TodoItem with user_id)
- [ ] T053 [P] [US2] Implement get_user_todos function in backend/src/services/todo_service.py (query todos by user_id with pagination)
- [ ] T054 [P] [US2] Implement get_todo_by_id function in backend/src/services/todo_service.py (get single todo, verify ownership)
- [ ] T055 [US2] Create backend/src/api/todos.py with /api/users/{user_id}/todos POST endpoint (TodoCreate schema, create_todo, return TodoItem)
- [ ] T056 [US2] Create GET /api/users/{user_id}/todos endpoint in backend/src/api/todos.py (get_user_todos with pagination, return TodoListResponse)
- [ ] T057 [US2] Create GET /api/users/{user_id}/todos/{todo_id} endpoint in backend/src/api/todos.py (get_todo_by_id, verify user_id matches current_user)
- [ ] T058 [US2] Add authorization checks in backend/src/api/todos.py (ensure user_id in path matches authenticated user)
- [ ] T059 [US2] Add validation for title (non-empty after strip) in backend/src/schemas/todo.py
- [ ] T060 [US2] Register todos router in backend/src/main.py (app.include_router(todos.router))
- [ ] T061 [US2] Run pytest and verify all US2 tests now PASS

**Checkpoint**: Users can create todos, view their todo list with pagination, and access individual todos. Data isolation enforced (users only see their own todos).

---

## Phase 5: User Story 3 - Task Completion and Incompletion (Priority: P3)

**Goal**: Enable users to toggle todo completion status (mark complete/incomplete)

**Independent Test**: Create todos, mark as complete, verify status change, mark back to incomplete, verify toggle works

### Tests for User Story 3 (TDD - Write FIRST, ensure FAIL) ⚠️

- [ ] T062 [P] [US3] Write test_toggle_todo_completion in tests/integration/test_todos_api.py (PATCH /api/users/{user_id}/todos/{id}/toggle toggles is_completed)
- [ ] T063 [P] [US3] Write test_toggle_todo_updates_updated_at in tests/integration/test_todos_api.py (verify updated_at timestamp changes)
- [ ] T064 [P] [US3] Write test_toggle_nonexistent_todo in tests/integration/test_todos_api.py (PATCH missing todo returns 404)
- [ ] T065 [P] [US3] Write test_toggle_service in tests/unit/test_todo_service.py (verify toggle business logic)

⚠️ **VERIFY ALL TESTS FAIL** before proceeding to implementation

### Implementation for User Story 3

- [ ] T066 [P] [US3] Implement toggle_todo_completion function in backend/src/services/todo_service.py (flip is_completed boolean, update updated_at)
- [ ] T067 [US3] Create PATCH /api/users/{user_id}/todos/{todo_id}/toggle endpoint in backend/src/api/todos.py (toggle_todo_completion, verify ownership, return updated TodoItem)
- [ ] T068 [US3] Add error handling for nonexistent todo in toggle endpoint
- [ ] T069 [US3] Run pytest and verify all US3 tests now PASS

**Checkpoint**: Users can toggle todo completion status. Completed todos visually distinguished from incomplete ones (frontend will handle this).

---

## Phase 6: User Story 4 - Task Editing and Deletion (Priority: P4)

**Goal**: Enable users to update todo details (title/description) and delete todos

**Independent Test**: Create todos, edit title/description, verify changes persist, delete todos, verify removal, verify access control

### Tests for User Story 4 (TDD - Write FIRST, ensure FAIL) ⚠️

- [ ] T070 [P] [US4] Write test_update_todo_title in tests/integration/test_todos_api.py (PUT /api/users/{user_id}/todos/{id} with new title returns updated todo)
- [ ] T071 [P] [US4] Write test_update_todo_description in tests/integration/test_todos_api.py (PUT with new description works)
- [ ] T072 [P] [US4] Write test_update_todo_both_fields in tests/integration/test_todos_api.py (PUT with both title and description updates)
- [ ] T073 [P] [US4] Write test_update_todo_validation_error in tests/integration/test_todos_api.py (PUT with empty title returns 400)
- [ ] T074 [P] [US4] Write test_delete_todo in tests/integration/test_todos_api.py (DELETE /api/users/{user_id}/todos/{id} removes todo)
- [ ] T075 [P] [US4] Write test_delete_nonexistent_todo in tests/integration/test_todos_api.py (DELETE missing todo returns 404)
- [ ] T076 [P] [US4] Write test_delete_service in tests/unit/test_todo_service.py (verify delete business logic)
- [ ] T077 [P] [US4] Write test_update_service in tests/unit/test_todo_service.py (verify update business logic)

⚠️ **VERIFY ALL TESTS FAIL** before proceeding to implementation

### Implementation for User Story 4

- [ ] T078 [P] [US4] Implement update_todo function in backend/src/services/todo_service.py (update title/description if provided, validate title, return updated TodoItem)
- [ ] T079 [P] [US4] Implement delete_todo function in backend/src/services/todo_service.py (delete TodoItem by id, verify ownership, return True/False)
- [ ] T080 [US4] Create PUT /api/users/{user_id}/todos/{todo_id} endpoint in backend/src/api/todos.py (update_todo, verify ownership, return updated TodoItem)
- [ ] T081 [US4] Create DELETE /api/users/{user_id}/todos/{todo_id} endpoint in backend/src/api/todos.py (delete_todo, verify ownership, return success message)
- [ ] T082 [US4] Add validation for empty title in update endpoint (reuse TodoUpdate schema validation)
- [ ] T083 [US4] Add error handling for update/delete of nonexistent todos
- [ ] T084 [US4] Run pytest and verify all US4 tests now PASS

**Checkpoint**: Full CRUD functionality complete. Users can create, read, update, toggle, and delete todos with proper access control.

---

## Phase 7: User Story 5 - Cross-Device Data Persistence (Priority: P5)

**Goal**: Verify data persists across devices and sessions (inherent in PostgreSQL implementation)

**Independent Test**: Create todos on one device, login from different device/browser, verify todos appear, verify changes sync

### Tests for User Story 5 (Integration Verification) ⚠️

- [ ] T085 [P] [US5] Write test_data_persistence_across_sessions in tests/integration/test_persistence.py (create todo, logout, login again, verify todo still exists)
- [ ] T086 [P] [US5] Write test_concurrent_access in tests/integration/test_persistence.py (simulate two sessions, verify data consistency)
- [ ] T087 [P] [US5] Write test_cascade_delete_user in tests/integration/test_persistence.py (delete user, verify all todos cascade deleted)

⚠️ **VERIFY ALL TESTS FAIL** before proceeding to implementation

### Implementation for User Story 5

- [ ] T088 [US5] Verify CASCADE delete is configured in TodoItem model (ondelete="CASCADE" in user_id foreign key)
- [ ] T089 [US5] Verify database session handles concurrent access correctly (connection pooling configured)
- [ ] T090 [US5] Run pytest and verify all US5 tests now PASS

**Checkpoint**: Cross-device persistence verified. Data survives application restarts and multiple concurrent sessions.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and production readiness

### Documentation

- [ ] T091 [P] Update backend/README.md with API documentation link (http://localhost:8000/docs)
- [ ] T092 [P] Create backend/requirements.txt from pyproject.toml (uv pip compile)
- [ ] T093 [P] Add docstrings to all public functions in backend/src/services/
- [ ] T094 [P] Add docstrings to all API endpoints in backend/src/api/

### Security Hardening

- [ ] T095 [P] Verify SECRET_KEY validation (raise error if not set in production)
- [ ] T096 [P] Add rate limiting to /auth/register endpoint (prevent spam registration)
- [ ] T097 [P] Add rate limiting to /auth/login endpoint (prevent brute force attacks)
- [ ] T098 [P] Verify CORS origins are properly configured (no wildcard in production)
- [ ] T099 [P] Add HTTPS enforcement in production (redirect HTTP to HTTPS)

### Performance & Monitoring

- [ ] T100 [P] Add database query logging to backend/src/core/database.py
- [ ] T101 [P] Add request timing middleware in backend/src/main.py
- [ ] T102 [P] Verify database indexes are created (users.email, todo_items.user_id)
- [ ] T103 [P] Add pagination to list todos endpoint (verify limit/offset work with large datasets)

### Error Handling

- [ ] T104 [P] Add global exception handler for TodoAPIError in backend/src/main.py
- [ ] T105 [P] Add global exception handler for unexpected errors in backend/src/main.py
- [ ] T106 [P] Ensure all endpoints return consistent error response format

### Testing

- [ ] T107 [P] Run full test suite (pytest --cov=backend/src) and verify >90% coverage
- [ ] T108 [P] Create test database migration script (test alembic upgrade/downgrade)
- [ ] T109 [P] Test API with OpenAPI spec validation (ensure matches contracts/openapi.yaml)

### Deployment Preparation

- [ ] T110 Create production .env template with all required variables
- [ ] T111 Add startup health check endpoint (GET /health returns {"status": "ok"})
- [ ] T112 Create backend Dockerfile (optional, for containerized deployment)
- [ ] T113 [P] Run quickstart.md validation (follow guide from scratch, verify all steps work)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (Authentication) must complete first (other stories depend on auth)
  - US2-US5 can proceed in parallel after US1 is complete
  - Each story is independently testable
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1 - Auth)**: Must complete first (blocks all other stories)
- **User Story 2 (P2 - Create/View)**: Depends on US1 (requires authenticated user)
- **User Story 3 (P3 - Toggle)**: Depends on US2 (requires existing todos)
- **User Story 4 (P4 - Edit/Delete)**: Depends on US2 (requires existing todos)
- **User Story 5 (P5 - Persistence)**: Depends on US2 (requires existing todos to test persistence)

### Within Each User Story (TDD Approach)

1. **Write ALL tests first** (marked with [P] can run in parallel)
2. **VERIFY TESTS FAIL** before any implementation
3. Implement services (business logic)
4. Implement API endpoints (depends on services)
5. Add error handling and validation
6. **VERIFY TESTS PASS** before moving to next story

### Parallel Opportunities

- **Setup Phase**: T003, T004, T005 can run in parallel (different files)
- **Foundational Phase**: T007-T023 can run in parallel after T006 completes
- **User Story Tests**: All test tasks marked [P] within a story can run in parallel
- **User Story Implementation**: After US1 completes, US2-US5 can be worked on in parallel by different developers
- **Polish Phase**: T091-T093, T095-T099, T100-T103, T104-T106 can run in parallel

---

## Parallel Example: User Story 2

```bash
# After US1 (Auth) is complete, launch all US2 tests together:
Task T045: "Write test_create_todo_success in tests/integration/test_todos_api.py"
Task T046: "Write test_create_todo_validation_error in tests/integration/test_todos_api.py"
Task T047: "Write test_list_todos in tests/integration/test_todos_api.py"
Task T048: "Write test_list_todos_pagination in tests/integration/test_todos_api.py"
Task T049: "Write test_get_todo_by_id in tests/integration/test_todos_api.py"
Task T050: "Write test_user_cannot_access_other_users_todos in tests/integration/test_todos_api.py"
Task T051: "Write test_todo_service in tests/unit/test_todo_service.py"

# After all tests written and verified failing, launch service implementations:
Task T052: "Create create_todo function in backend/src/services/todo_service.py"
Task T053: "Implement get_user_todos function in backend/src/services/todo_service.py"
Task T054: "Implement get_todo_by_id function in backend/src/services/todo_service.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only - Authentication)

**Target**: Working user registration and login

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T025) - **CRITICAL BLOCKER**
3. Complete Phase 3: User Story 1 (T026-T044)
4. **STOP and VALIDATE**: Test registration and login independently
5. Demo: User can register, login, receive JWT token

**Time Estimate**: ~4-6 hours for backend MVP

### Incremental Delivery (Add Todo Management)

**Target**: Full CRUD for todos

1. MVP Complete (Auth working)
2. Add User Story 2 (T045-T061) → Create & View todos
3. Add User Story 3 (T062-T069) → Toggle completion
4. Add User Story 4 (T070-T084) → Edit & Delete todos
5. User Story 5 (T085-T090) → Verify persistence (should already work)
6. Polish (T091-T113) → Production readiness

**Time Estimate**: ~8-12 hours additional for full backend

### Parallel Team Strategy (If Multiple Developers)

With multiple developers after Foundational phase completes:

1. **Together**: Setup + Foundational (T001-T025)
2. **Once Foundational done**:
   - Developer A: User Story 1 (Auth) - T026-T044
3. **After US1 complete**:
   - Developer B: User Story 2 (Create/View) - T045-T061
   - Developer C: User Story 3 (Toggle) - T062-T069
   - Developer D: User Story 4 (Edit/Delete) - T070-T084
4. **Merge & Integrate**: Combine all work, run full test suite

---

## Summary

**Total Tasks**: 113 tasks
- Setup: 5 tasks
- Foundational: 20 tasks
- User Story 1 (Auth): 19 tasks (8 tests + 11 implementation)
- User Story 2 (Create/View): 17 tasks (7 tests + 10 implementation)
- User Story 3 (Toggle): 8 tasks (4 tests + 4 implementation)
- User Story 4 (Edit/Delete): 15 tasks (8 tests + 7 implementation)
- User Story 5 (Persistence): 6 tasks (3 tests + 3 implementation)
- Polish: 23 tasks

**MVP Scope (User Story 1)**: 44 tasks (Setup + Foundational + US1)
**Full Backend Scope**: 113 tasks

**Parallel Opportunities**: 45 tasks marked [P] can run in parallel within their phases

**Independent Test Criteria**:
- US1: Register user, login, receive token → ✅ MVP
- US2: Create todos, view list → ✅ Core value
- US3: Toggle completion → ✅ Task tracking
- US4: Edit/delete todos → ✅ Full CRUD
- US5: Cross-device persistence → ✅ Production-ready

---

## Notes

- **[P] tasks** = different files, no dependencies, can run in parallel
- **[US#] label** = maps task to specific user story for traceability
- **TDD Approach**: Tests MUST be written FIRST and verified to FAIL before implementation
- **Frontend**: Not included in tasks - USER will create Next.js frontend
- **Commit Strategy**: Commit after each task or logical group (e.g., all tests for a story)
- **Stop at Checkpoints**: Validate story independently before proceeding
- **Neon Database**: Ensure DATABASE_URL is set in .env before running tests or migrations

---

## Next Steps After Backend Complete

Once all backend tasks (T001-T113) are complete:

1. **Verify Backend**: All tests pass, API documented at http://localhost:8000/docs
2. **Notify User**: "Backend is complete! Ready for you to create the Next.js frontend"
3. **Provide API**: Share OpenAPI spec (contracts/openapi.yaml) with user
4. **Support**: Assist with frontend integration as needed

---

**Tasks Status**: ✅ READY FOR IMPLEMENTATION
**Last Updated**: 2025-02-09
