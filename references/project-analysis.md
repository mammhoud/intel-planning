# Project Analysis Reference

Use this reference when writing `analysis.md` (Step 3).

## Analysis Table Template

| # | Area | Item | Detail | Risk | Decision | Evidence / Verified how |
|---|------|------|--------|------|----------|------------------------|
| 1 | Footprint | Spec dir | `docs/plans/specs/<slug>/` | Path collision | Verify `rg PL-###` unused | `scripts/tags.py used` |
| 2 | Constraints | AGENTS.md scope | Root + nested AGENTS.md | Instruction drift | Record in agent-impact.md | `find_agents_md()` |
| 3 | Risks | Skill not installed | Domain skill missing | Feature blocked | Offer `npx skills add` optional | `skills_probe.py` |
| 4 | Decisions | Engine | skill-discovery (rg/git) | No graph install | Record `engine: skill-discovery` | `scripts/skills_probe.py` |
| 5 | Open questions | Tags | PL-### allocation | Duplicate tags | `scripts/tags.py check` | `scripts/tags.py used` |

## Required Rows

Every `analysis.md` must include:

- **Footprint** — spec dir, docs root, affected products, paths touched
- **Constraints** — AGENTS.md hierarchy, safety rules, non-negotiables
- **Risks** — path collisions, skill gaps, stale docs, duplicate content
- **Decisions** — engine choice, tag allocation, skill activation states
- **Open questions** — anything unresolved before execution

## Verification Commands (`discover.py --verify-commands`)

For each affected product, record:

- Python/Django: `ruff check`, `manage.py check`, targeted `pytest`
- Astro/TS: `pnpm check`, `pnpm test`, `pnpm build`
- Rust/Tauri: `cargo check`, `cargo test`
- Docs: `make -C docs check`, `make -C docs build`

Each row in the analysis table must have a "Verified how" cell naming the actual command or `rg` search used to confirm it.