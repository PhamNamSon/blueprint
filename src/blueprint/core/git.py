import subprocess
from pathlib import Path

from .. import layout, settings
from ..errors import ScaffoldError


def _git(cwd: Path, *args: str) -> None:
    try:
        subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        raise ScaffoldError(_describe(exc)) from exc


def _describe(exc: subprocess.CalledProcessError) -> str:
    text = (exc.stderr or exc.stdout or "").strip()
    if text:
        return text
    return f"git exited with status {exc.returncode}: {' '.join(exc.cmd)}"


def init_repo(project: Path) -> None:
    _git(project, "init", "-b", "main")


def stage_all(project: Path) -> None:
    _git(project, "add", "-A")


def commit(project: Path, message: str) -> None:
    _git(project, "commit", "-m", message)


def exclude_design(project: Path) -> None:
    path = layout.git_exclude_path(project)
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if settings.WORK_EXCLUDE_LINE in existing.splitlines():
        return
    separator = "" if not existing or existing.endswith("\n") else "\n"
    path.write_text(
        f"{existing}{separator}{settings.WORK_EXCLUDE_LINE}\n",
        encoding="utf-8",
    )
