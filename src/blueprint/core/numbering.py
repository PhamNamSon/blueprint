import re
from pathlib import Path

from .. import layout

_FEATURE_FOLDER = re.compile(r"^(\d{4})-(.+)$")


def scan(
    scope_adr_dir: Path, label: str
) -> tuple[dict[int, str], list[str]]:
    found: dict[int, str] = {}
    warnings: list[str] = []
    if not scope_adr_dir.is_dir():
        warnings.append(f"missing {label}")
        return found, warnings

    for entry in sorted(scope_adr_dir.iterdir()):
        if not entry.is_dir():
            warnings.append(
                f"{label}: skipped {entry.name} (expected "
                "<four digits>-<name>/ directory)"
            )
            continue
        match = _FEATURE_FOLDER.match(entry.name)
        if not match:
            warnings.append(
                f"{label}: skipped {entry.name} (expected "
                "<four digits>-<name>/ directory)"
            )
            continue
        if not layout.adr_file(entry).is_file():
            warnings.append(f"{label}: {entry.name} is missing adr.md")
        if not layout.spec_file(entry).is_file():
            warnings.append(f"{label}: {entry.name} is missing spec.md")
        number = int(match.group(1))
        if number in found:
            warnings.append(
                f"{label}: skipped {entry.name} (duplicate number {number:04d})"
            )
            continue
        found[number] = match.group(2)
    return found, warnings


def next_number(found: dict[int, str]) -> str:
    highest = max(found, default=0)
    return f"{highest + 1:0{layout.NUMBER_WIDTH}d}"
