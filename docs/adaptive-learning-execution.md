# Adaptive Planning Controller

## Purpose and boundaries

The adaptive controller connects the deterministic selector, reviewed task
outcomes, graph/plan execution primitives, and a guarded feedback loop. It is
not an autonomous policy learner: it measures prior decisions, proposes
candidate selector functions, benchmarks them on a frozen labeled dataset,
and activates a candidate only after explicit approval.

## Components

- **IntegrityLedger:** automatically loads a JSONL history and validates each
  record's sequence, previous-hash link, payload hash, and schema. A corrupt
  record fails closed. The hash chain detects accidental or unsophisticated
  tampering; it is not a digital signature or protection against an attacker
  who can rewrite the entire file and recompute every hash.
- **AdaptiveOutcome:** records the PL task ID, chosen workflow, Focus, full
  Lenses, task result, rework count, reviewed expected labels, confidence, and
  SHA-256 evidence digest.
- **OutcomeLearner:** reconstructs its ranking data from the verified ledger.
  It learns a lens/focus/workflow label only when the reviewer supplied the
  corresponding expected label. Task success alone is not treated as proof
  that every selected lens was correct.
- **Metrics:** computes Focus and Lens precision/recall/F1, workflow accuracy,
  selection accuracy across available labels, rework rate, average rework,
  and successful-task counts. Metrics are null when no labeled denominator
  exists; the controller does not invent accuracy.
- **Pattern detector:** groups reviewed outcomes by workflow and attribute
  family (Focus or full Lenses). With reviewer labels it distinguishes false
  positives (selected but not expected) from false negatives (expected but
  omitted), and reports selection-error rates separately from operational
  failure/rework rates. Unlabeled records contribute only to operational
  signals, never fabricated selection-error labels. Correlation is a review
  signal, not proof that a rule caused the outcome.
- **Benchmark gate:** compares an injected candidate selector with the active
  selector on caller-supplied, frozen labeled benchmark cases. It reports
  Focus F1, Lens F1, workflow accuracy, aggregate score, improvement, and
  safety violations. A candidate must exceed the minimum improvement and
  preserve explicit, workflow-mandatory, baseline quality/provenance, and
  high-risk security/recovery lenses.
- **Approval gate:** a benchmark-qualified candidate still requires an
  explicit approve call. The active selector changes only in that controller
  instance. Persisting and distributing custom selector code remains the
  host application's responsibility.
- **Execution gate:** host-provided allowlisted handlers and verifiers are
  required. High-risk actions need approval; critical actions also need
  explicit go/no-go. Blocked or approval-pending actions are not learned as
  failures. Only attempted, explicitly reviewed, evidence-backed outcomes
  enter the ledger.

## Quick start

```python
from intel_planning.adaptive import AdaptivePlanningController
from intel_planning.selector import SelectionRequest

controller = AdaptivePlanningController()  # loads and verifies existing ledger
request = SelectionRequest(
    task="Fix API authentication regression and add tests",
    changed_paths=("src/auth/token.py", "tests/auth/test_token.py"),
)
selection = controller.select(request)

print(selection.workflow)
print(selection.focus)   # prioritized inspection subset
print(selection.lenses)  # complete inspection set
print(selection.evidence)
print(controller.metrics())
print(controller.detect_patterns())
```

## Record one reviewed PL task

A task outcome must have reviewer confirmation and evidence. Expected labels
are essential to measure whether the chosen attributes were actually correct.

```python
controller.record_outcome(
    "PL-014",
    selection,
    task_success=True,
    rework_count=0,
    evidence="Reviewed CI run URL, test report digest, and reviewer decision",
    reviewed=True,
    expected_focus=("security", "quality"),
    expected_lenses=("security", "quality", "dependency", "provenance"),
    expected_workflow="BUG",
    note="Reviewer confirmed the required inspection areas.",
)
```

The evidence text is hashed before persistence. Each PL task has one immutable
final reviewed outcome record; include the total rework count in that record.
Avoid storing secrets, raw private source code, tokens, or unnecessary personal
data in the ledger.
The default location is `.intel-planning/adaptive-learning.jsonl`.

## Accuracy and rework interpretation

- Focus and Lens metrics use set-based precision, recall, and F1 against
  reviewer-supplied expected labels.
- Workflow accuracy is exact-match accuracy against expected workflow labels.
- Selection accuracy is the mean of whichever of those labeled metrics exist.
- Rework rate is the fraction of reviewed task records at or above the
  configured rework threshold.
- Average rework is the arithmetic mean of recorded rework counts.
- No label means no selection-accuracy claim. A successful implementation
  without reviewed expected labels does not train the selector.

## Detect recurring selection errors

```python
for pattern in controller.detect_patterns():
    print(pattern["workflow"], pattern["attribute"], pattern["value"])
    print(pattern["samples"], pattern["failure_or_rework_rate"])
    print(pattern["recommendation"])
```

Patterns require at least three samples by default. A labeled selection-error
rate or operational failure/rework rate of at least 50% triggers a review
signal. Each pattern reports sample counts, false positives, false negatives,
selection-error rate, operational failure/rework rate, and a suggested
investigation. Configure the sample floor and rework threshold when
constructing the controller.

## Benchmark and approve a rule proposal

A host can inject a candidate selector function. The benchmark dataset must
be labeled, representative, frozen before comparison, and kept separate from
the data used to invent the candidate rule.

```python
from dataclasses import replace
from intel_planning.adaptive import BenchmarkCase
from intel_planning.selector import select_attributes

cases = [...]  # frozen, reviewed BenchmarkCase records

def candidate_selector(request, learner=None):
    baseline = select_attributes(request, learner=learner)
    # Example only: replace this with a proposed, evidence-backed rule.
    return replace(baseline, focus=("security", "quality"))

benchmark = controller.benchmark_proposal(
    "focus-security-quality-v2",
    candidate_selector,
    cases,
    minimum_improvement=0.02,
)
if benchmark["eligible_for_approval"]:
    controller.approve_proposal("focus-security-quality-v2", approved=True)
```

The candidate is rejected when it violates mandatory safeguards or does not
exceed the baseline by the configured minimum. A benchmark result is not
approval. If the reviewed learning ledger changes after benchmarking, the
proposal becomes stale and must be benchmarked again before approval. The proposal callable and its activation are in-memory; the host
must version and persist reviewed rule code/configuration separately.

## Five-phase orchestration

```python
from intel_planning.execution import Action, ActionExecutor

controller = AdaptivePlanningController(
    executor=ActionExecutor(
        handlers={"run-tests": run_tests},
        verifiers={"PL-014": tests_passed},
    )
)

result = controller.run_cycle(
    request,
    planner=lambda selected: [
        Action("PL-014", "run-tests", risk="high"),
    ],
    approvals={"PL-014": operator_approved},
    reviewed_outcomes={
        "PL-014": {
            "reviewed": True,
            "task_success": True,
            "rework_count": 0,
            "evidence": "Reviewed CI result and acceptance checklist",
            "expected_focus": ("quality", "security"),
            "expected_lenses": ("quality", "security", "dependency", "provenance"),
            "expected_workflow": "BUG",
        }
    },
)
```

The result reports the phase sequence:
1. **ANALYZE:** select attributes from task and repository evidence.
2. **PLAN:** ask the trusted host planner for bounded Action objects.
3. **EXECUTE:** invoke only registered handlers, subject to per-action approval.
4. **VERIFY:** require the registered verifier; handler completion alone is not success.
5. **LEARN:** record only attempted actions with explicit review and evidence.

The controller does not discover source files, author a complete plan, grant
approval, run arbitrary shell commands, deploy, merge, publish, or mutate
security policy. The host agent remains responsible for repository discovery,
plan quality, handler registration, approval UX, and verifier correctness.

## CLI

```bash
# Read accuracy, rework, integrity, and recurring patterns
intel-planning adaptive status

# Verify the ledger hash chain only
intel-planning adaptive verify

# Use a non-default ledger
intel-planning adaptive status --ledger .intel-planning/team-learning.jsonl
```

The CLI is read-only. Recording outcomes and running orchestration require the
Python API so that a trusted host can supply explicit approvals and verifiers.

## Operational safeguards

- Corrupt or malformed ledgers fail closed; never silently reset them.
- Only reviewed outcomes with evidence enter the training set.
- Evidence is stored as a digest, not as raw evidence content.
- Explicit user choices and mandatory lenses outrank learned scores.
- Learned scores are advisory tie-breakers, not policy authority.
- Candidate policies are benchmarked before activation and require explicit approval.
- Critical actions require both approval and go/no-go.
- Failed or blocked verification is never represented as success.
- No automatic policy deployment or privilege escalation is provided.
