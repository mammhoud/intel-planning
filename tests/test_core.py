from dataclasses import replace
import pytest
from intel_planning.options import PlanOption, compare_options
from intel_planning.timeline import HashChain
from intel_planning.tags import validate_tags
from intel_planning.diagrams import dependency_diagram


def test_option_comparison():
    result = compare_options([PlanOption("a", "Incremental", 3, 100, 2, 1, 8),
                              PlanOption("b", "Rewrite", 9, 900, 8, 4, 9)])
    assert result.recommended.option_id == "a"
    assert "Rewrite" in result.recommendation_reason


def test_timeline_roundtrip_and_verify():
    chain = HashChain()
    chain.append("task.created", {"task_id": "IP-001"})
    restored = HashChain.from_jsonl(chain.to_jsonl())
    assert restored.verify() == (True, "chain verified")


def test_timeline_tamper_detection():
    chain = HashChain()
    chain.append("task.created", {"task_id": "IP-001"})
    chain.records[0] = replace(chain.records[0], payload={"task_id": "IP-999"})
    assert not chain.verify()[0]


def test_timeline_reordering_detection():
    chain = HashChain()
    chain.append("start", {})
    chain.append("finish", {})
    chain.records.reverse()
    assert not chain.verify()[0]


def test_duplicate_tags():
    with pytest.raises(ValueError):
        validate_tags(["IP-001", "IP-001"])


def test_unknown_dependency():
    with pytest.raises(ValueError):
        dependency_diagram([{"id": "IP_001", "depends_on": ["IP_999"]}])
