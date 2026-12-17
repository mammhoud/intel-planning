"""uv pip-compile constraints helper for the CTC workspace.

Regenerates the single canonical `constraints.txt` bundle from the shared
pyproject.toml + pinned local optional dependencies. Uses the project's local
`uv` solver configuration (shared with the other operit-custom-platform and structa-lms
workspace packages) so the pin set stays aligned across the monorepo.

Usage:
    uv pip compile --allow-unsafe --generate-hashes --upgrade   \
        --output-file constraints.txt pyproject.toml
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = ROOT / "pyproject.toml"
CONSTRAINTS = ROOT / "constraints.txt"

__all__ = ["compile_constraints"]


def compile_constraints(
    output: Path = CONSTRAINTS,
    pyproject: Path = PYPROJECT,
    upgrade: bool = False,
    generate_hashes: bool = False,
    allow_unsafe: bool = False,
) -> Path:
    """Run `uv pip compile` against the project pyproject and write constraints."""
    cmd = [
        sys.executable, "-m", "uv", "pip", "compile",
        "--allow-unsafe" if allow_unsafe else None,
        "--generate-hashes" if generate_hashes else None,
        "--upgrade" if upgrade else None,
        "--output-file", str(output),
        str(pyproject),
    ]
    cmd = [c for c in cmd if c is not None]
    os.execvp("uv", cmd)
