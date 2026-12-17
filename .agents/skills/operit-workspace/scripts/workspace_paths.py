#!/usr/bin/env python3
"""Resolve and validate the workspace paths the Operit skills point at.

Why this exists
---------------
The Operit skills (operit-backend, operit-docs, operit-doc-authoring,
operit-industrial-ui) describe where code lives. This workspace has been
reorganised several times, and its layout is unusual: the directory the skills
live in is a *partial* checkout (Clients/, docs/, assets/, application/), while a
second, fuller checkout of the same workspace is nested at `projects/` and holds
the products the outer root does not have (libs/, CRM/, POS/, CMS/, platform/).

Consequence: a path written into a skill from memory goes stale silently. The
skill still reads perfectly well while the real directory moved one tree over.
This script is the single source of truth for those paths — skills resolve them
here instead of asserting them, and `check` mode fails when anything drifts.

Modes
-----
    resolve [--json] [--entity NAME]     print the resolved path for each entity
    check [--scope GLOB] [--all]         report entities and skill paths that do not resolve
    emit-reference [--out PATH]          (re)generate references/path-map.md

Exit codes: 0 = everything resolves, 1 = something is missing or stale.

After a rename, edit ENTITIES below (new path first, keep the old as fallback),
then: emit-reference, then check.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys
from datetime import date
from shutil import which

# ---------------------------------------------------------------------------
# Roots
#
# `ROOTS` lists the checkout roots in priority order: the directory the agent is
# working from wins, then the nested copy. A path token is checked against every
# root, so `Clients/platform` resolves even when the outer root lacks it.
# ---------------------------------------------------------------------------

ROOT_MARKERS = (
    "Makefile.deploy",
    "Justfile",
    "nx.json",
    "Clients/structa.cloud",
    "projects/libs/django-fusion",
    "libs/django-fusion",
)

# ---------------------------------------------------------------------------
# The path map. Edit here — and only here — when the tree changes.
#
# `candidates` is ordered canonical-first. The first candidate that exists in any
# ROOT wins, so ordering encodes "root-relative canonical, nested checkout
# fallback". A missing entity is a real signal, reported by `check`.
# ---------------------------------------------------------------------------

ENTITIES: dict[str, dict] = {
    "django-fusion": {
        "purpose": "Shared Django/Wagtail framework library",
        "candidates": ["libs/django-fusion", "projects/libs/django-fusion"],
    },
    "django-fusion-agents": {
        "purpose": "django-fusion scoped agent guidance",
        "candidates": [
            "libs/django-fusion/AGENTS.md",
            "projects/libs/django-fusion/AGENTS.md",
        ],
    },
    "django-fusion-docs": {
        "purpose": "django-fusion package docs (DF-0NN)",
        "candidates": ["libs/django-fusion/docs", "projects/libs/django-fusion/docs"],
    },
    "django-fusion-package": {
        "purpose": "The `django_fusion` importable package root",
        "candidates": [
            "libs/django-fusion/src/django_fusion",
            "projects/libs/django-fusion/src/django_fusion",
        ],
    },
    "docs-root": {
        "purpose": "Docus/Nuxt documentation site root",
        "candidates": ["docs", "projects/docs"],
    },
    "docs-assets": {
        "purpose": "Docs images (previews + screenshots)",
        "candidates": [
            "docs/assets/previews",
            "docs/assets/screenshots",
            "projects/docs/assets/previews",
        ],
    },
    "docs-arabic": {
        "purpose": "Arabic (RTL) content mirror",
        "candidates": ["docs/ar-content", "projects/docs/ar-content"],
    },
    "docs-architecture": {
        "purpose": "Monorepo architecture doc",
        "candidates": [
            "docs/architecture/ARCHITECTURE.md",
            "docs/ARCHITECTURE.md",
            "projects/docs/architecture/ARCHITECTURE.md",
        ],
    },
    "docs-reference": {
        "purpose": "Docs ownership/reference matrix",
        "candidates": ["docs/REFERENCE.md", "projects/docs/REFERENCE.md"],
    },
    "docs-product-operit": {
        "purpose": "Operit product documentation",
        "candidates": [
            "docs/products/operit",
            "docs/operit",
            "projects/docs/products/operit",
        ],
    },
    "product-structa": {
        "purpose": "Structa unified product (marketing/catalog + LMS)",
        "candidates": ["Clients/structa.cloud", "projects/Clients/structa.cloud"],
    },
    "product-structa-backend": {
        "purpose": "Structa unified Django backend",
        "candidates": [
            "Clients/structa.cloud/backend",
            "projects/Clients/structa.cloud/backend",
        ],
    },
    "product-structa-styles": {
        "purpose": "Structa unified frontend design tokens",
        "candidates": [
            "Clients/structa.cloud/frontend/src/styles/globals.css",
            "projects/Clients/structa.cloud/frontend/src/styles/globals.css",
        ],
    },
    "product-ctc": {
        "purpose": "CTC Research standalone site",
        "candidates": [
            "docs/structa/client/ctc-research",
            "Clients/ctc-research",
            "projects/Clients/ctc-research",
        ],
    },
    "product-ctc-styles": {
        "purpose": "CTC Research design tokens (canonical Swiss Industrial Print source)",
        "candidates": [
            "docs/structa/client/ctc-research",
            "Clients/ctc-research/frontend/src/styles/globals.css",
            "projects/Clients/ctc-research/frontend/src/styles/globals.css",
        ],
    },
    "product-ctc-blocks": {
        "purpose": "CTC Research Astro page blocks",
        "candidates": [
            "docs/structa/client/ctc-research",
            "Clients/ctc-research/frontend/src/components/blocks",
            "projects/Clients/ctc-research/frontend/src/components/blocks",
        ],
    },
    "product-platform": {
        "purpose": "Structa Dev multi-tenant platform",
        "candidates": ["platform", "Clients/platform", "projects/Clients/platform"],
    },
    "product-operit-crm": {
        "purpose": "Operit CRM + social scheduling",
        "candidates": ["CRM", "projects/CRM"],
    },
    "product-operit-crm-styles": {
        "purpose": "Operit CRM frontend design tokens",
        "candidates": [
            "CRM/frontend/src/styles/globals.css",
            "projects/CRM/frontend/src/styles/globals.css",
        ],
    },
    "product-operit-pos": {
        "purpose": "Operit POS family",
        "candidates": ["POS", "projects/POS"],
    },
    "traefik-dynamic": {
        "purpose": "Traefik dynamic router configs",
        "candidates": [
            "application/proxy/configs/traefik/dynamic",
            "projects/application/proxy/configs/traefik/dynamic",
        ],
    },
    "notes": {
        "purpose": "PlanInc notes tree",
        "candidates": ["Notes", "projects/Notes"],
    },
    "nested-checkout": {
        "purpose": "The second (fuller) checkout nested under the working root",
        "candidates": ["."],
    },
}

# Root-level directories that may start a path token in a skill file. Anything
# matching `<one of these>/<rest>` is treated as a claim about the tree and gets
# existence-checked. Keep in sync with ENTITIES' first candidate segments.
ROOT_SEGMENTS = (
    "Clients",
    "CMS",
    "POS",
    "CRM",
    "PlanInc",
    "Notes",
    "application",
    "assets",
    "docs",
    "libs",
    "projects",
    "scripts",
    "tests",
    "webpack",
)

# Tokens that are not filesystem claims. `application/json` etc. share a root
# segment with `application/proxy/...`, so MIME types must be filtered
# explicitly or every skill referencing HTTP headers reports a false stale path.
NON_PATH_TOKENS = {
    "application/json",
    "application/xml",
    "application/javascript",
    "application/octet-stream",
    "application/pdf",
    "application/x-msdownload",
    "text/html",
    "text/plain",
    "text/css",
    "image/png",
    "image/jpeg",
    "image/svg",
    "image/webp",
    "multipart/form-data",
}

# App-layout and other prose that must not be read as a path.
PROSE_TOKENS = {
    "models/services/handlers/api",
    "src/styles",
    "frontend/src",
    "and/or",
    "http/",
    "https/",
    "i/o",
}

TOKEN_RE = re.compile(r"(?<![\w`/*.-])((?:%s)/[\w./-]+)" % "|".join(ROOT_SEGMENTS))

# A line talking about a path that no longer exists is not claiming it exists.
# Without this, documenting "X moved" would itself be reported stale.
LEGACY_MARKERS = (
    "legacy",
    "no longer",
    "not current",
    "historically",
    "retired",
    "renamed",
    "did not",
    "does not exist",
)

# Files produced by emit-reference: their fallback column lists paths that may
# legitimately not exist, and the file is regenerated from ENTITIES anyway.
GENERATED_MARKER = "Generated by scripts/workspace_paths.py"

GENERATED_HEADER = (
    "<!-- Generated by scripts/workspace_paths.py — do not edit by hand. -->\n"
    "<!-- Refresh with: python3 scripts/workspace_paths.py emit-reference -->\n"
)


# ---------------------------------------------------------------------------
# Root discovery
# ---------------------------------------------------------------------------


def find_root(start: str | None = None) -> str:
    """Walk up from `start` until a directory looks like a workspace root."""
    here = os.path.abspath(start or os.getcwd())
    for candidate in [here, *iter_parents(here)]:
        if os.path.isdir(candidate) and score_root(candidate) >= 2:
            return candidate
    return here


def score_root(path: str) -> int:
    return sum(1 for marker in ROOT_MARKERS if os.path.exists(os.path.join(path, marker)))


def iter_parents(path: str):
    parent = os.path.dirname(path)
    while parent and parent != path:
        yield parent
        path, parent = parent, os.path.dirname(parent)


def discover_roots(root: str) -> list[str]:
    """The working root plus any nested checkout, in priority order."""
    roots = [root]
    nested = os.path.join(root, "projects")
    if os.path.isdir(nested) and score_root(nested) >= 2:
        roots.append(nested)
    return roots


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------


def resolve(root: str, name: str, roots: list[str] | None = None) -> str | None:
    """First existing candidate, searched across every root in priority order.

    Returns the path *relative to the working root*, so a match in the nested
    checkout is reported as `projects/libs/django-fusion` — a path you can
    actually type — rather than the bare `libs/django-fusion`, which does not
    exist from where you are standing.
    """
    roots = roots or discover_roots(root)
    entry = ENTITIES[name]
    for candidate in entry["candidates"]:
        for base in roots:
            if os.path.exists(os.path.join(base, candidate)):
                rel_base = os.path.relpath(base, root)
                if rel_base == ".":
                    return candidate
                return f"{rel_base}/{candidate}"
    return None


def resolve_all(root: str) -> tuple[dict[str, str | None], list[str]]:
    roots = discover_roots(root)
    return {name: resolve(root, name, roots) for name in ENTITIES}, roots


# ---------------------------------------------------------------------------
# check mode: read skill files and verify every path claim
# ---------------------------------------------------------------------------


def iter_markdown(skills_dir: str):
    for dirpath, dirnames, filenames in os.walk(skills_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in {"node_modules", ".git"})
        for filename in sorted(filenames):
            if filename.endswith(".md"):
                yield os.path.join(dirpath, filename)


def is_generated(text: str) -> bool:
    """True for files this script itself produced (skip: regenerated by design)."""
    return GENERATED_MARKER in text[:600]


def extract_path_tokens(text: str) -> list[str]:
    """Pull `repo-relative/path/...` claims out of markdown.

    Only tokens whose first segment is a real root-level directory count, which
    keeps app-layout prose (`models/services/handlers/api`), URLs, and MIME types
    (`application/json`) out of the audit. Lines describing a path as legacy are
    skipped: the check catches paths presented as current, not paths being
    documented as gone.
    """
    found: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        lowered = line.lower()
        if any(marker in lowered for marker in LEGACY_MARKERS):
            continue
        for match in TOKEN_RE.finditer(line):
            token = match.group(1).rstrip(".,;:)")
            if token in PROSE_TOKENS or token in NON_PATH_TOKENS:
                continue
            if "://" in token:
                continue
            found.append(token)
    return found


def token_exists(roots: list[str], skill_file: str, token: str) -> bool:
    """Resolve a token against the skill's own directory, then each workspace root.

    A token like `scripts/build.sh` inside a skill almost always means that
    skill's own `scripts/build.sh`, not a workspace-level one. Trying local
    bases first keeps third-party skills (full of illustrative example paths like
    `tests/checkout.spec.ts`) out of the report without hiding real drift.
    """
    local_base = os.path.dirname(os.path.abspath(skill_file))
    bases = [local_base, os.path.dirname(local_base), *roots]
    for base in bases:
        if os.path.exists(os.path.join(base, token)):
            return True
    return False


def check(root: str, skills_dir: str, verbose: bool = False, scope: str = "operit-*") -> int:
    problems: list[str] = []
    resolved, roots = resolve_all(root)

    print(f"workspace root: {root}")
    for extra in roots[1:]:
        print(f"nested checkout: {extra}")
    print(f"skills dir:     {skills_dir}")
    print(f"scope:          {scope}")
    print()

    print("== entities ==")
    for name, path in resolved.items():
        status = "ok " if path else "MISSING"
        print(f"  [{status}] {name:<28} {path or ENTITIES[name]['candidates'][0]}")
        if not path:
            problems.append(
                f"entity '{name}' did not resolve (tried {', '.join(ENTITIES[name]['candidates'])})"
            )
    print()

    print("== skill path claims ==")
    skill_files = []
    for path in iter_markdown(skills_dir) if os.path.isdir(skills_dir) else []:
        rel = os.path.relpath(path, skills_dir)
        top = rel.split(os.sep)[0]
        if scope != "*" and not fnmatch.fnmatch(top, scope):
            continue
        skill_files.append((rel, path))
    if not skill_files:
        print(f"  (no markdown matched scope under {skills_dir})")

    for rel, path in skill_files:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        if is_generated(text):
            if verbose:
                print(f"  [skip]  {rel} (generated file)")
            continue
        tokens = extract_path_tokens(text)
        stale = [t for t in tokens if not token_exists(roots, path, t)]
        if stale:
            print(f"  [STALE] {rel}")
            for token in sorted(set(stale)):
                print(f"           {token}")
                problems.append(f"{rel}: stale path '{token}'")
        elif verbose:
            print(f"  [ok]    {rel} ({len(tokens)} path claims)")

    print()
    if problems:
        print(f"FAIL — {len(problems)} problem(s):")
        for problem in problems:
            print(f"  - {problem}")
        print(
            "\nFix by editing ENTITIES in scripts/workspace_paths.py (for an entity)\n"
            "or the skill file that carries the stale literal path."
        )
        return 1
    print("PASS — every entity and every path claim in scope resolves.")
    return 0


# ---------------------------------------------------------------------------
# emit-reference: regenerate the human-readable map
# ---------------------------------------------------------------------------


def emit_reference(root: str, out_path: str) -> int:
    resolved, roots = resolve_all(root)
    nested_note = (
        f"with fallbacks resolved against the nested checkout at `{roots[1]}`"
        if len(roots) > 1
        else "no nested checkout present"
    )
    lines = [
        "# Workspace Path Map",
        "",
        "Canonical, machine-checked locations for the paths the Operit skills",
        "reference. Resolve them at runtime with `scripts/workspace_paths.py`",
        "instead of hardcoding them.",
        "",
        f"Verified against the checkout at `{root}` on {date.today().isoformat()}",
        f"{nested_note}.",
        "",
        "| Entity | Purpose | Resolved path | Fallbacks tried |",
        "| --- | --- | --- | --- |",
    ]
    for name, entry in ENTITIES.items():
        resolved_path = resolved.get(name)
        fallbacks = " · ".join(f"`{c}`" for c in entry["candidates"][1:]) or "—"
        cell = (
            f"`{resolved_path}`" if resolved_path else f"**unresolved** `{entry['candidates'][0]}`"
        )
        lines.append(f"| `{name}` | {entry['purpose']} | {cell} | {fallbacks} |")

    lines += [
        "",
        "## Layout note",
        "",
        "The directory this resolver lives in is a *partial* checkout; a second,",
        "fuller checkout of the same workspace is nested at `projects/`. That is",
        "normal, not a mistake: every candidate is searched in the working root",
        "first and the nested checkout second, so `CRM/`, `POS/`, `libs/` and",
        "`Clients/platform` resolve even though the outer root does not contain",
        "them.",
        "",
        "## Updating after a directory rename",
        "",
        "1. Edit the `ENTITIES` table in `scripts/workspace_paths.py`: put the new",
        "   path first in `candidates`, keep the old one as a fallback.",
        "2. `python3 scripts/workspace_paths.py emit-reference` to refresh this file.",
        "3. `python3 scripts/workspace_paths.py check` to fail if any skill still",
        "   hardcodes the old literal path.",
        "",
        "## Notes",
        "",
        f"- `rg` is not installed in this environment (`{'not on PATH' if not which('rg') else 'available'}`), so skills",
        "  must fall back to `grep -r` for codebase search.",
        "- There is no root `Makefile` in the working root; the command layer is",
        "  `Justfile` delegating to `Makefile.deploy`.",
        "",
    ]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(GENERATED_HEADER + "\n".join(lines) + "\n")
    print(f"wrote {out_path}")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", help="workspace root (auto-detected by walking up)")
    parser.add_argument("--skills", help="skills directory (default: <root>/.agents/skills)")
    sub = parser.add_subparsers(dest="mode", required=True)

    resolve_cmd = sub.add_parser("resolve", help="print resolved paths")
    resolve_cmd.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    resolve_cmd.add_argument("--entity", help="resolve a single entity")

    check_cmd = sub.add_parser("check", help="verify entities and every skill path claim")
    check_cmd.add_argument("-v", "--verbose", action="store_true")
    check_cmd.add_argument(
        "--scope",
        default="operit-*",
        help="limit the skill audit to a glob on the top-level skill directory "
        "(default: operit-*; use '*' to audit every installed skill)",
    )
    check_cmd.add_argument("--all", action="store_true", help="audit every installed skill")

    emit_cmd = sub.add_parser("emit-reference", help="regenerate references/path-map.md")
    emit_cmd.add_argument("--out", help="output path (default: references/path-map.md beside this script)")

    args = parser.parse_args(argv)

    root = os.path.abspath(args.root) if args.root else find_root()
    skills_dir = (
        os.path.abspath(args.skills) if args.skills else os.path.join(root, ".agents", "skills")
    )
    here = os.path.dirname(os.path.abspath(__file__))
    scope = "*" if getattr(args, "all", False) else getattr(args, "scope", "operit-*")

    if args.mode == "resolve":
        roots = discover_roots(root)
        if args.entity:
            value = resolve(root, args.entity, roots)
            if args.json:
                print(json.dumps({args.entity: value}, indent=2))
            else:
                print(value or "(unresolved)")
            return 0 if value else 1
        resolved = {name: resolve(root, name, roots) for name in ENTITIES}
        if args.json:
            print(json.dumps(resolved, indent=2))
            return 0 if all(resolved.values()) else 1
        width = max(len(name) for name in resolved)
        for name, value in resolved.items():
            print(f"{name:<{width}}  {value or '(unresolved)'}")
        return 0 if all(resolved.values()) else 1

    if args.mode == "check":
        return check(root, skills_dir, verbose=args.verbose, scope=scope)

    if args.mode == "emit-reference":
        out = args.out or os.path.join(here, "..", "references", "path-map.md")
        return emit_reference(root, out)

    parser.error("unknown mode")
    return 2


if __name__ == "__main__":
    sys.exit(main())
