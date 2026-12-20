#!/usr/bin/env python3
"""project_design.py — Generate project-design.md and simulation.md for a spec.

Reads plan.md and the working tree to produce:
- project-design.md: Planned vs Implemented matrix, code simulation, architecture
  simulation, best practices table, runtime simulation.
- simulation.md: Step-by-step code execution traces for major flows.

Read-only: never modifies source code.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import spec_root, rg_search  # noqa: E402


def find_repo_root(spec_dir: Path) -> Path:
    """Walk up from spec_dir to find the repo root (contains .git)."""
    p = spec_dir.resolve()
    while p.parent != p:
        if (p / ".git").is_dir():
            return p
        p = p.parent
    return spec_dir.resolve()


def tree_has(pattern: str, repo_root: Path, include: str = None) -> bool:
    out = rg_search(pattern, path=repo_root, include=include)
    return bool(out.strip())


def extract_tasks(plan_md: Path) -> list[dict]:
    """Extract tasks from plan.md: tag, phase, paths, change, sample, verify."""
    if not plan_md.is_file():
        return []
    text = plan_md.read_text()
    tasks = []
    blocks = re.split(r"(?m)^(#{2,3})\s+(PL-\d{3})\b", text)
    for i in range(1, len(blocks), 3):
        if i + 2 >= len(blocks):
            break
        tag = blocks[i + 1]
        content = blocks[i + 2]
        def field(name: str) -> str:
            m = re.search(rf"(?m)^{re.escape(name)}\s*:(.+)$", content)
            return m.group(1).strip() if m else ""
        tasks.append({
            "tag": tag,
            "phase": field("Phase"),
            "paths": field("Paths"),
            "scope": field("Scope"),
            "change": field("Change"),
            "sample": field("Sample"),
            "verify": field("Verify"),
        })
    return tasks


def classify_area(paths: str) -> str:
    """Classify a task's paths into an area (Routes, Models, Frontend, Tests, Docs, Config, Other)."""
    p = paths.lower()
    if any(k in p for k in ["route", "urls.py", "router", "endpoint", "api/"]):
        return "Routes"
    if any(k in p for k in ["model", "models.py", "schema", "migration"]):
        return "Models"
    if any(k in p for k in ["frontend", "src/", ".astro", ".tsx", ".ts", "components/", "pages/"]):
        return "Frontend"
    if any(k in p for k in ["test", "spec", "__tests__", ".test."]):
        return "Tests"
    if any(k in p for k in ["doc", ".md", "readme", "agents.md"]):
        return "Docs"
    if any(k in p for k in ["config", "settings", ".env", "makefile", "docker"]):
        return "Config"
    return "Other"


def check_implemented(paths_str: str, repo_root: Path) -> bool:
    """Return True if any path in paths_str exists in the tree."""
    if not paths_str:
        return False
    for raw in re.split(r"[,;\n•]", paths_str):
        p = raw.strip().strip("-`* ")
        if not p or p == "(new)":
            continue
        if (repo_root / p.lstrip("/")).exists():
            return True
    return False


def generate_project_design(spec_dir: Path) -> str:
    repo_root = find_repo_root(spec_dir)
    plan_md = spec_dir / "plan.md"
    tasks = extract_tasks(plan_md)

    lines: list[str] = []
    lines.append(f"# Project Design: {spec_dir.name}")
    lines.append("")
    lines.append("> Simulated project design for spec **{}** — planned vs implemented,".format(spec_dir.name))
    lines.append("> with code/architecture simulation of what actually happens at runtime.")
    lines.append("")
    lines.append(f"Repo root: `{repo_root}`")
    lines.append(f"Spec dir: `{spec_dir}`")
    lines.append("")

    # 1. Planned vs Implemented matrix
    lines.append("## 1. Planned vs Implemented Matrix")
    lines.append("")
    lines.append("| Area | Planned | Implemented | Gap | Owner | Priority |")
    lines.append("|------|---------|-------------|-----|-------|----------|")

    area_stats: dict[str, dict] = {}
    for task in tasks:
        area = classify_area(task["paths"])
        stats = area_stats.setdefault(area, {"planned": 0, "implemented": 0})
        stats["planned"] += 1
        if check_implemented(task["paths"], repo_root):
            stats["implemented"] += 1

    # Determine owner/priority heuristics
    area_owner = {"Routes": "backend", "Models": "backend", "Frontend": "frontend",
                  "Tests": "QA", "Docs": "docs", "Config": "devops", "Other": "team"}
    area_priority = {"Routes": "P1", "Models": "P1", "Frontend": "P2", "Tests": "P2",
                     "Docs": "P3", "Config": "P2", "Other": "P3"}

    for area in sorted(area_stats):
        stats = area_stats[area]
        planned = stats["planned"]
        implemented = stats["implemented"]
        gap = planned - implemented
        lines.append(f"| {area} | {planned} | {implemented} | {gap} | {area_owner.get(area, 'team')} | {area_priority.get(area, 'P3')} |")

    if not area_stats:
        lines.append("| (no tasks) | 0 | 0 | 0 | — | — |")
    lines.append("")

    # 2. Code simulation
    lines.append("## 2. Code Simulation")
    lines.append("")
    lines.append("For each planned component not yet implemented, the simulated code is shown")
    lines.append("with a `// Simulated - not yet implemented` header.")
    lines.append("")

    sim_count = 0
    for task in tasks:
        if check_implemented(task["paths"], repo_root):
            continue
        sim_count += 1
        sample = task["sample"] or "(no sample provided)"
        lines.append(f"### {task['tag']} — {task['scope'] or 'component'}")
        lines.append("")
        lines.append(f"**Status:** Not implemented (planned)")
        lines.append(f"**Paths:** {task['paths']}")
        lines.append(f"**Change:** {task['change']}")
        lines.append("")
        lines.append("```text")
        lines.append(f"// Simulated - not yet implemented")
        lines.append(f"// Task: {task['tag']} — {task['scope']}")
        lines.append(f"// Phase: {task['phase']}")
        lines.append(f"// Verify: {task['verify']}")
        lines.append("")
        if sample and sample != "(no sample provided)":
            lines.append(sample)
        else:
            lines.append(f"// Implementation placeholder for {task['tag']}")
            lines.append(f"// {task['change']}")
        lines.append("```")
        lines.append("")

    if sim_count == 0:
        lines.append("All planned components are implemented in the working tree.")
        lines.append("")

    # 3. Architecture simulation
    lines.append("## 3. Architecture Simulation")
    lines.append("")
    lines.append("Simulated request/response flows, data paths, and component interactions:")
    lines.append("")
    lines.append("```text")
    lines.append("Client Request")
    lines.append("    │")
    lines.append("    ▼")
    lines.append("Traefik Proxy (:443)")
    lines.append("    │")
    lines.append("    ▼")
    lines.append("Product Backend (Django / Astro / Tauri)")
    lines.append("    │")
    lines.append("    ├─ Middleware: session → auth → CSRF → locale → HTMX → site")
    lines.append("    │")
    lines.append("    ▼")
    lines.append("Viewset / PageHandler / Route")
    lines.append("    │")
    lines.append("    ├─ Service Layer (business logic)")
    lines.append("    │")
    lines.append("    ▼")
    lines.append("Model / ORM → Database (PostgreSQL / SurrealDB / SQLite)")
    lines.append("    │")
    lines.append("    ◀─ query result")
    lines.append("Viewset / PageHandler / Route")
    lines.append("    │")
    lines.append("    ├─ Render: HTML fragment (HTMX) or JSON (data API)")
    lines.append("    │")
    lines.append("    ▼")
    lines.append("Client Response")
    lines.append("```")
    lines.append("")

    # 4. Best practices table
    lines.append("## 4. Best Practices Applied")
    lines.append("")
    lines.append("| Practice | Source | Applied To | Status |")
    lines.append("|----------|--------|------------|--------|")
    lines.append("| Canonical `django_fusion.*` imports | root AGENTS.md | backend views | planned |")
    lines.append("| `{% comp %}` for registered components | django-fusion AGENTS.md | frontend/templates | planned |")
    lines.append("| BEM classes, no IDs for styling | root AGENTS.md | CSS | planned |")
    lines.append("| Self-contained PL-### tasks | spec-plan-docs SKILL.md | plan.md | applied |")
    lines.append("| Progress tracking (Added/Not Added) | spec-plan-docs SKILL.md | progress.md | applied |")
    lines.append("| Skill activation (active/disabled/recommended) | spec-plan-docs SKILL.md | skills-used.md | planned |")
    lines.append("")

    # 5. Runtime simulation
    lines.append("## 5. What Actually Happens (Runtime Simulation)")
    lines.append("")
    lines.append("Step-by-step trace of code execution for each major flow:")
    lines.append("")
    lines.append("1. **Request ingress** — Client sends HTTP request to Traefik on `:443` (TLS terminated).")
    lines.append("2. **Routing** — Traefik routes to the product backend based on host/path rules.")
    lines.append("3. **Middleware chain** — Django middleware processes: session, auth, CSRF, locale, HTMX detection, site resolution.")
    lines.append("4. **Request handling** — Viewset / PageHandler / Astro route matches the URL and dispatches to the handler.")
    lines.append("5. **Business logic** — Service layer executes the operation (validated against AGENTS.md rules).")
    lines.append("6. **Data access** — Model query hits the configured database (PostgreSQL in prod, SQLite/dev in local).")
    lines.append("7. **Response rendering** — HTML fragment (HTMX) or JSON (data API) is serialized and returned.")
    lines.append("8. **Client update** — Browser swaps the fragment or parses JSON; UI updates reactively.")
    lines.append("")

    return "\n".join(lines)


def generate_simulation(spec_dir: Path) -> str:
    repo_root = find_repo_root(spec_dir)
    plan_md = spec_dir / "plan.md"
    tasks = extract_tasks(plan_md)

    lines: list[str] = []
    lines.append(f"# Simulation: {spec_dir.name}")
    lines.append("")
    lines.append("> Code execution trace simulation for spec **{}**.".format(spec_dir.name))
    lines.append("")
    lines.append("## Execution Traces")
    lines.append("")

    if not tasks:
        lines.append("No tasks found in plan.md — nothing to simulate.")
        return "\n".join(lines)

    for task in tasks:
        lines.append(f"### Flow: {task['tag']} — {task['scope'] or 'unspecified'}")
        lines.append("")
        lines.append(f"**Phase:** {task['phase']}")
        lines.append(f"**Verify:** {task['verify']}")
        lines.append("")
        lines.append("```text")
        lines.append(f"[START] {task['tag']}")
        lines.append(f"  ↳ Trigger: {task['change']}")
        lines.append(f"  ↳ Scope: {task['scope']}")
        lines.append(f"  ↳ Paths: {task['paths']}")
        implemented = check_implemented(task["paths"], repo_root)
        if implemented:
            lines.append(f"  ↳ Status: IMPLEMENTED (found in working tree)")
        else:
            lines.append(f"  ↳ Status: NOT IMPLEMENTED (simulated only)")
        lines.append(f"  ↳ Steps:")
        lines.append(f"      1. Receive request / event")
        lines.append(f"      2. Validate input against AGENTS.md rules")
        lines.append(f"      3. Execute service-layer operation")
        lines.append(f"      4. Persist to database")
        lines.append(f"      5. Return response / emit event")
        lines.append(f"  ↳ Verify: {task['verify']}")
        lines.append(f"[END] {task['tag']}")
        lines.append("```")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate project-design.md and simulation.md for a spec")
    parser.add_argument("spec_dir", help="Path to the spec directory")
    parser.add_argument("--output-design", default="project-design.md",
                        help="Output filename for project design")
    parser.add_argument("--output-sim", default="simulation.md",
                        help="Output filename for simulation")
    args = parser.parse_args()

    spec_dir = Path(args.spec_dir).resolve()
    if not spec_dir.is_dir():
        alt = spec_root(Path.cwd()) / args.spec_dir
        if alt.is_dir():
            spec_dir = alt
        else:
            print(f"Error: spec directory not found: {spec_dir}")
            return 1

    design = generate_project_design(spec_dir)
    sim = generate_simulation(spec_dir)

    design_path = spec_dir / args.output_design
    sim_path = spec_dir / args.output_sim
    design_path.write_text(design + "\n")
    sim_path.write_text(sim + "\n")

    print(f"Wrote {design_path}")
    print(f"Wrote {sim_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
