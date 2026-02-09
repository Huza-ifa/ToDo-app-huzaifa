"""Task data model for Todo Console."""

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
