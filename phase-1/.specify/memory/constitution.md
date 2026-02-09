<!--
Sync Impact Report:
- Version change: [initial] → 1.0.0
- Modified principles: N/A (initial version)
- Added sections: All sections (Core Principles, Code Standards, Development Workflow, Testing Standards, Governance)
- Removed sections: N/A (initial version)
- Templates requiring updates:
  ✅ plan-template.md - reviewed, compatible
  ✅ spec-template.md - reviewed, compatible
  ✅ tasks-template.md - reviewed, compatible
- Follow-up TODOs: None
-->

# TodoConsole Constitution

## Core Principles

### I. Clean Code

Code MUST be readable, maintainable, and follow Python best practices. Every function MUST have a single, clear responsibility. Variable and function names MUST be descriptive and self-documenting. Code MUST be formatted using standard Python tools (ruff/black). Complex logic MUST be extracted into well-named helper functions. Comments MUST explain "why" not "what" - the code should show what it does.

**Rationale**: Clean code reduces bugs, speeds up development, and makes the codebase maintainable for future iterations.

### II. TDD-First (NON-NEGOTIABLE)

Test-Driven Development is MANDATORY for all features. Tests MUST be written BEFORE implementation code. The Red-Green-Refactor cycle MUST be strictly enforced:
1. **Red**: Write failing test first
2. **Green**: Write minimum code to pass
3. **Refactor**: Improve code while keeping tests green

Tests MUST cover the happy path and error cases. No implementation code without corresponding tests.

**Rationale**: TDD ensures code is testable by design, provides safety net for refactoring, and serves as living documentation.

### III. CLI-First

This is a command-line application - all functionality MUST be accessible via CLI interface. User interactions MUST follow clear text protocols:
- Input: Command-line arguments and interactive prompts
- Output: Human-readable text to stdout
- Errors: Clear error messages to stderr

Commands MUST be discoverable and self-documenting (help text available). CLI behavior MUST be consistent across all operations.

**Rationale**: CLI-first ensures the application meets its core purpose as a console tool and keeps the user interface simple and predictable.

### IV. In-Memory-Storage

All task data MUST be stored in memory during application runtime. NO persistent storage (database, files, etc.) is permitted in Phase I. Data structures MUST be simple and efficient (lists, dictionaries). State management MUST be centralized and predictable.

Data loss on application exit is ACCEPTABLE and expected for Phase I.

**Rationale**: In-memory storage keeps Phase I simple, focuses on core functionality, and defers persistence complexity to future phases.

### V. Simplicity (YAGNI)

You Aren't Gonna Need It - implement ONLY what is required for the current phase. Avoid:
- Unnecessary abstractions
- Premature optimization
- Guessing future requirements
- Over-engineering

Keep data structures simple (lists, dicts, basic classes). Use standard library over external dependencies unless absolutely necessary.

**Rationale**: Simplicity enables rapid development, easier understanding, and keeps the codebase manageable for learning purposes.

## Code Standards

### Python Style

- Follow PEP 8 style guidelines
- Use type hints for function signatures
- Maximum line length: 100 characters
- Use f-strings for string formatting
- Docstrings for all modules, classes, and public functions

### Project Structure

```
src/
├── __init__.py
├── models/          # Data models (Task, etc.)
├── services/        # Business logic
├── cli/             # Command-line interface
└── main.py          # Entry point

tests/
├── __init__.py
├── unit/            # Unit tests
└── integration/     # Integration tests
```

### Dependencies

- Use UV for package management
- Python 3.13+ required
- Prefer standard library over external packages
- Document each dependency with rationale in pyproject.toml

## Development Workflow

### Feature Development

1. Specification: Create/update spec.md with clear user stories
2. Planning: Generate plan.md with architecture decisions
3. Tasks: Break down into tasks.md with dependency ordering
4. Implementation: Follow tasks in order, test-first

### Code Review Gates

All code MUST pass:
1. Type checking (mypy if enabled)
2. Linting (ruff)
3. Formatting (black/ruff format)
4. All tests (pytest)
5. Manual CLI testing

## Testing Standards

### Test Categories

- **Unit Tests**: Test individual functions/classes in isolation
- **Integration Tests**: Test CLI commands and user workflows
- **Contract Tests**: Verify data model invariants

### Test Quality

Tests MUST be:
- Independent: No test should depend on another
- Clear: Test names describe what is being tested
- Fast: Unit tests should run in milliseconds
- Maintainable: Easy to understand and modify

## Technology Stack

- **Language**: Python 3.13+
- **Package Manager**: UV
- **Testing**: pytest
- **Linting**: ruff
- **Type Checking**: mypy (optional but recommended)

## Governance

### Amendment Process

Constitution changes require:
1. Document proposal with rationale
2. Update version following semantic versioning
3. Update all dependent templates
4. Record change in Sync Impact Report

### Compliance

- All code MUST comply with core principles
- Violations MUST be documented with rationale in plan.md Complexity Tracking table
- When in doubt, choose simpler approach

### Living Document

This constitution guides development. Amendments should be rare and well-justified. When principles conflict, prioritize Simplicity and Clean Code.

**Version**: 1.0.0 | **Ratified**: 2026-02-09 | **Last Amended**: 2026-02-09
