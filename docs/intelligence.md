# Skill discovery and predictive reports

## Scope and guarantees

Intel Planning exposes two distinct capabilities:

1. **Repository skill probe**: a bounded script that inspects installed skill metadata and computes a deterministic name/domain relevance score.
2. **Python predictive API**: a heuristic report that identifies requested paths, evidence gaps, risks, and candidate tests.

Neither capability proves that a skill is high quality or that a forecast will be correct. Both are decision-support signals that require human review.

## Skill probe CLI

The supported command is:

```bash
python scripts/skills_probe.py \
  --feature payment-reconciliation \
  --name "Payment reconciliation" \
  --domain backend,testing \
  --repo-root . \
  --output docs/plans/specs/payment-reconciliation/skills-used.md \
  --limit 5
```

Supported arguments:

| Argument | Required | Meaning |
|---|---:|---|
| `--feature` | Yes | Feature slug used in the report heading |
| `--name` | No | Human-readable feature name |
| `--domain` | No | Comma-separated configured domains |
| `--repo-root` | No | Project root used for config-reference checks |
| `--output` | No | Markdown output path; defaults to `skills-used.md` |
| `--skills-dir` | No | Explicit installed-skills root |
| `--limit` | No | Maximum active candidates and keyword hints |

Configured domains include docs, planning, agents, code-review, mcp, frontend, backend, devops, data, and testing.

## Actual probe behavior

- Discovers installed skill directories using the shared script helper.
- Reads at most the first 80 lines of each `SKILL.md`.
- Extracts a short heading/purpose summary.
- Scores skill names against configured domain keywords. It does not rank by full-body token overlap.
- Marks a skill active only when the relevance threshold is met and a project configuration reference is found.
- Writes a Markdown report and does not install skills or make network calls.

A candidate keyword is not an installable package identifier. Verify the exact owner, repository, skill identifier, license, and compatibility before proposing installation.

## Predictive Python API

There is no `forecast` subcommand in `scripts/intel-plan.py`. Forecasting is exposed as a Python API:

```python
from intel_planning.predictive import forecast

report = forecast(
    repo_root=".",
    feature="docs-reorganization",
    paths=["docs/00-index.md", "docs/installation.md"],
)
print(report.render())
```

Use the exact function signature and result types from the installed package version. The report is heuristic and must be checked against direct file reads and repository evidence.

## Activation policy

| State | Meaning | Action |
|---|---|---|
| Active | Installed, domain-matched, and referenced in project config | Map to relevant PL tasks |
| Disabled | Installed but missing relevance or config reference | Record; do not silently activate |
| Discovery candidate | Search keyword suggests a capability | Verify source before recommending |
| Unknown | Insufficient evidence | Ask for inspection or leave unclassified |

## Review checklist

- Confirm each reported skill path exists.
- Read the actual skill before relying on its instructions.
- Confirm the project config reference.
- Map selected skills to specific PL tasks.
- Record why a skill is not used when that affects delivery.
- Never auto-install or claim forecast certainty.

## Related references

- [Security and privacy](06-security-and-privacy.md)
- [Follow-up roadmap](11-follow-up-roadmap.md)
- [Planning alternatives](planning.md)
