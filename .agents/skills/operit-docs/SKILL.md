---
name: operit-docs
description: "Operit documentation conventions — the monorepo-personalized documentation skill. Use for any documentation work in this repo: writing or updating docs/ pages, ADRs, runbooks, API specs, product guides, and the docs/ai/ agent-integration docs. Encodes the repo's actual docs layout (resolve it with operit-workspace — docs/docus and docs/_sidebar.md are not current), ADR format, Remarks & Notes rule, AI-generated review markers, and the requirement to keep documentation paths synchronized with the real tree and Makefile aliases."
tags: [documentation, docs, adr, runbook, api-spec, operit]
argument-hint: "<what to document and which product>"
---

# Operit Docs — Documentation Conventions

## 1. Skill Meta

**Name:** Operit Docs
**Companion skills:** `operit-workspace` (resolve every path) · `operit-doc-authoring` (authoring a new page end-to-end).
**Description:** The repo's canonical documentation standards. Documentation is
a first-class deliverable here: every architecture decision, route change, or
feature must be reflected in the docs tree. This skill encodes the real layout,
format rules, and sync obligations so docs stay truthful.

## 2. The docs/ Landscape

The layout below is a **map of section kinds, not a guarantee of exact names** —
section directories have been renamed more than once. Resolve each with
`operit-workspace` before relying on it:

```text
docs/
├── architecture/         # high-level monorepo architecture
├── ai/                   # agent integration docs (mcp-integration, prompts, agents)
├── assets/               # images: previews/, screenshots/
├── guides/  features/  dev/  libs/  shared/  operations/
├── plans/  decisions/   # ADR-style decisions, migration plans, case studies
├── products/            # per-product docs: structa, operit, pos, cms, crm, planinc
├── reference/            # ownership/reference matrix
├── startup/              # private strategy (frontmatter-tagged, keep private)
├── ar-content/           # Arabic (RTL) mirror of user-facing pages
└── README.md
```

Before writing: **scan the docs tree first** — the answer may already exist (link
to it instead of duplicating). There is no `_sidebar.md` in the docs root in this
checkout, so do not tell anyone to update it; check whether the current docs app
has a sidebar/nav config and update that instead.

## 3. Document Types (repo-flavored)

### ADR / Decision (`docs/plans/` or `docs/decisions/`)
- Every ADR needs a **date** and a **status**: `Proposed` / `Accepted` / `Superseded`.
- Structure: Context → Options considered → Decision → Consequences → `## Remarks & Notes`.
- Reference the actual file paths and command aliases involved (canonical path + compatibility alias).

### Architecture Doc
- Follow the style of the `docs-architecture` entity: context/goals, diagrams, key
  decisions and trade-offs, data flow and integration points.
- Cite real resolved paths — the root `AGENTS.md`/`CLAUDE.md` map is the source of truth.

### Runbook
- When to use → prerequisites/access → step-by-step → rollback → escalation.
- Include the actual commands the dispatcher accepts. There is **no root
  `Makefile`** here: the command layer is `Justfile` → `Makefile.deploy`, plus
  each product's own `Makefile`. Verify a target exists before documenting it.

### API Docs (per product)
- Endpoint reference with request/response examples, auth, error codes, rate limits, pagination.
- Document the render-first/data-API contract where it exists (server-rendered HTML vs HTMX fragment vs JSON for Astro) — preserve explicit endpoint contracts and headers.

### Product Guide
- Setup, key systems and how they connect, common tasks with walkthroughs, who to ask for what.

## 4. Format Rules (mandatory)

1. **`## Remarks & Notes` at the end of EVERY generated document.** Put operational caveats here: "Watch out for X", "This config was tested with Y; later versions may deprecate Z", "Middleware order matters".
2. **`<!-- AI-generated: review needed -->`** marker on AI-written sections that need human verification.
3. **Code blocks with language hints** for all snippets (`yaml`, `python`, `django`, `nginx`, `bash`, `astro`, `typescript`).
4. **Link, don't duplicate.** Reference other docs instead of copying content; keep the docs app's nav config in sync if one exists.
5. **Keep docs paths synchronized with the real tree.** If a product is renamed or migrated, document BOTH the canonical path and the compatibility alias. Do not document stale legacy paths as current — and never "fix" a stale path by inventing a plausible one: resolve it.
6. **No secrets.** Never print tokens, passwords, or full `.env` files — use `.env.example` names without values.

## 5. Writing Principles

1. **Write for the reader** — who is reading this and what do they need?
2. **Start with the most useful information** — don't bury the lede.
3. **Show, don't tell** — code examples, commands, configs.
4. **Keep it current** — outdated docs are worse than no docs; when you change code, update the doc in the same change.
5. **Precise path hygiene** — always name the owning product and canonical path (per root ownership rules), and state the alias when the two differ.

## 6. Sync Obligations

When you change code in this repo, also update docs that reference it:
- A route/handler change → the product's API/frontend doc and the site's Traefik dynamic file comment header (`application/proxy/configs/traefik/dynamic/<site>.yml` documents routes).
- A new field/model → the product API doc.
- A new pattern/architecture decision → ADR in `docs/plans/` or `docs/decisions/` (date + status + Remarks).
- An MCP/agent capability → `docs/ai/mcp-integration.md`.
- A proxy/scaling change → the routing docs that mirror the Traefik dynamic configs.

## 7. Pre-Flight Checklist

1. Scanned the docs tree for existing coverage? (Link, don't duplicate.)
2. Picked the right doc type and location (product doc vs ADR vs runbook)?
3. Every path you wrote down was resolved through `operit-workspace`, not recalled?
4. Included `## Remarks & Notes`?
5. Added `<!-- AI-generated: review needed -->` where applicable?
6. Used language-hinted code blocks and real, verified commands/paths?
7. Documented canonical path + compatibility alias for any renamed entity?
8. No secrets, no stale paths, docs tree in sync with the real tree?

## 8. Remarks & Notes

- `docs/docus/` and `docs/_sidebar.md` were once documented here and are
  **not** current paths. The docs app is Docus/Nuxt rooted at the `docs-root`
  entity, and the Arabic mirror is the `docs-arabic` entity — not an
  `ar-content` subfolder of the docs app.
- Validate docs with the docs app's own scripts
  (`npm run prepare-content && npm run validate-content` from the docs root)
  after resolving the docs root — do not assume `docs/docus` as the working dir.
- This skill is itself path-sensitive; if the docs tree is restructured, update
  `ENTITIES` in `operit-workspace/scripts/workspace_paths.py` and re-run `check`.