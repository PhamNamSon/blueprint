import os
import re
import shutil
import subprocess
from pathlib import Path

from . import layout
from .errors import ScaffoldError


def normalize_parent(parent: str) -> str:
    stripped = parent.rstrip("/")
    return stripped if stripped else "/"


def init_project(
    parent: str, name: str, feature_name: str | None, mode: str
) -> Path:
    parent = normalize_parent(parent)
    project = Path(os.path.join(parent, name))

    if not os.path.isdir(parent):
        raise ScaffoldError(f"parent does not exist: {parent}")

    if os.path.lexists(project):
        raise ScaffoldError(f"target already exists: {project}")

    fname = (
        feature_name
        if feature_name is not None
        else layout.DEFAULT_FEATURE_NAME
    )
    feature = layout.feature_dir(project, layout.FIRST_FEATURE_NUMBER, fname)
    adr = layout.adr_path(project, layout.FIRST_FEATURE_NUMBER, fname)

    try:
        _build(project, feature, adr, name, mode)
    except (OSError, subprocess.CalledProcessError) as exc:
        _cleanup(project)
        raise ScaffoldError(_describe(exc)) from exc

    return project


def _build(
    project: Path, feature: Path, adr: Path, name: str, mode: str
) -> None:
    project.mkdir()
    layout.design_root(project).mkdir()
    layout.adr_dir(project).mkdir()
    layout.features_dir(project).mkdir()
    feature.mkdir()
    layout.spec_path(feature).touch()
    layout.tickets_path(feature).mkdir()
    adr.touch()
    layout.config_path(project).write_text(
        layout.CONFIG_CONTENT[mode], encoding="utf-8"
    )
    layout.readme_path(project).write_text(f"# {name}\n", encoding="utf-8")
    layout.gitignore_path(project).touch()

    _git(project, "init", "-b", "main")
    if mode == layout.MODE_WORK:
        _exclude_design(project)
    _git(project, "add", "-A")
    _git(project, "commit", "-m", f"init {name}")


def _exclude_design(project: Path) -> None:
    path = layout.git_exclude_path(project)
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if layout.WORK_EXCLUDE_LINE in existing.splitlines():
        return
    separator = "" if not existing or existing.endswith("\n") else "\n"
    path.write_text(
        f"{existing}{separator}{layout.WORK_EXCLUDE_LINE}\n", encoding="utf-8"
    )


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )


def _describe(exc: BaseException) -> str:
    if isinstance(exc, subprocess.CalledProcessError):
        text = (exc.stderr or exc.stdout or "").strip()
        if text:
            return text
        return f"git exited with status {exc.returncode}: {' '.join(exc.cmd)}"
    return str(exc)


def _cleanup(project: Path) -> None:
    shutil.rmtree(project, ignore_errors=True)


_PARSED_FEATURE = re.compile(r"^(\d{4})-(.+)$")
_PARSED_ADR = re.compile(r"^(\d{4})-(.+)\.md$")


def resolve_project(name: str, location: str | None) -> Path:
    if location is not None:
        project = Path(os.path.join(normalize_parent(location), name))
        if not os.path.isdir(project):
            raise ScaffoldError(f"project does not exist: {project}")
        return project

    leaves = [layout.MODE_PERSONAL, layout.MODE_WORK]
    found = []
    for leaf in leaves:
        candidate = Path(layout.default_parent(leaf)) / name
        if os.path.isdir(candidate):
            found.append(candidate)
    if len(found) == 2:
        raise ScaffoldError(
            f"project '{name}' exists in both leaves: {found[0]} and {found[1]}; "
            "pass --location to choose one"
        )
    if not found:
        raise ScaffoldError(
            f"project '{name}' not found in {layout.default_parent(layout.MODE_PERSONAL)} "
            f"or {layout.default_parent(layout.MODE_WORK)}; pass --location"
        )
    return found[0]


def _scan(entries_dir: Path, kind: str, label: str) -> dict[int, str]:
    found: dict[int, str] = {}
    pattern = _PARSED_ADR if kind == "file" else _PARSED_FEATURE
    for entry in sorted(entries_dir.iterdir()):
        match = pattern.match(entry.name)
        if kind == "dir" and not entry.is_dir():
            raise ScaffoldError(
                f"malformed entry in {label}: {entry.name} is not a directory"
            )
        if kind == "file" and not entry.is_file():
            raise ScaffoldError(
                f"malformed entry in {label}: {entry.name} is not a file"
            )
        if not match:
            expected = (
                "<four digits>-<name>.md"
                if kind == "file"
                else "<four digits>-<name>"
            )
            raise ScaffoldError(
                f"malformed entry in {label}: {entry.name} (expected {expected})"
            )
        number = int(match.group(1))
        if number in found:
            raise ScaffoldError(
                f"duplicate feature number in {label}: {entry.name}"
            )
        found[number] = match.group(2)
    return found


def check_pairing(project: Path) -> tuple[dict[int, str], dict[int, str]]:
    design = layout.design_root(project)
    if not design.is_dir():
        raise ScaffoldError(f"not a project (missing .design/): {project}")
    features = layout.features_dir(project)
    adrs = layout.adr_dir(project)
    if not features.is_dir():
        raise ScaffoldError(f"missing .design/features/ in {project}")
    if not adrs.is_dir():
        raise ScaffoldError(f"missing .design/adr/ in {project}")

    feature_map = _scan(features, "dir", ".design/features/")
    adr_map = _scan(adrs, "file", ".design/adr/")

    for number, slug in sorted(feature_map.items()):
        if number not in adr_map:
            raise ScaffoldError(
                f"feature {number:0{layout.NUMBER_WIDTH}d}-{slug} has no ADR in .design/adr/"
            )
        if adr_map[number] != slug:
            raise ScaffoldError(
                f"feature and ADR disagree at {number:0{layout.NUMBER_WIDTH}d}: "
                f"feature is '{slug}', ADR is '{adr_map[number]}'"
            )
    for number, slug in sorted(adr_map.items()):
        if number not in feature_map:
            raise ScaffoldError(
                f"ADR {number:0{layout.NUMBER_WIDTH}d}-{slug} has no feature in .design/features/"
            )
    return feature_map, adr_map


def feature_project(project: Path, name: str) -> Path:
    feature_map, adr_map = check_pairing(project)
    highest = max([*feature_map, *adr_map], default=0)
    number = f"{highest + 1:0{layout.NUMBER_WIDTH}d}"
    feature = layout.feature_dir(project, number, name)
    adr = layout.adr_path(project, number, name)

    try:
        feature.mkdir()
        layout.spec_path(feature).touch()
        layout.tickets_path(feature).mkdir()
        adr.touch()
    except OSError as exc:
        _remove_partial_feature(feature, adr)
        raise ScaffoldError(_describe(exc)) from exc

    return feature


def _remove_partial_feature(feature: Path, adr: Path) -> None:
    shutil.rmtree(feature, ignore_errors=True)
    try:
        adr.unlink()
    except FileNotFoundError:
        pass
