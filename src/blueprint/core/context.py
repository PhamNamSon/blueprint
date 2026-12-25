import os
import shutil
from pathlib import Path

from .. import layout
from ..errors import ScaffoldError
from . import feature
from .fs import remove_partial


def _require_context_rooted(project: Path) -> Path:
    design = layout.design_root(project)
    if not design.is_dir():
        raise ScaffoldError(f"not a project (missing .design/): {project}")
    contexts = layout.contexts_dir(project)
    if not contexts.is_dir():
        raise ScaffoldError(
            f"not a context-rooted project (missing .design/contexts/): {project}"
        )
    return contexts


def resolve_context_root(
    project: Path, context_name: str
) -> Path:
    contexts = _require_context_rooted(project)
    context_root = contexts / context_name
    if not context_root.is_dir() or context_root.is_symlink():
        raise ScaffoldError(
            f"context does not exist: {context_name} in {project}"
        )
    return context_root


def create_context(
    project: Path, context_name: str, feature_name: str | None = None
) -> Path:
    _require_context_rooted(project)
    context_root = layout.context_dir(project, context_name)
    if os.path.lexists(context_root):
        raise ScaffoldError(f"context already exists: {context_root}")

    created: list[Path] = []
    try:
        context_root.mkdir()
        created.append(context_root)
        layout.context_glossary_path(context_root).touch()
        layout.context_adr_dir(context_root).mkdir()
        layout.context_features_dir(context_root).mkdir()
        if feature_name is not None:
            feature.write_pair(
                layout.context_feature_dir(
                    context_root, layout.FIRST_FEATURE_NUMBER, feature_name
                ),
                layout.context_adr_path(
                    context_root, layout.FIRST_FEATURE_NUMBER, feature_name
                ),
            )
    except (OSError, ScaffoldError) as exc:
        remove_partial(created)
        if isinstance(exc, ScaffoldError):
            raise
        raise ScaffoldError(str(exc)) from exc

    return context_root
