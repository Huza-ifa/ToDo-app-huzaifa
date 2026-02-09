"""Unit tests for Task model."""

import pytest

from src.models.task import Task
from src.services.todo_service import validate_title


class TestTaskDataclass:
    """Tests for Task dataclass initialization."""

    def test_task_creation_with_all_fields(self):
        """Test creating a task with all fields provided."""
        task = Task(id=1, title="Buy groceries", description="Milk, eggs, bread", complete=False)

        assert task.id == 1
        assert task.title == "Buy groceries"
        assert task.description == "Milk, eggs, bread"
        assert task.complete is False

    def test_task_creation_with_minimal_fields(self):
        """Test creating a task with only required fields."""
        task = Task(id=1, title="Call mom")

        assert task.id == 1
        assert task.title == "Call mom"
        assert task.description == ""
        assert task.complete is False

    def test_task_creation_with_complete_true(self):
        """Test creating a task with complete=True."""
        task = Task(id=1, title="Done task", complete=True)

        assert task.complete is True


class TestTaskMethods:
    """Tests for Task instance methods."""

    def test_is_complete_returns_complete_status(self):
        """Test is_complete() returns the complete status."""
        task_incomplete = Task(id=1, title="Task", complete=False)
        task_complete = Task(id=2, title="Task", complete=True)

        assert task_incomplete.is_complete() is False
        assert task_complete.is_complete() is True

    def test_mark_complete_sets_complete_to_true(self):
        """Test mark_complete() sets complete to True."""
        task = Task(id=1, title="Task", complete=False)
        task.mark_complete()

        assert task.complete is True

    def test_mark_incomplete_sets_complete_to_false(self):
        """Test mark_incomplete() sets complete to False."""
        task = Task(id=1, title="Task", complete=True)
        task.mark_incomplete()

        assert task.complete is False

    def test_mark_complete_and_incomplete_toggles_status(self):
        """Test marking complete then incomplete toggles status."""
        task = Task(id=1, title="Task", complete=False)

        task.mark_complete()
        assert task.complete is True

        task.mark_incomplete()
        assert task.complete is False


class TestValidateTitle:
    """Tests for validate_title() helper function."""

    def test_validate_title_with_valid_title(self):
        """Test validate_title() returns True for non-empty title."""
        assert validate_title("Buy groceries") is True
        assert validate_title("  Buy groceries  ") is True
        assert validate_title("a") is True

    def test_validate_title_with_empty_string(self):
        """Test validate_title() returns False for empty string."""
        assert validate_title("") is False
        assert validate_title("   ") is False
        assert validate_title("\t\n") is False

    def test_validate_title_with_none(self):
        """Test validate_title() returns False for None."""
        assert validate_title(None) is False
