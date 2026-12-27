from ..core import context as core_context
from ..core import feature as core_feature
from ..core import project as core_project
from .common import add_location

NAME = "feature"


def add_parser(sub):
    p = sub.add_parser(
        "feature",
        help="add a feature to an existing project",
        description="Add the next feature folder (adr.md and spec.md) to an "
        "existing project.",
        allow_abbrev=False,
    )
    p.add_argument(
        "project_name",
        metavar="<project_name>",
        help="name of the project directory",
    )
    p.add_argument(
        "second",
        metavar="<context_name>|<feature>",
        help="the feature name (plain project) or the context name "
        "(context-rooted project, with a third positional)",
    )
    p.add_argument(
        "third",
        nargs="?",
        default=None,
        metavar="<feature>",
        help="name of the new feature (context-rooted project)",
    )
    add_location(p)
    p.set_defaults(run=run, parser=p)
    return p


def run(args) -> str:
    project = core_project.resolve_project(args.project_name, args.location)
    if args.third is not None:
        context_root = core_context.resolve_context_root(project, args.second)
        core_feature.add_context_feature(
            context_root, args.second, project, args.third
        )
        feature_name = args.third
    else:
        core_feature.add_plain_feature(project, args.second)
        feature_name = args.second
    return f"create feature '{feature_name}' at {args.project_name}"
