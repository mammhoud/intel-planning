"""Bounded skill discovery and explainable token-overlap ranking."""
from pathlib import Path
import re


def discover_skills(roots: list[str | Path], query: str = "") -> list[dict]:
    """Find SKILL.md files beneath explicit roots and rank by query token overlap.

    This heuristic is not a quality or correctness rating. Parent directories and
    home-directory skill locations are not searched unless explicitly supplied.
    """
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    results, seen = [], set()
    for root_value in roots:
        root = Path(root_value).expanduser().resolve()
        if not root.is_dir():
            continue
        for path in root.rglob("SKILL.md"):
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            content = path.read_text(encoding="utf-8", errors="replace")
            tokens = set(re.findall(r"[a-z0-9]+", (path.parent.name + " " + content).lower()))
            matches = sorted(terms & tokens)
            results.append({"path": str(path), "name": path.parent.name,
                            "score": round(len(matches) / max(len(terms), 1), 3),
                            "matched_terms": matches,
                            "evidence": "name and SKILL.md token overlap"})
    return sorted(results, key=lambda item: (-item["score"], item["name"]))
