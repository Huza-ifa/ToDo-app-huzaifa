# TodoConsole - In-Memory Command-Line Todo Application

A simple, elegant command-line todo application that stores tasks in memory. Built with Python 3.13+, UV, and following clean code principles with TDD.

## Features

- ✅ Add tasks with title and optional description
- 📋 View all tasks with status indicators
- ✨ Mark tasks as complete/incomplete
- ✏️ Update task details
- 🗑️ Delete tasks

## Installation

### Prerequisites

- Python 3.13 or higher
- UV package manager

### Setup

```bash
# Install UV if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
cd todo-console

# Install dependencies
uv sync
```

## Usage

### Add a Task

```bash
# Add task with title only
uv run todo add "Buy groceries"

# Add task with title and description
uv run todo add "Call mom" --description "Ask about dinner plans"
```

### List All Tasks

```bash
uv run todo list
```

Output:
```
ID: 1
Title: Buy groceries
Status: ⬜ Incomplete

ID: 2
Title: Call mom
Description: Ask about dinner plans
Status: ✅ Complete
```

### Mark Task Complete/Incomplete

```bash
# Mark task as complete
uv run todo complete 1

# Mark task as incomplete
uv run todo incomplete 1
```

### Update a Task

```bash
# Update title
uv run todo update 1 --title "Buy groceries and cook dinner"

# Update description
uv run todo update 1 --description "Weekly meal prep"

# Update both
uv run todo update 1 --title "Buy groceries" --description "Milk, eggs, bread"
```

### Delete a Task

```bash
uv run todo delete 1
```

### Get Help

```bash
# Show all commands
uv run todo --help

# Show command-specific help
uv run todo add --help
```

## Development

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src --cov-report=html

# Run specific test file
uv run pytest tests/unit/test_task.py
```

### Code Quality

```bash
# Lint code
uv run ruff check src/ tests/

# Auto-fix linting issues
uv run ruff check --fix src/ tests/

# Format code
uv run ruff format src/ tests/

# Check formatting
uv run ruff format --check src/ tests/
```

### Project Structure

```
src/
├── models/          # Data models (Task)
├── services/        # Business logic (TodoService)
├── cli/             # Command-line interface
└── main.py          # Entry point

tests/
├── unit/            # Unit tests
└── integration/     # Integration tests
```

## Architecture

- **Storage**: In-memory (data lost on application exit - Phase I)
- **CLI Framework**: argparse (Python standard library)
- **Testing**: pytest with TDD approach
- **Code Quality**: ruff for linting and formatting

## Principles

This project follows Spec-Driven Development with these core principles:

1. **Clean Code**: Readable, maintainable, Python best practices
2. **TDD-First**: Tests written before implementation (Red-Green-Refactor)
3. **CLI-First**: Clear text protocols (stdin/stdout/stderr)
4. **In-Memory-Storage**: Simple data structures for Phase I
5. **Simplicity (YAGNI)**: Only implement current requirements

## Version

1.0.0 - Phase I: In-Memory Console Application

## License

MIT
