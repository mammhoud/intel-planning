"""Reusable, evidence-oriented workflow blocks for common engineering changes."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class WorkflowBlock:
    """Describe a workflow trigger, lenses, steps, and exit evidence."""
    name: str
    trigger: str
    lenses: tuple[str, ...]
    steps: tuple[str, ...]
    exit_evidence: tuple[str, ...]

_BLOCKS = (
    WorkflowBlock("investigate-first", "Unknown behavior or repository area",
        ("environment", "architecture", "dependency"),
        ("Capture branch and commit baseline.", "Inspect governing instructions and relevant paths.",
         "Trace callers, contracts, and nearest tests."),
        ("Evidence index with source paths.", "Confirmed facts and explicit unknowns.")),
    WorkflowBlock("lean-build", "Bounded feature",
        ("requirements", "architecture", "quality"),
        ("Map REQ IDs to observable acceptance criteria.", "Reuse established patterns.",
         "Implement the smallest complete vertical slice."),
        ("Requirement coverage matrix.", "Focused tests and reviewed diff.")),
    WorkflowBlock("surgical-patch", "Localized reproducible defect",
        ("quality", "dependency", "security"),
        ("Reproduce the defect.", "Patch the narrowest responsible boundary.",
         "Add a regression test."),
        ("Regression test fails before and passes after.", "No unrelated changes.")),
    WorkflowBlock("safe-refactor", "Internal restructuring without behavior change",
        ("architecture", "dependency", "quality"),
        ("Record public behavior and call graph.", "Refactor in atomic slices.",
         "Compare behavior and run regression tests."),
        ("Behavior parity evidence.", "No public contract drift.")),
    WorkflowBlock("migration", "Schema, API, runtime, or data transition",
        ("data", "dependency", "operations", "security"),
        ("Inventory producers and consumers.", "Define compatibility and bridge period.",
         "Test forward, rollback, and partial-failure paths."),
        ("Migration and rollback evidence.", "Consumer compatibility matrix.")),
    WorkflowBlock("verify-and-stop", "Implementation appears complete",
        ("requirements", "quality", "security", "documentation"),
        ("Reconcile requirements with code and test evidence.", "Run focused then integration checks.",
         "Record skipped checks and residual risks."),
        ("No unmapped release-blocking requirement.", "Exact commands and results.")),
    WorkflowBlock("deprecation-audit", "Feature or contract retirement",
        ("deprecation", "dependency", "documentation"),
        ("Verify source-backed lifecycle dates.", "Find aliases and cross-plan dependants.",
         "Tag dependants and link replacement/removal work."),
        ("Replacement graph and date provenance.", "Removal proof or explicit blocker.")),
    WorkflowBlock("docs-cascade", "Public behavior or contract changes",
        ("documentation", "dependency", "quality"),
        ("Find canonical docs and examples.", "Update user, developer, API, and release docs.",
         "Check links and examples against implementation."),
        ("No stale references.", "Documentation checks pass.")),
    WorkflowBlock("release-gate", "Publication preparation",
        ("operations", "security", "quality", "documentation"),
        ("Verify version and changelog.", "Build reproducible artifacts and checksums.",
         "Review provenance, compatibility, and rollback."),
        ("Build and integrity evidence.", "Maintainer approval and release record.")),
    WorkflowBlock("integration-review", "Independent work streams combine",
        ("architecture", "dependency", "quality"),
        ("Check interface contracts and file ownership.", "Integrate shared boundaries sequentially.",
         "Run cross-component tests and reconcile evidence."),
        ("No conflicting ownership.", "Integration tests and final review.")),
)
WORKFLOW_BLOCKS = {block.name: block for block in _BLOCKS}

def get_workflow_block(name: str) -> WorkflowBlock:
    """Return a named workflow block or raise KeyError."""
    try:
        return WORKFLOW_BLOCKS[name]
    except KeyError as exc:
        raise KeyError(f"unknown workflow block: {name}") from exc
