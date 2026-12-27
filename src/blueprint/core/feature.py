import sys
from pathlib import Path

from .. import layout
from ..errors import ScaffoldError
from . import numbering
from .fs import remove_partial


def write_feature(folder: Path) -> None:
    created: list[Path] = []
    try:
        folder.mkdir()
        created.append(folder)
        layout.spec_file(folder).touch()
        layout.adr_file(folder).touch()
    except OSError as exc:
        remove_partial(created)
        raise ScaffoldError(str(exc)) from exc


def warn(lines: list[str]) -> None:
    for line in lines:
        print(f"blueprint: warning: {line}", file=sys.stderr)


def context_rooted(project: Path) -> bool:
    return layout.contexts_dir(project).is_dir()


def require_design(project: Path) -> None:
    if not layout.design_root(project).is_dir():
        raise ScaffoldError(f"not a project (missing .design/): {project}")


def add_plain_feature(project: Path, name: str) -> Path:
    require_design(project)
    if context_rooted(project):
        raise ScaffoldError(
            f"project '{project.name}' is context-rooted; "
            "pass <project_name> <context_name> <feature>"
        )
    adr_dir = layout.adr_dir(project)
    label = ".design/adr/"
    found, warnings = numbering.scan(adr_dir, label)
    warn(warnings)
    number = numbering.next_number(found)
    folder = layout.feature_folder(adr_dir, number, name)
    write_feature(folder)
    return folder


def add_context_feature(
    context_root: Path, context_name: str, project: Path, name: str
) -> Path:
    adr_dir = layout.context_adr_dir(context_root)
    label = f".design/contexts/{context_name}/adr/"
    found, warnings = numbering.scan(adr_dir, label)
    warn(warnings)
    number = numbering.next_number(found)
    folder = layout.feature_folder(adr_dir, number, name)
    write_feature(folder)
    return folder
