# Quickstart Guide: Todo Console App

**Feature**: 001-todo-console
**Date**: 2026-02-09
**Audience**: Developers

## Overview

This guide provides step-by-step instructions to set up, run, and test the Todo Console application from scratch.

---

## Prerequisites

- **Python**: 3.13 or higher
- **UV**: Latest version (package manager)
- **Git**: For version control (optional but recommended)

### Check Prerequisites

```bash
# Check Python version
python --version
# Expected: Python 3.13.x or higher

# Check UV installation
uv --version
# Expected: uv 0.x.x or higher

# If UV not installed, install it:
curl -LsSf https://astral.sh/uv/install.sh | sh
# or on Windows (PowerShell):
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## Setup Instructions

### 1. Clone or Navigate to Project

```bash
# If cloning from git:
git clone <repository-url>
cd todo-console

# Or navigate to existing project:
cd path/to/todo-console
```

### 2. Initialize UV Project

```bash
# Initialize UV project (creates pyproject.toml)
uv init --lib
```

### 3. Create Project Structure

```bash
# Create source directories
mkdir -p src/models src/services src/cli
mkdir -p tests/unit tests/integration

# Create __init__.py files
touch src/__init__.py
touch src/models/__init__.py
touch src/services/__init__.py
touch src/cli/__init__.py
touch tests/__init__.py
touch tests/unit/__init__.py
touch tests/integration/__init__.py
```

### 4. Configure Development Tools

Create or update `pyproject.toml`:

```toml
[project]
name = "todo-console"
version = "1.0.0"
description = "In-memory command-line todo application"
requires-python = ">=3.13"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
]

[project.scripts]
todo = "src.main:main"

[tool.uv]
dev-dependencies = [
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
]

[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
```

### 5. Install Dependencies

```bash
# Install dependencies with UV
uv sync

# Activate virtual environment (optional, UV handles this automatically)
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate     # Windows
```

### 6. Verify Setup

```bash
# Run pytest to verify test setup
uv run pytest

# Expected: No tests collected (0 tests) but no errors
```

---

## Development Workflow

### Running the Application

```bash
# Run via Python module
uv run python -m todo --help

# Or via entry point (after installation)
uv run todo --help
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src --cov-report=html

# Run specific test file
uv run pytest tests/unit/test_task.py

# Run with verbose output
uv run pytest -v
```

### Code Quality Checks

```bash
# Run linter (check only)
uv run ruff check src/ tests/

# Auto-fix linting issues
uv run ruff check --fix src/ tests/

# Format code
uv run ruff format src/ tests/

# Check formatting without making changes
uv run ruff format --check src/ tests/
```

---

## Basic Usage Examples

### Start Using the Todo App

```bash
# 1. Add your first task
uv run todo add "Buy groceries"
# Output: Task created with ID: 1

# 2. Add task with description
uv run todo add "Call mom" --description "Ask about dinner plans"
# Output: Task created with ID: 2

# 3. List all tasks
uv run todo list
# Output:
# ID: 1
# Title: Buy groceries
# Status: ⬜ Incomplete
#
# ID: 2
# Title: Call mom
# Description: Ask about dinner plans
# Status: ⬜ Incomplete

# 4. Mark task as complete
uv run todo complete 1
# Output: Task 1 marked as complete

# 5. Update task
uv run todo update 2 --title "Call mom about dinner"
# Output: Task 2 updated successfully

# 6. Delete task
uv run todo delete 1
# Output: Task 1 deleted successfully
```

---

## Testing Your Implementation

### Unit Tests (Task Model)

```bash
# Test Task dataclass
uv run pytest tests/unit/test_task.py -v

# Expected output:
# tests/unit/test_task.py::test_task_creation PASSED
# tests/unit/test_task.py::test_task_mark_complete PASSED
# tests/unit/test_task.py::test_task_validation PASSED
```

### Integration Tests (CLI Commands)

```bash
# Test CLI commands end-to-end
uv run pytest tests/integration/test_cli.py -v

# Expected output:
# tests/integration/test_cli.py::test_add_task PASSED
# tests/integration/test_cli.py::test_list_tasks PASSED
# tests/integration/test_cli.py::test_complete_task PASSED
# tests/integration/test_cli.py::test_delete_task PASSED
```

---

## Project File Structure

After setup, your project should look like this:

```
todo-console/
├── .venv/                 # Virtual environment (created by UV)
├── specs/                 # Specification documents
│   └── 001-todo-console/
│       ├── spec.md
│       ├── plan.md
│       ├── research.md
│       ├── data-model.md
│       ├── quickstart.md
│       └── contracts/
│           └── cli-api.md
├── src/                   # Source code
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py              # Task dataclass
│   ├── services/
│   │   ├── __init__.py
│   │   └── todo_service.py      # Business logic
│   ├── cli/
│   │   ├── __init__.py
│   │   └── commands.py          # CLI commands
│   └── main.py                  # Entry point
├── tests/                  # Test files
│   ├── __init__.py
│   ├── unit/
│   │   ├── __init__.py
│   │   └── test_task.py         # Task model tests
│   └── integration/
│       ├── __init__.py
│       └── test_cli.py          # CLI command tests
├── pyproject.toml         # Project configuration
├── README.md              # User documentation
├── CLAUDE.md              # Claude Code instructions
└── .gitignore             # Git ignore rules
```

---

## Common Issues and Solutions

### Issue: "Module not found" Error

**Solution**: Ensure you're using `uv run` to execute commands:

```bash
# Wrong
python -m todo --help

# Correct
uv run python -m todo --help
# or
uv run todo --help
```

### Issue: Tests Fail with Import Errors

**Solution**: Install project in development mode:

```bash
uv sync
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
```

### Issue: Ruff Format/Check Fails

**Solution**: Install ruff and run auto-fix:

```bash
uv add --dev ruff
uv run ruff check --fix src/ tests/
uv run ruff format src/ tests/
```

### Issue: "python: unrecognized command"

**Solution**: Ensure Python 3.13+ is installed and in PATH:

```bash
# Check Python location
which python  # Linux/macOS
where python  # Windows

# Reinstall if needed
```

---

## Next Steps

### For Implementation

1. **Follow TDD**: Write tests first, then implement
2. **Start Simple**: Begin with Task model, then service, then CLI
3. **Run Tests Frequently**: After each small change
4. **Keep It Clean**: Follow clean code principles from constitution

### For Feature Development

1. **Read the Spec**: Review [spec.md](spec.md) for requirements
2. **Check Data Model**: See [data-model.md](data-model.md) for entity details
3. **Review CLI Contract**: See [contracts/cli-api.md](contracts/cli-api.md) for command specifications
4. **Follow Constitution**: Adhere to [TodoConsole Constitution](../../.specify/memory/constitution.md)

### For Testing

1. **Unit Tests First**: Test Task model in isolation
2. **Integration Tests**: Test CLI commands end-to-end
3. **Edge Cases**: Test error handling and validation
4. **Coverage**: Aim for >80% code coverage

---

## Summary

✅ **Setup**: 5 minutes (UV init, create structure, install dependencies)
✅ **Run**: `uv run todo <command>`
✅ **Test**: `uv run pytest`
✅ **Lint**: `uv run ruff check --fix`
✅ **Format**: `uv run ruff format`

You're ready to start implementing the Todo Console application!
