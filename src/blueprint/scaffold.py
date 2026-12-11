"""Filesystem and git work behind the `init` command.

Creates a project directory and its `.design/` tree, writes the two root files,
and turns the result into a committed git repository on `main`. Git is invoked
as an argv list, never through a shell, and the environment is passed through
unchanged. There is no preflight: a missing git or an unconfigured identity
fails the commit, and the whole build is rolled back.
"""

import os
import shutil
import subprocess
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
    """Create `<parent>/<name>/`, write its root files, and commit it on `main`.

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
        _build(project, feature, name)
    except (OSError, subprocess.CalledProcessError) as exc:
        _cleanup(project)
        raise ScaffoldError(_describe(exc)) from exc

    return project


def _build(project: Path, feature: Path, name: str) -> None:
    """Create every container, then the root files, then commit."""
    project.mkdir()
    layout.adr_dir(project).mkdir(parents=True)
    layout.features_dir(project).mkdir()
    feature.mkdir()
    # 0-byte spec.md: created, never written to.
    layout.spec_path(feature).touch()
    layout.tickets_path(feature).mkdir()
    layout.readme_path(project).write_text(f"# {name}\n", encoding="utf-8")
    # 0-byte .gitignore: created, never written to.
    layout.gitignore_path(project).touch()

    _git(project, "init", "-b", "main")
    _git(project, "add", "-A")
    _git(project, "commit", "-m", f"init {name}")


def _git(cwd: Path, *args: str) -> None:
    """Run one git command in `cwd` as an argv list.

    stdout and stderr are captured so a failure can reprint git's own text
    instead of a paraphrase. A non-zero exit raises CalledProcessError.
    """
    subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )


def _describe(exc: BaseException) -> str:
    """Render a failure for the user, keeping git's own output when there is one."""
    if isinstance(exc, subprocess.CalledProcessError):
        text = (exc.stderr or exc.stdout or "").strip()
        if text:
            return text
        return f"git exited with status {exc.returncode}: {' '.join(exc.cmd)}"
    return str(exc)


def _cleanup(project: Path) -> None:
    """Remove a partially built project, never masking the original error."""
    shutil.rmtree(project, ignore_errors=True)
