from ..core import context as core_context
from ..core import project as core_project
from .common import add_location

NAME = "context"


def add_parser(sub):
    p = sub.add_parser(
        "context",
        help="add a context to a context-rooted project",
        description="Add a new context (GLOSSARY.md, adr/, features/) to a "
        "context-rooted project, optionally with its first feature.",
        allow_abbrev=False,
    )
    p.add_argument(
        "project_name",
        metavar="<project_name>",
        help="name of the project directory",
    )
    p.add_argument(
        "context_name",
        metavar="<context_name>",
        help="name of the new context",
    )
    p.add_argument(
        "feature",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="optional name of the context's first feature",
    )
    add_location(p)
    p.set_defaults(run=run, parser=p)
    return p


def run(args) -> str:
    project = core_project.resolve_project(args.project_name, args.location)
    core_context.create_context(project, args.context_name, args.feature)
    if args.feature is None:
        return f"create context '{args.context_name}' at {args.project_name}"
    return (
        f"create context '{args.context_name}' with feature "
        f"'{args.feature}' at {args.project_name}"
    )
