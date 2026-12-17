"""Repo-level settings helper for the shared workspace layout.

This module is the single place that answers "where is the workspace root?".
The workspace root is the directory that owns ``libs/`` — the monorepo root
on a host checkout, ``/app`` in a baked container image.  Historically the
location was hard-coded as ``Path(__file__).parents[6]``, which overran with
``IndexError`` in the flatter container layout and silently broke the
entrypoint's database-readiness check and the Dramatiq worker.

Resolution order (first match wins):

1. the ``WORKSPACE_DIR`` environment variable (explicit override);
2. the nearest ancestor of this file that contains a ``libs/`` directory;
3. the historical ``parents[6]`` position, when the path is deep enough;
4. the project root (two levels above this file, i.e. next to ``backend/``).

``configs/settings/conf.py`` is also the hook the shared config cascade uses
to append the project YAML files (``defaults.yml`` → ``site.yml`` →
``admin.yml`` → ``theme.yml``) before ``Env/_site.yml``; callers that need
that ordering import :func:`project_config_files` instead of hard-coding the
directory names.
"""

from __future__ import annotations

import os
from pathlib import Path

__all__ = ["WORKSPACE_DIR", "PROJECT_ROOT", "_resolve_workspace_dir", "project_config_files"]


def _resolve_workspace_dir() -> Path:
    """Return the workspace root (the directory owning ``libs/``)."""
    override = os.environ.get("WORKSPACE_DIR")
    if override:
        return Path(override)

    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "libs").is_dir():
            return parent

    parents = here.parents
    if len(parents) > 6:
        return parents[6]
    # ``<project>/configs/settings/conf.py`` → parents[2] is the project root.
    return parents[2] if len(parents) > 2 else parents[-1]


#: Root of the workspace / monorepo checkout (owns ``libs/``).
WORKSPACE_DIR = _resolve_workspace_dir()

#: Root of this project (beside ``backend/``, ``frontend/`` and ``configs/``).
PROJECT_ROOT = Path(__file__).resolve().parents[2]

#: YAML files of the project config cascade, in load order.
_CONFIG_FILES = ("defaults.yml", "site.yml", "admin.yml", "theme.yml")


def project_config_files(config_dir: Path | None = None) -> list[Path]:
    """Return the existing project YAML cascade files, in load order.

    ``config_dir`` defaults to ``<project root>/configs``; missing files are
    skipped so solo-dev checkouts without a full cascade still boot.
    """
    base = Path(config_dir) if config_dir is not None else PROJECT_ROOT / "configs"
    return [path for path in (base / name for name in _CONFIG_FILES) if path.is_file()]
