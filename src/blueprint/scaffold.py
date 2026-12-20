"""Filesystem and git work behind the `init` command.

Creates a project directory and its `.design/` tree, writes the two root files,
records the project's kind, and turns the result into a committed git
repository on `main`. In work mode `.design/` is appended to
`.git/info/exclude` after `git init` and before `git add -A`, so the first
commit never contains the design record.

Git is invoked as an argv list, never through a shell, and the environment is
passed through unchanged. There is no preflight: a missing git or an
unconfigured identity fails the commit, and the whole build is rolled back.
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


def init_project(parent: str, name: str, feature_name: str | None, mode: str) -> Path:
    """Create `<parent>/<name>/`, write its files, and commit it on `main`.

    `mode` is `layout.MODE_PERSONAL` or `layout.MODE_WORK`. Returns the created
    project path. Raises ScaffoldError on any state error. A failure after the
    project directory exists removes everything this run created, then
    re-raises.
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
        _build(project, feature, name, mode)
    except (OSError, subprocess.CalledProcessError) as exc:
        _cleanup(project)
        raise ScaffoldError(_describe(exc)) from exc

    return project


def _build(project: Path, feature: Path, name: str, mode: str) -> None:
    """Create every container, then the root files, then commit."""
    project.mkdir()
    layout.design_root(project).mkdir()
    layout.adr_dir(project).mkdir()
    layout.features_dir(project).mkdir()
    feature.mkdir()
    # 0-byte spec.md: created, never written to.
    layout.spec_path(feature).touch()
    layout.tickets_path(feature).mkdir()
    # The project's kind record: one `key: value` line.
    layout.config_path(project).write_text(
        layout.CONFIG_CONTENT[mode], encoding="utf-8"
    )
    layout.readme_path(project).write_text(f"# {name}\n", encoding="utf-8")
    # 0-byte .gitignore: created, never written to.
    layout.gitignore_path(project).touch()

    _git(project, "init", "-b", "main")
    if mode == layout.MODE_WORK:
        _exclude_design(project)
    _git(project, "add", "-A")
    _git(project, "commit", "-m", f"init {name}")


def _exclude_design(project: Path) -> None:
    """Append `.design/` to this working copy's `.git/info/exclude`.

    Local-only by design: the exclusion must not travel with the repo, so it
    never goes in `.gitignore`. Appends to the file git creates, and never
    writes the line twice.
    """
    path = layout.git_exclude_path(project)
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if layout.WORK_EXCLUDE_LINE in existing.splitlines():
        return
    separator = "" if not existing or existing.endswith("\n") else "\n"
    path.write_text(
        f"{existing}{separator}{layout.WORK_EXCLUDE_LINE}\n", encoding="utf-8"
    )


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
