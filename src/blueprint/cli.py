import argparse
import functools
import re
import sys

from . import argv as argv_mod
from .commands import COMMANDS
from .errors import ScaffoldError, UsageError

_ANSI = r"(?:\x1b\[[0-9;]*m)*"


class EqualsFormatter(argparse.HelpFormatter):
    def format_help(self):
        pattern = rf"(--[\w-]+{_ANSI}) (?={_ANSI}(?:<|true\|))"
        return re.sub(pattern, r"\1=", super().format_help())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="blueprint",
        description="Scaffold projects that keep their design record beside their code.",
        allow_abbrev=False,
    )
    sub = parser.add_subparsers(
        dest="command",
        required=True,
        metavar="<command>",
        parser_class=functools.partial(
            argparse.ArgumentParser, formatter_class=EqualsFormatter
        ),
    )
    for command in COMMANDS:
        command.add_parser(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    tokens = list(argv) if argv is not None else sys.argv[1:]
    try:
        tokens = argv_mod.reorder(tokens)
    except UsageError as exc:
        print(f"blueprint: error: {exc}", file=sys.stderr)
        return 2

    args = parser.parse_args(tokens)
    try:
        line = args.run(args)
    except UsageError as exc:
        args.parser.error(str(exc))
    except ScaffoldError as exc:
        print(f"blueprint: error: {exc}", file=sys.stderr)
        return 1
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
