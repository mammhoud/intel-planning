# Spec integration

## Purpose

This guide defines how Intel Planning's workflow surfaces relate to each other. The repository contains one canonical skill, one OpenCode V2 adapter, Python utilities, and repository scripts. There is no second skill dependency or delegated legacy project.

## Capability map

| Surface | Responsibility | Boundary |
|---|---|---|
| Root `SKILL.md` | Canonical agent workflow and policies | Instruction document, not executable enforcement |
| `scripts/discover.py` | Read-only repository discovery | Reports structure and metadata |
| `scripts/skills_probe.py` | Installed-skill metadata probe | Bounded name/domain heuristic |
| `scripts/tags.py` | Task tag allocation and validation | PL-### convention |
| `scripts/lint_plan.py` | Plan structure and contract linting | Does not approve a plan |
| `scripts/project_design.py` | Design/simulation artifacts | Generated output requires review |
| Python package | Reusable deterministic utilities | Does not orchestrate the complete lifecycle |
| OpenCode V2 plugin | Registers skill and prompt commands | Does not execute tools or edit source |

## Source-checkout commands

```bash
python scripts/discover.py --repo-root .
python scripts/skills_probe.py --feature feature-slug --domain backend,testing
python scripts/tags.py next -n 12 --spec docs/plans/specs/feature-slug
python scripts/lint_plan.py docs/plans/specs/feature-slug
python scripts/project_design.py docs/plans/specs/feature-slug
```

## Workflow boundaries

- PLAN mode writes planning artifacts only and must not modify product source code.
- A successful lint is structural validation, not stakeholder approval.
- EXECUTE requires explicit approval and is performed by the host agent/operator.
- DOCUMENT and FOLLOWUP are guided artifact workflows, not autonomous CLI operations.
- CLOSE requires evidence and explicit state updates; do not infer closure from command exit code.
- AUTO currently runs discovery, plan linting, and design generation only. It stops before implementation and closeout.

## Skill distribution

The root `SKILL.md` is canonical. The bundled copy at `packages/opencode-plugin/skills/intel-planning/SKILL.md` must be byte-for-byte synchronized before a release. CI should enforce this contract.

## Legacy references

Do not use obsolete `.skill-lock.json` instructions or legacy file names such as `mcp_presets.ts`, `mcp_validation.ts`, or `mcp_router.py`. MCP helpers live under `src/intel_planning/mcp/`. Use the actual tree and current source as authority.
