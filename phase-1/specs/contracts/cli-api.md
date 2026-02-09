# CLI API Contract: Todo Console App

**Feature**: 001-todo-console
**Date**: 2026-02-09
**Version**: 1.0.0

## Overview

This document defines the command-line interface contract for the Todo Console application. All commands follow constitution principle III (CLI-First): clear text protocols with human-readable input/output.

---

## Command Structure

### Invocation Pattern

```bash
python -m todo <command> [arguments]
```

Or via entry point (if installed):

```bash
todo <command> [arguments]
```

### Global Options

| Option | Short | Type | Description |
|--------|-------|------|-------------|
| `--help` | `-h` | flag | Display help message and exit |
| `--version` | `-V` | flag | Display version number and exit |

---

## Commands Reference

### 1. Add Task

Creates a new task with title and optional description.

**Command**:
```bash
todo add <title> [--description <desc>]
```

**Arguments**:
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `title` | string | Yes | Task title (must be non-empty) |
| `--description` | string | No | Task description (optional) |

**Success Output** (stdout):
```
Task created with ID: 1
```

**Error Output** (stderr):
```
Error: Task title cannot be empty
```

**Exit Codes**:
- `0` - Success
- `1` - Validation error (empty title)

**Examples**:
```bash
# Add task with title only
todo add "Buy groceries"
# Output: Task created with ID: 1

# Add task with title and description
todo add "Buy groceries" --description "Milk, eggs, bread"
# Output: Task created with ID: 2

# Error: empty title
todo add ""
# Output (stderr): Error: Task title cannot be empty
# Exit code: 1
```

---

### 2. List All Tasks

Displays all tasks with their ID, title, description, and completion status.

**Command**:
```bash
todo list
```

**Arguments**: None

**Success Output** (stdout) - Tasks Found:
```
ID: 1
Title: Buy groceries
Description: Milk, eggs, bread
Status: ⬜ Incomplete

ID: 2
Title: Call mom
Status: ✅ Complete
```

**Success Output** (stdout) - No Tasks:
```
No tasks found
```

**Error Output**: None (always succeeds)

**Exit Codes**:
- `0` - Success (tasks found or no tasks)

**Examples**:
```bash
# List with tasks
todo list
# Output: Formatted list of all tasks

# List empty
todo list
# Output: No tasks found
```

---

### 3. Mark Task Complete

Marks a task as complete by its ID.

**Command**:
```bash
todo complete <id>
```

**Arguments**:
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | integer | Yes | Task ID to mark as complete |

**Success Output** (stdout):
```
Task 1 marked as complete
```

**Error Output** (stderr):
```
Error: Task with ID 99 not found
```

**Exit Codes**:
- `0` - Success
- `1` - Task not found

**Examples**:
```bash
# Mark task complete
todo complete 1
# Output: Task 1 marked as complete

# Error: task not found
todo complete 99
# Output (stderr): Error: Task with ID 99 not found
# Exit code: 1
```

---

### 4. Mark Task Incomplete

Marks a task as incomplete by its ID.

**Command**:
```bash
todo incomplete <id>
```

**Arguments**:
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | integer | Yes | Task ID to mark as incomplete |

**Success Output** (stdout):
```
Task 1 marked as incomplete
```

**Error Output** (stderr):
```
Error: Task with ID 99 not found
```

**Exit Codes**:
- `0` - Success
- `1` - Task not found

**Examples**:
```bash
# Mark task incomplete
todo incomplete 1
# Output: Task 1 marked as incomplete

# Error: task not found
todo incomplete 99
# Output (stderr): Error: Task with ID 99 not found
# Exit code: 1
```

---

### 5. Update Task

Updates a task's title and/or description by its ID.

**Command**:
```bash
todo update <id> [--title <new_title>] [--description <new_desc>]
```

**Arguments**:
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | integer | Yes | Task ID to update |
| `--title` | string | No* | New task title (*at least one of --title or --description required) |
| `--description` | string | No* | New task description (*at least one required) |

**Success Output** (stdout):
```
Task 1 updated successfully
```

**Error Output** (stderr):
```
Error: Task with ID 99 not found
Error: Task title cannot be empty
Error: At least one of --title or --description must be provided
```

**Exit Codes**:
- `0` - Success
- `1` - Task not found, validation error, or no fields provided

**Examples**:
```bash
# Update title only
todo update 1 --title "Buy groceries and cook dinner"
# Output: Task 1 updated successfully

# Update description only
todo update 1 --description "Weekly meal prep"
# Output: Task 1 updated successfully

# Update both
todo update 1 --title "Buy groceries" --description "Milk, eggs, bread"
# Output: Task 1 updated successfully

# Error: task not found
todo update 99 --title "New title"
# Output (stderr): Error: Task with ID 99 not found
# Exit code: 1

# Error: empty title
todo update 1 --title ""
# Output (stderr): Error: Task title cannot be empty
# Exit code: 1

# Error: no fields
todo update 1
# Output (stderr): Error: At least one of --title or --description must be provided
# Exit code: 1
```

---

### 6. Delete Task

Deletes a task by its ID.

**Command**:
```bash
todo delete <id>
```

**Arguments**:
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | integer | Yes | Task ID to delete |

**Success Output** (stdout):
```
Task 1 deleted successfully
```

**Error Output** (stderr):
```
Error: Task with ID 99 not found
```

**Exit Codes**:
- `0` - Success
- `1` - Task not found

**Examples**:
```bash
# Delete task
todo delete 1
# Output: Task 1 deleted successfully

# Error: task not found
todo delete 99
# Output (stderr): Error: Task with ID 99 not found
# Exit code: 1
```

---

## Output Formatting Specification

### Task Display Format

When displaying a single task (in list output):

```
ID: <integer>
Title: <string>
Description: <string>  # Only if description is non-empty
Status: <indicator> <state>
```

Where:
- `<integer>`: Task ID (right-aligned optional, but clear separation required)
- `<string>`: Title or description text
- `<indicator>`: Unicode emoji - `✅` for complete, `⬜` for incomplete
- `<state>`: Text "Complete" or "Incomplete"

**Spacing Rules**:
- One blank line between tasks
- No blank line before first task or after last task
- Consistent indentation not required (simple format)

### Status Indicators

| Status | Indicator | Text |
|--------|-----------|------|
| Complete | `✅` | "Complete" |
| Incomplete | `⬜` | "Incomplete" |

---

## Error Handling Specification

### Error Message Format

All error messages follow this pattern:

```
Error: <message>
```

Error messages are written to `stderr`, not `stdout`.

### Error Categories

| Error Type | Message Format | Exit Code |
|------------|----------------|-----------|
| Task not found | "Error: Task with ID {id} not found" | 1 |
| Empty title | "Error: Task title cannot be empty" | 1 |
| No update fields | "Error: At least one of --title or --description must be provided" | 1 |
| Invalid ID format | "Error: Invalid task ID '{value}'. Must be an integer." | 1 |

### Invalid Input Handling

- **Non-integer ID**: Display "Invalid task ID" error
- **Missing required argument**: argparse shows built-in error (acceptable)
- **Unknown command**: argparse shows built-in error (acceptable)

---

## Help Text Specification

### Main Help (todo --help)

```
Todo Console - In-memory task management

Usage:
  todo <command> [arguments]

Commands:
  add           Add a new task
  list          List all tasks
  complete      Mark a task as complete
  incomplete    Mark a task as incomplete
  update        Update a task
  delete        Delete a task
  --help        Show this help message
  --version     Show version

Examples:
  todo add "Buy groceries" --description "Milk, eggs, bread"
  todo list
  todo complete 1
  todo delete 1
```

### Command-Specific Help (todo add --help)

```
Usage: todo add <title> [--description <desc>]

Add a new task with a title and optional description.

Arguments:
  title                 Task title (required, non-empty)

Options:
  --description <desc>  Task description (optional)
  --help                Show this help message

Examples:
  todo add "Buy groceries"
  todo add "Call mom" --description "Ask about dinner plans"
```

---

## Version Information

### Version Output (todo --version)

```
TodoConsole v1.0.0
```

---

## Testing Contract

### Integration Test Requirements

Tests must verify:
1. **Exit codes**: Assert correct exit code for each command
2. **Stdout content**: Assert expected output appears in stdout
3. **Stderr content**: Assert error messages appear in stderr (not stdout)
4. **State changes**: Verify task list state after command execution

### Test Runner

Use `pytest` with `CliRunner` from `click.testing` or custom subprocess wrapper:

```python
from click.testing import CliRunner

def test_add_task():
    runner = CliRunner()
    result = runner.invoke(main, ['add', 'Test task'])
    assert result.exit_code == 0
    assert 'Task created with ID: 1' in result.stdout
```

---

## Summary

✅ **6 Commands**: add, list, complete, incomplete, update, delete
✅ **Clear I/O**: stdin arguments → stdout results → stderr errors
✅ **Exit Codes**: 0 for success, 1 for errors
✅ **Help System**: Global and per-command help text
✅ **Validation**: Empty title, task not found, invalid ID
✅ **Formatting**: Human-readable text with status indicators

CLI contract is complete and ready for implementation.
