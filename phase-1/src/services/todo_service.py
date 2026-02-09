"""Todo service for managing tasks."""

from typing import List

from src.models.task import Task


class TodoService:
    """Service for managing todo tasks in memory."""

    def __init__(self) -> None:
        """Initialize the TodoService with empty task list and ID counter."""
        self._tasks: List[Task] = []
        self._next_id: int = 1

    def _generate_next_id(self) -> int:
        """Generate the next unique task ID.

        Returns:
            The next ID to assign to a task.
        """
        current_id = self._next_id
        self._next_id += 1
        return current_id

    def add_task(self, title: str, description: str = "") -> Task:
        """Add a new task to the list.

        Args:
            title: Task title (must be non-empty).
            description: Optional task description.

        Returns:
            The created Task object.

        Raises:
            ValueError: If title is empty or invalid.
        """
        if not validate_title(title):
            raise ValueError("Task title cannot be empty")

        task_id = self._generate_next_id()
        task = Task(id=task_id, title=title.strip(), description=description.strip())
        self._tasks.append(task)
        return task

    def get_all_tasks(self) -> list[Task]:
        """Get all tasks in the list.

        Returns:
            List of all tasks, in creation order.
        """
        return self._tasks.copy()

    def get_task(self, task_id: int) -> Task | None:
        """Get a task by ID.

        Args:
            task_id: The ID of the task to retrieve.

        Returns:
            The Task if found, None otherwise.
        """
        for task in self._tasks:
            if task.id == task_id:
                return task
        return None

    def mark_complete(self, task_id: int) -> bool:
        """Mark a task as complete.

        Args:
            task_id: The ID of the task to mark as complete.

        Returns:
            True if task was found and marked, False otherwise.
        """
        task = self.get_task(task_id)
        if task:
            task.mark_complete()
            return True
        return False

    def mark_incomplete(self, task_id: int) -> bool:
        """Mark a task as incomplete.

        Args:
            task_id: The ID of the task to mark as incomplete.

        Returns:
            True if task was found and marked, False otherwise.
        """
        task = self.get_task(task_id)
        if task:
            task.mark_incomplete()
            return True
        return False

    def update_task(self, task_id: int, title: str | None = None, description: str | None = None) -> Task | None:
        """Update a task's title and/or description.

        Args:
            task_id: The ID of the task to update.
            title: New title (optional).
            description: New description (optional).

        Returns:
            The updated Task if found, None otherwise.

        Raises:
            ValueError: If title is provided but empty.
        """
        task = self.get_task(task_id)
        if not task:
            return None

        if title is not None:
            if not validate_title(title):
                raise ValueError("Task title cannot be empty")
            task.title = title.strip()

        if description is not None:
            task.description = description.strip()

        return task

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID.

        Args:
            task_id: The ID of the task to delete.

        Returns:
            True if task was found and deleted, False otherwise.
        """
        task = self.get_task(task_id)
        if task:
            self._tasks.remove(task)
            return True
        return False


def validate_title(title: str) -> bool:
    """Validate that a task title is non-empty.

    Args:
        title: The title to validate.

    Returns:
        True if title is valid (non-empty after stripping), False otherwise.
    """
    return title is not None and len(title.strip()) > 0
