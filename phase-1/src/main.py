"""Main entry point for Todo Console application."""

import sys

from src.cli.commands import (
    create_parser,
    handle_add,
    handle_complete,
    handle_delete,
    handle_incomplete,
    handle_list,
    handle_update,
)


def main() -> None:
    """Main entry point for the CLI application."""
    parser = create_parser()
    args = parser.parse_args()

    # If no command specified, show help
    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Route to appropriate handler
    command_handlers = {
        "add": handle_add,
        "list": handle_list,
        "complete": handle_complete,
        "incomplete": handle_incomplete,
        "update": handle_update,
        "delete": handle_delete,
    }

    handler = command_handlers.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
