"""Tests for bounded outcome learning."""
import pytest
from intel_planning.learning import LearningEvent, OutcomeLearner


def test_learning_ranks_reviewed_outcomes_and_round_trips():
    learner = OutcomeLearner()
    digest = learner.evidence_digest("verified test output")
    learner.record(LearningEvent("workflow", "BUG", True, digest))
    learner.record(LearningEvent("workflow", "BUG", True, digest))
    learner.record(LearningEvent("workflow", "FEATURE", False, digest))
    assert learner.recommend("workflow", ["FEATURE", "BUG"])[0]["value"] == "BUG"
    restored = OutcomeLearner.from_jsonl(learner.to_jsonl())
    assert restored.score("workflow", "BUG") == learner.score("workflow", "BUG")


def test_learning_rejects_untraceable_feedback():
    with pytest.raises(ValueError, match="SHA-256"):
        LearningEvent("workflow", "BUG", True, "not-a-digest")


def test_no_samples_are_neutral_not_certain():
    assert OutcomeLearner().score("workflow", "BUG") == 0.5
