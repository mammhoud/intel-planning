"""Tests for diagrams."""

import pytest
from intel_planning.diagrams import dependency_diagram, gantt_diagram


def test_dependency_diagram_simple():
    """Basic flowchart generation."""
    tasks = [
        {"id": "A", "name": "Task A", "depends_on": []},
        {"id": "B", "name": "Task B", "depends_on": ["A"]},
    ]
    result = dependency_diagram(tasks)
    assert "flowchart TD" in result
    assert 'A["Task A"]' in result
    assert 'B["Task B"]' in result
    assert "A --> B" in result


def test_dependency_diagram_unknown_dependency():
    """Unknown dependency raises ValueError."""
    with pytest.raises(ValueError, match="unknown dependency"):
        dependency_diagram([{"id": "A", "depends_on": ["Z"]}])


def test_dependency_diagram_invalid_id():
    """Invalid task ID raises ValueError."""
    with pytest.raises(ValueError, match="invalid Mermaid task ID"):
        dependency_diagram([{"id": "123", "depends_on": []}])


def test_gantt_diagram():
    """Gantt chart generation."""
    phases = [
        {"name": "Discovery", "start": "2026-12-21", "duration": "2d"},
        {"name": "Build", "start": "after discovery", "duration": "5d"},
    ]
    result = gantt_diagram(phases)
    assert "gantt" in result
    assert "title Intel Planning delivery timeline" in result
    assert "Discovery :2026-12-21, 2026-12-21, 2d" in result
    assert "Build :after discovery, after discovery, 5d" in result
