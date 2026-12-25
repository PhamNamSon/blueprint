from pathlib import Path

from .. import layout
from ..errors import ScaffoldError
from . import numbering
from .fs import remove_partial


def _write_feature_pair(feature: Path, adr: Path) -> None:
    """Create one feature dir + its ADR; roll back only what this call made."""
    created: list[Path] = []
    try:
        feature.mkdir()
        created.append(feature)
        layout.spec_path(feature).touch()
        layout.tickets_path(feature).mkdir()
        adr.touch()
        created.append(adr)
    except OSError as exc:
        remove_partial(created)
        raise ScaffoldError(_describe(exc)) from exc


def _describe(exc: OSError) -> str:
    return str(exc)


def write_pair(feature: Path, adr: Path) -> None:
    _write_feature_pair(feature, adr)


def _check_root_pairing(project: Path) -> tuple[dict[int, str], dict[int, str]]:
    design = layout.design_root(project)
    if not design.is_dir():
        raise ScaffoldError(f"not a project (missing .design/): {project}")
    return numbering.check_pairing(
        layout.features_dir(project),
        layout.adr_dir(project),
        ".design/features/",
        ".design/adr/",
    )


def context_rooted(project: Path) -> bool:
    return layout.contexts_dir(project).is_dir()


def add_plain_feature(project: Path, name: str) -> Path:
    if context_rooted(project):
        raise ScaffoldError(
            f"project '{project.name}' is context-rooted; "
            "pass <project_name> <context_name> <feature>"
        )
    feature_map, adr_map = _check_root_pairing(project)
    number = numbering.next_feature_number(feature_map, adr_map)
    feature = layout.feature_dir(project, number, name)
    adr = layout.adr_path(project, number, name)
    _write_feature_pair(feature, adr)
    return feature


def context_check_pairing(
    context_root: Path, context_name: str, project: Path
) -> tuple[dict[int, str], dict[int, str]]:
    prefix = f".design/contexts/{context_name}"
    return numbering.check_pairing(
        layout.context_features_dir(context_root),
        layout.context_adr_dir(context_root),
        f"{prefix}/features/",
        f"{prefix}/adr/",
    )


def add_context_feature(
    context_root: Path, context_name: str, project: Path, name: str
) -> Path:
    feature_map, adr_map = context_check_pairing(
        context_root, context_name, project
    )
    number = numbering.next_feature_number(feature_map, adr_map)
    feature = layout.context_feature_dir(context_root, number, name)
    adr = layout.context_adr_path(context_root, number, name)
    _write_feature_pair(feature, adr)
    return feature
