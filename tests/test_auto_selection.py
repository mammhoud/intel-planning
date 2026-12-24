"""Tests for explainable automatic planning-attribute selection."""
import pytest
from intel_planning.selector import SelectionRequest, select_attributes


def test_payment_migration_selects_gated_deep_workflow_and_safety_lenses():
    """Payment schema migration selects data, dependency, operations and safety lenses."""
    result = select_attributes(SelectionRequest(
        task="Migrate payment ledger schema in production and preserve rollback",
        changed_paths=("src/payments/models.py", "migrations/0042_ledger.sql",
                       "tests/payments/test_ledger.py"),
    ))
    assert result.workflow == "MIGRATION"
    assert result.planning_profile in {"deep", "critical"}
    assert result.tasking_profile == "gated"
    assert {"data", "dependency", "operations", "security", "recovery"} <= set(result.lenses)
    assert "risk:high" in result.tags
    assert result.needs_review


def test_docs_only_paths_select_docs_workflow():
    """Documentation paths add the documentation workflow and lens."""
    result = select_attributes(SelectionRequest(
        task="Update README and guides",
        changed_paths=("README.md", "docs/guide.md"),
    ))
    assert result.workflow == "DOCS"
    assert "documentation" in result.lenses


def test_explicit_user_overrides_win_and_are_auditable():
    """Explicit workflow, profiles and lens choices override inference."""
    result = select_attributes(SelectionRequest(
        task="Add a small endpoint", changed_paths=("src/api.py",),
        workflow="FEATURE", planning_profile="deep", tasking_profile="sequential",
        prompt_profile="comprehensive", explicit_lenses=("accessibility",),
    ))
    assert (result.workflow, result.planning_profile, result.tasking_profile) == ("FEATURE", "deep", "sequential")
    assert result.prompt_profile == "comprehensive"
    assert "accessibility" in result.lenses
    assert any(item.source == "explicit" for item in result.evidence)


def test_ambiguous_request_returns_low_confidence_review():
    """Missing evidence returns a conservative discovery recommendation."""
    result = select_attributes(SelectionRequest(task="Help me with the project"))
    assert result.workflow == "DISCOVERY"
    assert result.confidence < 0.7
    assert result.needs_review
    assert "evidence:unknown" in result.tags


def test_high_risk_safety_lenses_cannot_be_excluded():
    """High-risk plans retain mandatory security and recovery lenses."""
    result = select_attributes(SelectionRequest(
        task="Implement sensitive data export", risk="high",
        excluded_lenses=("security", "recovery"),
    ))
    assert {"security", "recovery"} <= set(result.lenses)


def test_invalid_lens_and_profile_values_fail_closed():
    """Reject misspelled lenses and unsupported profiles."""
    with pytest.raises(ValueError, match="unknown lens"):
        select_attributes(SelectionRequest(task="Fix a bug", explicit_lenses=("securty",)))
    with pytest.raises(ValueError, match="unknown prompt profile"):
        select_attributes(SelectionRequest(task="Fix a bug", prompt_profile="huge"))


def test_observed_paths_and_repo_signals_add_relevant_lenses():
    """Observed auth paths, tests and CI signals add corresponding lenses."""
    result = select_attributes(SelectionRequest(
        task="Optimize the API",
        changed_paths=("src/auth/token.py", "tests/auth/test_token.py"),
        repository_signals=("OAuth2 authorization flow", "deployment pipeline is managed by CI/CD", "CI workflow uses Python 3.12"),
    ))
    assert {"security", "quality", "architecture", "operations"} <= set(result.lenses)


def test_multi_file_scope_does_not_assume_cross_system_or_parallel():
    """Multiple paths are not proof of separate deployable systems or independence."""
    result = select_attributes(SelectionRequest(
        task="Update the API and its tests",
        changed_paths=("src/api/handler.py", "tests/api/test_handler.py"),
    ))
    assert result.scope == "multi"
    assert result.tasking_profile == "sequential"


def test_parallel_requires_explicit_independence_evidence():
    """Parallel execution is selected only when independent work is stated."""
    result = select_attributes(SelectionRequest(
        task="Update multiple independent workstreams with disjoint ownership",
        changed_paths=("src/a.py", "src/b.py", "src/c.py", "src/d.py", "src/e.py"),
        risk="low", uncertainty="low",
    ))
    assert result.tasking_profile == "parallel"


def test_workflow_mandatory_lenses_cannot_be_excluded():
    """Explicit exclusions cannot remove lenses required by the selected workflow."""
    result = select_attributes(SelectionRequest(
        task="Migrate database schema and update consumers",
        risk="medium",
        excluded_lenses=("data", "dependency", "operations"),
    ))
    assert {"data", "dependency", "operations", "quality", "provenance"} <= set(result.lenses)


def test_critical_risk_cannot_be_downgraded_by_profile_overrides():
    """Explicit shallow profiles cannot bypass critical-risk planning gates."""
    result = select_attributes(SelectionRequest(
        task="Update a routine report",
        risk="critical",
        planning_profile="quick",
        tasking_profile="atomic",
        prompt_profile="minimal",
    ))
    assert result.planning_profile == "critical"
    assert result.tasking_profile == "gated"
    assert result.prompt_profile == "comprehensive"


def test_migration_precedes_generic_bug_fix_when_both_signals_match():
    """A migration task with a fix verb routes through migration safeguards."""
    result = select_attributes(SelectionRequest(
        task="Fix the database migration and update consumers",
        changed_paths=("migrations/0044_fix.sql", "src/db/consumer.py"),
    ))
    assert result.workflow == "MIGRATION"


def test_freshness_is_a_supported_lens():
    """Context freshness can be explicitly selected and appears in the output."""
    result = select_attributes(SelectionRequest(
        task="Check whether repository context is stale",
        explicit_lenses=("freshness",),
    ))
    assert "freshness" in result.lenses


def test_focus_is_a_prioritized_subset_of_selected_lenses():
    """Focus is separate from the full lens set and is evidence-ranked."""
    result = select_attributes(SelectionRequest(
        task="Investigate authentication performance and test coverage",
        changed_paths=("src/auth/token.py", "tests/auth/test_token.py"),
    ))
    assert result.focus
    assert len(result.focus) <= 3
    assert set(result.focus) <= set(result.lenses)
    assert any(item.attribute == "focus" for item in result.evidence)


def test_explicit_focus_is_preserved_and_validated():
    """Explicit focus values override automatic focus ranking."""
    result = select_attributes(SelectionRequest(
        task="Add a small endpoint", explicit_focus=("security", "performance"),
    ))
    assert result.focus == ("security", "performance")


def test_reviewed_learning_is_an_optional_focus_tie_breaker():
    """Feedback is accepted as an advisory selector input."""
    from intel_planning.learning import LearningEvent, OutcomeLearner

    learner = OutcomeLearner()
    digest = learner.evidence_digest("reviewed focus outcome")
    learner.record(LearningEvent("focus", "quality", True, digest))
    result = select_attributes(
        SelectionRequest(task="Investigate API quality and performance"),
        learner=learner,
    )
    assert set(result.focus) <= set(result.lenses)
    assert any(item.attribute == "focus" for item in result.evidence)
