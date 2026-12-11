"""Filesystem work behind the `init` command.

Creates a project directory and its `.design/` tree. Creates folders and files
and nothing else: no subprocess call, no git, no config.
"""

import os
import shutil
from pathlib import Path

from . import layout
from .errors import ScaffoldError


def normalize_parent(parent: str) -> str:
    """Strip trailing slashes from the parent path.

    Not realpath-ed, not ~-expanded, symlinks not resolved: the caller's path
    is used as given, minus redundant trailing separators.
    """
    stripped = parent.rstrip("/")
    return stripped if stripped else "/"


def init_project(parent: str, name: str, feature_name: str | None) -> Path:
    """Create `<parent>/<name>/` with the full `.design/` tree.

    Returns the created project path. Raises ScaffoldError on any state error.
    A failure after the project directory exists removes everything this run
    created, then re-raises.
    """
    parent = normalize_parent(parent)
    project = Path(os.path.join(parent, name))

    if not os.path.isdir(parent):
        raise ScaffoldError(f"parent does not exist: {parent}")

    if os.path.lexists(project):
        raise ScaffoldError(f"target already exists: {project}")

    fname = feature_name if feature_name is not None else layout.DEFAULT_FEATURE_NAME
    feature = layout.feature_dir(project, layout.FIRST_FEATURE_NUMBER, fname)

    try:
        _build(project, feature)
    except OSError as exc:
        _cleanup(project)
        raise ScaffoldError(str(exc)) from exc

    return project


def _build(project: Path, feature: Path) -> None:
    """Create every container, in order, none of it written to."""
    project.mkdir()
    layout.adr_dir(project).mkdir(parents=True)
    layout.features_dir(project).mkdir()
    feature.mkdir()
    # 0-byte spec.md: created, never written to.
    layout.spec_path(feature).touch()
    layout.tickets_path(feature).mkdir()


def _cleanup(project: Path) -> None:
    """Remove a partially built project, never masking the original error."""
    shutil.rmtree(project, ignore_errors=True)
