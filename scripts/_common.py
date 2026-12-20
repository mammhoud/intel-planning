"""Shared constants and discovery helpers for Intel Planning scripts."""
from __future__ import annotations
import json
import subprocess
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
REFERENCES_DIR = SKILL_DIR / "references"
EXAMPLES_DIR = SKILL_DIR / "examples"
ASSETS_DIR = SKILL_DIR / "assets"
DOCS_ROOT_CANDIDATES = ["docs/plans", "docs/plan", "docs/specs", "docs"]
RESERVED_TAGS = {"PL-000"}
TAG_PREFIX = "PL-"

def find_docs_root(repo_root: Path | str = Path.cwd()) -> Path:
    """Return the first existing docs root candidate under repo_root."""
    root = Path(repo_root).resolve()
    for candidate in DOCS_ROOT_CANDIDATES:
        path = root / candidate
        if path.is_dir():
            return path
    return root / "docs"

def spec_root(repo_root: Path | str = Path.cwd(), feature: str | None = None) -> Path:
    """Return the spec root directory, optionally for a feature slug."""
    root = find_docs_root(repo_root)
    return root / "specs" / feature if feature else root / "specs"

def load_config(repo_root: Path | str = Path.cwd()) -> dict[str, Any]:
    """Load optional .spec-plan.json config from repo root."""
    path = Path(repo_root).resolve() / ".spec-plan.json"
    if path.is_file():
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}
    return {}

def run_cmd(cmd: list[str], cwd: Path | str | None = None) -> subprocess.CompletedProcess:
    """Run a command and return its result, including a safe missing-command result."""
    try:
        return subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, check=False)
    except OSError as exc:
        return subprocess.CompletedProcess(cmd, 127, "", str(exc))

def git_status(repo_root: Path | str = Path.cwd()) -> str:
    """Return git status short output, or empty string if unavailable."""
    return run_cmd(["git", "status", "--short"], cwd=repo_root).stdout.strip()

def git_log(repo_root: Path | str = Path.cwd(), n: int = 5) -> str:
    """Return recent git log, or empty string if unavailable."""
    return run_cmd(["git", "log", "--oneline", f"-{n}"], cwd=repo_root).stdout.strip()

def rg_search(pattern: str, path: Path | str = None, include: str = None) -> str:
    """Run ripgrep search and return stdout or an empty string."""
    cmd = ["rg", pattern]
    if include:
        cmd.extend(["-g", include])
    if path:
        cmd.append(str(path))
    return run_cmd(cmd).stdout.strip()

def find_agents_md(repo_root: Path | str = Path.cwd()) -> list[Path]:
    """Find instruction files while skipping generated and vendor trees."""
    root = Path(repo_root).resolve()
    ignored = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}
    return sorted({p for name in ("AGENTS.md", "CLAUDE.md") for p in root.rglob(name) if not any(part in ignored for part in p.parts)})

def find_skills_installed(skills_dir: Path | str = None) -> list[Path]:
    """List skills below an explicit root, also accepting a root containing SKILL.md.

    This supports both a skills collection directory and one direct skill directory.
    It never crawls parent directories or assumes that a parent belongs to the workspace.
    """
    root = Path(skills_dir).expanduser() if skills_dir is not None else Path.home() / ".agents" / "skills"
    if not root.is_dir():
        return []
    candidates = [root] if (root / "SKILL.md").is_file() else []
    candidates.extend(child for child in root.iterdir() if child.is_dir() and (child / "SKILL.md").is_file())
    return sorted({path.resolve() for path in candidates})

__all__ = ["SKILL_DIR", "SCRIPTS_DIR", "REFERENCES_DIR", "EXAMPLES_DIR", "ASSETS_DIR", "DOCS_ROOT_CANDIDATES", "RESERVED_TAGS", "TAG_PREFIX", "find_docs_root", "spec_root", "load_config", "run_cmd", "git_status", "git_log", "rg_search", "find_agents_md", "find_skills_installed"]