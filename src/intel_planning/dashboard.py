"""Progress dashboard across all specs.

Renders a summary of every spec under ``docs/plans/specs/`` as JSON, Markdown,
or a self-contained HTML page.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TAG_RE = re.compile(r"\bPL-(\d{3})\b")
DONE_STATUSES = {"done", "added"}


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text())
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def _progress_counts(progress: Path) -> tuple[int, int]:
    """Return (done, total) from the progress table."""
    if not progress.is_file():
        return 0, 0
    done = 0
    total = 0
    for line in progress.read_text(errors="ignore").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or not TAG_RE.fullmatch(cells[0].strip("`").strip()):
            continue
        total += 1
        status = cells[1].lower() if len(cells) > 1 else ""
        if status in DONE_STATUSES:
            done += 1
    return done, total


def collect(repo_root: str | Path = ".") -> list[dict[str, Any]]:
    """Collect dashboard rows for every spec directory."""
    root = Path(repo_root).resolve()
    specs_dir = root / "docs" / "plans" / "specs"
    if not specs_dir.is_dir():
        return []

    rows: list[dict[str, Any]] = []
    for spec in sorted(p for p in specs_dir.iterdir() if p.is_dir()):
        if spec.name.startswith("_"):
            continue
        meta = _read_json(spec / "meta.json")
        gates = meta.get("gates") or {}
        passed = sum(1 for v in gates.values() if v is True)
        done, total = _progress_counts(spec / "progress.md")
        rows.append(
            {
                "feature": meta.get("feature", spec.name),
                "name": meta.get("name", spec.name),
                "state": meta.get("state", "unknown"),
                "profile": meta.get("profile", ""),
                "gates_passed": passed,
                "gates_total": len(gates),
                "tags_done": done,
                "tags_total": total,
                "percent": round((done / total) * 100) if total else 0,
                "path": str(spec.relative_to(root)),
            }
        )
    return rows


def render_json(rows: list[dict[str, Any]]) -> str:
    return json.dumps({"specs": rows, "count": len(rows)}, indent=2)


def render_markdown(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# Intel Planning — Progress Dashboard",
        "",
        f"Specs: {len(rows)}",
        "",
        "| Feature | State | Gates | Tags | Progress |",
        "|---------|-------|-------|------|----------|",
    ]
    for r in rows:
        lines.append(
            f"| {r['name']} (`{r['feature']}`) | {r['state']} | "
            f"{r['gates_passed']}/{r['gates_total']} | "
            f"{r['tags_done']}/{r['tags_total']} | {r['percent']}% |"
        )
    return "\n".join(lines) + "\n"


def render_html(rows: list[dict[str, Any]]) -> str:
    """Render portfolio rows through the full single-file visual report."""
    from .visual_report import render_report
    return render_report({
        "project": {"name": "Intel Planning Portfolio"},
        "summary": {"description": "Progress dashboard across discovered specification folders."},
        "specs": rows,
    })

def build(repo_root: str | Path = ".", fmt: str = "md") -> str:
    """Build the dashboard in the requested format."""
    rows = collect(repo_root)
    if fmt == "json":
        return render_json(rows)
    if fmt == "html":
        return render_html(rows)
    return render_markdown(rows)


__all__ = ["collect", "render_json", "render_markdown", "render_html", "build"]
