"""Argument parser and dispatch for the `blueprint` command."""

import argparse
import sys

from . import scaffold
from .errors import ScaffoldError

DEFAULT_PARENT = "/run/media/namson/workspace/personal"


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
        "--location",
        default=None,
        metavar="<parent>",
        help=f"parent directory to create the project in (default: {DEFAULT_PARENT})",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        parent = args.location if args.location is not None else DEFAULT_PARENT
        try:
            project = scaffold.init_project(
                parent, args.project_name, args.feature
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
