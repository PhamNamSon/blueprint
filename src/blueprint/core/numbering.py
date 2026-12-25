import re
from pathlib import Path

from .. import layout
from ..errors import ScaffoldError

_PARSED_FEATURE = re.compile(r"^(\d{4})-(.+)$")
_PARSED_ADR = re.compile(r"^(\d{4})-(.+)\.md$")


def scan(entries_dir: Path, kind: str, label: str) -> dict[int, str]:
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


def check_pairing(
    features: Path, adrs: Path, feature_label: str, adr_label: str
) -> tuple[dict[int, str], dict[int, str]]:
    if not features.is_dir():
        raise ScaffoldError(f"missing {feature_label}")
    if not adrs.is_dir():
        raise ScaffoldError(f"missing {adr_label}")

    feature_map = scan(features, "dir", feature_label)
    adr_map = scan(adrs, "file", adr_label)

    for number, slug in sorted(feature_map.items()):
        if number not in adr_map:
            raise ScaffoldError(
                f"feature {number:0{layout.NUMBER_WIDTH}d}-{slug} has no ADR in {adr_label}"
            )
        if adr_map[number] != slug:
            raise ScaffoldError(
                f"feature and ADR disagree at {number:0{layout.NUMBER_WIDTH}d}: "
                f"feature is '{slug}', ADR is '{adr_map[number]}'"
            )
    for number, slug in sorted(adr_map.items()):
        if number not in feature_map:
            raise ScaffoldError(
                f"ADR {number:0{layout.NUMBER_WIDTH}d}-{slug} has no feature in {feature_label}"
            )
    return feature_map, adr_map


def next_feature_number(
    feature_map: dict[int, str], adr_map: dict[int, str]
) -> str:
    highest = max([*feature_map, *adr_map], default=0)
    return f"{highest + 1:0{layout.NUMBER_WIDTH}d}"
