# Worked example: team-invitations

A complete, lint-clean spec folder produced by the skill. It shows every artifact at the
**approved** design state. Use it as the shape to copy, not as content to reuse.

It assumes a project where the highest existing tag is `PL-031` and `PL-019` / `PL-020` are
reserved (see `assets/spec-plan.config.example.json`). Paths such as
`src/features/team/TeamPage.tsx` stand in for real files; when you copy this example into a
real project, run `python3 scripts/lint_plan.py <spec-dir>` and fix every path error.

Artifacts: `meta.json`, `usecase.md`, `analysis.md`, `plan.md`, `agent-impact.md`,
`docs-impact.md`, `followups.md`, `prompts/PL-036.md`.
