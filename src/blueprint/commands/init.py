from .. import settings
from ..core import project as core_project
from ..errors import UsageError
from .common import add_location

NAME = "init"


def _mode_from_flag(value: str) -> str:
    if value == "true":
        return settings.MODE_PERSONAL
    if value == "false":
        return settings.MODE_WORK
    raise UsageError(f"invalid value {value!r}: choose 'true' or 'false'")


def add_parser(sub):
    p = sub.add_parser(
        "init",
        help="create a new project",
        description="Create a new project and its .design/ tree.",
        allow_abbrev=False,
    )
    p.add_argument(
        "project_name",
        metavar="<project_name>",
        help="name of the project directory",
    )
    p.add_argument(
        "second",
        nargs="?",
        default=None,
        metavar="<context_name>",
        help="either the first feature (plain project) or, with a third "
        "positional, the context name (context-rooted project); plain "
        "feature default: init",
    )
    p.add_argument(
        "third",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="name of the first feature of a context-rooted project",
    )
    p.add_argument(
        "--personal",
        default=None,
        metavar="<true|false>",
        help="true builds a personal project (the default), "
        "false a work project (which keeps .design/ out of the commit)",
    )
    add_location(p)
    p.set_defaults(run=run, parser=p)
    return p


def run(args) -> str:
    mode = _mode_from_flag(
        args.personal if args.personal is not None else "true"
    )
    parent = (
        args.location
        if args.location is not None
        else settings.default_parent(mode)
    )
    if args.third is not None:
        context_name, feature_name = args.second, args.third
    else:
        context_name, feature_name = None, args.second
    project = core_project.init_project(
        parent, args.project_name, feature_name, mode, context_name
    )
    return f"create project '{args.project_name}' at {project}"
