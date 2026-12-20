"""Argument parser and dispatch for the `blueprint` command."""

import argparse
import sys

from . import layout, scaffold
from .errors import ScaffoldError


def _mode_from_flag(value: str) -> str:
    """Map the `--personal` value to a mode, explicitly.

    argparse's own boolean coercion is not used: it treats any non-empty
    string as truthy and would accept `--personal=false` as personal.
    """
    if value == "true":
        return layout.MODE_PERSONAL
    if value == "false":
        return layout.MODE_WORK
    raise ValueError(
        f"invalid value {value!r}: choose 'true' or 'false'"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="blueprint",
        description="Scaffold projects that keep their design record beside their code.",
    )
    sub = parser.add_subparsers(
        dest="command", required=True, metavar="<command>"
    )

    p_init = sub.add_parser(
        "init",
        help="create a new project",
        description="Create a new project and its .design/ tree.",
    )
    p_init.add_argument(
        "project_name",
        metavar="<project_name>",
        help="name of the project directory",
    )
    p_init.add_argument(
        "feature",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="name of the first feature (default: init)",
    )
    p_init.add_argument(
        "--personal",
        default=None,
        metavar="true|false",
        help="true builds a personal project (the default), "
        "false a work project (which keeps .design/ out of the commit)",
    )
    p_init.add_argument(
        "--location",
        default=None,
        metavar="<parent>",
        help="parent directory to create the project in "
        f"(default: {layout.WORKSPACE_BASE}/<mode leaf>)",
    )

    return parser


def _init_parser(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """The `init` subparser, for error reporting without reaching inside argparse."""
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return action.choices["init"]
    raise AssertionError("init subparser missing")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        try:
            mode = _mode_from_flag(
                args.personal if args.personal is not None else "true"
            )
        except ValueError as exc:
            _init_parser(parser).error(str(exc))  # exits 2 with a usage line
        parent = (
            args.location if args.location is not None else layout.default_parent(mode)
        )
        try:
            project = scaffold.init_project(
                parent, args.project_name, args.feature, mode
            )
        except ScaffoldError as exc:
            print(f"blueprint: error: {exc}", file=sys.stderr)
            return 1
        print(f"create project '{args.project_name}' at {project}")
        return 0

    # Unreachable: argparse rejects unknown subcommands with exit 2.
    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
