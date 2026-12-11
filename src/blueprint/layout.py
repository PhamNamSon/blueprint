"""Layout knowledge for a Blueprint project.

The one place that knows what a project looks like on disk. Everything that
creates or inspects a project goes through here, so a change to the structure
is a one-location change.
"""

from pathlib import Path

DESIGN_DIR = ".design"
ADR_DIR = "adr"
FEATURES_DIR = "features"
SPEC_FILE = "spec.md"
README_FILE = "README.md"
GITIGNORE_FILE = ".gitignore"
TICKETS_DIR = "tickets"

FIRST_FEATURE_NUMBER = "0001"
DEFAULT_FEATURE_NAME = "init"


def design_root(project: Path) -> Path:
    return project / DESIGN_DIR


def adr_dir(project: Path) -> Path:
    return design_root(project) / ADR_DIR


def features_dir(project: Path) -> Path:
    return design_root(project) / FEATURES_DIR


def feature_dir(project: Path, number: str, name: str) -> Path:
    return features_dir(project) / f"{number}-{name}"


def spec_path(feature: Path) -> Path:
    return feature / SPEC_FILE


def tickets_path(feature: Path) -> Path:
    return feature / TICKETS_DIR


def readme_path(project: Path) -> Path:
    return project / README_FILE


def gitignore_path(project: Path) -> Path:
    return project / GITIGNORE_FILE
