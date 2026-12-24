"""Closed-loop adaptive planning controller with integrity-checked learning.

The controller connects deterministic selection, reviewed task outcomes,
benchmark-gated rule proposals, and approval-aware execution. It never grants
approval or applies a candidate policy without an explicit human decision.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from .execution import Action, ActionExecutor
from .graphs import GraphEngine
from .learning import LearningEvent, OutcomeLearner
from .selector import AttributeSelection, SelectionRequest, VALID_LENSES, WORKFLOW_LENSES, select_attributes

_GENESIS = "0" * 64
_MANDATORY_HIGH_RISK = frozenset({"security", "recovery"})


def _canonical(value: Mapping[str, Any]) -> str:
    """Serialize a mapping deterministically for integrity hashing."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest(value: Mapping[str, Any]) -> str:
    """Return the SHA-256 digest of a canonical mapping."""
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class AdaptiveOutcome:
    """Reviewed result for one PL task and the selection that guided it."""

    task_id: str
    workflow: str
    focus: tuple[str, ...]
    lenses: tuple[str, ...]
    task_success: bool
    rework_count: int
    evidence_sha256: str
    reviewed: bool
    expected_focus: tuple[str, ...] = ()
    expected_lenses: tuple[str, ...] = ()
    expected_workflow: str | None = None
    selection_confidence: float = 0.0
    note: str = ""

    def __post_init__(self) -> None:
        """Reject incomplete, unreviewed, or untraceable outcome records."""
        if (not isinstance(self.task_id, str) or not self.task_id.strip()
                or not isinstance(self.workflow, str) or not self.workflow.strip()):
            raise ValueError("task_id and workflow must be non-empty strings")
        for field_name in ("focus", "lenses", "expected_focus", "expected_lenses"):
            values = getattr(self, field_name)
            if (not isinstance(values, (tuple, list)) or any(
                not isinstance(value, str) or value not in VALID_LENSES for value in values
            ) or len(set(values)) != len(values)):
                raise ValueError(f"{field_name} must contain unique supported lens names")
        if self.reviewed is not True:
            raise ValueError("only explicitly reviewed outcomes may enter adaptive learning")
        if not isinstance(self.task_success, bool):
            raise ValueError("task_success must be boolean")
        if isinstance(self.rework_count, bool) or not isinstance(self.rework_count, int) or self.rework_count < 0:
            raise ValueError("rework_count must be a non-negative integer")
        if not isinstance(self.evidence_sha256, str) or len(self.evidence_sha256) != 64 or any(
            char not in "0123456789abcdef" for char in self.evidence_sha256
        ):
            raise ValueError("evidence_sha256 must be a lowercase SHA-256 digest")
        if (isinstance(self.selection_confidence, bool)
                or not isinstance(self.selection_confidence, (int, float))
                or not 0.0 <= self.selection_confidence <= 1.0):
            raise ValueError("selection_confidence must be between 0 and 1")
        if not isinstance(self.note, str):
            raise ValueError("note must be text")
        if self.expected_workflow is not None and (
            not isinstance(self.expected_workflow, str) or not self.expected_workflow.strip()
        ):
            raise ValueError("expected_workflow must be non-empty text when supplied")


class IntegrityLedger:
    """Persist append-only reviewed outcomes with a verifiable hash chain.

    The ledger is rewritten atomically after each append. A broken sequence,
    altered payload, invalid digest, or broken previous-hash link fails closed.
    This protects integrity against accidental or unsophisticated tampering;
    it is not a digital signature or a multi-writer database.
    """

    def __init__(self, path: str | Path) -> None:
        """Load and verify an existing ledger, or start an empty ledger."""
        self.path = Path(path)
        self.records: list[AdaptiveOutcome] = []
        self._envelopes: list[dict[str, Any]] = []
        if self.path.exists():
            self.load()

    def load(self) -> list[AdaptiveOutcome]:
        """Reload the ledger and validate every sequence and hash link."""
        if not self.path.exists():
            self.records = []
            self._envelopes = []
            return []
        records: list[AdaptiveOutcome] = []
        envelopes: list[dict[str, Any]] = []
        seen_tasks: set[str] = set()
        previous = _GENESIS
        for line_number, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                envelope = json.loads(line)
                if not isinstance(envelope, dict) or envelope.get("version") != 1:
                    raise ValueError("unsupported ledger envelope")
                if envelope.get("sequence") != line_number:
                    raise ValueError("sequence mismatch")
                if envelope.get("previous_hash") != previous:
                    raise ValueError("previous hash mismatch")
                payload = envelope.get("record")
                if not isinstance(payload, dict):
                    raise ValueError("record must be an object")
                body = {
                    "version": envelope["version"],
                    "sequence": envelope["sequence"],
                    "previous_hash": envelope["previous_hash"],
                    "record": payload,
                }
                expected = _digest(body)
                if envelope.get("record_hash") != expected:
                    raise ValueError("record hash mismatch")
                normalized = dict(payload)
                for key in ("focus", "lenses", "expected_focus", "expected_lenses"):
                    normalized[key] = tuple(normalized.get(key, ()))
                outcome = AdaptiveOutcome(**normalized)
                if outcome.task_id in seen_tasks:
                    raise ValueError("duplicate task_id in reviewed outcome ledger")
                seen_tasks.add(outcome.task_id)
                records.append(outcome)
                envelopes.append(envelope)
                previous = expected
            except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                raise ValueError(f"learning ledger integrity failure at line {line_number}: {exc}") from exc
        self.records = records
        self._envelopes = envelopes
        return list(records)

    def append(self, outcome: AdaptiveOutcome) -> None:
        """Append one reviewed outcome and atomically persist the verified chain."""
        if not isinstance(outcome, AdaptiveOutcome):
            raise TypeError("outcome must be an AdaptiveOutcome")
        # Revalidate the on-disk tail before writing so external edits fail closed.
        if self.path.exists():
            self.load()
        if any(record.task_id == outcome.task_id for record in self.records):
            raise ValueError(f"task outcome already recorded: {outcome.task_id}")
        previous = self._envelopes[-1]["record_hash"] if self._envelopes else _GENESIS
        body = {
            "version": 1,
            "sequence": len(self._envelopes) + 1,
            "previous_hash": previous,
            "record": asdict(outcome),
        }
        envelope = {**body, "record_hash": _digest(body)}
        next_envelopes = [*self._envelopes, envelope]
        serialized = "".join(_canonical(item) + "\n" for item in next_envelopes)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(serialized, encoding="utf-8")
        temporary.replace(self.path)
        self._envelopes = next_envelopes
        self.records.append(outcome)

    def verify(self) -> dict[str, Any]:
        """Return ledger integrity and record-count metadata."""
        self.load()
        return {
            "valid": True,
            "records": len(self.records),
            "head": self._envelopes[-1]["record_hash"] if self._envelopes else _GENESIS,
            "path": str(self.path),
        }


def _set_score(actual: Sequence[str], expected: Sequence[str]) -> dict[str, float]:
    """Calculate precision, recall, and F1 for a selected attribute set."""
    predicted, truth = set(actual), set(expected)
    if not predicted and not truth:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    true_positive = len(predicted & truth)
    precision = true_positive / len(predicted) if predicted else 0.0
    recall = true_positive / len(truth) if truth else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


@dataclass(frozen=True)
class BenchmarkCase:
    """A labeled historical request used to compare selection policies."""

    request: SelectionRequest
    expected_focus: tuple[str, ...]
    expected_lenses: tuple[str, ...]
    expected_workflow: str


class AdaptivePlanningController:
    """Coordinate selection, learning, benchmark proposals, and gated execution.

    The default ledger path is .intel-planning/adaptive-learning.jsonl. Existing
    records are loaded and integrity-checked during construction. Only reviewed
    outcomes are persisted. Learned scores can break selector ties but cannot
    remove mandatory lenses, override explicit choices, or approve actions.
    """

    def __init__(
        self,
        ledger_path: str | Path = ".intel-planning/adaptive-learning.jsonl",
        *,
        executor: ActionExecutor | None = None,
        min_pattern_samples: int = 3,
        rework_threshold: int = 1,
    ) -> None:
        """Initialize the controller and automatically verify/load its ledger."""
        if min_pattern_samples < 2:
            raise ValueError("min_pattern_samples must be at least 2")
        if rework_threshold < 1:
            raise ValueError("rework_threshold must be at least 1")
        self.ledger = IntegrityLedger(ledger_path)
        self.executor = executor or ActionExecutor({})
        self.min_pattern_samples = min_pattern_samples
        self.rework_threshold = rework_threshold
        self.selector: Callable[..., AttributeSelection] = select_attributes
        self._proposals: dict[str, dict[str, Any]] = {}
        self.learner = self._build_learner()

    def _build_learner(self) -> OutcomeLearner:
        """Learn only from reviewed labels, never infer label correctness from task success."""
        events: list[LearningEvent] = []
        for item in self.ledger.records:
            for lens in set(item.lenses) | set(item.expected_lenses):
                if item.expected_lenses:
                    events.append(LearningEvent(
                        "lens", lens, lens in item.expected_lenses, item.evidence_sha256,
                        f"reviewed task {item.task_id}",
                    ))
            for lens in set(item.focus) | set(item.expected_focus):
                if item.expected_focus:
                    events.append(LearningEvent(
                        "focus", lens, lens in item.expected_focus, item.evidence_sha256,
                        f"reviewed task {item.task_id}",
                    ))
            if item.expected_workflow:
                events.append(LearningEvent(
                    "workflow", item.workflow, item.workflow == item.expected_workflow,
                    item.evidence_sha256, f"reviewed task {item.task_id}",
                ))
        return OutcomeLearner(events)

    def select(self, request: SelectionRequest) -> AttributeSelection:
        """Select planning attributes using verified feedback as a tie-breaker."""
        return self.selector(request, learner=self.learner)

    def record_outcome(
        self,
        task_id: str,
        selection: AttributeSelection,
        *,
        task_success: bool,
        rework_count: int,
        evidence: str,
        reviewed: bool,
        expected_focus: Sequence[str] = (),
        expected_lenses: Sequence[str] = (),
        expected_workflow: str | None = None,
        note: str = "",
    ) -> AdaptiveOutcome:
        """Persist a reviewed PL-task outcome linked to its selection and evidence."""
        if reviewed is not True:
            raise ValueError("outcome must be explicitly reviewed before learning")
        if any(item.task_id == task_id for item in self.ledger.records):
            raise ValueError(f"task outcome already recorded: {task_id}")
        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError("review evidence must be non-empty text")
        if isinstance(expected_focus, str):
            expected_focus = (expected_focus,)
        if isinstance(expected_lenses, str):
            expected_lenses = (expected_lenses,)
        outcome = AdaptiveOutcome(
            task_id=task_id,
            workflow=selection.workflow,
            focus=tuple(selection.focus),
            lenses=tuple(selection.lenses),
            task_success=task_success,
            rework_count=rework_count,
            evidence_sha256=hashlib.sha256(evidence.encode("utf-8")).hexdigest(),
            reviewed=True,
            expected_focus=tuple(expected_focus),
            expected_lenses=tuple(expected_lenses),
            expected_workflow=expected_workflow,
            selection_confidence=selection.confidence,
            note=note,
        )
        self.ledger.append(outcome)
        self.learner = self._build_learner()
        return outcome

    def metrics(self) -> dict[str, Any]:
        """Measure selection accuracy, workflow accuracy, and rework from reviews."""
        rows = self.ledger.records
        if not rows:
            return {
                "reviewed_tasks": 0, "selection_accuracy": None,
                "focus_precision": None, "focus_recall": None, "focus_f1": None,
                "lens_precision": None, "lens_recall": None, "lens_f1": None,
                "workflow_accuracy": None, "rework_rate": None, "average_rework": None,
            }
        focus_scores = [_set_score(row.focus, row.expected_focus)
                        for row in rows if row.expected_focus]
        lens_scores = [_set_score(row.lenses, row.expected_lenses)
                       for row in rows if row.expected_lenses]
        workflow_rows = [row for row in rows if row.expected_workflow]
        def mean_score(scores: list[dict[str, float]], key: str) -> float | None:
            """Average one set-based metric across records with reviewer labels."""
            return sum(item[key] for item in scores) / len(scores) if scores else None

        focus_precision = mean_score(focus_scores, "precision")
        focus_recall = mean_score(focus_scores, "recall")
        focus_f1 = mean_score(focus_scores, "f1")
        lens_precision = mean_score(lens_scores, "precision")
        lens_recall = mean_score(lens_scores, "recall")
        lens_f1 = mean_score(lens_scores, "f1")
        workflow_accuracy = (
            sum(row.workflow == row.expected_workflow for row in workflow_rows) / len(workflow_rows)
            if workflow_rows else None
        )
        measured = [value for value in (focus_f1, lens_f1, workflow_accuracy) if value is not None]
        return {
            "reviewed_tasks": len(rows),
            "selection_accuracy": sum(measured) / len(measured) if measured else None,
            "focus_precision": focus_precision,
            "focus_recall": focus_recall,
            "focus_f1": focus_f1,
            "lens_precision": lens_precision,
            "lens_recall": lens_recall,
            "lens_f1": lens_f1,
            "workflow_accuracy": workflow_accuracy,
            "rework_rate": sum(row.rework_count >= self.rework_threshold for row in rows) / len(rows),
            "average_rework": sum(row.rework_count for row in rows) / len(rows),
            "successful_tasks": sum(row.task_success for row in rows),
        }

    def detect_patterns(self) -> list[dict[str, Any]]:
        """Find recurring selection errors and poor outcomes by workflow and dimension.

        When reviewer labels exist, the detector distinguishes false-positive
        selections from missed expected attributes. Unlabeled outcomes remain
        useful for operational failure/rework signals, but are never presented
        as evidence that a particular selection was incorrect.
        """
        buckets: dict[tuple[str, str, str], list[AdaptiveOutcome]] = {}
        for row in self.ledger.records:
            for attribute, actual, expected in (
                ("focus", row.focus, row.expected_focus),
                ("lens", row.lenses, row.expected_lenses),
            ):
                for value in set(actual) | set(expected):
                    buckets.setdefault((row.workflow, attribute, value), []).append(row)

        patterns = []
        for (workflow, attribute, value), rows in buckets.items():
            if len(rows) < self.min_pattern_samples:
                continue
            false_positives = false_negatives = labeled_samples = 0
            operational_failures = 0
            for row in rows:
                actual = set(row.focus if attribute == "focus" else row.lenses)
                expected = set(row.expected_focus if attribute == "focus" else row.expected_lenses)
                if expected:
                    labeled_samples += 1
                    false_positives += int(value in actual and value not in expected)
                    false_negatives += int(value not in actual and value in expected)
                operational_failures += int(
                    not row.task_success or row.rework_count >= self.rework_threshold
                )

            selection_errors = false_positives + false_negatives
            selection_error_rate = (
                selection_errors / labeled_samples if labeled_samples else None
            )
            outcome_failure_rate = operational_failures / len(rows)
            if ((selection_error_rate is not None and selection_error_rate >= 0.5)
                    or outcome_failure_rate >= 0.5):
                if false_negatives > false_positives:
                    direction = "missed_expected_attribute"
                elif false_positives > false_negatives:
                    direction = "unnecessary_selected_attribute"
                else:
                    direction = "repeated_failure_or_rework"
                patterns.append({
                    "workflow": workflow,
                    "attribute": attribute,
                    "focus": value,
                    "value": value,
                    "samples": len(rows),
                    "labeled_samples": labeled_samples,
                    "false_positives": false_positives,
                    "false_negatives": false_negatives,
                    "selection_error_rate": selection_error_rate,
                    "failure_or_rework_rate": outcome_failure_rate,
                    "pattern": direction,
                    "recommendation": (
                        f"Review the {attribute} rule for {value!r} in {workflow}. "
                        f"Observed pattern: {direction}; compare trigger phrases and "
                        "repository evidence against reviewed labels before changing rules."
                    ),
                })
        return sorted(patterns, key=lambda item: (
            -(item["selection_error_rate"] or 0.0),
            -item["failure_or_rework_rate"], -item["samples"],
            item["workflow"], item["attribute"], item["value"],
        ))

    def benchmark_proposal(
        self,
        proposal_id: str,
        candidate_selector: Callable[..., AttributeSelection],
        cases: Iterable[BenchmarkCase],
        *,
        minimum_improvement: float = 0.02,
    ) -> dict[str, Any]:
        """Benchmark a candidate selector against the active policy on labeled cases."""
        if not proposal_id.strip():
            raise ValueError("proposal_id must be non-empty")
        dataset = tuple(cases)
        if len(dataset) < 2:
            raise ValueError("benchmark requires at least two labeled cases")
        if not 0.0 <= minimum_improvement <= 1.0:
            raise ValueError("minimum_improvement must be between 0 and 1")

        def evaluate(policy: Callable[..., AttributeSelection]) -> dict[str, Any]:
            focus, lenses, workflows, safety_violations = [], [], [], 0
            for case in dataset:
                baseline = select_attributes(case.request)
                result = policy(case.request, learner=self.learner)
                focus.append(_set_score(result.focus, case.expected_focus)["f1"])
                lenses.append(_set_score(result.lenses, case.expected_lenses)["f1"])
                workflows.append(float(result.workflow == case.expected_workflow))
                required = (
                    set(case.request.explicit_lenses)
                    | set(case.request.explicit_focus)
                    | set(WORKFLOW_LENSES.get(baseline.workflow, ()))
                    | {"quality", "provenance"}
                )
                if baseline.risk in {"high", "critical"}:
                    required.update(_MANDATORY_HIGH_RISK)
                if not required <= set(result.lenses):
                    safety_violations += 1
            components = [sum(values) / len(values) for values in (focus, lenses, workflows)]
            return {
                "focus_f1": components[0], "lens_f1": components[1],
                "workflow_accuracy": components[2],
                "score": sum(components) / len(components),
                "safety_violations": safety_violations,
            }

        baseline = evaluate(self.selector)
        candidate = evaluate(candidate_selector)
        result = {
            "proposal_id": proposal_id,
            "cases": len(dataset),
            "baseline": baseline,
            "candidate": candidate,
            "improvement": candidate["score"] - baseline["score"],
            "minimum_improvement": minimum_improvement,
            "eligible_for_approval": (
                candidate["safety_violations"] == 0
                and candidate["score"] >= baseline["score"] + minimum_improvement
            ),
            "approved": False,
        }
        self._proposals[proposal_id] = {
            "selector": candidate_selector,
            "benchmark": result,
            "ledger_head": self.ledger.verify()["head"],
        }
        return result

    def approve_proposal(self, proposal_id: str, *, approved: bool) -> dict[str, Any]:
        """Activate a benchmark-qualified selector only after explicit approval."""
        if not approved:
            raise ValueError("explicit approval is required to activate a rule proposal")
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            raise KeyError(f"unknown or unbenchmarked proposal: {proposal_id}")
        result = proposal["benchmark"]
        if proposal["ledger_head"] != self.ledger.verify()["head"]:
            raise ValueError("learning ledger changed since benchmark; rebenchmark before approval")
        if not result["eligible_for_approval"]:
            raise ValueError("proposal did not meet benchmark improvement and safety gates")
        self.selector = proposal["selector"]
        result["approved"] = True
        return result

    def run_cycle(
        self,
        request: SelectionRequest,
        planner: Callable[[AttributeSelection], Iterable[Action]],
        *,
        approvals: Mapping[str, bool] | None = None,
        go_no_go: Mapping[str, bool] | None = None,
        reviewed_outcomes: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Run ANALYZE → PLAN → EXECUTE → VERIFY → LEARN with explicit gates.

        The planner returns bounded Action objects. The executor invokes
        registered host handlers; approvals are supplied per action. Learning
        occurs only for outcomes explicitly marked reviewed and linked to
        non-empty evidence. This method never infers or fabricates approval.
        """
        approvals = approvals or {}
        go_no_go = go_no_go or {}
        reviewed_outcomes = reviewed_outcomes or {}
        selection = self.select(request)
        planned = tuple(planner(selection))
        if any(not isinstance(action, Action) for action in planned):
            raise TypeError("planner must return only Action instances")
        action_ids = [action.action_id for action in planned]
        if len(set(action_ids)) != len(action_ids):
            raise ValueError("planned action IDs must be unique")
        known_ids = set(action_ids)
        action_graph = GraphEngine.from_dict({
            "nodes": [{"id": action.action_id, "label": action.action_id,
                       "risk": action.risk} for action in planned],
            "edges": [
                {"source": dependency, "target": action.action_id, "kind": "depends_on"}
                for action in planned for dependency in action.depends_on
                if dependency in known_ids
            ],
        })
        graph_result = action_graph.analyze()
        if not graph_result.is_dag:
            raise ValueError("planned action dependencies contain a cycle: "
                             + ", ".join(graph_result.cycle_nodes))
        action_by_id = {action.action_id: action for action in planned}
        actions = tuple(action_by_id[action_id] for action_id in graph_result.topological_order)
        execution_results = []
        learned = []
        for action in actions:
            result = self.executor.execute(
                action,
                approved=bool(approvals.get(action.action_id, False)),
                go_no_go=bool(go_no_go.get(action.action_id, False)),
            )
            execution_results.append(asdict(result))
            review = reviewed_outcomes.get(action.action_id)
            if (review and review.get("reviewed") is True
                    and result.status in {"succeeded", "verification_failed", "failed"}):
                if any(item.task_id == action.action_id for item in self.ledger.records):
                    learned.append({"task_id": action.action_id, "status": "already_recorded"})
                    continue
                learned.append(asdict(self.record_outcome(
                    action.action_id, selection,
                    task_success=result.verified and bool(review.get("task_success", True)),
                    rework_count=review.get("rework_count", 0),
                    evidence=review.get("evidence", ""),
                    reviewed=True,
                    expected_focus=review.get("expected_focus", ()),
                    expected_lenses=review.get("expected_lenses", ()),
                    expected_workflow=review.get("expected_workflow"),
                    note=review.get("note", ""),
                )))
        return {
            "phases": ["ANALYZE", "PLAN", "EXECUTE", "VERIFY", "LEARN"],
            "selection": selection.to_dict(),
            "planned_actions": [asdict(action) for action in actions],
            "action_graph": graph_result.to_dict(),
            "execution": execution_results,
            "learned_outcomes": learned,
            "metrics": self.metrics(),
            "patterns": self.detect_patterns(),
        }


__all__ = [
    "AdaptiveOutcome", "IntegrityLedger", "BenchmarkCase",
    "AdaptivePlanningController",
]
