import os
from pathlib import Path

from .. import layout, settings
from ..errors import ScaffoldError
from . import context, feature, git
from .fs import normalize_parent, remove_partial

FIRST_FEATURE_NUMBER = "0001"
DEFAULT_FEATURE_NAME = "init"


def resolve_project(name: str, location: str | None) -> Path:
    if location is not None:
        project = Path(os.path.join(normalize_parent(location), name))
        if not os.path.isdir(project):
            raise ScaffoldError(f"project does not exist: {project}")
        return project

    found = []
    for leaf in settings.MODES:
        candidate = Path(settings.default_parent(leaf)) / name
        if os.path.isdir(candidate):
            found.append(candidate)
    if len(found) == 2:
        raise ScaffoldError(
            f"project '{name}' exists in both leaves: {found[0]} and {found[1]}; "
            "pass --location to choose one"
        )
    if not found:
        raise ScaffoldError(
            f"project '{name}' not found in {settings.default_parent(settings.MODE_PERSONAL)} "
            f"or {settings.default_parent(settings.MODE_WORK)}; pass --location"
        )
    return found[0]


def init_project(
    parent: str,
    name: str,
    feature_name: str | None,
    mode: str,
    context_name: str | None = None,
) -> Path:
    parent = normalize_parent(parent)
    project = Path(os.path.join(parent, name))

    if not os.path.isdir(parent):
        raise ScaffoldError(f"parent does not exist: {parent}")

    if os.path.lexists(project):
        raise ScaffoldError(f"target already exists: {project}")

    fname = feature_name if feature_name is not None else DEFAULT_FEATURE_NAME

    try:
        if context_name is None:
            _build_plain(project, fname, name, mode)
        else:
            _build_context_rooted(project, context_name, fname, name, mode)
    except (OSError, ScaffoldError) as exc:
        remove_partial([project])
        if isinstance(exc, ScaffoldError):
            raise
        raise ScaffoldError(str(exc)) from exc

    return project


def _build_common(project: Path, name: str, mode: str) -> None:
    project.mkdir()
    layout.design_root(project).mkdir()
    layout.adr_dir(project).mkdir()
    layout.config_path(project).write_text(
        settings.CONFIG_CONTENT[mode], encoding="utf-8"
    )
    layout.readme_path(project).write_text(f"# {name}\n", encoding="utf-8")
    layout.gitignore_path(project).touch()


def _commit_initial(project: Path, name: str, mode: str) -> None:
    git.init_repo(project)
    if mode == settings.MODE_WORK:
        git.exclude_design(project)
    git.stage_all(project)
    git.commit(project, f"init {name}")


def _build_plain(project: Path, fname: str, name: str, mode: str) -> None:
    _build_common(project, name, mode)
    layout.features_dir(project).mkdir()
    feature.write_pair(
        layout.feature_dir(project, FIRST_FEATURE_NUMBER, fname),
        layout.adr_path(project, FIRST_FEATURE_NUMBER, fname),
    )
    _commit_initial(project, name, mode)


def _build_context_rooted(
    project: Path, context_name: str, fname: str, name: str, mode: str
) -> None:
    _build_common(project, name, mode)
    layout.adr_path(
        project, FIRST_FEATURE_NUMBER, DEFAULT_FEATURE_NAME
    ).touch()
    layout.contexts_dir(project).mkdir()
    context_root = layout.context_dir(project, context_name)
    context_root.mkdir()
    layout.context_glossary_path(context_root).touch()
    layout.context_adr_dir(context_root).mkdir()
    layout.context_features_dir(context_root).mkdir()
    feature.write_pair(
        layout.context_feature_dir(
            context_root, FIRST_FEATURE_NUMBER, fname
        ),
        layout.context_adr_path(context_root, FIRST_FEATURE_NUMBER, fname),
    )
    _commit_initial(project, name, mode)
