"""Multi-view graph analytics for plans, dependencies, impact, risk, and evidence."""
from __future__ import annotations
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable, Mapping

RISK_LEVELS = {"none": 0, "low": 1, "medium": 2, "med": 2, "high": 3, "critical": 4}
BUILTIN_ENGINES = ("dependency", "impact", "execution", "risk", "evidence")


@dataclass(frozen=True)
class GraphNode:
    """A normalized graph node with optional planning metadata."""
    id: str
    label: str
    kind: str = "task"
    status: str = "unknown"
    risk: str = "none"
    duration: float = 1.0
    metadata: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class GraphEdge:
    """A directed relationship between two graph nodes."""
    source: str
    target: str
    kind: str = "depends_on"
    weight: float = 1.0
    label: str = ""


@dataclass
class GraphAnalysis:
    """Machine-readable graph integrity, topology, and centrality report."""
    node_count: int
    edge_count: int
    is_dag: bool
    topological_order: list[str]
    layers: dict[str, int]
    cycle_nodes: list[str]
    critical_path: list[str]
    critical_path_weight: float
    node_metrics: list[dict[str, Any]]
    engine_views: dict[str, dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation."""
        return asdict(self)


class GraphEngine:
    """Analyze a typed directed graph and expose multiple planning lenses."""
    def __init__(self, nodes: Iterable[GraphNode], edges: Iterable[GraphEdge]) -> None:
        """Validate and index nodes and edges."""
        node_list, edge_list = list(nodes), list(edges)
        self.nodes = {node.id: node for node in node_list}
        if len(self.nodes) != len(node_list):
            raise ValueError("graph node IDs must be unique")
        if any(not node.id.strip() for node in node_list):
            raise ValueError("graph node IDs must be non-empty")
        self.edges = edge_list
        for edge in edge_list:
            if edge.source not in self.nodes or edge.target not in self.nodes:
                raise ValueError(f"edge references unknown node: {edge.source} -> {edge.target}")
            if edge.weight < 0:
                raise ValueError("edge weights must be non-negative")

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "GraphEngine":
        """Build a graph from JSON-compatible node and edge mappings."""
        nodes = [GraphNode(
            id=str(item["id"]), label=str(item.get("label", item.get("name", item["id"]))),
            kind=str(item.get("kind", "task")), status=str(item.get("status", "unknown")),
            risk=str(item.get("risk", "none")).lower(),
            duration=max(0.0, float(item.get("duration", item.get("estimate", 1)) or 0)),
            metadata=item.get("metadata", {}) if isinstance(item.get("metadata", {}), dict) else {},
        ) for item in payload.get("nodes", [])]
        edges = [GraphEdge(
            source=str(item["source"]), target=str(item["target"]),
            kind=str(item.get("kind", item.get("type", "depends_on"))),
            weight=float(item.get("weight", 1) or 0),
            label=str(item.get("label", "")),
        ) for item in payload.get("edges", [])]
        return cls(nodes, edges)

    def _topology(self) -> tuple[list[str], list[str], dict[str, int]]:
        """Return deterministic topological order, cycle members, and layers."""
        outgoing: dict[str, list[str]] = defaultdict(list)
        indegree = {key: 0 for key in self.nodes}
        for edge in self.edges:
            if self._matches("dependency", edge.kind):
                outgoing[edge.source].append(edge.target)
                indegree[edge.target] += 1
        queue = deque(sorted(key for key, degree in indegree.items() if degree == 0))
        order, layers = [], {key: 0 for key in self.nodes}
        while queue:
            current = queue.popleft()
            order.append(current)
            for target in sorted(outgoing[current]):
                layers[target] = max(layers[target], layers[current] + 1)
                indegree[target] -= 1
                if indegree[target] == 0:
                    queue.append(target)
        return order, sorted(key for key, degree in indegree.items() if degree > 0), layers

    def analyze(self) -> GraphAnalysis:
        """Compute topology, downstream impact, risk, and graph-engine views."""
        outgoing: dict[str, list[str]] = defaultdict(list)
        incoming: dict[str, list[str]] = defaultdict(list)
        for edge in self.edges:
            outgoing[edge.source].append(edge.target)
            incoming[edge.target].append(edge.source)
        order, cycles, layers = self._topology()
        dag = not cycles
        downstream = {key: set() for key in self.nodes}
        critical_weight: dict[str, float] = {}
        critical_parent: dict[str, str | None] = {}
        dependency_incoming: dict[str, list[str]] = defaultdict(list)
        for edge in self.edges:
            if self._matches("dependency", edge.kind):
                dependency_incoming[edge.target].append(edge.source)
        propagated_risk: dict[str, int] = {}
        if dag:
            for key in self.nodes:
                visited: set[str] = set()
                pending = list(outgoing[key])
                while pending:
                    target = pending.pop()
                    if target == key or target in visited:
                        continue
                    visited.add(target)
                    pending.extend(outgoing[target])
                downstream[key] = visited
            for key in order:
                parents = dependency_incoming[key]
                parent = max(parents, key=lambda p: critical_weight.get(p, 0), default=None)
                critical_parent[key] = parent
                critical_weight[key] = (critical_weight.get(parent, 0) if parent else 0) + self.nodes[key].duration
                own_risk = RISK_LEVELS.get(self.nodes[key].risk, 0)
                propagated_risk[key] = max([own_risk] + [propagated_risk.get(p, 0) for p in parents])
        denom = max(1, len(self.nodes) - 1)
        metrics = []
        for key in sorted(self.nodes):
            node = self.nodes[key]
            impact = len(downstream[key])
            metrics.append({
                "id": key, "label": node.label, "kind": node.kind, "status": node.status,
                "risk": node.risk, "in_degree": len(incoming[key]), "out_degree": len(outgoing[key]),
                "degree_centrality": round((len(incoming[key]) + len(outgoing[key])) / denom, 4),
                "downstream_impact": impact, "impact_score": round(impact / denom, 4),
                "risk_score": RISK_LEVELS.get(node.risk, 0),
                "propagated_risk_score": propagated_risk.get(key, RISK_LEVELS.get(node.risk, 0)),
                "layer": layers.get(key, 0),
                "critical_path_weight": round(critical_weight.get(key, 0), 3),
                "metadata": dict(node.metadata),
            })
        path, path_weight = [], 0.0
        if dag and critical_weight:
            end = max(critical_weight, key=lambda key: (critical_weight[key], key))
            path_weight = critical_weight[end]
            while end is not None:
                path.append(end)
                end = critical_parent[end]
            path.reverse()
        views = {}
        for engine in BUILTIN_ENGINES:
            selected = [e for e in self.edges if self._matches(engine, e.kind)]
            touched = {e.source for e in selected} | {e.target for e in selected}
            if engine == "risk":
                touched.update(n.id for n in self.nodes.values() if RISK_LEVELS.get(n.risk, 0) >= 2)
            if engine == "execution":
                touched.update(n.id for n in self.nodes.values() if n.status.lower() in {
                    "in-progress", "in_progress", "blocked", "done", "added", "not-started"})
            descriptions = {
                "dependency": "Prerequisite ordering, cycles, layers, and critical path",
                "impact": "Downstream change impact and degree centrality",
                "execution": "Task state and delivery sequencing",
                "risk": "Risk-bearing nodes and risk relationships",
                "evidence": "Traceability links between tasks and proof",
            }
            views[engine] = {"nodes": len(touched), "edges": len(selected),
                             "relationships": [asdict(e) for e in selected],
                             "description": descriptions[engine]}
        return GraphAnalysis(len(self.nodes), len(self.edges), dag, order, layers, cycles,
                             path, round(path_weight, 3), metrics, views)

    @staticmethod
    def _matches(engine: str, kind: str) -> bool:
        """Map typed relationships to their graph-engine view."""
        kind = kind.lower().replace("-", "_")
        allowed = {
            "dependency": {"depends_on", "dependency", "blocks", "blocked_by"},
            "impact": {"impacts", "calls", "imports", "uses", "changes"},
            "execution": {"depends_on", "dependency", "blocks", "executes", "follows"},
            "risk": {"risks", "mitigates", "exposes", "depends_on", "blocks"},
            "evidence": {"verified_by", "evidenced_by", "implements", "tests", "documents"},
        }
        return kind in allowed[engine]


def analyze_graph(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize and analyze a graph payload."""
    return GraphEngine.from_dict(payload).analyze().to_dict()


__all__ = ["GraphNode", "GraphEdge", "GraphAnalysis", "GraphEngine",
           "analyze_graph", "BUILTIN_ENGINES", "RISK_LEVELS"]
