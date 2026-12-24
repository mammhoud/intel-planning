"""Tests for guarded, idempotent action execution."""
from intel_planning.execution import Action, ActionExecutor


def test_high_risk_action_requires_approval_and_is_idempotent():
    calls = []
    executor = ActionExecutor({"deploy": lambda: calls.append("deployed") or "ok"},
                              {"deploy-prod": lambda output: output == "ok"})
    action = Action("deploy-prod", "deploy", risk="high")
    assert executor.execute(action).status == "approval_required"
    assert executor.execute(action, approved=True).status == "succeeded"
    executor.execute(action, approved=True)
    assert calls == ["deployed"]


def test_critical_action_requires_go_no_go():
    executor = ActionExecutor({"rotate": lambda: True}, {"rotate-key": bool})
    action = Action("rotate-key", "rotate", risk="critical")
    assert executor.execute(action, approved=True).status == "go_no_go_required"
    assert executor.execute(action, approved=True, go_no_go=True).status == "succeeded"


def test_dependencies_and_allowlist_fail_closed():
    executor = ActionExecutor({"run": lambda: True})
    assert executor.execute(Action("second", "run", depends_on=("first",))).status == "blocked"
    assert executor.execute(Action("unknown", "shell")).status == "blocked"


def test_failed_verification_is_not_success():
    executor = ActionExecutor({"write": lambda: "written"}, {"write-file": lambda _: False})
    assert executor.execute(Action("write-file", "write")).status == "verification_failed"


def test_low_risk_action_without_verifier_is_not_claimed_verified():
    """Handler completion alone is not evidence that an action succeeded."""
    executor = ActionExecutor({"write": lambda: "written"})
    result = executor.execute(Action("write-file", "write"))
    assert result.status == "verification_failed"
    assert not result.verified


def test_irreversible_action_requires_approval_even_when_low_risk():
    """Irreversible operations always require a human approval gate."""
    executor = ActionExecutor({"publish": lambda: "published"}, {"publish": bool})
    action = Action("publish", "publish", reversible=False)
    assert executor.execute(action).status == "approval_required"
