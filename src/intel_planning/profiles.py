"""Risk-based planning and task-execution profile definitions."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PlanningProfile:
    """Describe analysis depth and minimum planning outputs."""
    name: str
    purpose: str
    use_when: str
    required_outputs: tuple[str, ...]
    escalation_signal: str


@dataclass(frozen=True)
class TaskingProfile:
    """Describe safe work decomposition and execution coordination."""
    name: str
    purpose: str
    use_when: str
    coordination: str
    safeguards: tuple[str, ...]


PLANNING_PROFILES = {
    "micro": PlanningProfile(
        "micro", "Tiny, reversible change",
        "One obvious edit with known location, negligible risk, and an immediate check.",
        ("scope", "single task", "one acceptance check"),
        "Any uncertainty, cross-file impact, or behavior change beyond the stated edit.",
    ),
    "quick": PlanningProfile(
        "quick", "Bounded low-risk change",
        "One small feature or bug fix with known paths and limited uncertainty.",
        ("brief", "ordered tasks", "acceptance checks", "focused tests", "gap list"),
        "Cross-component impact, hidden dependencies, or unresolved requirements.",
    ),
    "standard": PlanningProfile(
        "standard", "Multi-file feature",
        "Several related files, moderate uncertainty, or a normal product feature.",
        ("requirements", "REQ-to-PL traceability", "impact analysis", "risks",
         "dependencies", "verification plan", "relevant diagrams"),
        "Security, migration, architectural, or broad integration risk.",
    ),
    "deep": PlanningProfile(
        "deep", "High-impact engineering change",
        "Architecture changes, migrations, external integrations, or significant uncertainty.",
        ("standard outputs", "alternatives", "failure modes", "simulation",
         "staged verification", "rollout and rollback plan"),
        "Critical safety, compliance, or business-continuity impact requiring formal review.",
    ),
    "critical": PlanningProfile(
        "critical", "Mission-critical or high-consequence change",
        "Security boundaries, sensitive data, financial integrity, compliance, or outage-critical systems.",
        ("deep outputs", "threat and abuse analysis", "independent review",
         "recovery evidence", "audit trail", "explicit go/no-go gate"),
        "Any missing evidence, unresolved blocker, failed control, or unapproved risk.",
    ),
}

TASKING_PROFILES = {
    "atomic": TaskingProfile(
        "atomic", "One small independently verifiable task",
        "A tiny change with no useful parallel work.",
        "One task at a time; keep the diff small.",
        ("Define a rollback or revert path.", "Run the focused check before closing."),
    ),
    "sequential": TaskingProfile(
        "sequential", "Dependency-ordered implementation",
        "Tasks share state, schema, interfaces, or tightly coupled files.",
        "Complete and verify prerequisites before dependent tasks.",
        ("Declare dependencies.", "Update progress after each task.", "Revalidate downstream assumptions."),
    ),
    "parallel": TaskingProfile(
        "parallel", "Independent work streams",
        "Tasks have separate ownership and minimal shared-file or shared-state contention.",
        "Split by bounded component; integrate through explicit contracts.",
        ("Declare file ownership.", "Avoid concurrent edits to shared files.", "Run integration tests after merge."),
    ),
    "gated": TaskingProfile(
        "gated", "Approval-controlled high-risk execution",
        "Security, data, production, migration, or release-critical work.",
        "Use explicit checkpoints and human approval between phases.",
        ("No implementation before approval.", "Require evidence at each gate.",
         "Keep rollback and recovery steps reviewable."),
    ),
}


def get_planning_profile(name: str) -> PlanningProfile:
    """Return a named planning profile or raise a helpful ValueError."""
    try:
        return PLANNING_PROFILES[name.lower()]
    except KeyError as exc:
        raise ValueError(f"unknown planning profile: {name}") from exc


def get_tasking_profile(name: str) -> TaskingProfile:
    """Return a named tasking profile or raise a helpful ValueError."""
    try:
        return TASKING_PROFILES[name.lower()]
    except KeyError as exc:
        raise ValueError(f"unknown tasking profile: {name}") from exc


def recommend_profiles(*, risk: str, scope: str, uncertainty: str) -> tuple[str, str]:
    """Recommend planning and tasking profiles from explicit qualitative inputs.

    This is a transparent ruleset, not an ML prediction. Callers must review
    the recommendation and escalate when repository evidence warrants it.
    """
    risk, scope, uncertainty = risk.lower(), scope.lower(), uncertainty.lower()
    if risk not in {"low", "medium", "high", "critical"}:
        raise ValueError("risk must be low, medium, high, or critical")
    if scope not in {"single", "multi", "cross-system"}:
        raise ValueError("scope must be single, multi, or cross-system")
    if uncertainty not in {"low", "medium", "high"}:
        raise ValueError("uncertainty must be low, medium, or high")

    if risk == "critical":
        planning = "critical"
    elif risk == "high" or uncertainty == "high" or scope == "cross-system":
        planning = "deep"
    elif scope == "multi" or uncertainty == "medium" or risk == "medium":
        planning = "standard"
    elif scope == "single" and risk == "low" and uncertainty == "low":
        planning = "micro"
    else:
        planning = "quick"

    if risk in {"high", "critical"}:
        tasking = "gated"
    elif scope == "cross-system":
        tasking = "sequential"
    elif scope == "multi" and uncertainty == "low":
        tasking = "parallel"
    elif scope == "single":
        tasking = "atomic"
    else:
        tasking = "sequential"
    return planning, tasking
