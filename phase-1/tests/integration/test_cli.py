"""Integration tests for CLI commands."""

from click.testing import CliRunner

from src.main import main


class TestAddCommand:
    """Tests for 'todo add' command."""

    def test_add_task_with_title_only(self):
        """Test adding a task with only title."""
        runner = CliRunner()
        result = runner.invoke(main, ["add", "Buy groceries"])

        assert result.exit_code == 0
        assert "Task created with ID:" in result.stdout

    def test_add_task_with_title_and_description(self):
        """Test adding a task with title and description."""
        runner = CliRunner()
        result = runner.invoke(main, ["add", "Call mom", "--description", "Ask about dinner"])

        assert result.exit_code == 0
        assert "Task created with ID:" in result.stdout

    def test_add_task_with_empty_title(self):
        """Test adding a task with empty title shows error."""
        runner = CliRunner()
        result = runner.invoke(main, ["add", ""])

        assert result.exit_code == 1
        assert "Task title cannot be empty" in result.output or "required" in result.output.lower()


class TestListCommand:
    """Tests for 'todo list' command."""

    def test_list_with_no_tasks(self):
        """Test listing tasks when none exist."""
        runner = CliRunner()
        result = runner.invoke(main, ["list"])

        assert result.exit_code == 0
        assert "No tasks found" in result.stdout

    def test_list_with_tasks(self):
        """Test listing tasks when some exist."""
        runner = CliRunner()

        # Add a task first
        runner.invoke(main, ["add", "Test task"])

        # List tasks
        result = runner.invoke(main, ["list"])

        assert result.exit_code == 0
        assert "ID: 1" in result.stdout
        assert "Test task" in result.stdout
        assert "Status:" in result.stdout
