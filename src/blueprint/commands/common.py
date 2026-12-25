from .. import settings


def add_location(parser) -> None:
    parser.add_argument(
        "--location",
        default=None,
        metavar="<parent>",
        help="parent directory holding the project "
        f"(default: the personal or work leaf under {settings.WORKSPACE_BASE})",
    )
