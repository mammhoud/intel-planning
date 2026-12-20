# 04. KPIs and benchmark policy

## 4.1 Measurement principle

Optimize cost per **verified requirement**, not raw token count or lines of code. Never reduce security, validation, accessibility, data integrity, or test coverage to improve an efficiency score.

**Measurement status:** no validated benchmark dataset is currently committed with this documentation refresh. Therefore all actual values below are marked **Not measured**. Targets are proposals, not results.

## 4.2 KPI definitions

| ID | KPI | Formula | Initial target | Evidence |
|---|---|---|---:|---|
| KPI-01 | Requirement mapping coverage | In-scope REQs with acceptance criteria and PL tags ÷ all in-scope REQs | 100% | requirement-coverage.md |
| KPI-02 | Verified evidence coverage | Verified REQs with code and test evidence ÷ all REQs marked verified | 100% | requirement-coverage.md |
| KPI-03 | Release-blocking gaps at close | Count of unresolved release-blocking gaps | 0 | Review report |
| KPI-04 | Active skill context | Full skill bodies loaded per run | ≤ 3 default | Run log |
| KPI-05 | Repository inspection scope | Files read in full per task | Establish baseline | Discovery report |
| KPI-06 | Token cost per verified requirement | Total input + output tokens ÷ verified requirements | Establish baseline, then reduce without quality loss | Provider usage export |
| KPI-07 | Cycle time | Approved execution start to verified close | Establish by profile | Timeline |
| KPI-08 | Risky-path test coverage | Risky changed paths with focused tests ÷ risky changed paths | 100% | Test report |
| KPI-09 | Rework rate | Reopened verified tasks ÷ verified tasks | Trend down | Progress + follow-ups |
| KPI-10 | Forecast calibration | Forecasted impact items confirmed ÷ forecasted items reviewed | Track confidence bands | Analysis + closeout |

KPI-06 is expressed as **tokens per verified requirement**, not requirements per token. State the token accounting method and provider in every benchmark record.

## 4.3 Measurement record

Store one JSON object per run in a JSONL file. Required fields:

```json
{
  "schema_version": "1.0",
  "run_id": "example-001",
  "recorded_at": "2026-12-20T12:00:00Z",
  "repository": "owner/repository",
  "commit": "full-commit-sha",
  "feature": "feature-slug",
  "profile": "standard",
  "model": "provider/model",
  "tokens": {"input": 0, "output": 0, "total": 0},
  "requirements": {"in_scope": 0, "verified": 0},
  "tasks": {"planned": 0, "verified": 0, "reopened": 0},
  "blockers": {"release_blocking": 0},
  "tests": {"executed": 0, "passed": 0, "failed": 0},
  "elapsed_seconds": 0,
  "tool_calls": 0,
  "notes": "Replace example values with measured evidence."
}
```

Do not publish placeholder values as benchmark results. Preserve raw records and explain missing fields.

## 4.4 Benchmark protocol

1. Select representative tasks: small feature, multi-file feature, bug fix, migration, and security-sensitive change.
2. Freeze repository commit, task statement, model, tools, and test suite.
3. Run baseline and enhanced workflows on equivalent tasks.
4. Use repeated runs where stochastic variance matters.
5. Compare medians and per-task distributions, not only pooled averages.
6. Have a reviewer assess correctness and safety without knowing the run condition where practical.
7. Publish raw task-level results, exclusions, uncertainty, and limitations.
8. Reject apparent cost wins that reduce acceptance coverage or increase escaped defects.

## 4.5 Current scorecard

| Metric | Actual | Target | Status |
|---|---:|---:|---|
| KPI-01 | Not measured | 100% | Baseline required |
| KPI-02 | Not measured | 100% | Baseline required |
| KPI-03 | Not measured | 0 | Baseline required |
| KPI-04 | Not measured | ≤ 3 | Baseline required |
| KPI-06 | Not measured | Establish baseline | Baseline required |
| KPI-08 | Not measured | 100% | Baseline required |

No historical percentage or count is treated as measured unless its raw run record and calculation are available.

## 4.6 Context, recovery, and cost dimensions\n\nThe benchmark schema accepts optional context, quality, cost, cache, recovery, execution, and tag fields. Record provider cost and token counts only when supplied by provider usage or billing evidence. Character counts, local estimates, and inferred token savings must remain labeled as estimates. Recovery failure, regression, or requirement-coverage loss invalidates an apparent efficiency win. See [evaluation and cost accounting](evaluation-and-cost.md).\n\n## 4.7 Decision rule

Accept a planning optimization only when requirement coverage does not regress, security/privacy/data integrity guardrails remain intact, risky logic retains appropriate tests, and the measured efficiency result is reproducible. If evidence is incomplete, report **Not measured** rather than estimating.
