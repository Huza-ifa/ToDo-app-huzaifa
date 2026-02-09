# Research: Todo In-Memory Console App

**Feature**: 001-todo-console
**Date**: 2026-02-09
**Status**: Complete

## Overview

This document captures research findings for implementing a command-line todo application with in-memory storage. All technical decisions align with the TodoConsole constitution principles (Clean Code, TDD-First, CLI-First, In-Memory-Storage, Simplicity).

---

## CLI Framework Selection

### Decision: Use Python `argparse` Standard Library

**Rationale**:
- Part of Python standard library (no external dependency)
- Aligns with constitution principle V (Simplicity/YAGNI)
- Provides built-in help generation, argument parsing, and error handling
- Sufficient for Phase I requirements (no complex CLI features needed)

**Alternatives Considered**:
1. **click** - Full-featured CLI framework
   - **Rejected**: External dependency adds complexity. Constitution favors standard library.
2. **typer** - Modern CLI wrapper on click
   - **Rejected**: Over-engineering for simple use case. Violates YAGNI principle.
3. **custom parsing** - Manual sys.argv parsing
   - **Rejected**: Reinventing wheel. argparse is battle-tested and standard.

**References**:
- Python argparse documentation: https://docs.python.org/3/library/argparse.html
- Constitution principle III (CLI-First): Commands must be discoverable and self-documenting

---

## Task Storage Design

### Decision: Simple In-Memory List with Task Objects

**Rationale**:
- Aligns with constitution principle IV (In-Memory-Storage)
- Simple list of Task objects is sufficient for Phase I
- Sequential integer IDs can be tracked with a counter variable
- No database, files, or serialization needed for Phase I

**Data Structure**:
```python
tasks: List[Task] = []
next_id: int = 1
```

**Alternatives Considered**:
1. **Dictionary keyed by ID** - `{id: Task}`
   - **Rejected**: List is simpler for iteration (view all tasks). O(n) lookup is acceptable for Phase I scale.
2. **Class-based manager** - TodoManager class with methods
   - **Partially adopted**: Will use service layer per constitution structure, but keep implementation simple
3. **Generator-based IDs** - UUID or hash-based
   - **Rejected**: Spec requires integer IDs starting from 1

**References**:
- Spec requirement FR-002: "assign a unique integer ID to each task upon creation (starting from 1, incrementing)"
- Constitution principle IV: "Data structures MUST be simple and efficient (lists, dictionaries)"

---

## Task Model Design

### Decision: Dataclass with Validation

**Rationale**:
- Python 3.7+ `@dataclass` provides clean, declarative syntax
- Built-in `__init__`, `__repr__`, equality methods
- Aligns with constitution principle I (Clean Code) and V (Simplicity)
- Type hints support constitution code standards

**Structure**:
```python
@dataclass
class Task:
    id: int
    title: str
    description: str = ""
    complete: bool = False
```

**Validation Approach**:
- Validate in service layer, not dataclass (separation of concerns)
- Use simple if-checks per constitution principle V (avoid over-engineering)
- No pydantic or similar validation libraries (external dependency)

**Alternatives Considered**:
1. **Pydantic model** - Automatic validation and serialization
   - **Rejected**: External dependency. Overkill for Phase I.
2. **Plain class** - Manual `__init__` and methods
   - **Rejected**: More boilerplate. dataclass is standard Python 3.13+ practice.
3. **NamedTuple** - Immutable tuple with named fields
   - **Rejected**: Tasks need mutability (update title, mark complete)

**References**:
- Constitution principle I (Clean Code): "Use type hints for function signatures"
- Python dataclass documentation: https://docs.python.org/3/library/dataclasses.html

---

## Testing Strategy

### Decision: pytest with Fixtures

**Rationale**:
- pytest is de facto standard for Python testing
- Aligns with constitution Technology Stack specification
- Fixtures support clean test setup/teardown
- Simple assertion syntax (`assert` statements)

**Test Structure**:
- **Unit tests**: Test individual functions (Task creation, validation logic)
- **Integration tests**: Test CLI commands end-to-end using `CliRunner`
- **Contract tests**: Verify Task model invariants (ID uniqueness, required fields)

**Alternatives Considered**:
1. **unittest** - Python standard library framework
   - **Rejected**: Verbose, more boilerplate than pytest
2. **nose2** - unittest extension
   - **Rejected**: Less popular, pytest ecosystem better
3. **Manual testing only** - No automated tests
   - **Rejected**: Violates constitution principle II (TDD-First NON-NEGOTIABLE)

**References**:
- Constitution principle II (TDD-First): "Red-Green-Refactor cycle MUST be strictly enforced"
- Constitution Technology Stack: "pytest for testing"

---

## Output Formatting

### Decision: Plain Text with Column Alignment

**Rationale**:
- Aligns with constitution principle III (CLI-First): "Human-readable text to stdout"
- Simple string formatting is sufficient
- No external table-formatting libraries needed
- Consistent with principle V (Simplicity/YAGNI)

**Format**:
```
ID: 1
Title: Buy groceries
Description: Milk, eggs, bread
Status: ⬜ Incomplete

ID: 2
Title: Call mom
Status: ✅ Complete
```

**Alternatives Considered**:
1. **tabulate library** - Pretty table formatting
   - **Rejected**: External dependency. Unnecessary for Phase I.
2. **JSON output** - Machine-readable format
   - **Rejected**: Constitution specifies "Human-readable text"
3. **CSV format** - Comma-separated values
   - **Rejected**: Not user-friendly for console display

**References**:
- Spec requirement FR-003: "display all tasks in a list showing ID, title, description, and completion status"
- Constitution principle III: "Output: Human-readable text to stdout"

---

## Error Handling Strategy

### Decision: Explicit Error Messages to stderr

**Rationale**:
- Aligns with constitution principle III (CLI-First): "Errors: Clear error messages to stderr"
- Simple try/except with user-friendly messages
- No stack traces to end users (internal debugging only)
- Exit with non-zero status code on errors

**Approach**:
```python
def add_task(title: str, description: str = "") -> Task:
    if not title or not title.strip():
        print("Error: Task title cannot be empty", file=sys.stderr)
        sys.exit(1)
    # ... rest of implementation
```

**Alternatives Considered**:
1. **Custom exception hierarchy** - Domain-specific exceptions
   - **Rejected**: Over-engineering for Phase I. Keep it simple.
2. **logging module** - Structured logging framework
   - **Rejected**: Unnecessary complexity for console app. Direct output is clearer.
3. **Silent failures** - Ignore invalid input
   - **Rejected**: Poor UX. Users must know what went wrong.

**References**:
- Spec success criteria SC-005: "All error messages clearly indicate what went wrong and how to fix it"
- Constitution principle I (Clean Code): "Errors MUST be handled"

---

## Project Structure

### Decision: Single-Project Layout

**Rationale**:
- Aligns with constitution project structure
- Simple monolithic layout for single console application
- Clear separation of concerns (models, services, cli)
- Easy to navigate and understand

**Final Structure**:
```
src/
├── __init__.py
├── models/
│   ├── __init__.py
│   └── task.py           # Task dataclass
├── services/
│   ├── __init__.py
│   └── todo_service.py   # Business logic
├── cli/
│   ├── __init__.py
│   └── commands.py       # CLI argument parsing and commands
└── main.py               # Entry point

tests/
├── __init__.py
├── unit/
│   ├── __init__.py
│   └── test_task.py      # Task model tests
└── integration/
    ├── __init__.py
    └── test_cli.py       # CLI command tests

pyproject.toml            # UV project configuration
README.md                 # Setup instructions
```

**Alternatives Considered**:
1. **Flat structure** - All files in src/ root
   - **Rejected**: No separation of concerns. Violates Clean Code principle.
2. **Multi-package** - Separate packages for models, services, cli
   - **Rejected**: Over-engineering for Phase I. Single application with modules is sufficient.

**References**:
- Constitution Code Standards: Project structure section
- Constitution principle I (Clean Code): "Every function MUST have a single, clear responsibility"

---

## Development Tools Configuration

### Decision: ruff for Linting and Formatting

**Rationale**:
- ruff is fast, modern, and replaces multiple tools (black, flake8, isort)
- Aligns with constitution Technology Stack
- Single configuration in pyproject.toml
- Excellent Python 3.13+ support

**Configuration**:
```toml
[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
```

**Alternatives Considered**:
1. **black + flake8** - Traditional formatting and linting
   - **Rejected**: Two tools, two configs. ruff is simpler and faster.
2. **autopep8** - Auto-formatter
   - **Rejected**: Less opinionated than black/ruff. Inconsistent formatting.
3. **No linting** - Skip code quality tools
   - **Rejected**: Violates constitution principle I (Clean Code) and code review gates.

**References**:
- Constitution principle I: "Code MUST be formatted using standard Python tools (ruff/black)"
- Constitution Code Review Gates: "2. Linting (ruff)"

---

## Summary

All research questions resolved. Technical decisions align with TodoConsole constitution:

✅ CLI Framework: argparse (standard library, simple)
✅ Task Storage: In-memory list with counter
✅ Task Model: dataclass with type hints
✅ Testing: pytest with fixtures
✅ Output Format: Plain text with column alignment
✅ Error Handling: Explicit messages to stderr
✅ Project Structure: Single-project layout (src/, tests/)
✅ Development Tools: ruff for linting/formatting

No NEEDS CLARIFICATION markers remain. Ready for Phase 1 design.
