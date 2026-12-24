"""Integration tests for the adaptive planning controller."""
import json
from dataclasses import replace

import pytest

from intel_planning.adaptive import (
    AdaptivePlanningController, BenchmarkCase, IntegrityLedger,
)
from intel_planning.execution import Action, ActionExecutor
from intel_planning.selector import SelectionRequest, select_attributes


def test_reviewed_outcomes_round_trip_and_metrics(tmp_path):
    """Controller reloads reviewed PL-task outcomes and computes accuracy/rework."""
    path = tmp_path / "learning.jsonl"
    controller = AdaptivePlanningController(path)
    request = SelectionRequest(task="Fix API bug and add regression tests")
    selection = controller.select(request)
    controller.record_outcome(
        "PL-001", selection, task_success=True, rework_count=0,
        evidence="CI run 123 passed and reviewer confirmed selection",
        reviewed=True, expected_focus=selection.focus,
        expected_lenses=selection.lenses, expected_workflow=selection.workflow,
    )
    restored = AdaptivePlanningController(path)
    metrics = restored.metrics()
    assert restored.ledger.verify()["valid"]
    assert metrics["reviewed_tasks"] == 1
    assert metrics["selection_accuracy"] == 1.0
    assert metrics["focus_precision"] == 1.0
    assert metrics["focus_recall"] == 1.0
    assert metrics["lens_precision"] == 1.0
    assert metrics["lens_recall"] == 1.0
    assert metrics["rework_rate"] == 0.0
    assert len(restored.learner.events) > 0


def test_unreviewed_or_untraceable_outcomes_are_rejected(tmp_path):
    """Unreviewed model guesses and evidence-free outcomes never enter learning."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl")
    selection = controller.select(SelectionRequest(task="Fix a bug"))
    with pytest.raises(ValueError, match="reviewed"):
        controller.record_outcome(
            "PL-001", selection, task_success=True, rework_count=0,
            evidence="CI pass", reviewed=False,
        )
    with pytest.raises(ValueError, match="non-empty"):
        controller.record_outcome(
            "PL-001", selection, task_success=True, rework_count=0,
            evidence="", reviewed=True,
        )


def test_hash_chain_detects_tampering(tmp_path):
    """Changing a persisted task record without recomputing its hash fails closed."""
    path = tmp_path / "learning.jsonl"
    controller = AdaptivePlanningController(path)
    selection = controller.select(SelectionRequest(task="Fix a bug"))
    controller.record_outcome(
        "PL-001", selection, task_success=True, rework_count=0,
        evidence="reviewed evidence", reviewed=True,
    )
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["record"]["task_id"] = "PL-999"
    path.write_text(json.dumps(envelope) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="integrity failure"):
        IntegrityLedger(path)


def test_rework_patterns_require_minimum_samples_and_surface_repeat_errors(tmp_path):
    """Repeated failures for a workflow/focus pair become an inspectable pattern."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl", min_pattern_samples=3)
    selection = controller.select(SelectionRequest(task="Fix API bug"))
    for index in range(3):
        controller.record_outcome(
            f"PL-{index + 1:03}", selection, task_success=False, rework_count=2,
            evidence=f"review {index}", reviewed=True,
        )
    patterns = controller.detect_patterns()
    assert patterns
    assert all(item["samples"] == 3 for item in patterns)
    assert all(item["failure_or_rework_rate"] == 1.0 for item in patterns)
    assert {"focus", "lens"} <= {item["attribute"] for item in patterns}
    assert controller.metrics()["rework_rate"] == 1.0


def test_benchmark_must_improve_before_explicit_policy_approval(tmp_path):
    """A candidate focus rule is activated only after measured improvement."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl")
    cases = []
    for task in ("Fix API bug", "Fix API bug with regression tests"):
        request = SelectionRequest(task=task, risk="low")
        baseline = select_attributes(request)
        cases.append(BenchmarkCase(
            request=request, expected_focus=("security",),
            expected_lenses=baseline.lenses, expected_workflow=baseline.workflow,
        ))

    def candidate(request, learner=None):
        """Candidate rule prioritizes security when the labeled benchmark requires it."""
        return replace(select_attributes(request, learner=learner), focus=("security",))

    result = controller.benchmark_proposal("security-focus-v1", candidate, cases)
    assert result["eligible_for_approval"]
    assert result["improvement"] > 0
    with pytest.raises(ValueError, match="explicit approval"):
        controller.approve_proposal("security-focus-v1", approved=False)
    assert controller.approve_proposal("security-focus-v1", approved=True)["approved"]


def test_benchmark_rejects_candidates_that_drop_high_risk_safeguards(tmp_path):
    """A candidate that removes mandatory security/recovery lenses cannot pass."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl")
    request = SelectionRequest(task="Migrate production payment ledger", risk="high")
    baseline = select_attributes(request)
    case = BenchmarkCase(request, baseline.focus, baseline.lenses, baseline.workflow)

    def unsafe_candidate(request, learner=None):
        result = select_attributes(request, learner=learner)
        return replace(result, lenses=tuple(x for x in result.lenses if x not in {"security", "recovery"}))

    result = controller.benchmark_proposal("unsafe-v1", unsafe_candidate, [case, case])
    assert result["candidate"]["safety_violations"] > 0
    assert not result["eligible_for_approval"]
    with pytest.raises(ValueError, match="benchmark"):
        controller.approve_proposal("unsafe-v1", approved=True)


def test_cycle_respects_approval_and_learns_only_reviewed_verified_actions(tmp_path):
    """The complete five-phase cycle cannot bypass approvals or verification."""
    calls = []
    executor = ActionExecutor(
        {"write-result": lambda: calls.append("executed") or "ok"},
        {"PL-001": lambda output: output == "ok"},
    )
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl", executor=executor)
    request = SelectionRequest(task="Add a small API endpoint")
    def plan(selection):
        return [Action("PL-001", "write-result", risk="high")]

    blocked = controller.run_cycle(
        request, plan,
        reviewed_outcomes={"PL-001": {"reviewed": True, "evidence": "reviewed blocked result"}},
    )
    assert blocked["phases"] == ["ANALYZE", "PLAN", "EXECUTE", "VERIFY", "LEARN"]
    assert blocked["execution"][0]["status"] == "approval_required"
    assert calls == []
    assert blocked["learned_outcomes"] == []
    assert blocked["metrics"]["reviewed_tasks"] == 0

    controller = AdaptivePlanningController(
        tmp_path / "second.jsonl",
        executor=ActionExecutor(
            {"write-result": lambda: calls.append("executed") or "ok"},
            {"PL-001": lambda output: output == "ok"},
        ),
    )
    selected = controller.select(request)
    result = controller.run_cycle(
        request, plan, approvals={"PL-001": True},
        reviewed_outcomes={"PL-001": {
            "reviewed": True, "task_success": True, "rework_count": 0,
            "evidence": "reviewed CI verification",
            "expected_focus": selected.focus, "expected_lenses": selected.lenses,
            "expected_workflow": selected.workflow,
        }},
    )
    assert result["execution"][0]["status"] == "succeeded"
    assert result["execution"][0]["verified"]
    assert len(result["learned_outcomes"]) == 1
    assert calls == ["executed"]
    replay = controller.run_cycle(
        request, plan, approvals={"PL-001": True},
        reviewed_outcomes={"PL-001": {
            "reviewed": True, "task_success": True, "rework_count": 0,
            "evidence": "reviewed CI verification",
            "expected_focus": selected.focus, "expected_lenses": selected.lenses,
            "expected_workflow": selected.workflow,
        }},
    )
    assert replay["learned_outcomes"][0]["status"] == "already_recorded"
    assert replay["metrics"]["reviewed_tasks"] == 1
    assert calls == ["executed"]


def test_cli_adaptive_status_and_verify(tmp_path, capsys):
    """The CLI exposes read-only adaptive metrics and hash-chain verification."""
    from argparse import Namespace
    from intel_planning.cli import cmd_adaptive

    ledger = tmp_path / "learning.jsonl"
    assert cmd_adaptive(Namespace(ledger=str(ledger), adaptive_action="status")) == 0
    assert '"reviewed_tasks": 0' in capsys.readouterr().out
    assert cmd_adaptive(Namespace(ledger=str(ledger), adaptive_action="verify")) == 0
    assert '"valid": true' in capsys.readouterr().out


def test_cycle_uses_graph_topology_to_order_actions_and_reject_cycles(tmp_path):
    """Graph analysis orders dependent actions and blocks cyclic plans before effects."""
    calls = []
    executor = ActionExecutor(
        {"first": lambda: calls.append("first") or True,
         "second": lambda: calls.append("second") or True},
        {"PL-001": bool, "PL-002": bool},
    )
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl", executor=executor)
    request = SelectionRequest(task="Add a small API endpoint")
    result = controller.run_cycle(
        request,
        lambda selection: [
            Action("PL-002", "second", depends_on=("PL-001",)),
            Action("PL-001", "first"),
        ],
    )
    assert [item["action_id"] for item in result["planned_actions"]] == ["PL-001", "PL-002"]
    assert calls == ["first", "second"]
    assert result["action_graph"]["is_dag"]

    cyclic = AdaptivePlanningController(tmp_path / "other.jsonl")
    with pytest.raises(ValueError, match="cycle"):
        cyclic.run_cycle(
            request,
            lambda selection: [
                Action("PL-010", "unknown", depends_on=("PL-011",)),
                Action("PL-011", "unknown", depends_on=("PL-010",)),
            ],
        )


def test_learner_records_missed_expected_lenses_as_positive_examples(tmp_path):
    """A correct lens omitted by the old selector becomes a learnable positive label."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl")
    selection = controller.select(SelectionRequest(
        task="Fix API bug", explicit_focus=("quality",),
    ))
    assert "security" not in selection.focus
    controller.record_outcome(
        "PL-020", selection, task_success=True, rework_count=0,
        evidence="Reviewer identified a missed security review concern",
        reviewed=True, expected_focus=("security",),
        expected_lenses=tuple(set(selection.lenses) | {"security"}),
        expected_workflow=selection.workflow,
    )
    assert controller.learner.score("focus", "security") > 0.5
    assert controller.learner.score("lens", "security") > 0.5


def test_one_immutable_review_record_per_pl_task(tmp_path):
    """Duplicate task reviews cannot silently inflate accuracy or rework metrics."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl")
    selection = controller.select(SelectionRequest(task="Fix API bug"))
    kwargs = {
        "task_success": True, "rework_count": 0,
        "evidence": "reviewed final result", "reviewed": True,
        "expected_focus": selection.focus, "expected_lenses": selection.lenses,
        "expected_workflow": selection.workflow,
    }
    controller.record_outcome("PL-030", selection, **kwargs)
    with pytest.raises(ValueError, match="already recorded"):
        controller.record_outcome("PL-030", selection, **kwargs)


def test_benchmark_becomes_stale_when_reviewed_learning_history_changes(tmp_path):
    """A candidate must be rebenchmarked after new reviewed outcomes arrive."""
    controller = AdaptivePlanningController(tmp_path / "learning.jsonl")
    request = SelectionRequest(task="Fix API bug", risk="low")
    baseline = select_attributes(request)
    case = BenchmarkCase(request, ("security",), baseline.lenses, baseline.workflow)

    def candidate(request, learner=None):
        return replace(select_attributes(request, learner=learner), focus=("security",))

    result = controller.benchmark_proposal("security-focus-stale", candidate, [case, case])
    assert result["eligible_for_approval"]
    selection = controller.select(request)
    controller.record_outcome(
        "PL-099", selection, task_success=True, rework_count=0,
        evidence="new reviewed selection labels",
        reviewed=True, expected_focus=selection.focus,
        expected_lenses=selection.lenses, expected_workflow=selection.workflow,
    )
    with pytest.raises(ValueError, match="rebenchmark"):
        controller.approve_proposal("security-focus-stale", approved=True)



def test_pattern_detector_finds_repeated_missed_expected_focus(tmp_path):
    """The detector reports false negatives, not only failures of selected lenses."""
    controller = AdaptivePlanningController(
        tmp_path / "learning.jsonl", min_pattern_samples=3,
    )
    selection = controller.select(SelectionRequest(
        task="Fix API bug", explicit_focus=("quality",),
    ))
    assert "security" not in selection.focus
    for index in range(3):
        controller.record_outcome(
            f"PL-MISS-{index}", selection,
            task_success=True, rework_count=0,
            evidence=f"reviewed missed security focus {index}",
            reviewed=True, expected_focus=("security",),
            expected_lenses=selection.lenses,
            expected_workflow=selection.workflow,
        )
    pattern = next(
        item for item in controller.detect_patterns()
        if item["attribute"] == "focus" and item["value"] == "security"
    )
    assert pattern["pattern"] == "missed_expected_attribute"
    assert pattern["false_negatives"] == 3
    assert pattern["false_positives"] == 0
    assert pattern["selection_error_rate"] == 1.0
