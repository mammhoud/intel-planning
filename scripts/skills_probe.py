#!/usr/bin/env python3
"""Bounded installed-skill discovery for Intel Planning.

The report distinguishes installed skills from search keywords. It never
installs skills, invents package identifiers, or reads complete skill bodies.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import find_skills_installed  # noqa: E402

DOMAIN_KEYWORDS = {
    "docs": ["documentation", "writing", "process-docs", "accessibility"],
    "planning": ["planning", "roadmap-planning", "mvp-scoping", "prd-writing"],
    "agents": ["writing-for-agents", "find-skills", "skill-creator"],
    "code-review": ["code-review", "security-review", "systematic-debugging"],
    "mcp": ["mcp-builder", "mcp-cli", "context7"],
    "frontend": ["frontend-design", "tailwind", "shadcn"],
    "backend": ["django-patterns", "python-performance", "observability"],
    "devops": ["cicd", "deployment", "docker"],
    "data": ["data-engineering", "data-analysis", "surrealdb", "sql"],
    "testing": ["testing", "playwright", "vitest", "tdd", "pytest"],
}


def skill_domain_relevance(skill_name: str, feature_domain: str | None) -> float:
    """Return a deterministic name/domain relevance score, not a quality score."""
    if not feature_domain:
        return 0.0
    name = skill_name.lower().replace("_", "-")
    best = 0.0
    for domain in (part.strip().lower() for part in feature_domain.split(",")):
        if not domain:
            continue
        if domain in name:
            best = max(best, 0.9)
        if any(keyword in name for keyword in DOMAIN_KEYWORDS.get(domain, [])):
            best = max(best, 0.85)
    return best


def is_referenced_in_project_configs(skill_name: str, repo_root: Path) -> bool:
    """Check known project skill configuration locations without broad scans."""
    candidates = (
        repo_root / "skills-lock.json",
        repo_root / "opencode.json",
        repo_root / "opencode.jsonc",
        repo_root / ".opencode" / "skills",
    )
    for path in candidates:
        try:
            if path.is_file() and skill_name in path.read_text(encoding="utf-8"):
                return True
            if path.is_dir() and (path / skill_name / "SKILL.md").is_file():
                return True
        except OSError:
            continue
    return False


def read_skill_summary(skill_dir: Path, max_lines: int = 80) -> dict:
    """Read a bounded metadata window from a skill's SKILL.md."""
    path = skill_dir / "SKILL.md"
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[:max_lines]
    except OSError:
        lines = []
    name = skill_dir.name
    description = next(
        (line[2:].strip() for line in lines if line.startswith("# ") and line[2:].strip()),
        "",
    )
    purpose = ""
    for index, line in enumerate(lines):
        if line.strip().lower() in {"## purpose", "## description"}:
            purpose = " ".join(
                value.strip() for value in lines[index + 1:index + 5] if value.strip()
            )[:500]
            break
    return {
        "name": name,
        "path": str(skill_dir),
        "description": description,
        "purpose": purpose,
        "skill_md_exists": path.is_file(),
    }


def main() -> int:
    """Write a compact, evidence-aware skill report."""
    parser = argparse.ArgumentParser(description="Probe installed skills for feature relevance")
    parser.add_argument("--feature", required=True, help="Feature slug")
    parser.add_argument("--name", help="Human-readable feature name")
    parser.add_argument("--domain", help="Comma-separated domains")
    parser.add_argument("--repo-root", default=".", help="Repository root")
    parser.add_argument("--output", default="skills-used.md", help="Output Markdown path")
    parser.add_argument("--skills-dir", help="Explicit installed-skills root")
    parser.add_argument("--limit", type=int, default=5, help="Maximum active skills to list")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    repo_root = Path(args.repo_root).resolve()
    installed = find_skills_installed(args.skills_dir)
    records = []
    for skill_dir in installed:
        info = read_skill_summary(skill_dir)
        relevance = skill_domain_relevance(info["name"], args.domain)
        referenced = is_referenced_in_project_configs(info["name"], repo_root)
        records.append({
            **info,
            "relevance": relevance,
            "referenced": referenced,
            "active": relevance >= 0.8 and referenced,
        })
    records.sort(key=lambda item: (-item["relevance"], item["name"]))
    active = [item for item in records if item["active"]][:args.limit]
    disabled = [item for item in records if not item["active"]]

    keywords = []
    for domain in (part.strip().lower() for part in (args.domain or "").split(",")):
        for keyword in DOMAIN_KEYWORDS.get(domain, []):
            if keyword not in keywords:
                keywords.append(keyword)

    lines = [
        f"# Skills Used — {args.feature}",
        "",
        f"Feature: {args.name or args.feature}",
        f"Domain: {args.domain or '(not specified)'}",
        "",
        "## Cost and scope",
        "",
        f"- Installed skills inspected: {len(records)}.",
        "- Metadata window: at most 80 lines per skill.",
        f"- Active candidates displayed: {len(active)} (limit: {args.limit}).",
        "- No network calls, installs, or full skill-body dumps.",
        "- Relevance is a name/domain heuristic, not a skill quality score.",
        "",
        "## Installed skills",
        "",
        "| Skill | Relevance | State | Config reference |",
        "|---|---:|---|---|",
    ]
    for item in records:
        state = "active" if item["active"] else "disabled"
        configured = "yes" if item["referenced"] else "no"
        lines.append(
            f"| {item['name']} | {item['relevance']:.2f} | {state} | {configured} |"
        )
    lines += ["", "## Active skill mapping", ""]
    if active:
        lines += ["| Skill | Task mapping |", "|---|---|"]
        lines += [
            f"| {item['name']} | Activate only for tasks requiring its capability |"
            for item in active
        ]
    else:
        lines.append("No installed skill met both the relevance and project-config checks.")
    lines += ["", "## Disabled skills", ""]
    lines += [
        f"- {item['name']}: not both domain-matched and referenced by project config."
        for item in disabled[:20]
    ]
    if len(disabled) > 20:
        lines.append(f"- {len(disabled) - 20} additional entries omitted.")
    lines += ["", "## Capability discovery keywords", ""]
    lines.append(
        "Search hints only. Verify the exact repository, owner, license, and skill identifier "
        "before suggesting installation."
    )
    lines.extend(f"- {keyword}" for keyword in keywords[:args.limit])
    if not keywords:
        lines.append("- No domain keywords configured.")
    lines += [
        "",
        "## Summary",
        "",
        f"- Installed: {len(records)}",
        f"- Active: {len(active)}",
        f"- Disabled: {len(disabled)}",
        f"- Search keywords: {min(len(keywords), args.limit)}",
        "",
    ]

    output = Path(args.output)
    if not output.is_absolute():
        output = Path.cwd() / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote skills-used.md to {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
