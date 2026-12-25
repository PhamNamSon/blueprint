import shutil
from pathlib import Path


def normalize_parent(parent: str) -> str:
    stripped = parent.rstrip("/")
    return stripped if stripped else "/"


def remove_partial(paths: list[Path]) -> None:
    """Remove only the paths this run created; never anything given by the caller."""
    for path in paths:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path, ignore_errors=True)
        else:
            try:
                path.unlink()
            except FileNotFoundError:
                pass
