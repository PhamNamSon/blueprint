import argparse
import sys

from . import layout, scaffold
from .errors import ScaffoldError

# Flags that take a value. Used only to reorder argv so that flags never
# break positional binding (argparse's subparser stops at a flag in the
# middle of positionals, which would make `init p --location=X c f` flip the
# shape decision by positional count).
_VALUE_FLAGS = ("--location", "--personal")


def _mode_from_flag(value: str) -> str:
    if value == "true":
        return layout.MODE_PERSONAL
    if value == "false":
        return layout.MODE_WORK
    raise ValueError(f"invalid value {value!r}: choose 'true' or 'false'")


def _bind_positionals(argv: list[str]) -> list[str]:
    """Move options before the positionals so the count is stable.

    Keeps the subcommand name first, then every option (with its value),
    then the positionals in the order given. Flags never fill a positional
    slot and never interrupt the positional run.
    """
    if not argv:
        return argv
    head = argv[:1]
    rest = argv[1:]
    options: list[str] = []
    positionals: list[str] = []
    i = 0
    while i < len(rest):
        token = rest[i]
        if token == "--":
            positionals.extend(rest[i + 1:])
            break
        matched = None
        for flag in _VALUE_FLAGS:
            if token == flag:
                matched = flag
                break
            if token.startswith(flag + "="):
                matched = flag
                break
        if matched is not None:
            if token == matched:
                # Only when a real value follows; otherwise let argparse
                # try the original order and reject it with exit 2.
                if i + 1 < len(rest) and not rest[i + 1].startswith("-"):
                    options.append(token)
                    options.append(rest[i + 1])
                    i += 1
                else:
                    return argv
            else:
                options.append(token)
        elif token.startswith("-") and token != "-":
            options.append(token)
        else:
            positionals.append(token)
        i += 1
    return [*head, *options, *positionals]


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
        "second",
        nargs="?",
        default=None,
        metavar="<context_name>",
        help="either the first feature (plain project) or, with a third "
        "positional, the context name (context-rooted project); plain "
        "feature default: init",
    )
    p_init.add_argument(
        "third",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="name of the first feature of a context-rooted project",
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

    p_feature = sub.add_parser(
        "feature",
        help="add a feature and its ADR to an existing project",
        description="Add the next feature and its paired ADR to an existing project.",
    )
    p_feature.add_argument(
        "project_name",
        metavar="<project_name>",
        help="name of the project directory",
    )
    p_feature.add_argument(
        "second",
        metavar="<context_name>|<feature>",
        help="the feature name (plain project) or the context name "
        "(context-rooted project, with a third positional)",
    )
    p_feature.add_argument(
        "third",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="name of the new feature (context-rooted project)",
    )
    p_feature.add_argument(
        "--location",
        default=None,
        metavar="<parent>",
        help="parent directory holding the project "
        f"(default: the personal or work leaf under {layout.WORKSPACE_BASE})",
    )

    p_context = sub.add_parser(
        "context",
        help="add a context to a context-rooted project",
        description="Add a new context (GLOSSARY.md, adr/, features/) to a "
        "context-rooted project, optionally with its first feature.",
    )
    p_context.add_argument(
        "project_name",
        metavar="<project_name>",
        help="name of the project directory",
    )
    p_context.add_argument(
        "context_name",
        metavar="<context_name>",
        help="name of the new context",
    )
    p_context.add_argument(
        "feature",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="optional name of the context's first feature",
    )
    p_context.add_argument(
        "--location",
        default=None,
        metavar="<parent>",
        help="parent directory holding the project "
        f"(default: the personal or work leaf under {layout.WORKSPACE_BASE})",
    )

    return parser


def _init_parser(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return action.choices["init"]
    raise AssertionError("init subparser missing")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(_bind_positionals(list(argv) if argv is not None else sys.argv[1:]))

    if args.command == "init":
        try:
            mode = _mode_from_flag(
                args.personal if args.personal is not None else "true"
            )
        except ValueError as exc:
            _init_parser(parser).error(str(exc))
        parent = (
            args.location
            if args.location is not None
            else layout.default_parent(mode)
        )
        # Positional count picks the shape: 1/2 -> plain, 3 -> context-rooted.
        if args.third is not None:
            context_name, feature_name = args.second, args.third
        else:
            context_name, feature_name = None, args.second
        try:
            project = scaffold.init_project(
                parent, args.project_name, feature_name, mode, context_name
            )
        except ScaffoldError as exc:
            print(f"blueprint: error: {exc}", file=sys.stderr)
            return 1
        print(f"create project '{args.project_name}' at {project}")
        return 0

    if args.command == "feature":
        try:
            project = scaffold.resolve_project(
                args.project_name, args.location
            )
            if args.third is not None:
                scaffold.context_feature_project(
                    project, args.second, args.third
                )
                feature_name = args.third
            else:
                if scaffold.context_rooted(project):
                    raise ScaffoldError(
                        f"project '{args.project_name}' is context-rooted; "
                        "pass <project_name> <context_name> <feature>"
                    )
                scaffold.feature_project(project, args.second)
                feature_name = args.second
        except ScaffoldError as exc:
            print(f"blueprint: error: {exc}", file=sys.stderr)
            return 1
        print(f"create feature '{feature_name}' at {args.project_name}")
        return 0

    if args.command == "context":
        try:
            project = scaffold.resolve_project(
                args.project_name, args.location
            )
            scaffold.create_context(project, args.context_name, args.feature)
        except ScaffoldError as exc:
            print(f"blueprint: error: {exc}", file=sys.stderr)
            return 1
        if args.feature is None:
            print(
                f"create context '{args.context_name}' at {args.project_name}"
            )
        else:
            print(
                f"create context '{args.context_name}' with feature "
                f"'{args.feature}' at {args.project_name}"
            )
        return 0

    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
