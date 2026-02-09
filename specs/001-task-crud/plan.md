# Implementation Plan: Task CRUD Operations

**Branch**: `001-task-crud` | **Date**: 2026-01-06 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-task-crud/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a minimalist Terminal To-Do App CLI that enables users to Create, Read, Update, and Delete (CRUD) tasks stored locally in a JSON file. The application prioritizes speed (<100ms operations), minimalism (<5KB dependencies), and user experience (color-coded interface, clear error messages). Technical approach uses Node.js with TypeScript, CAC for CLI framework, Picocolors for terminal colors, and native file system operations with atomic writes for data integrity.

## Technical Context

**Language/Version**: TypeScript 5.x on Node.js 20.x
**Primary Dependencies**:
- `cac` (2.4KB) - CLI framework
- `picocolors` (0.8KB) - Terminal colors
- `tinydate` (0.1KB) - Date formatting
**Storage**: Local JSON file at `~/.todo-app/tasks.json` (atomic write pattern)
**Testing**: Vitest for unit/integration tests (dev dependency)
**Target Platform**: Cross-platform CLI (Windows, macOS, Linux)
**Project Type**: Single project
**Performance Goals**:
- CLI startup: <50ms
- Data operations: <100ms
- Support 10,000+ tasks without degradation
**Constraints**:
- Bundle size: <5MB total
- Memory usage: <50MB
- Offline-capable (single-user, local-only)
**Scale/Scope**: Single user, <10,000 tasks, hackathon MVP delivery

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Pre-Design Evaluation

✅ **I. Minimalism First**: PASS
- Only 3 production dependencies (CAC, Picocolors, tinydate) = ~3.3KB
- Each dependency directly enables core functionality
- No organizational-only abstractions planned

✅ **II. Speed & Performance**: PASS
- CLI framework (CAC) optimized for fast startup (<10ms overhead)
- Native async fs/promises for non-blocking I/O
- In-memory operations for task manipulation
- All operations designed for <100ms completion

✅ **III. Local Data Persistence (NON-NEGOTIABLE)**: PASS
- JSON file storage at `~/.todo-app/tasks.json` (configurable)
- Atomic write pattern (temp + rename) implemented
- Schema versioning for backward compatibility
- File path configurable via environment variable or flag

✅ **IV. Color-Coded User Interface**: PASS
- Picocolors selected for color hierarchy
- Success: Green, Errors: Red, Warnings: Yellow, Info: Blue/Gray
- Status indicators: Green (done), Yellow (pending)

✅ **V. Error Handling & User Feedback**: PASS
- ValidationError class for typed errors
- POSIX exit codes (0=success, non-zero=errors)
- User-friendly messages per contracts
- File system errors include path and suggested fix

### Post-Design Evaluation

✅ All gates still PASS after Phase 1 design. No violations detected.

## Project Structure

### Documentation (this feature)

```text
specs/001-task-crud/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   └── cli-commands.md  # CLI command specifications
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
src/
├── models/              # Data structures and validation
│   ├── Task.ts          # Task interface and validation
│   └── index.ts         # Model exports
├── services/            # Business logic
│   ├── TaskService.ts   # Task CRUD operations
│   └── StorageService.ts # File I/O with atomic writes
├── cli/                 # Command-line interface
│   ├── commands/        # Individual command handlers
│   │   ├── add.ts       # Add task command
│   │   ├── list.ts      # List tasks command
│   │   ├── update.ts    # Update task command
│   │   └── delete.ts    # Delete task command
│   ├── index.ts         # CLI setup with CAC
│   └── formatting.ts    # Display utilities
├── lib/                 # Utilities
│   ├── logger.ts        # Colored console output
│   ├── validators.ts    # Input validation helpers
│   └── time.ts          # Relative timestamp formatting
└── index.ts             # Main entry point

tests/
├── unit/                # Unit tests for individual functions
│   ├── models/
│   │   └── Task.test.ts
│   ├── services/
│   │   ├── TaskService.test.ts
│   │   └── StorageService.test.ts
│   └── lib/
│       ├── validators.test.ts
│       └── time.test.ts
├── integration/         # End-to-end CLI workflow tests
│   └── cli/
│       ├── add.test.ts
│       ├── list.test.ts
│       ├── update.test.ts
│       └── delete.test.ts
└── fixtures/            # Sample data for tests
    ├── empty-tasks.json
    ├── sample-tasks.json
    └── corrupted.json

data/                    # Default location for tasks.json (created at runtime)
package.json             # Project configuration
tsconfig.json            # TypeScript compiler options
README.md                # Project documentation
```

**Structure Decision**: Single project structure selected per Constitution requirements. This is a CLI tool, not a web or mobile application, so a single `src/` directory with organized subdirectories (models, services, cli, lib) provides clear separation of concerns without unnecessary complexity. The structure aligns with the Constitution's defined project layout.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations. All constitution principles are satisfied without complexity.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |

## Phase 0: Research Findings

See [research.md](research.md) for complete technical research including:

### Key Decisions

1. **CLI Framework**: CAC (Command And Control)
   - Ultra-minimalist (2.4KB), zero dependencies
   - Fastest startup time, modern TypeScript support

2. **Color Library**: Picocolors
   - 14x smaller, 2x faster than Chalk
   - Used by major tools (PostCSS, ESLint)

3. **File I/O**: Native `fs/promises` with atomic writes
   - Temp file + rename pattern for corruption prevention
   - No file locking needed (single-process assumption)

4. **Timestamp Formatting**: Custom + tinydate
   - Minimal dependency (0.1KB) for "5 minutes ago" format

5. **Confirmation Prompts**: Native `readline`
   - Zero dependencies, cross-platform compatible

### Performance Budget

- **Total dependencies**: ~3.3KB
- **Startup overhead**: <5ms (well under 50ms requirement)
- **Operation target**: <100ms for all CRUD operations

## Phase 1: Design Artifacts

### Data Model

See [data-model.md](data-model.md) for complete TypeScript interfaces:

**Core Types**:
- `Task`: id, description, status, created_at, updated_at
- `TaskStatus`: "pending" | "done"
- `TaskList`: version, tasks[]
- `TaskInput`: description only (for creation)
- `TaskUpdate`: description?, status? (for updates)

**Validation Rules**:
- ID: Sequential, unique, never reused
- Description: 1-1000 characters, required
- Status: Validated against enum
- Timestamps: ISO 8601 format

### CLI Contracts

See [contracts/cli-commands.md](contracts/cli-commands.md) for complete command specifications:

**Command Summary**:
| Command | Alias | Purpose | Priority |
|---------|-------|---------|----------|
| `add <description>` | `a` | Create new task | P1 |
| `list [--status <s>]` | `ls` | View all or filtered tasks | P1 |
| `update <id> [options]` | `u` | Modify task description or status | P2 |
| `delete <id>` | `rm` | Remove task with confirmation | P2 |

**Exit Codes**: 0 (success), 1 (not found/invalid), 2 (cancelled), 3 (file system error)

**Color Scheme**:
- Success: Green (#32CD32)
- Error: Red (#FF4444)
- Warning: Yellow (#FFD700)
- Info: Blue (#4A90E2)
- Pending: Yellow (#FFD700)
- Done: Green (#32CD32)

### Developer Quickstart

See [quickstart.md](quickstart.md) for:
- Installation and build instructions
- Usage examples for all commands
- Development workflow (test, lint, format)
- Troubleshooting guide
- FAQ

## Implementation Phases

### Phase 1: Setup & Storage (Foundational Infrastructure)

**Goal**: Initialize project structure and data persistence layer

**Tasks**:
1. Initialize Node.js/TypeScript project with tsconfig.json
2. Configure ESLint + Prettier per Constitution
3. Install dependencies: cac, picocolors, tinydate
4. Create directory structure (src/, tests/)
5. Implement StorageService with atomic file operations
6. Implement Task model with validation
7. Create logger utility with colored output

**Checkpoint**: Project builds, can read/write empty TaskList to JSON file

**Acceptance**:
```bash
npm run build  # Compiles without errors
npm test       # Placeholder tests pass
# Manual: File ~/.todo-app/tasks.json created with {"version":"1.0","tasks":[]}
```

---

### Phase 2: Core Logic (Task Manipulation)

**Goal**: Implement business logic for CRUD operations

**Tasks**:
1. Implement TaskService.addTask()
   - Input: TaskInput
   - Output: Task with generated ID
   - Validation: description not empty, ≤1000 chars
2. Implement TaskService.listTasks()
   - Input: optional status filter
   - Output: sorted Task[] (newest first)
3. Implement TaskService.updateTask()
   - Input: id, TaskUpdate
   - Output: updated Task
   - Validation: id exists, status/description valid
4. Implement TaskService.deleteTask()
   - Input: id
   - Output: void
   - Validation: id exists
5. Implement relative timestamp formatter
6. Add unit tests for all service methods

**Checkpoint**: All CRUD operations work in-memory with 100% coverage

**Acceptance**:
```bash
npm test unit
# Coverage: TaskService methods 100%
```

---

### Phase 3: CLI Interface (Command Syntax)

**Goal**: Expose functionality via command-line interface

**Tasks**:
1. Setup CAC CLI framework with base command structure
2. Implement `add` command (P1 - US1)
   - Parse description argument
   - Call TaskService.addTask()
   - Display success/error with colors
3. Implement `list` command (P1 - US2)
   - Parse optional --status flag
   - Call TaskService.listTasks()
   - Format output as list with status icons
4. Implement `update` command (P2 - US3)
   - Parse id argument + options
   - Call TaskService.updateTask()
   - Display success/error
5. Implement `delete` command (P2 - US4)
   - Parse id argument
   - Show confirmation prompt with readline
   - Call TaskService.deleteTask() if confirmed
6. Add --data flag for custom file path
7. Add --version and --help flags
8. Create CLI formatting utilities

**Checkpoint**: All commands work from terminal, MVP complete

**Acceptance**:
```bash
todo add "Buy groceries"        # ✓ Task added successfully (ID: 1)
todo list                       # Shows task list
todo update 1 --status done      # ✓ Task updated successfully
todo delete 1                   # Prompts for confirmation
```

---

### Phase 4: UI/UX Polish (Display Formatting)

**Goal**: Enhance visual presentation and user experience

**Tasks**:
1. Add status icons (◐ for pending, ✓ for done)
2. Implement table formatting for task list display
   - Columns: ID, Status, Description, Created
   - Alignment and spacing
3. Add color coding to task list (green for done, yellow for pending)
4. Implement relative timestamp display ("5 minutes ago", "yesterday")
5. Add empty state message ("No tasks found. Add a task to get started!")
6. Format confirmation prompt with task details
7. Improve error messages with context and suggestions
8. Add visual hierarchy to output (headers, separators)

**Checkpoint**: CLI output is polished and user-friendly

**Acceptance**:
```bash
todo list
# Output:
# Task List (2 tasks)
#
# ID  Status  Description              Created
# ─────────────────────────────────────────────
# 2   ◐       Buy groceries             5 minutes ago
# 1   ✓       Review PR #123            2 hours ago
```

---

### Phase 5: Testing & Edge Cases

**Goal**: Comprehensive test coverage and edge case handling

**Tasks**:
1. Write unit tests for all service methods
2. Write integration tests for CLI workflows
3. Test edge cases from spec:
   - Corrupted JSON file → restore from backup
   - Empty description → error message
   - Very long description (1000+ chars) → handled
   - Special characters (emojis, unicode) → preserved
   - Missing storage directory → created automatically
   - Out of disk space → user-friendly error
   - Duplicate IDs on load → validation error
4. Test concurrent access (last write wins)
5. Test keyboard interrupt during write (atomic rename prevents corruption)
6. Verify performance with 10,000 tasks
7. Test on Windows, macOS, Linux

**Checkpoint**: All edge cases handled, tests passing

**Acceptance**:
```bash
npm test
# All tests pass
# Coverage: >80% overall, 100% for storage layer
```

---

### Phase 6: Documentation & Delivery

**Goal**: Complete documentation and package for hackathon demo

**Tasks**:
1. Update README.md with quick start guide
2. Add contributing guidelines (if applicable)
3. Verify quickstart.md is accurate
4. Create demo script showing all features
5. Test installation from scratch
6. Package for distribution (if needed)
7. Final performance validation (<100ms operations)

**Checkpoint**: Ready for hackathon demo

**Acceptance**:
```bash
# Fresh clone and install works
git clone <repo>
cd to-do-app
npm install
npm run build
todo --version  # Shows version
```

## Required Functions and Signatures

### src/models/Task.ts

```typescript
export interface Task { ... }
export interface TaskList { ... }
export type TaskStatus = 'pending' | 'done'

export function validateTaskInput(input: TaskInput): void
export function validateTaskStatus(status: string): asserts status is TaskStatus
export function generateNextId(tasks: Task[]): number
export function validateUniqueIds(tasks: Task[]): void
export function sortTasksByCreated(tasks: Task[]): Task[]
```

### src/services/StorageService.ts

```typescript
class StorageService {
  constructor(dataPath: string)
  async load(): Promise<TaskList>
  async save(data: TaskList): Promise<void>
  private createBackup(): Promise<void>
}
```

### src/services/TaskService.ts

```typescript
class TaskService {
  constructor(storage: StorageService)
  async addTask(input: TaskInput): Promise<Task>
  async listTasks(filter?: TaskStatus): Promise<Task[]>
  async getTaskById(id: number): Promise<Task>
  async updateTask(id: number, update: TaskUpdate): Promise<Task>
  async deleteTask(id: number): Promise<void>
}
```

### src/cli/commands/add.ts

```typescript
export async function handleAdd(
  description: string,
  dataPath: string
): Promise<number>
```

### src/cli/commands/list.ts

```typescript
export async function handleList(
  options: { status?: 'pending' | 'done' | 'all' },
  dataPath: string
): Promise<number>
```

### src/cli/commands/update.ts

```typescript
export async function handleUpdate(
  id: number,
  options: { description?: string; status?: TaskStatus },
  dataPath: string
): Promise<number>
```

### src/cli/commands/delete.ts

```typescript
export async function handleDelete(
  id: number,
  dataPath: string
): Promise<number>
```

### src/lib/logger.ts

```typescript
export function success(message: string): void
export function error(message: string): void
export function warning(message: string): void
export function info(message: string): void
export function dim(message: string): void
```

### src/lib/time.ts

```typescript
export function formatRelative(isoDate: string): string
export function isValidISODate(date: string): boolean
```

## Dependencies

### Production (3.3KB total)

```json
{
  "cac": "^6.7.14",
  "picocolors": "^1.0.0",
  "tinydate": "^1.3.0"
}
```

### Development

```json
{
  "@types/node": "^20.0.0",
  "typescript": "^5.0.0",
  "vitest": "^1.0.0",
  "eslint": "^8.0.0",
  "prettier": "^3.0.0"
}
```

## Success Metrics

Per spec success criteria:

| Criterion | Target | Validation |
|-----------|--------|------------|
| SC-001 | Add task in <5 seconds | Manual testing with stopwatch |
| SC-002 | View list in <2 seconds | Manual testing |
| SC-003 | 95% first-time success | User testing with 5 people |
| SC-004 | Zero data corruption | Integration tests + manual interrupt testing |
| SC-005 | 100 cycles without degradation | Automated test loop |
| SC-006 | Clear error messages | User feedback on error clarity |
| SC-007 | Handle 10,000 tasks | Performance test with large dataset |
| SC-008 | Color-coded interface | Visual inspection + user feedback |

## Next Steps

1. ✅ **Phase 0 Complete**: Research done, technical decisions made
2. ✅ **Phase 1 Complete**: Data model, contracts, quickstart defined
3. **Next**: Run `/sp.tasks` to generate actionable task list
4. **Then**: Begin implementation starting with Phase 1 (Setup & Storage)

## Notes

- All phases build incrementally on previous work
- Each phase checkpoint represents a shippable state
- P1 phases (1-2) deliver MVP; P2 phases (3-4) add polish
- Tests are OPTIONAL per spec; include only if explicitly requested
- Constitution principles must be maintained throughout
