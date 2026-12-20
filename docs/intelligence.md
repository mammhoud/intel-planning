# Skill discovery and predictive reports

## Purpose

Skill discovery helps agents find relevant installed skills, rank them by token overlap against a query, and map each skill to concrete `PL-###` tasks. Predictive reports estimate implementation confidence, identify missing paths, list risks, and suggest focused tests before execution begins.

## Skill discovery

### Command

```bash
python scripts/skills_probe.py --root <repo-root> --query "<search terms>" \
  --spec docs/plans/specs/<feature-slug>
```

### Behavior

- Scans only explicitly supplied roots — never home directories or parent directories outside the workspace.
- Ranks skills by token overlap between the query and each `SKILL.md` content.
- Returns `score` (0.0–1.0) and `matched_terms` for transparency.
- Deduplicates skills reachable via multiple roots.
- Skips non-existent roots and non-directory entries gracefully.

### Output fields

| Field | Meaning |
|---|---|
| `name` | Skill directory name |
| `score` | Token-overlap relevance score (0.0–1.0) |
| `matched_terms` | Query terms found in the skill's SKILL.md |
| `path` | Absolute path to the skill directory |
| `skills` | All discovered skills with scores |

### Skill activation rules

A skill is **active** only when all three conditions hold:
1. It is installed in `.agents/skills/` or `.opencode/skills/`.
2. Its domain matches the feature's paths/tasks.
3. It is referenced in a project config (e.g., `skills-lock.json`, `.spec-plan.json`, `opencode.json`).

| Skill state | Condition | Action |
|---|---|---|
| Active | Installed + domain match + config reference | Map to PL-### tasks; use |
| Disabled | Installed but not referenced, or domain mismatch | Note in skills-used.md; do not auto-use |
| Recommended | Not installed but domain matches | Offer `npx skills add <owner/repo@skill>` as optional task |

## Predictive forecasts

### Command

```bash
python scripts/intel-plan.py forecast <repo-root> <feature-slug> <path...>
```

### Confidence levels

| Level | Condition |
|---|---|
| `high` | All paths exist under root; no path escapes root |
| `medium` | All paths exist; some indirect references |
| `low` | Some paths missing or empty path list |

### Forecast sections

| Section | Content |
|---|---|
| Paths | Each requested path with existence status |
| Evidence | What was confirmed vs. what is missing |
| Risks | Potential implementation risks |
| Suggested tests | Focused tests for risky branches |
| Confidence | `high`, `medium`, or `low` |

### Example output

```
# Predictive report: docs-reorganization

**Confidence:** medium

## Paths
- docs/plans/specs/archive: exists
- docs/DOC-GROUPING.md: missing

## Evidence
- Requested but not found: docs/DOC-GROUPING.md
- Existing path: docs/plans/specs/archive

## Risks
- Stale cross-references after document moves
- Deleting unique content without verification

## Suggested tests
- grep for old doc paths after reorganization
- Verify each deleted file before removal

> Heuristic forecast only — verify with file reads before execution.
```

## Usage

```python
from intel_planning.discovery import discover_skills
from intel_planning.predictive import forecast

# Discover relevant skills
skills = discover_skills(["~/.agents/skills/"], query="documentation planning")

# Generate forecast for a feature
report = forecast(".", "my-feature", ["docs/plans/specs/my-feature/plan.md"])
print(report.render())
```

## Non-negotiables

- Skill output and grep output are **leads, not proof**. Confirm with file reads before entering any task.
- Never auto-install skills; offer them as optional tasks only.
- Predictive reports are heuristics — always verify independently before acting.
