from pathlib import Path

DESIGN_DIR = ".design"
ADR_DIR = "adr"
CONTEXTS_DIR = "contexts"
GLOSSARY_FILE = "GLOSSARY.md"
ADR_FILE = "adr.md"
SPEC_FILE = "spec.md"
README_FILE = "README.md"
GITIGNORE_FILE = ".gitignore"
CONFIG_FILE = "config.yaml"
GIT_EXCLUDE_FILE = "exclude"
NUMBER_WIDTH = 4
FIRST_FEATURE_NUMBER = "0001"


def design_root(project: Path) -> Path:
    return project / DESIGN_DIR


def config_path(project: Path) -> Path:
    return design_root(project) / CONFIG_FILE


def git_exclude_path(project: Path) -> Path:
    return project / ".git" / "info" / GIT_EXCLUDE_FILE


def adr_dir(project: Path) -> Path:
    return design_root(project) / ADR_DIR


def contexts_dir(project: Path) -> Path:
    return design_root(project) / CONTEXTS_DIR


def context_dir(project: Path, context: str) -> Path:
    return contexts_dir(project) / context


def context_glossary_path(context_root: Path) -> Path:
    return context_root / GLOSSARY_FILE


def context_adr_dir(context_root: Path) -> Path:
    return context_root / ADR_DIR


def feature_folder(scope_adr_dir: Path, number: str, name: str) -> Path:
    return scope_adr_dir / f"{number}-{name}"


def adr_file(feature: Path) -> Path:
    return feature / ADR_FILE


def spec_file(feature: Path) -> Path:
    return feature / SPEC_FILE


def system_adr_path(project: Path, number: str, name: str) -> Path:
    return adr_dir(project) / f"{number}-{name}.md"


def readme_path(project: Path) -> Path:
    return project / README_FILE


def gitignore_path(project: Path) -> Path:
    return project / GITIGNORE_FILE
