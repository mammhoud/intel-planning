"""Tests for graph analytics and integrity validation."""
import pytest
from intel_planning.graphs import GraphEngine, analyze_graph


def test_graph_computes_topology_critical_path_and_impact():
    result = analyze_graph({"nodes": [
        {"id": "A", "label": "Discover", "duration": 2},
        {"id": "B", "label": "Build", "duration": 4},
        {"id": "C", "label": "Verify", "duration": 1},
        {"id": "D", "label": "Docs", "duration": 1}],
        "edges": [{"source": "A", "target": "B", "kind": "depends_on"},
                  {"source": "B", "target": "C", "kind": "depends_on"},
                  {"source": "B", "target": "D", "kind": "documents"}]})
    assert result["is_dag"]
    assert result["critical_path"] == ["A", "B", "C"]
    assert result["critical_path_weight"] == 7
    assert next(row for row in result["node_metrics"] if row["id"] == "A")["downstream_impact"] == 3
    assert result["engine_views"]["evidence"]["edges"] == 1


def test_graph_reports_cycles_without_fabricating_a_critical_path():
    result = analyze_graph({"nodes": [{"id": "A"}, {"id": "B"}],
                            "edges": [{"source": "A", "target": "B"},
                                      {"source": "B", "target": "A"}]})
    assert not result["is_dag"]
    assert result["cycle_nodes"] == ["A", "B"]
    assert result["critical_path"] == []


def test_graph_rejects_unknown_nodes_duplicate_ids_and_negative_weights():
    with pytest.raises(ValueError, match="unknown node"):
        GraphEngine.from_dict({"nodes": [{"id": "A"}], "edges": [{"source": "A", "target": "B"}]})
    with pytest.raises(ValueError, match="unique"):
        GraphEngine.from_dict({"nodes": [{"id": "A"}, {"id": "A"}], "edges": []})
    with pytest.raises(ValueError, match="non-negative"):
        GraphEngine.from_dict({"nodes": [{"id": "A"}, {"id": "B"}],
                               "edges": [{"source": "A", "target": "B", "weight": -1}]})


def test_critical_path_ignores_non_dependency_edges_and_propagates_risk():
    """Evidence relationships must not distort the delivery critical path."""
    result = analyze_graph({
        "nodes": [
            {"id": "A", "duration": 2, "risk": "high"},
            {"id": "B", "duration": 3},
            {"id": "C", "duration": 1},
        ],
        "edges": [
            {"source": "A", "target": "B", "kind": "depends_on"},
            {"source": "B", "target": "C", "kind": "depends_on"},
            {"source": "A", "target": "C", "kind": "documents"},
        ],
    })
    assert result["critical_path"] == ["A", "B", "C"]
    assert next(row for row in result["node_metrics"] if row["id"] == "C")["propagated_risk_score"] == 3
