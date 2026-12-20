"""Shared constants and discovery helpers for spec-plan-docs scripts."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

# Base directory of this skill (scripts/ is a child)
SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
REFERENCES_DIR = SKILL_DIR / "references"
EXAMPLES_DIR = SKILL_DIR / "examples"
ASSETS_DIR = SKILL_DIR / "assets"

# Default docs root candidates (in priority order)
DOCS_ROOT_CANDIDATES = [
    "docs/plans",
    "docs/plan",
    "docs/specs",
    "docs",
]

# Reserved PL-000 tag is plan-level only
RESERVED_TAGS = {"PL-000"}

# Default tag prefix
TAG_PREFIX = "PL-"


def find_docs_root(repo_root: Path | str = Path.cwd()) -> Path:
    """Return the first existing docs root candidate under repo_root."""
    root = Path(repo_root).resolve()
    for cand in DOCS_ROOT_CANDIDATES:
        p = root / cand
        if p.is_dir():
            return p
    # Fall back to docs/ if none of the candidates exist
    return root / "docs"


def spec_root(repo_root: Path | str = Path.cwd(), feature: str | None = None) -> Path:
    """Return the spec root directory, optionally for a feature slug."""
    root = find_docs_root(repo_root)
    if feature:
        return root / "specs" / feature
    return root / "specs"


def load_config(repo_root: Path | str = Path.cwd()) -> Dict[str, Any]:
    """Load optional .spec-plan.json config from repo root."""
    cfg = Path(repo_root).resolve() / ".spec-plan.json"
    if cfg.is_file():
        try:
            return json.loads(cfg.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def run_cmd(cmd: List[str], cwd: Path | str = None) -> subprocess.CompletedProcess:
    """Run a command and return the CompletedProcess (never raise)."""
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None,
                          capture_output=True, text=True)


def git_status(repo_root: Path | str = Path.cwd()) -> str:
    """Return git status short output, or empty string if not a repo."""
    r = run_cmd(["git", "status", "--short"], cwd=repo_root)
    return r.stdout.strip()


def git_log(repo_root: Path | str = Path.cwd(), n: int = 5) -> str:
    """Return recent git log, or empty string if not a repo."""
    r = run_cmd(["git", "log", "--oneline", f"-{n}"], cwd=repo_root)
    return r.stdout.strip()


def rg_search(pattern: str, path: Path | str = None, include: str = None) -> str:
    """Run ripgrep search, return stdout or empty string."""
    cmd = ["rg", pattern]
    if include:
        cmd.extend(["-g", include])
    if path:
        cmd.append(str(path))
    r = run_cmd(cmd)
    return r.stdout.strip()


def find_agents_md(repo_root: Path | str = Path.cwd()) -> List[Path]:
    """Find all AGENTS.md / CLAUDE.md files under repo_root (excluding node_modules)."""
    root = Path(repo_root).resolve()
    found: List[Path] = []
    for p in root.rglob("AGENTS.md"):
        if "node_modules" in p.parts or ".git" in p.parts:
            continue
        found.append(p)
    for p in root.rglob("CLAUDE.md"):
        if "node_modules" in p.parts or ".git" in p.parts:
            continue
        found.append(p)
    return sorted(found)


def find_skills_installed(skills_dir: Path | str = None) -> List[Path]:
    """List installed skill directories under ~/.agents/skills/."""
    if skills_dir is None:
        skills_dir = Path.home() / ".agents" / "skills"
    else:
        skills_dir = Path(skills_dir)
    if not skills_dir.is_dir():
        return []
    return sorted([d for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()])


__all__ = [
    "SKILL_DIR", "SCRIPTS_DIR", "REFERENCES_DIR", "EXAMPLES_DIR", "ASSETS_DIR",
    "DOCS_ROOT_CANDIDATES", "RESERVED_TAGS", "TAG_PREFIX",
    "find_docs_root", "spec_root", "load_config", "run_cmd",
    "git_status", "git_log", "rg_search", "find_agents_md", "find_skills_installed",
]
