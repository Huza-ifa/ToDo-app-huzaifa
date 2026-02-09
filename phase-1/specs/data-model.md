# Data Model: Todo In-Memory Console App

**Feature**: 001-todo-console
**Date**: 2026-02-09
**Status**: Complete

## Overview

This document defines the data model for the Todo Console application. All entities are stored in memory during runtime per constitution principle IV (In-Memory-Storage).

---

## Entity: Task

### Purpose
Represents a single todo item that can be created, viewed, updated, marked complete/incomplete, or deleted.

### Attributes

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `id` | `int` | Yes | Unique identifier for the task | Auto-assigned, starting at 1, increments by 1 |
| `title` | `str` | Yes | Title/name of the task | Cannot be empty or whitespace-only |
| `description` | `str` | No | Detailed description of the task | Optional, defaults to empty string |
| `complete` | `bool` | Yes | Completion status of the task | Defaults to `False` (incomplete) |

### Invariants

1. **ID Uniqueness**: No two tasks may have the same `id` value
2. **Title Required**: `title` must be non-empty after stripping whitespace
3. **Sequential IDs**: IDs are assigned sequentially from 1 with no gaps in allocation (though deletion may create gaps in the active set)
4. **Immutability of ID**: Once assigned, a task's `id` never changes

### State Transitions

```
[Task Created]
     |
     v
Incomplete (complete=False)
     |
     | mark_complete()
     v
Complete (complete=True)
     |
     | mark_incomplete()
     v
Incomplete (complete=False)
```

**Notes**:
- Tasks are created in incomplete state by default
- Completion status toggles between complete and incomplete
- No other state transitions exist (no "deleted" state - tasks are removed from collection)

### Python Implementation

```python
from dataclasses import dataclass

@dataclass
class Task:
    """Represents a todo item.

    Attributes:
        id: Unique identifier (auto-assigned, sequential)
        title: Task title (required, non-empty)
        description: Optional detailed description
        complete: Completion status (False = incomplete, True = complete)
    """
    id: int
    title: str
    description: str = ""
    complete: bool = False

    def is_complete(self) -> bool:
        """Check if task is complete."""
        return self.complete

    def mark_complete(self) -> None:
        """Mark task as complete."""
        self.complete = True

    def mark_incomplete(self) -> None:
        """Mark task as incomplete."""
        self.complete = False
```

---

## Collection: TaskList

### Purpose
Manages the in-memory collection of all tasks. Provides CRUD operations and ID generation.

### Data Structure

```python
tasks: List[Task] = []  # List of all Task objects
next_id: int = 1        # Counter for generating unique IDs
```

### Operations

| Operation | Input | Output | Description |
|-----------|-------|--------|-------------|
| `add_task(title, description)` | title: str, description: str | Task | Creates new task, assigns next ID, increments counter |
| `get_task(id)` | id: int | Task \| None | Retrieves task by ID, or None if not found |
| `get_all_tasks()` | - | List[Task] | Returns all tasks in insertion order |
| `update_task(id, title, description)` | id: int, title: str, description: str | Task \| None | Updates task fields, returns updated task or None |
| `delete_task(id)` | id: int | bool | Deletes task, returns True if deleted or False if not found |
| `mark_complete(id)` | id: int | bool | Marks task complete, returns True if success |
| `mark_incomplete(id)` | id: int | bool | Marks task incomplete, returns True if success |

### Constraints

1. **Insertion Order**: Tasks are stored in creation order (list append)
2. **ID Allocation**: New task gets `next_id`, then `next_id` increments
3. **No Persistence**: Collection is lost on application exit (per Phase I scope)
4. **Single Instance**: Only one TaskList exists per application runtime

### ID Generation Algorithm

```python
def _generate_next_id() -> int:
    current_id = next_id
    next_id += 1
    return current_id
```

**Notes**:
- IDs are never reused (even after deletion)
- This ensures no confusion between old and new tasks
- Acceptable for Phase I as IDs won't exhaust in single session

---

## Validation Rules

### Task Title Validation

```python
def validate_title(title: str) -> bool:
    """Validate task title is non-empty."""
    return title is not None and len(title.strip()) > 0
```

**Error Message**: "Task title cannot be empty"

### Task ID Validation

```python
def task_exists(id: int) -> bool:
    """Check if task with given ID exists."""
    return any(task.id == id for task in tasks)
```

**Error Message**: "Task with ID {id} not found"

### Description Validation

- No validation required (optional field)
- Empty string is valid default
- Whitespace-only descriptions are allowed (user choice)

---

## Data Flow Examples

### Example 1: Create and List Tasks

```
Initial State:
  tasks = []
  next_id = 1

Operation: add_task("Buy groceries", "Milk, eggs, bread")
Result:
  tasks = [
    Task(id=1, title="Buy groceries", description="Milk, eggs, bread", complete=False)
  ]
  next_id = 2

Operation: add_task("Call mom")
Result:
  tasks = [
    Task(id=1, title="Buy groceries", description="Milk, eggs, bread", complete=False),
    Task(id=2, title="Call mom", description="", complete=False)
  ]
  next_id = 3

Operation: get_all_tasks()
Result: Returns list with 2 tasks
```

### Example 2: Mark Complete and Delete

```
Initial State:
  tasks = [
    Task(id=1, title="Buy groceries", description="...", complete=False),
    Task(id=2, title="Call mom", description="", complete=False)
  ]
  next_id = 3

Operation: mark_complete(1)
Result:
  tasks[0].complete = True
  Returns: True

Operation: delete_task(1)
Result:
  tasks = [
    Task(id=2, title="Call mom", description="", complete=False)
  ]
  Returns: True

Operation: get_task(1)
Result: None (task was deleted)

Operation: add_task("New task")
Result:
  tasks = [
    Task(id=2, title="Call mom", description="", complete=False),
    Task(id=3, title="New task", description="", complete=False)
  ]
  next_id = 4
```

---

## Relationships

**No Relationships**: Phase I has only one entity (Task). There are no relationships between tasks or to other entities.

**Future Considerations** (out of scope for Phase I):
- Task categories/tags
- Task dependencies (task blocked by another task)
- Subtasks
- Due dates/priorities
- User assignment (multi-user support)

---

## Persistence Strategy

**Phase I**: No persistence. All data lost on application exit.

**Future Phases** (out of scope):
- Phase II: File-based persistence (JSON, CSV)
- Phase III: Database persistence (SQLite, PostgreSQL)
- Phase IV: Cloud sync and multi-device support

---

## Summary

✅ **Single Entity**: Task with 4 attributes (id, title, description, complete)
✅ **In-Memory Storage**: List of Task objects with sequential ID counter
✅ **Clear Operations**: CRUD methods defined with validation
✅ **No Relationships**: Phase I scope is single-user, single-entity
✅ **Validation Rules**: Title non-empty, task ID exists before operations

Data model is complete and ready for implementation.
