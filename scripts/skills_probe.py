#!/usr/bin/env python3
"""skills_probe.py — Discover relevant installed skills via find-skills + installed scan.

Scans ~/.agents/skills/ and evaluates each skill against the feature domain.
Writes skills-used.md with active/disabled/recommended state per skill.

Read-only: never installs or edits skills.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import (  # noqa: E402
    find_skills_installed, load_config, SKILL_DIR,
)


# Domain keywords mapped to skill name substrings (heuristic relevance)
DOMAIN_KEYWORDS = {
    "docs": ["documentation", "writing", "process-docs", "writing-guidelines",
             "web-design-guidelines", "better-accessibility", "content-strategy",
             "content-production", "support-docs", "api-design-principles",
             "deployment-documentation"],
    "planning": ["planning", "roadmap-planning", "mvp-scoping", "prd-writing",
                 "launch-strategy", "market-research", "competitive-analysis"],
    "agents": ["writing-for-agents", "find-skills", "spec-plan-docs", "skill-creator",
               "enhance-prompt", "gpt-taste", "ui-ux-pro-max"],
    "code-review": ["code-review", "security-review", "systematic-debugging",
                    "rust-patterns", "django-patterns", "python-performance-optimization"],
    "mcp": ["mcp-builder", "mcp-cli", "context7", "graphify", "azure-messaging"],
    "frontend": ["shadcn-ui", "tailwind-design-system", "minimalist-ui",
                 "industrial-brutalist-ui", "stitch-design-taste", "design-taste-frontend",
                 "frontend-design", "redesign-existing-projects", "image-to-code",
                 "imagegen-frontend-web", "imagegen-frontend-mobile", "gsap-core",
                 "bang-motion", "animate", "slides", "brandkit", "high-end-visual-design"],
    "backend": ["django-patterns", "frappe-core", "frappe-core-database",
                "frappe-impl-controllers", "wagtail-field-customizer",
                "python-appservice-deploy", "python-observability",
                "python-performance-optimization"],
    "devops": ["cicd-setup", "devops-deployment", "docker-compose", "multi-stage-dockerfile",
               "reverse-proxy", "ssl-tls-management", "azure-deploy", "azure-prepare",
               "azure-validate", "azure-upgrade", "azure-compute", "azure-kubernetes",
               "azure-storage", "azure-messaging", "azure-ai", "azure-aigateway"],
    "data": ["explore-data", "data-room", "surrealql", "surrealdb-cli", "surrealql-functions",
             "surrealql-performance", "azure-kusto"],
    "testing": ["playwright-best-practices", "react-testing", "webapp-testing",
                "tdd", "vercel-react-best-practices"],
    "sales": ["cold-outreach", "sales-script", "sourcing-outreach", "partnership-outreach",
              "earned-media-outreach", "fundraising-email", "pitch-deck", "investor-research",
              "crm", "lead-scoring"],
    "content": ["content-creator", "content-production", "content-strategy", "social",
                "social-content", "emails", "email-marketing", "copywriting",
                "founder-thought-leadership", "board-update", "proposal-generation",
                "job-description", "terms-of-service", "privacy-policy", "contract-review"],
}


def skill_domain_relevance(skill_name: str, feature_domain: str | None) -> float:
    """Return a relevance score 0.0-1.0 for a skill given a feature domain."""
    if not feature_domain:
        return 0.5  # neutral
    name_lower = skill_name.lower()
    domains = [d.strip() for d in feature_domain.split(",")]
    best = 0.0
    for dom in domains:
        dom_key = dom.strip().lower()
        keywords = DOMAIN_KEYWORDS.get(dom_key, [])
        for kw in keywords:
            if kw in name_lower:
                best = max(best, 0.9)
        # fuzzy match: domain word in skill name
        if dom_key in name_lower:
            best = max(best, 0.8)
    return best


def is_referenced_in_project_configs(skill_name: str, repo_root: Path) -> bool:
    """Check if a skill name is referenced in project config files."""
    config_files = [
        repo_root / "skills-lock.json",
        repo_root / "opencode.json",
        repo_root / "opencode.jsonc",
        repo_root / ".opencode" / "skills",
    ]
    for cf in config_files:
        if cf.is_file():
            try:
                text = cf.read_text()
                if skill_name in text:
                    return True
            except OSError:
                pass
        if cf.is_dir():
            # scan .opencode/skills/ for the skill dir
            for child in cf.iterdir():
                if child.is_dir() and child.name == skill_name:
                    return True
    return False


def read_skill_summary(skill_dir: Path) -> dict:
    """Read a skill's SKILL.md and extract name/domain summary."""
    skill_md = skill_dir / "SKILL.md"
    name = skill_dir.name
    description = ""
    purpose = ""
    if skill_md.is_file():
        # Read only a bounded metadata window; load full skill bodies only when needed.
        lines = skill_md.read_text(encoding="utf-8", errors="replace").splitlines()[:80]
        for i, line in enumerate(lines):
            if line.startswith("# ") and i > 0:
                description = line[2:].strip()
                break
        # Look for "Purpose" section
        for i, line in enumerate(lines):
            if line.strip() == "## Purpose":
                # grab next non-empty lines
                purpose_lines = []
                for j in range(i + 1, min(i + 6, len(lines))):
                    if lines[j].strip():
                        purpose_lines.append(lines[j].strip())
                    else:
                        break
                purpose = " ".join(purpose_lines)
                break
    return {
        "name": name,
        "path": str(skill_dir),
        "description": description,
        "purpose": purpose,
        "skill_md_exists": skill_md.is_file(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe installed skills for relevance to a feature")
    parser.add_argument("--feature", required=True, help="Feature slug (e.g. docs-reorg)")
    parser.add_argument("--name", help="Feature name (human readable)")
    parser.add_argument("--domain", help="Comma-separated domains (docs, planning, agents, ...)")
    parser.add_argument("--repo-root", default=".", help="Repository root")
    parser.add_argument("--output", default="skills-used.md",
                        help="Output path for skills-used.md (relative to spec dir)")
    parser.add_argument("--skills-dir", default=None,
                        help="Override installed skills directory")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    skills_dir = Path(args.skills_dir) if args.skills_dir else None
    installed = find_skills_installed(skills_dir)

    lines: list[str] = []
    lines.append(f"# Skills Used — {args.feature}")
    lines.append("")
    lines.append(f"Feature: {args.name or args.feature}")
    lines.append(f"Domain: {args.domain or '(not specified)'}")
    lines.append("")
    lines.append("## Skill Activation Rules")
    lines.append("")
    lines.append("- **Active**: installed AND domain matches feature AND referenced in project config")
    lines.append("- **Disabled**: installed but not referenced in project config OR domain does not match")
    lines.append("- **Discovery keywords**: search hints only; not proof that a skill exists or is installable")
    lines.append("")
    lines.append("## Installed Skills Evaluation")
    lines.append("")
    lines.append("| Skill | Relevance | State | Reason | Project Config Ref |")
    lines.append("|-------|-----------|-------|--------|-------------------|")

    active_skills: list[dict] = []
    disabled_skills: list[dict] = []
    recommended_skills: list[dict] = []

    for skill_dir in installed:
        info = read_skill_summary(skill_dir)
        name = info["name"]
        relevance = skill_domain_relevance(name, args.domain)
        in_config = is_referenced_in_project_configs(name, repo_root)

        if relevance >= 0.8 and in_config:
            state = "active"
            reason = "installed + domain match + config reference"
            active_skills.append(info)
        elif relevance >= 0.5 and not in_config:
            state = "disabled"
            reason = "installed but not in project config (or weak domain match)"
            disabled_skills.append(info)
        else:
            state = "disabled"
            reason = "installed but domain does not match feature"
            disabled_skills.append(info)

        rel_str = f"{relevance:.2f}"
        cfg_str = "yes" if in_config else "no"
        lines.append(f"| {name} | {rel_str} | {state} | {reason} | {cfg_str} |")

    # Recommended skills (not installed but relevant)
    lines.append("")
    lines.append("## Capability discovery keywords (not verified package IDs)")
    lines.append("")
    lines.append("Use these terms to search for skills; verify the exact repository and skill identifier before installation.")
    lines.append("No installation command is generated from keyword matches.")
    lines.append("")

    # Build a set of installed names for quick lookup
    installed_names = {s.name for s in installed}
    # Candidate recommended skills based on domain
    candidate_recommendations: list[str] = []
    if args.domain:
        for dom in [d.strip() for d in args.domain.split(",")]:
            for kw in DOMAIN_KEYWORDS.get(dom.lower(), []):
                if kw not in installed_names and kw not in candidate_recommendations:
                    candidate_recommendations.append(kw)

    if candidate_recommendations:
        lines.append("| Search keyword | Domain match | Next step |")
        lines.append("|---|---|---|")
        for skill_name in candidate_recommendations[:10]:
            lines.append(f"| {skill_name} | domain match | `npx skills add <owner/repo@{skill_name}` |")
    else:
        lines.append("(no specific recommendations based on domain)")

    # Active skills mapping
    lines.append("")
    lines.append("## Active Skills → Task Mapping")
    lines.append("")
    if active_skills:
        lines.append("| Skill | Mapped PL-### Tasks |")
        lines.append("|-------|---------------------|")
        for s in active_skills:
            lines.append(f"| {s['name']} | (map during PLAN step) |")
    else:
        lines.append("(no active skills — all installed skills are disabled for this feature)")

    # Disabled skills detail
    lines.append("")
    lines.append("## Disabled Skills (installed, not active)")
    lines.append("")
    if disabled_skills:
        lines.append("| Skill | Reason |")
        lines.append("|-------|--------|")
        for s in disabled_skills:
            lines.append(f"| {s['name']} | not referenced in project config / weak domain match |")
    else:
        lines.append("(none)")

    lines.append("")
    lines.append("## Summary")
    lines.append(f"- Installed skills scanned: {len(installed)}")
    lines.append(f"- Active: {len(active_skills)}")
    lines.append(f"- Disabled: {len(disabled_skills)}")
    lines.append(f"- Capability search keywords: {len(candidate_recommendations)}")

    output = Path(args.output)
    # If output is relative and we're inside a spec dir, write there
    if not output.is_absolute():
        # Try to write next to the script's parent spec context
        output = Path.cwd() / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n")
    print(f"Wrote skills-used.md to {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
