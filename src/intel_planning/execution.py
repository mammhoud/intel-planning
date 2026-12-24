"""Approval-aware, idempotent action execution primitives."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Callable, Mapping


@dataclass(frozen=True)
class Action:
    """A bounded action with explicit dependencies and risk classification."""
    action_id: str
    handler: str
    risk: str = "low"
    depends_on: tuple[str, ...] = ()
    reversible: bool = True
    requires_approval: bool = False

    def __post_init__(self) -> None:
        """Validate action identity and risk before it enters a plan."""
        if not self.action_id.strip() or not self.handler.strip():
            raise ValueError("action_id and handler must be non-empty")
        if self.risk not in {"low", "medium", "high", "critical"}:
            raise ValueError("risk must be low, medium, high, or critical")


@dataclass(frozen=True)
class ActionResult:
    """Immutable outcome of one action attempt."""
    action_id: str
    status: str
    message: str
    verified: bool = False


class ActionExecutor:
    """Execute allowlisted actions with dependency, approval, and retry gates."""
    def __init__(self, handlers: Mapping[str, Callable[[], object]],
                 verifiers: Mapping[str, Callable[[object], bool]] | None = None) -> None:
        """Create an executor with explicit host-provided handlers."""
        self.handlers = dict(handlers)
        self.verifiers = dict(verifiers or {})
        self.results: dict[str, ActionResult] = {}

    def execute(self, action: Action, *, approved: bool = False,
                go_no_go: bool = False) -> ActionResult:
        """Run one action only after all safety and dependency checks pass.

        High/critical actions require approval; critical actions also require
        explicit go/no-go. Successful actions are idempotently returned.
        """
        previous = self.results.get(action.action_id)
        if previous and previous.status == "succeeded":
            return previous
        if action.handler not in self.handlers:
            return ActionResult(action.action_id, "blocked", "handler is not allowlisted")
        if any(self.results.get(dep, ActionResult(dep, "missing", "")).status != "succeeded"
               for dep in action.depends_on):
            return ActionResult(action.action_id, "blocked", "dependencies are not complete")
        if (action.requires_approval or action.risk in {"high", "critical"}) and not approved:
            return ActionResult(action.action_id, "approval_required", "human approval is required")
        if action.risk == "critical" and not go_no_go:
            return ActionResult(action.action_id, "go_no_go_required", "explicit go/no-go is required")
        try:
            output = self.handlers[action.handler]()
            verifier = self.verifiers.get(action.action_id)
            verified = verifier(output) if verifier else action.risk in {"low", "medium"}
            if not verified:
                result = ActionResult(action.action_id, "verification_failed",
                                      "handler completed but verification did not pass")
            else:
                result = ActionResult(action.action_id, "succeeded",
                                      "action completed and verified", True)
        except Exception as exc:
            result = ActionResult(action.action_id, "failed", f"{type(exc).__name__}: {exc}")
        self.results[action.action_id] = result
        return result

    def report(self) -> list[dict[str, object]]:
        """Return a stable, JSON-compatible execution report."""
        return [asdict(self.results[key]) for key in sorted(self.results)]
