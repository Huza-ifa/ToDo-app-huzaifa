"""CLI command handlers for Todo Console."""

import argparse
import sys

from src.services.todo_service import TodoService, validate_title

# Global service instance (in-memory, single session)
_service: TodoService = TodoService()


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser for todo commands.

    Returns:
        Configured ArgumentParser with all subcommands.
    """
    parser = argparse.ArgumentParser(
        prog="todo",
        description="Todo Console - In-memory task management",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Task title (required, non-empty)")
    add_parser.add_argument(
        "--description",
        default="",
        help="Task description (optional)",
    )

    # List command
    subparsers.add_parser("list", help="List all tasks")

    # Complete command
    complete_parser = subparsers.add_parser("complete", help="Mark a task as complete")
    complete_parser.add_argument("id", type=int, help="Task ID to mark as complete")

    # Incomplete command
    incomplete_parser = subparsers.add_parser(
        "incomplete", help="Mark a task as incomplete"
    )
    incomplete_parser.add_argument("id", type=int, help="Task ID to mark as incomplete")

    # Update command
    update_parser = subparsers.add_parser("update", help="Update a task")
    update_parser.add_argument("id", type=int, help="Task ID to update")
    update_parser.add_argument("--title", help="New task title")
    update_parser.add_argument("--description", help="New task description")

    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Task ID to delete")

    # Help command
    subparsers.add_parser("help", help="Show help message")

    return parser


def handle_add(args: argparse.Namespace) -> None:
    """Handle the add command.

    Args:
        args: Parsed command-line arguments.
    """
    try:
        task = _service.add_task(args.title, args.description)
        print(f"Task created with ID: {task.id}")
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def handle_list(args: argparse.Namespace) -> None:
    """Handle the list command.

    Args:
        args: Parsed command-line arguments.
    """
    tasks = _service.get_all_tasks()

    if not tasks:
        print("No tasks found")
        return

    for task in tasks:
        status_indicator = "✅" if task.complete else "⬜"
        status_text = "Complete" if task.complete else "Incomplete"

        print(f"ID: {task.id}")
        print(f"Title: {task.title}")

        if task.description:
            print(f"Description: {task.description}")

        print(f"Status: {status_indicator} {status_text}")

        # Add blank line between tasks
        if task != tasks[-1]:
            print()


def handle_complete(args: argparse.Namespace) -> None:
    """Handle the complete command.

    Args:
        args: Parsed command-line arguments.
    """
    if _service.mark_complete(args.id):
        print(f"Task {args.id} marked as complete")
    else:
        print(f"Error: Task with ID {args.id} not found", file=sys.stderr)
        sys.exit(1)


def handle_incomplete(args: argparse.Namespace) -> None:
    """Handle the incomplete command.

    Args:
        args: Parsed command-line arguments.
    """
    if _service.mark_incomplete(args.id):
        print(f"Task {args.id} marked as incomplete")
    else:
        print(f"Error: Task with ID {args.id} not found", file=sys.stderr)
        sys.exit(1)


def handle_update(args: argparse.Namespace) -> None:
    """Handle the update command.

    Args:
        args: Parsed command-line arguments.
    """
    if args.title is None and args.description is None:
        print("Error: At least one of --title or --description must be provided", file=sys.stderr)
        sys.exit(1)

    try:
        task = _service.update_task(args.id, args.title, args.description)
        if task:
            print(f"Task {args.id} updated successfully")
        else:
            print(f"Error: Task with ID {args.id} not found", file=sys.stderr)
            sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def handle_delete(args: argparse.Namespace) -> None:
    """Handle the delete command.

    Args:
        args: Parsed command-line arguments.
    """
    if _service.delete_task(args.id):
        print(f"Task {args.id} deleted successfully")
    else:
        print(f"Error: Task with ID {args.id} not found", file=sys.stderr)
        sys.exit(1)
