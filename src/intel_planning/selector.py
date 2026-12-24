"""Evidence-based automatic selection of planning attributes."""
from __future__ import annotations
import re
from dataclasses import asdict, dataclass, field
from pathlib import PurePosixPath
from typing import Iterable
from .profiles import recommend_profiles
from .learning import OutcomeLearner

VALID_LENSES = frozenset({
    "environment", "architecture", "dependency", "deprecation", "security",
    "data", "quality", "operations", "accessibility", "documentation", "cost",
    "context", "retrieval", "prompt", "evaluation", "privacy", "requirements",
    "provenance", "recovery", "compatibility", "performance", "freshness",
})
WORKFLOW_RULES = {
    "DEPRECATION": (r"\bdeprecat", r"\bretir", r"\bsunset\b", r"\bremove (?:the )?(?:legacy|old|deprecated)\b"),
    "MIGRATION": (r"\bmigrat", r"\bschema change\b", r"\bdata transition\b", r"\bupgrade (?:the )?(?:runtime|database|framework|api)\b"),
    "INCIDENT": (r"\bincident\b", r"\boutage\b", r"\bproduction failure\b", r"\bsecurity breach\b", r"\bdata loss\b"),
    "RELEASE": (r"\brelease\b", r"\bpublish", r"\bdeploy", r"\bversion bump\b", r"\bship\b"),
    "DOCS": (r"\bdocumentation only\b", r"\breadme\b", r"\bdocs? only\b", r"\bupdate (?:the )?(?:guide|documentation|docs)\b"),
    "REFACTOR": (r"\brefactor", r"\brestructure\b", r"\bextract (?:a )?module\b", r"\bno behavior change\b"),
    "BUG": (r"\bbug\b", r"\bdefect\b", r"\bregression\b", r"\bfix", r"\bdoes not work\b", r"\bbroken\b"),
    "FEATURE": (r"\bfeature\b", r"\badd (?:a |an |the )?(?:new )?(?:endpoint|screen|workflow|capability)\b", r"\bimplement\b", r"\bintroduce\b", r"\bbuild\b"),
    "DISCOVERY": (r"\binvestigat", r"\banaly[sz]e\b", r"\bexplore\b", r"\bunknown behavior\b", r"\bwhat exists\b"),
}
WORKFLOW_PRIORITY = {
    "INCIDENT": 0, "DEPRECATION": 1, "MIGRATION": 2, "RELEASE": 3,
    "BUG": 4, "FEATURE": 5, "REFACTOR": 6, "DOCS": 7, "DISCOVERY": 8,
}
WORKFLOW_LENSES = {
    "DISCOVERY": ("environment", "architecture", "dependency", "provenance"),
    "FEATURE": ("requirements", "architecture", "quality", "documentation"),
    "CHANGE": ("requirements", "dependency", "compatibility", "quality"),
    "BUG": ("quality", "dependency", "security"),
    "REFACTOR": ("architecture", "dependency", "quality"),
    "MIGRATION": ("data", "dependency", "operations", "security", "compatibility"),
    "DEPRECATION": ("deprecation", "dependency", "documentation"),
    "INCIDENT": ("security", "operations", "recovery", "provenance"),
    "DOCS": ("documentation", "dependency", "quality"),
    "RELEASE": ("operations", "security", "quality", "documentation"),
}
LENS_RULES = {
    "environment": (r"\binstall\b", r"\btoolchain\b", r"\bruntime\b", r"\bcontainer\b", r"\bci\b"),
    "architecture": (r"\barchitect", r"\bmodule boundary\b", r"\bdesign\b", r"\bstructure\b"),
    "dependency": (r"\bdependenc", r"\bconsumer\b", r"\bcaller\b", r"\bintegration\b", r"\bimpact\b"),
    "deprecation": (r"\bdeprecat", r"\bretir", r"\bsunset\b", r"\bremoval date\b"),
    "security": (r"\bsecurity\b", r"\bauth(?:entication|orization|z)\b", r"\bpermission\b", r"\bsecret\b", r"\bthreat\b", r"\bvulnerab"),
    "data": (r"\bdatabase\b", r"\bschema\b", r"\bsql\b", r"\bdata\b", r"\bledger\b", r"\betl\b", r"\bretention\b"),
    "quality": (r"\btest", r"\bregression\b", r"\bquality\b", r"\bcoverage\b", r"\blint\b", r"\btype.?check\b"),
    "operations": (r"\bdeploy", r"\bproduction\b", r"\brollback\b", r"\bmonitor", r"\bci/?cd\b"),
    "accessibility": (r"\ba11y\b", r"\baccessibility\b", r"\bscreen reader\b", r"\bkeyboard navigation\b", r"\bcontrast\b"),
    "documentation": (r"\bdocs?\b", r"\breadme\b", r"\bguide\b", r"\bchangelog\b", r"\bexamples?\b"),
    "cost": (r"\bcost\b", r"\bbudget\b", r"\btoken", r"\boptimi[sz]"),
    "context": (r"\bcontext\b", r"\bprompt\b", r"\bskill\b", r"\bagent\b", r"\bmemory\b"),
    "retrieval": (r"\bretriev", r"\bsearch\b", r"\bindex", r"\bselect", r"\bcontext window\b"),
    "prompt": (r"\bprompt\b", r"\binstruction\b", r"\btoken budget\b"),
    "evaluation": (r"\bbenchmark\b", r"\beval", r"\bmeasure", r"\bbaseline\b"),
    "privacy": (r"\bprivacy\b", r"\bpersonal data\b", r"\bpii\b", r"\btelemetry\b", r"\bretention policy\b"),
    "requirements": (r"\brequirement\b", r"\bacceptance criteria\b", r"\buser story\b", r"\buse case\b"),
    "provenance": (r"\bevidence\b", r"\bsource of truth\b", r"\bprovenance\b", r"\bverified\b"),
    "recovery": (r"\brecover", r"\brollback\b", r"\brestore\b", r"\bbackup\b"),
    "compatibility": (r"\bcompatib", r"\bbackward", r"\bbreaking change\b", r"\bapi contract\b"),
    "performance": (r"\bperformance\b", r"\blatency\b", r"\bthroughput\b", r"\bmemory usage\b", r"\bscale\b"),
}
CRITICAL = (r"\bfinancial integrity\b", r"\bpayment settlement\b", r"\bproduction outage\b", r"\bcredential exposure\b", r"\bpersonal data breach\b", r"\bcompliance\b", r"\bcritical security\b", r"\bdata loss\b")
HIGH = (r"\bsecurity\b", r"\bauth\b", r"\bauthori[sz]ation\b", r"\bpermissions?\b", r"\biam\b", r"\bprivacy\b", r"\bpersonal data\b", r"\bproduction\b", r"\bmigration\b", r"\bpayments?\b", r"\bledger\b", r"\brollback\b")
UNCERTAIN = (r"\bunknown\b", r"\bunclear\b", r"\binvestigat", r"\bnot sure\b", r"\bdiscover\b", r"\bexplore\b", r"\bno known path\b")
CROSS = (r"\bcross.?system\b", r"\bmultiple services\b", r"\bend.?to.?end\b", r"\bfull stack\b", r"\bmonorepo wide\b", r"\bplatform wide\b")


@dataclass(frozen=True)
class SelectionEvidence:
    """Explain a selected attribute with its evidence source and reason."""
    attribute: str
    value: str
    source: str
    reason: str
    score: int = 0


@dataclass(frozen=True)
class SelectionRequest:
    """Task and verified repository facts used by the selector."""
    task: str
    changed_paths: tuple[str, ...] = ()
    repository_signals: tuple[str, ...] = ()
    risk: str | None = None
    scope: str | None = None
    uncertainty: str | None = None
    workflow: str | None = None
    planning_profile: str | None = None
    tasking_profile: str | None = None
    prompt_profile: str | None = None
    explicit_lenses: tuple[str, ...] = ()
    excluded_lenses: tuple[str, ...] = ()
    extra_tags: tuple[str, ...] = ()
    explicit_focus: tuple[str, ...] = ()


@dataclass(frozen=True)
class AttributeSelection:
    """Automatic recommendation with confidence and auditable evidence."""
    workflow: str
    planning_profile: str
    tasking_profile: str
    prompt_profile: str
    risk: str
    scope: str
    uncertainty: str
    lenses: tuple[str, ...]
    tags: tuple[str, ...]
    confidence: float
    needs_review: bool
    evidence: tuple[SelectionEvidence, ...] = field(default_factory=tuple)
    focus: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-compatible selection report."""
        return asdict(self)


def _matches(text: str, patterns: Iterable[str]) -> list[str]:
    """Return matched patterns in stable declaration order."""
    return [pattern for pattern in patterns if re.search(pattern, text, re.I)]


def _path_lenses(paths: tuple[str, ...]) -> set[str]:
    """Infer inspection lenses from observed path families."""
    lenses: set[str] = set()
    for raw in paths:
        path = PurePosixPath(raw.replace("\\", "/"))
        parts = {part.casefold() for part in path.parts}
        suffix = path.suffix.casefold()
        if "migrations" in parts or suffix == ".sql":
            lenses.update(("data", "dependency", "quality"))
        if suffix in {".md", ".rst", ".adoc"} or "docs" in parts:
            lenses.add("documentation")
        if suffix in {".yml", ".yaml", ".toml", ".ini"} or "deploy" in parts or ".github" in parts:
            lenses.update(("environment", "operations"))
        if suffix in {".py", ".rs", ".go", ".java", ".ts", ".tsx", ".js"}:
            lenses.update(("architecture", "quality"))
        if "tests" in parts or path.name.casefold().startswith("test_"):
            lenses.add("quality")
        if parts.intersection({"auth", "security", "permissions", "iam"}):
            lenses.add("security")
        if parts.intersection({"billing", "payments", "ledger", "finance"}):
            lenses.add("data")
    return lenses


def _risk(text: str, explicit: str | None) -> tuple[str, str]:
    """Infer impact conservatively; an explicit value takes precedence."""
    if explicit:
        value = explicit.casefold()
        if value not in {"low", "medium", "high", "critical"}:
            raise ValueError("risk must be low, medium, high, or critical")
        return value, "explicit user input"
    if _matches(text, CRITICAL):
        return "critical", "critical-consequence phrase in task or repository signal"
    if _matches(text, HIGH):
        return "high", "high-risk domain phrase in task or repository signal"
    if re.search(r"\b(?:small|minor|typo|formatting only|one-line)\b", text, re.I):
        return "low", "explicitly bounded low-impact wording"
    return "medium", "conservative default; impact is not yet verified"


def _scope(text: str, paths: tuple[str, ...], explicit: str | None) -> tuple[str, str]:
    """Infer scope from explicit input, task wording, and changed path distribution."""
    if explicit:
        value = explicit.casefold()
        if value not in {"single", "multi", "cross-system"}:
            raise ValueError("scope must be single, multi, or cross-system")
        return value, "explicit user input"
    if _matches(text, CROSS):
        return "cross-system", "cross-system phrase in task"
    workspace_roots = {"apps", "packages", "services", "projects", "crates", "modules", "workspaces"}
    components = {
        f"{parts[0]}/{parts[1]}"
        for p in paths
        if len(parts := PurePosixPath(p.replace("\\", "/")).parts) > 1
        and parts[0].casefold() in workspace_roots
    }
    if len(components) > 1:
        return "cross-system", "paths span distinct declared workspace components"
    if len(paths) > 4 or len({str(PurePosixPath(p).parent) for p in paths}) > 2:
        return "multi", "paths span multiple files or directories"
    if paths:
        return ("single", "one bounded path") if len(paths) == 1 else ("multi", "multiple changed paths")
    if re.search(r"\b(?:several|multiple|many) (?:files|modules|components)\b", text, re.I):
        return "multi", "multi-file scope stated in task"
    return "single", "no cross-component evidence supplied"


def _uncertainty(text: str, paths: tuple[str, ...], explicit: str | None) -> tuple[str, str]:
    """Infer uncertainty without mistaking missing evidence for certainty."""
    if explicit:
        value = explicit.casefold()
        if value not in {"low", "medium", "high"}:
            raise ValueError("uncertainty must be low, medium, or high")
        return value, "explicit user input"
    if _matches(text, UNCERTAIN):
        return "high", "investigation or unknown-state wording"
    if not paths:
        return "medium", "no changed paths supplied; discovery may be required"
    if len(paths) > 4:
        return "medium", "broad path set requires impact verification"
    return "low", "bounded task with supplied paths"


def _workflow(text: str, paths: tuple[str, ...], explicit: str | None) -> tuple[str, float, list[SelectionEvidence]]:
    """Select the best-supported workflow and expose tie/ambiguity confidence."""
    if explicit:
        value = explicit.upper()
        if value not in {*WORKFLOW_RULES, "CHANGE"}:
            raise ValueError(f"unknown workflow: {explicit}")
        return value, 1.0, [SelectionEvidence("workflow", value, "explicit", "explicit user override", 100)]
    scores: dict[str, int] = {}
    evidence: list[SelectionEvidence] = []
    for name, patterns in WORKFLOW_RULES.items():
        matched = _matches(text, patterns)
        if matched:
            scores[name] = len(matched) * 2
            evidence.append(SelectionEvidence("workflow", name, "task_text", "matched " + ", ".join(matched), scores[name]))
    if any("migrations" in PurePosixPath(p.replace("\\", "/")).parts for p in paths):
        scores["MIGRATION"] = scores.get("MIGRATION", 0) + 3
        evidence.append(SelectionEvidence("workflow", "MIGRATION", "changed_paths", "migration directory present", 3))
    if paths and all(PurePosixPath(p).suffix.casefold() in {".md", ".rst", ".adoc"} for p in paths):
        scores["DOCS"] = scores.get("DOCS", 0) + 3
        evidence.append(SelectionEvidence("workflow", "DOCS", "changed_paths", "all paths are documentation", 3))
    if not scores:
        return ("CHANGE", 0.55, evidence) if paths else ("DISCOVERY", 0.45, evidence)
    ranked = sorted(scores.items(), key=lambda pair: (-pair[1], WORKFLOW_PRIORITY.get(pair[0], 99)))
    winner, top = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0
    confidence = 0.5 if len(ranked) > 1 and top == second else min(0.99, 0.55 + (top - second) / max(top, 1) * 0.4)
    return winner, round(confidence, 2), evidence


def select_attributes(request: SelectionRequest, learner: OutcomeLearner | None = None) -> AttributeSelection:
    """Select workflow, profiles, lenses, and tags from task and repo evidence.

    Explicit user choices override inference. Weak confidence, high risk, or
    unknown material facts require review. This function does not crawl files,
    assign real owners, execute tools, or authorize changes.
    """
    task = request.task.strip()
    if not task:
        raise ValueError("task must be non-empty")
    combined = " ".join((task, *request.repository_signals)).casefold()
    risk_context = " ".join((task, *request.changed_paths)).casefold()
    workflow, confidence, evidence = _workflow(task.casefold(), request.changed_paths, request.workflow)
    risk, risk_reason = _risk(risk_context, request.risk)
    scope, scope_reason = _scope(task, request.changed_paths, request.scope)
    uncertainty, uncertainty_reason = _uncertainty(task, request.changed_paths, request.uncertainty)
    valid_planning = {"micro", "quick", "standard", "deep", "critical"}
    valid_tasking = {"atomic", "sequential", "parallel", "gated"}
    valid_prompt = {"minimal", "standard", "comprehensive"}
    if request.planning_profile and request.planning_profile not in valid_planning:
        raise ValueError(f"unknown planning profile: {request.planning_profile}")
    if request.tasking_profile and request.tasking_profile not in valid_tasking:
        raise ValueError(f"unknown tasking profile: {request.tasking_profile}")
    if request.prompt_profile and request.prompt_profile not in valid_prompt:
        raise ValueError(f"unknown prompt profile: {request.prompt_profile}")
    suggested_planning, suggested_tasking = recommend_profiles(risk=risk, scope=scope, uncertainty=uncertainty)
    planning = request.planning_profile or suggested_planning
    tasking = request.tasking_profile or suggested_tasking
    if risk == "critical" and planning != "critical":
        planning = "critical"
    elif risk == "high" and planning in {"micro", "quick", "standard"}:
        planning = "deep"
    if risk in {"high", "critical"}:
        tasking = "gated"
    if risk in {"high", "critical"}:
        prompt = "comprehensive"
    else:
        prompt = request.prompt_profile or ("comprehensive" if planning in {"deep", "critical"} else "minimal" if planning in {"micro", "quick"} else "standard")
    if tasking == "parallel" and not _matches(
        combined, (r"\bindependent (?:tasks|workstreams|work streams)\b",
                   r"\bdisjoint ownership\b", r"\bno shared files\b")
    ):
        tasking = "sequential"
    if planning not in {"micro", "quick", "standard", "deep", "critical"}:
        raise ValueError(f"unknown planning profile: {planning}")
    if tasking not in {"atomic", "sequential", "parallel", "gated"}:
        raise ValueError(f"unknown tasking profile: {tasking}")
    if request.prompt_profile and risk not in {"high", "critical"}:
        prompt = request.prompt_profile
    if prompt not in {"minimal", "standard", "comprehensive"}:
        raise ValueError(f"unknown prompt profile: {prompt}")

    scores: dict[str, int] = {}
    reasons: dict[str, list[str]] = {}
    for lens, patterns in LENS_RULES.items():
        matched = _matches(combined, patterns)
        if matched:
            scores[lens] = len(matched) * 2
            reasons.setdefault(lens, []).append("matched task/repository signals: " + ", ".join(matched))
    for lens in _path_lenses(request.changed_paths):
        scores[lens] = scores.get(lens, 0) + 2
        reasons.setdefault(lens, []).append("observed changed path family")
    for lens in WORKFLOW_LENSES.get(workflow, ()):
        scores[lens] = scores.get(lens, 0) + 2
        reasons.setdefault(lens, []).append(f"required by {workflow} workflow")
    for lens in ("quality", "provenance"):
        scores[lens] = scores.get(lens, 0) + 1
        reasons.setdefault(lens, []).append("baseline evidence safeguard")
    if risk in {"high", "critical"}:
        for lens in ("security", "recovery"):
            scores[lens] = scores.get(lens, 0) + 2
            reasons.setdefault(lens, []).append(f"mandatory safeguard for {risk} risk")

    if len(request.explicit_focus) > 3:
        raise ValueError("explicit_focus accepts at most three lenses")
    if len(set(request.explicit_focus)) != len(request.explicit_focus):
        raise ValueError("explicit_focus values must be unique")
    invalid = (set(request.explicit_lenses) | set(request.excluded_lenses) | set(request.explicit_focus)) - VALID_LENSES
    if invalid:
        raise ValueError("unknown lens: " + ", ".join(sorted(invalid)))
    selected = {name for name, score in scores.items() if score >= 2}
    selected.update(request.explicit_lenses)
    selected.difference_update(request.excluded_lenses)
    selected.update(request.explicit_focus)
    mandatory_lenses = set(WORKFLOW_LENSES.get(workflow, ())) | {"quality", "provenance"}
    if risk in {"high", "critical"}:
        mandatory_lenses.update(("security", "recovery"))
    selected.update(mandatory_lenses)
    lenses = tuple(sorted(selected))
    # Focus is a small, prioritized subset; lenses remain the complete inspection set.
    focus = tuple(request.explicit_focus) or tuple(
        name for name, _ in sorted(
            scores.items(),
            key=lambda item: (-item[1], -(learner.score("focus", item[0]) if learner else 0.5), item[0]),
        ) if name in selected
    )[:3]
    for name in request.explicit_focus:
        evidence.append(SelectionEvidence("focus", name, "explicit", "explicit user focus", 100))
    for name in focus:
        if name not in request.explicit_focus:
            evidence.append(SelectionEvidence("focus", name, "learned_tiebreaker" if learner else "inference", "evidence-weighted priority with reviewed feedback as tie-breaker" if learner else "highest evidence-weighted lens priority", scores.get(name, 0)))
    for name in request.explicit_lenses:
        evidence.append(SelectionEvidence("lens", name, "explicit", "explicit user inclusion", 100))
    for name in request.excluded_lenses:
        evidence.append(SelectionEvidence("lens", name, "explicit", "explicit user exclusion", -100))
    for name in lenses:
        if name in reasons:
            evidence.append(SelectionEvidence("lens", name, "inference", "; ".join(reasons[name]), scores.get(name, 0)))

    tags = {
        f"risk:{risk}", f"scope:{scope}", f"uncertainty:{uncertainty}",
        f"workflow:{workflow.casefold()}", f"planning:{planning}", f"tasking:{tasking}",
        f"prompt:{prompt}",
        "evidence:source-backed" if request.changed_paths or request.repository_signals else "evidence:unknown",
    }
    tags.update(f"lens:{name}" for name in lenses)
    tags.update(request.extra_tags)
    evidence.extend((
        SelectionEvidence("risk", risk, "inference", risk_reason),
        SelectionEvidence("scope", scope, "inference", scope_reason),
        SelectionEvidence("uncertainty", uncertainty, "inference", uncertainty_reason),
        SelectionEvidence("planning_profile", planning, "ruleset", "explicit override" if request.planning_profile else "risk/scope/uncertainty rules"),
        SelectionEvidence("tasking_profile", tasking, "ruleset", "explicit override" if request.tasking_profile else "risk/dependency rules"),
        SelectionEvidence("prompt_profile", prompt, "ruleset", "explicit override" if request.prompt_profile else "derived from planning depth"),
    ))
    needs_review = confidence < 0.7 or risk in {"high", "critical"} or uncertainty == "high"
    return AttributeSelection(workflow, planning, tasking, prompt, risk, scope, uncertainty,
                              lenses, tuple(sorted(tags)), confidence, needs_review, tuple(evidence), focus)
