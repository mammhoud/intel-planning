"""Generate self-contained visual HTML reports from planning and analysis data."""
from __future__ import annotations
import html
import json
from pathlib import Path
from typing import Any, Mapping
from .graphs import GraphEngine

DEFAULT_TEMPLATE = Path(__file__).parent / "templates" / "report.html"


def _records(value: Any) -> list[dict[str, Any]]:
    """Normalize an optional list of mapping records."""
    return [dict(item) for item in value if isinstance(item, Mapping)] if isinstance(value, list) else []


def prepare_report(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize input and compute graph analytics and dashboard metrics.

    Accepted sections include project, summary, tasks, requirements, risks,
    findings, evidence, decisions, specs, selection, metrics, nodes, and edges.
    """
    data = dict(payload)
    project = data.get("project", {})
    project = dict(project) if isinstance(project, Mapping) else {"name": str(project)}
    tasks = _records(data.get("tasks"))
    requirements, risks = _records(data.get("requirements")), _records(data.get("risks"))
    findings, evidence = _records(data.get("findings")), _records(data.get("evidence"))
    decisions, specs = _records(data.get("decisions")), _records(data.get("specs"))
    graph_input = data.get("graph", {})
    graph_input = graph_input if isinstance(graph_input, Mapping) else {}
    nodes = _records(graph_input.get("nodes")) or _records(data.get("nodes"))
    edges = _records(graph_input.get("edges")) or _records(data.get("edges"))
    if not nodes:
        for index, task in enumerate(tasks, 1):
            task_id = str(task.get("id", task.get("tag", f"PL-{index:03d}")))
            nodes.append({"id": task_id, "label": task.get("title", task.get("name", task_id)),
                          "kind": "task", "status": task.get("status", "unknown"),
                          "risk": task.get("risk", "none"),
                          "duration": task.get("duration", task.get("estimate", 1)),
                          "metadata": task})
    if not edges:
        for task in tasks:
            target = str(task.get("id", task.get("tag", "")))
            for dependency in task.get("depends_on", task.get("dependencies", [])) or []:
                source = str(dependency.get("id")) if isinstance(dependency, Mapping) else str(dependency)
                edges.append({"source": source, "target": target, "kind": "depends_on"})
    try:
        graph_result = GraphEngine.from_dict({"nodes": nodes, "edges": edges}).analyze().to_dict()
    except (KeyError, TypeError, ValueError) as exc:
        graph_result = {"node_count": len(nodes), "edge_count": len(edges), "is_dag": False,
                        "topological_order": [], "layers": {}, "cycle_nodes": [],
                        "critical_path": [], "critical_path_weight": 0, "node_metrics": [],
                        "engine_views": {}, "validation_error": str(exc)}
    statuses: dict[str, int] = {}
    for task in tasks:
        status = str(task.get("status", "unknown")).lower()
        statuses[status] = statuses.get(status, 0) + 1
    completed = sum(v for k, v in statuses.items()
                    if k in {"done", "added", "complete", "completed", "verified"})
    insights: list[dict[str, str]] = []
    if graph_result.get("cycle_nodes"):
        insights.append({"severity": "critical", "title": "Dependency cycle detected",
                         "description": "Resolve cyclic task relationships before trusting sequencing or critical-path estimates."})
    if graph_result.get("validation_error"):
        insights.append({"severity": "high", "title": "Graph validation needs attention",
                         "description": str(graph_result["validation_error"])})
    for metric in graph_result.get("node_metrics", []):
        if metric.get("risk_score", 0) >= 3 and metric.get("downstream_impact", 0) >= 2:
            insights.append({"severity": "high", "title": "High-risk dependency bottleneck: " + metric["id"],
                             "description": metric["label"] + " has elevated risk and affects " + str(metric["downstream_impact"]) + " downstream nodes. Review mitigation and sequencing."})
    blocked = [task for task in tasks if str(task.get("status", "")).lower() == "blocked"]
    if blocked:
        insights.append({"severity": "medium", "title": str(len(blocked)) + " blocked task(s)",
                         "description": "Review blockers, missing inputs, and dependency ownership before expanding execution."})
    isolated = [metric for metric in graph_result.get("node_metrics", [])
                if metric.get("in_degree", 0) == 0 and metric.get("out_degree", 0) == 0]
    if isolated:
        insights.append({"severity": "low", "title": str(len(isolated)) + " isolated graph node(s)",
                         "description": "Confirm whether these records are intentionally independent or missing relationship links."})
    unlinked = [item for item in requirements if not (item.get("tasks") or item.get("task_ids") or item.get("evidence"))]
    if unlinked:
        insights.append({"severity": "medium", "title": str(len(unlinked)) + " requirement(s) lack traceability links",
                         "description": "Connect requirements to implementation tasks and verification evidence."})
    adaptive = data.get("adaptive", {})
    if isinstance(adaptive, Mapping) and adaptive:
        integrity = adaptive.get("integrity", {})
        if isinstance(integrity, Mapping) and integrity.get("valid") is False:
            insights.append({"severity": "critical", "title": "Adaptive learning ledger integrity failure",
                             "description": str(integrity.get("error", "Ledger verification failed. Do not use these learning records."))})
        patterns = adaptive.get("patterns", [])
        for pattern in patterns if isinstance(patterns, list) else []:
            insights.append({"severity": "medium", "title": "Recurring selection pattern: " + str(pattern.get("workflow", "unknown")) + " / " + str(pattern.get("focus", "unknown")),
                             "description": str(pattern.get("recommendation", "Review this recurring outcome pattern."))})
    generated = {
        "tasks_total": len(tasks), "tasks_completed": completed,
        "tasks_open": len(tasks) - completed,
        "completion_percent": round(completed / len(tasks) * 100) if tasks else 0,
        "requirements_total": len(requirements), "risks_total": len(risks),
        "findings_total": len(findings), "evidence_total": len(evidence),
        "decisions_total": len(decisions), "specs_total": len(specs),
        "task_statuses": statuses,
    }
    supplied = data.get("metrics", {})
    if isinstance(supplied, Mapping):
        generated.update(dict(supplied))
    data.update({
        "project": project, "summary": data.get("summary", {}), "tasks": tasks,
        "requirements": requirements, "risks": risks, "findings": findings,
        "evidence": evidence, "decisions": decisions, "specs": specs,
        "engines": _records(data.get("engines")), "metrics": generated, "insights": insights,
        "graph": {"nodes": nodes, "edges": edges, "analysis": graph_result},
    })
    return data


def render_report(payload: Mapping[str, Any], *, title: str | None = None,
                  template_path: str | Path | None = None, use_cdn: bool = True) -> str:
    """Render one HTML document with inline data, CSS, and JavaScript.

    CDN libraries are progressive enhancements; core report rendering and graph
    visualization run locally without them.
    """
    data = prepare_report(payload)
    report_title = title or str(data["project"].get("name", "Intel Planning")) + " | Analysis Report"
    template = Path(template_path) if template_path else DEFAULT_TEMPLATE
    if not template.is_file():
        raise FileNotFoundError(f"visual report template not found: {template}")
    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    document = template.read_text(encoding="utf-8")
    cdn_head = (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
        '<link href="https://cdn.jsdelivr.net/npm/daisyui@5/daisyui.css" rel="stylesheet" type="text/css">'
        '<link href="https://cdn.jsdelivr.net/npm/daisyui@5/themes.css" rel="stylesheet" type="text/css">'
        '<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>'
        '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>'
    ) if use_cdn else "<!-- CDN disabled: local CSS, SVG charts, and graph renderer remain available. -->"
    cdn_body = (
        "<!-- daisyUI is CSS-only; report interactions remain in the local report script. -->"
    ) if use_cdn else "<!-- CDN disabled: no external component assets are loaded. -->"
    return (document.replace("__REPORT_TITLE__", html.escape(report_title, quote=True))
            .replace("__REPORT_DATA__", serialized)
            .replace("__CDN_HEAD__", cdn_head)
            .replace("__CDN_BODY__", cdn_body))


def build_report(payload: Mapping[str, Any], output: str | Path, **kwargs: Any) -> Path:
    """Write a complete visual report as one HTML file."""
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render_report(payload, **kwargs), encoding="utf-8")
    return destination


__all__ = ["prepare_report", "render_report", "build_report", "DEFAULT_TEMPLATE"]
