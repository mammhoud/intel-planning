"""Generate Mermaid dependency and Gantt diagrams."""
import re


def dependency_diagram(tasks: list[dict]) -> str:
    """Build a Mermaid flowchart and reject unknown dependency references."""
    known = {task["id"] for task in tasks}
    lines = ["flowchart TD"]
    for task in tasks:
        task_id = task["id"]
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", task_id):
            raise ValueError(f"invalid Mermaid task ID: {task_id}")
        label = str(task.get("name", task_id)).replace('"', "'")
        lines.append(f'    {task_id}["{label}"]')
        for dependency in task.get("depends_on", []):
            if dependency not in known:
                raise ValueError(f"unknown dependency {dependency}")
            lines.append(f"    {dependency} --> {task_id}")
    return "\n".join(lines)


def gantt_diagram(phases: list[dict]) -> str:
    """Build a Mermaid Gantt chart from phase name, start date, and duration."""
    lines = ["gantt", "    title Intel Planning delivery timeline", "    dateFormat YYYY-MM-DD"]
    for phase in phases:
        name = str(phase["name"]).replace(":", "-")
        lines.append(f"    {name} :{phase['start']}, {phase['start']}, {phase['duration']}")
    return "\n".join(lines)
