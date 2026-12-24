# Adaptive Learning and Guarded Execution

## Learning loop

Record a `LearningEvent` only after a human or trusted CI process has reviewed
the outcome and attached a SHA-256 digest for the evidence.

```python
from intel_planning.learning import LearningEvent, OutcomeLearner
learner = OutcomeLearner()
digest = learner.evidence_digest("CI run URL + reviewed result summary")
learner.record(LearningEvent("workflow", "BUG", True, digest))
print(learner.recommend("workflow", ["BUG", "FEATURE"]))
```

The learner uses Laplace smoothing and reports observation counts. Its score is
a ranking signal, not a probability guarantee. Pass it explicitly to
`select_attributes(request, learner=learner)`; reviewed feedback is used only as
a tie-breaker between equally evidence-ranked focus lenses. Hard safety floors,
mandatory lenses, explicit user choices, and critical-risk gates remain outside learning.
Never train from unverified model claims, secrets, or raw private source code.

## Action execution loop

The executor is a host-side primitive, not a shell runner. A host registers
explicit handlers and verifiers. Unknown handlers fail closed. High/critical
actions require approval; critical actions also require explicit go/no-go.
Dependencies must already be verified as successful. Verification failures
are never marked successful.

```python
from intel_planning.execution import Action, ActionExecutor
executor = ActionExecutor(
    handlers={"write-release-note": lambda: "created"},
    verifiers={"release-note": lambda result: result == "created"},
)
result = executor.execute(Action("release-note", "write-release-note"))
assert result.verified
```

## Closed-loop workflow

1. Discover environment and source evidence.
2. Select attributes using deterministic rules and explicit overrides.
3. Build a plan with measurable acceptance and verification.
4. Request approval for gated work.
5. Execute one bounded action through an allowlisted host handler.
6. Verify the result and record exact evidence.
7. Collect reviewed feedback; never infer success from tool invocation alone.
8. Re-score candidate attributes without changing safety policy.
9. Invalidate stale findings when source fingerprints change.

## Non-goals

No arbitrary shell execution, implicit filesystem writes, automatic deployment,
merge, release, autonomous policy mutation, or bypass of human approval.
