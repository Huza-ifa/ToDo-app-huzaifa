---

description: "Task list for Todo In-Memory Console App implementation"
---

# Tasks: Todo In-Memory Console App

**Input**: Design documents from `/specs/001-todo-console/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), data-model.md, contracts/cli-api.md

**Tests**: TDD approach is REQUIRED per constitution principle II (TDD-First). Tests are written FIRST, must FAIL, then implementation follows.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths shown follow plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Initialize UV project with `pyproject.toml` configuration including pytest, ruff, pytest-cov dependencies
- [X] T002 Create project directory structure: src/models, src/services, src/cli, tests/unit, tests/integration with __init__.py files
- [X] T003 [P] Configure ruff in pyproject.toml (line-length=100, target-version=py313, select E/F/I/N/W rules)
- [X] T004 [P] Create README.md with setup instructions, usage examples, and development workflow
- [X] T005 [P] Create .gitignore for .venv/, __pycache__/, .pytest_cache/, *.pyc, .coverage, htmlcov/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Create Task dataclass in src/models/task.py with id, title, description, complete fields and type hints
- [ ] T007 Create TodoService in src/services/todo_service.py with tasks list and next_id counter initialization
- [ ] T008 Implement _generate_next_id() private method in TodoService for sequential ID generation
- [ ] T009 Implement validate_title() helper function in src/services/todo_service.py for empty title validation
- [ ] T010 Create main entry point in src/main.py with main() function and argparse setup stub
- [ ] T011 Create CLI command structure in src/cli/commands.py with argparse subparsers for add, list, complete, incomplete, update, delete commands

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Add and View Tasks (Priority: P1) 🎯 MVP

**Goal**: Users can create tasks with title/description and view all tasks in a list format

**Independent Test**: Run `uv run todo add "Test task"` then `uv run todo list` to verify task appears with correct ID and details

### Tests for User Story 1 (TDD - Write These FIRST) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T012 [P] [US1] Write unit test for Task dataclass initialization in tests/unit/test_task.py
- [ ] T013 [P] [US1] Write unit test for Task mark_complete() and mark_incomplete() methods in tests/unit/test_task.py
- [ ] T014 [P] [US1] Write unit test for validate_title() with empty title in tests/unit/test_task.py
- [ ] T015 [P] [US1] Write integration test for `todo add` command with title only in tests/integration/test_cli.py
- [ ] T016 [P] [US1] Write integration test for `todo add` command with title and description in tests/integration/test_cli.py
- [ ] T017 [P] [US1] Write integration test for `todo add` with empty title error in tests/integration/test_cli.py
- [ ] T018 [P] [US1] Write integration test for `todo list` with tasks in tests/integration/test_cli.py
- [ ] T019 [P] [US1] Write integration test for `todo list` with no tasks in tests/integration/test_cli.py

### Implementation for User Story 1

- [ ] T020 [US1] Implement add_task() method in TodoService (src/services/todo_service.py) with validation and ID generation (depends on T006-T009)
- [ ] T021 [US1] Implement get_all_tasks() method in TodoService (src/services/todo_service.py) returning list of all tasks
- [ ] T022 [US1] Implement add command handler in src/cli/commands.py with --description argument support (depends on T011, T020)
- [ ] T023 [US1] Implement list command handler in src/cli/commands.py with task formatting showing ID, title, description, status (depends on T011, T021)
- [ ] T024 [US1] Wire up add and list commands in src/main.py main() function to call command handlers
- [ ] T025 [US1] Add task display formatting in list command with ✅/⬜ status indicators and blank line separation

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently. Users can add and view tasks.

---

## Phase 4: User Story 2 - Mark Tasks Complete/Incomplete (Priority: P2)

**Goal**: Users can toggle task completion status and see visual indicators in the task list

**Independent Test**: Create a task, run `uv run todo complete 1`, then `uv run todo list` to verify ✅ appears. Run `uv run todo incomplete 1` to verify ⬜ appears.

### Tests for User Story 2 (TDD - Write These FIRST) ⚠️

- [ ] T026 [P] [US2] Write integration test for `todo complete` command in tests/integration/test_cli.py
- [ ] T027 [P] [US2] Write integration test for `todo incomplete` command in tests/integration/test_cli.py
- [ ] T028 [P] [US2] Write integration test for complete command with non-existent task ID in tests/integration/test_cli.py
- [ ] T029 [P] [US2] Write integration test for incomplete command with non-existent task ID in tests/integration/test_cli.py
- [ ] T030 [P] [US2] Write integration test verifying status indicators (✅/⬜) appear in list output in tests/integration/test_cli.py

### Implementation for User Story 2

- [ ] T031 [US2] Implement mark_complete() method in TodoService (src/services/todo_service.py) with task existence check
- [ ] T032 [US2] Implement mark_incomplete() method in TodoService (src/services/todo_service.py) with task existence check
- [ ] T033 [US2] Implement complete command handler in src/cli/commands.py with ID argument and error handling
- [ ] T034 [US2] Implement incomplete command handler in src/cli/commands.py with ID argument and error handling
- [ ] T035 [US2] Wire up complete and incomplete commands in src/main.py main() function
- [ ] T036 [US2] Update list command to display ✅ for complete tasks and ⬜ for incomplete tasks (depends on T025)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently. Users can add, view, and toggle task completion.

---

## Phase 5: User Story 3 - Update Task Details (Priority: P3)

**Goal**: Users can modify task title and/or description without deleting and recreating

**Independent Test**: Create a task, run `uv run todo update 1 --title "New title"`, then `uv run todo list` to verify title changed.

### Tests for User Story 3 (TDD - Write These FIRST) ⚠️

- [ ] T037 [P] [US3] Write integration test for `todo update` with --title only in tests/integration/test_cli.py
- [ ] T038 [P] [US3] Write integration test for `todo update` with --description only in tests/integration/test_cli.py
- [ ] T039 [P] [US3] Write integration test for `todo update` with both --title and --description in tests/integration/test_cli.py
- [ ] T040 [P] [US3] Write integration test for update command with non-existent task ID in tests/integration/test_cli.py
- [ ] T041 [P] [US3] Write integration test for update command with empty title in tests/integration/test_cli.py
- [ ] T042 [P] [US3] Write integration test for update command with no fields provided in tests/integration/test_cli.py

### Implementation for User Story 3

- [ ] T043 [US3] Implement update_task() method in TodoService (src/services/todo_service.py) with title/description updates and validation
- [ ] T044 [US3] Implement update command handler in src/cli/commands.py with --title and --description optional arguments
- [ ] T045 [US3] Add validation in update handler for at least one field provided (depends on T044)
- [ ] T046 [US3] Add validation in update handler for empty title (reuses validate_title from T009)
- [ ] T047 [US3] Wire up update command in src/main.py main() function

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently. Users can add, view, toggle status, and update tasks.

---

## Phase 6: User Story 4 - Delete Tasks (Priority: P4)

**Goal**: Users can remove tasks from the list to maintain a clean task list

**Independent Test**: Create two tasks, run `uv run todo delete 1`, then `uv run todo list` to verify only task 2 remains.

### Tests for User Story 4 (TDD - Write These FIRST) ⚠️

- [ ] T048 [P] [US4] Write integration test for `todo delete` command in tests/integration/test_cli.py
- [ ] T049 [P] [US4] Write integration test for delete command with non-existent task ID in tests/integration/test_cli.py
- [ ] T050 [P] [US4] Write integration test verifying deleted task doesn't appear in list output in tests/integration/test_cli.py
- [ ] T051 [P] [US4] Write integration test for attempting operations on deleted task ID in tests/integration/test_cli.py

### Implementation for User Story 4

- [ ] T052 [US4] Implement delete_task() method in TodoService (src/services/todo_service.py) with task existence check and removal
- [ ] T053 [US4] Implement delete command handler in src/cli/commands.py with ID argument and error handling (depends on T052)
- [ ] T054 [US4] Wire up delete command in src/main.py main() function

**Checkpoint**: All user stories should now be independently functional. Full CRUD capability complete.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T055 [P] Add --help global option showing all available commands in src/cli/commands.py
- [ ] T056 [P] Add --version global option showing version number in src/cli/commands.py
- [ ] T057 [P] Add per-command help text (e.g., `todo add --help`) in src/cli/commands.py
- [ ] T058 [P] Add edge case handling for non-integer task IDs in all command handlers (src/cli/commands.py)
- [ ] T059 [P] Run `uv run ruff format src/ tests/` to ensure consistent code formatting
- [ ] T060 [P] Run `uv run ruff check --fix src/ tests/` to resolve any linting issues
- [ ] T061 [P] Run `uv run pytest --cov=src --cov-report=html` and verify >80% coverage
- [ ] T062 [P] Update README.md with complete usage examples for all commands
- [ ] T063 [P] Verify quickstart.md instructions work by following them from scratch
- [ ] T064 Add docstrings to all modules, classes, and public functions per constitution code standards

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion (T001-T005) - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion (T006-T011)
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (US1 → US2 → US3 → US4)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1 - Add/View)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2 - Mark Complete)**: Can start after Foundational (Phase 2) - Integrates with US1 but independently testable
- **User Story 3 (P3 - Update)**: Can start after Foundational (Phase 2) - Integrates with US1/US2 but independently testable
- **User Story 4 (P4 - Delete)**: Can start after Foundational (Phase 2) - Integrates with all stories but independently testable

### Within Each User Story

- Tests (TDD) MUST be written and FAIL before implementation (TDD-first is NON-NEGOTIABLE per constitution)
- Models before services (T006 before T020-T031)
- Services before CLI handlers (T020-T021 before T022-T023)
- CLI handlers before main wiring (T022-T023 before T024)
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] (T003-T005) can run in parallel
- All Foundational tasks must run sequentially due to dependencies
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members
- All Polish tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (TDD - Red Phase):
Task: "Write unit test for Task dataclass initialization in tests/unit/test_task.py"
Task: "Write unit test for Task mark_complete() and mark_incomplete() methods in tests/unit/test_task.py"
Task: "Write unit test for validate_title() with empty title in tests/unit/test_task.py"
Task: "Write integration test for todo add command with title only in tests/integration/test_cli.py"
Task: "Write integration test for todo add command with title and description in tests/integration/test_cli.py"
Task: "Write integration test for todo add with empty title error in tests/integration/test_cli.py"
Task: "Write integration test for todo list with tasks in tests/integration/test_cli.py"
Task: "Write integration test for todo list with no tasks in tests/integration/test_cli.py"

# After all tests FAIL (Red Phase complete), proceed to implementation (Green Phase)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T011) - CRITICAL - blocks all stories
3. Complete Phase 3: User Story 1 (T012-T025)
4. **STOP and VALIDATE**: Test User Story 1 independently (add task, list tasks, verify)
5. Deploy/demo if ready - MVP is complete and valuable!

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T011)
2. Once Foundational is done:
   - Developer A: User Story 1 (T012-T025)
   - Developer B: User Story 2 (T026-T036)
   - Developer C: User Story 3 (T037-T047)
   - Developer D: User Story 4 (T048-T054)
3. Stories complete and integrate independently

---

## TDD Workflow (Constitution Principle II - NON-NEGOTIABLE)

### For Each User Story

1. **Red Phase** (Write Tests):
   - Write all tests for the story (marked [P] can run in parallel)
   - Run `uv run pytest` - ALL tests MUST FAIL
   - If any test passes, you're writing the test wrong or code already exists

2. **Green Phase** (Implement):
   - Write minimum code to make tests pass
   - Run `uv run pytest` frequently after each small change
   - Stop when all tests pass

3. **Refactor Phase** (Improve):
   - Improve code structure while keeping tests green
   - Extract helper functions, improve names, reduce duplication
   - Run `uv run pytest` after each refactor - tests must stay green

### TDD Validation

Before marking any implementation task complete:
- [ ] All tests written first (Red phase complete)
- [ ] All tests now pass (Green phase complete)
- [ ] Code reviewed for refactoring opportunities (Refactor phase considered)
- [ ] `uv run pytest` shows 0 failures

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- TDD is MANDATORY per constitution principle II
- Verify tests fail before implementing (Red-Green-Refactor cycle)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Run `uv run ruff format` and `uv run ruff check` before commits
- Coverage target: >80% measured by pytest-cov
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

## Task Summary

- **Total Tasks**: 64
- **Setup (Phase 1)**: 5 tasks
- **Foundational (Phase 2)**: 6 tasks (BLOCKING - must complete before user stories)
- **User Story 1 (Phase 3)**: 14 tasks (8 tests + 6 implementation) - MVP
- **User Story 2 (Phase 4)**: 11 tasks (5 tests + 6 implementation)
- **User Story 3 (Phase 5)**: 11 tasks (6 tests + 5 implementation)
- **User Story 4 (Phase 6)**: 7 tasks (4 tests + 3 implementation)
- **Polish (Phase 7)**: 10 tasks

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 = 25 tasks (complete P1 user story)
**Full Feature**: All phases = 64 tasks (all user stories + polish)

**Parallel Opportunities**:
- Setup: 3 parallel tasks (T003-T005)
- US1 Tests: 8 parallel test writing tasks (T012-T019)
- US2 Tests: 5 parallel test writing tasks (T026-T030)
- US3 Tests: 6 parallel test writing tasks (T037-T042)
- US4 Tests: 4 parallel test writing tasks (T048-T051)
- Polish: 5 parallel tasks (T055, T057-T060, T062-T063)
