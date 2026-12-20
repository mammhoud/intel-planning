# 04. KPIs and benchmark policy

## 4.1 Measurement principle

Optimize cost per **verified requirement**, not raw token count or lines of code. Never reduce security, validation, accessibility, data integrity, or test coverage to improve an efficiency score.

All targets below are proposed operating targets. The repository has not yet established a reproducible baseline; therefore actual results are **not measured** until benchmark runs are recorded.

![KPI scorecard conceptual mockup](assets/02-kpi-scorecard.svg)

## 4.2 KPI definitions

| ID | KPI | Formula | Initial target | Source |
|---|---|---|---:|---|
| KPI-01 | Requirement mapping coverage | In-scope REQs with acceptance criteria and PL tags ÷ all in-scope REQs | 100% | requirement-coverage.md |
| KPI-02 | Verified evidence coverage | Verified REQs with code + test evidence ÷ all REQs marked verified | 100% | requirement-coverage.md |
| KPI-03 | Release-blocking gaps at close | Count of unresolved release-blocking gaps | 0 | review report |
| KPI-04 | Active skill context | Relevant skill bodies fully loaded per run | ≤ 3 by default | skills-used.md / run log |
| KPI-05 | Repository inspection scope | Files read in full per task | Minimize; record baseline | discovery report |
| KPI-06 | Prompt efficiency | Input + output tokens ÷ verified REQs | Establish baseline, then reduce without quality loss | provider usage export |
| KPI-07 | Cycle time | Start of approved execution to verified close | Establish baseline by profile | timeline |
| KPI-08 | Risky-logic test coverage | Risky changed paths with a focused test ÷ risky changed paths | 100% | test report |
| KPI-09 | Rework rate | Reopened verified tasks ÷ verified tasks | Establish baseline, trend down | progress + follow-ups |
| KPI-10 | Forecast calibration | Forecasted impact items confirmed ÷ forecasted items reviewed | Track confidence bands | analysis + closeout |

## 4.3 Measurement record

Record each run in a CSV or JSONL file with:
- run ID, date, repository and commit;
- profile and task/feature identifier;
- model/provider and token usage when available;
- files inspected and skills loaded;
- elapsed time and number of tool calls;
- REQ count, verified REQ count, blocker count;
- tests executed and pass/fail result;
- rework and forecast calibration at close.

Do not compare runs with different models, repositories, task sizes, or acceptance criteria without noting the confounders.

## 4.4 Benchmark protocol

1. Select a representative task set: small feature, multi-file feature, bug fix, migration, and security-sensitive change.
2. Freeze repository commit, task statement, model, tools, and test suite.
3. Run a baseline without the planning enhancement.
4. Run the enhanced workflow on the same tasks.
5. Use at least five runs per task where stochastic variance matters.
6. Compare medians and per-task distributions, not only a pooled average.
7. Have a reviewer assess correctness and safety blind to the run condition.
8. Publish raw task-level results, exclusions, confidence intervals where practical, and known limitations.
9. Reject any apparent cost win that reduces acceptance coverage or increases escaped defects.

## 4.5 Scorecard status

| Metric | Current measured value | Target | Status |
|---|---:|---:|---|
| KPI-01 | Not measured | 100% | Instrumentation required |
| KPI-02 | Not measured | 100% | Instrumentation required |
| KPI-03 | Not measured | 0 | Instrumentation required |
| KPI-04 | Not measured | ≤ 3 default | Run logs required |
| KPI-06 | Not measured | Baseline then improve | Provider usage data required |
| KPI-08 | Not measured | 100% | Risk-path classification required |

A target is not a result. Do not put a target in the "actual" column.

## 4.6 Decision rule

A planning optimization is accepted only when:
- requirement coverage does not regress;
- no security, privacy, data-loss, or accessibility guardrail regresses;
- test evidence remains complete for applicable risky logic;
- measured efficiency improves or stays neutral;
- the change is reproducible and documented.
