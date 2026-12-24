# Changelog

## 2.0.0 - 2026-12-16

Generalized, verified and made publishable. Backwards compatible with 1.0.0 artifacts (`usecase.md`,
`plan.md`, `PL-###` tags, gates G1-G8).

### Added
- **Helper scripts** (standard-library Python): `discover.py` (runtime discovery of docs, categories, tags, all nested `AGENTS.md`, agents, config, verify commands, doc placement scoring), `tags.py` (collision-free tag allocation), `lint_plan.py` (rubric and tag checks, leaf-task list), `graphify_probe.py` (engine selection and freshness).
- **Graphify integration** (`references/graphify-integration.md`): install ladder, per-step command map, trust rules, privacy, MCP option, fallback and troubleshooting. Verified against Graphify 0.9.130.
- **Design state**: spec lifecycle (`draft` to `done`), transition rules and interaction state matrix (`references/usecase-design-state.md`), plus the skill's own use case.
- **Project analysis** playbook and `analysis.md` artifact; new `ANALYZE` mode.
- `meta.json` schema; `.spec-plan.json` config; fully worked example in `examples/team-invitations/`.

### Changed
- Removed hardcoded `POS/...` paths and the "Operit POS" naming from the core; the PL-019/PL-020 reservation moved to config (`assets/spec-plan.config.example.json`).
- Phase map in the plan template now matches the five default phases P0-P4 (it listed P0-P3).
- Template dates are placeholders instead of a copied date.
- `category:` is the single frontmatter key for classification (the old docs mixed `team:` and `category:`, and `planning` meant two things). `team:` and `edition:` are optional.
- Task field `Edition scope` is now `Scope`; one task template instead of two.
- Component prompts must contain resolved values (real `AGENTS.md` path, agent ID, test command), not shell commands.
- Leaf task now has a precise definition that excludes the research and close phases.
- Nested code fences in templates use longer outer fences so they render.
- Discovery placeholders such as `grep "PL-###"` replaced with working commands.
- PLAN mode may write the derived, gitignored `graphify-out/` cache; installs that edit `AGENTS.md`, `.opencode/` or git hooks require approval and an `agent-impact.md` entry.

### Fixed
- Paths created by an earlier task no longer fail the "verify paths" rule when later tasks edit them.
