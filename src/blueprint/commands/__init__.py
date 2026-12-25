from dataclasses import dataclass

from . import context, feature, init


@dataclass(frozen=True)
class Command:
    name: str
    add_parser: object


COMMANDS: tuple[Command, ...] = (
    Command("init", init.add_parser),
    Command("feature", feature.add_parser),
    Command("context", context.add_parser),
)
