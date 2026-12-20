# Intel Planning

Evidence-driven planning, skill discovery, predictive impact analysis, and tamper-evident execution timelines.

## Features
- Compare execution options by effort, cost, risk, dependencies, and benefits.
- Explain recommendations and why alternatives ranked lower.
- Maintain ordered SHA-256 hash-chained decision and task timelines.
- Generate Mermaid dependency and Gantt diagrams.
- Discover relevant skills in explicitly supplied directories.
- Produce evidence-linked heuristic forecasts and test suggestions.

## Requirements
Python 3.10+. Runtime uses the standard library.

## Install from GitHub
```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git"
```

For a pinned version after a tag exists:
```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git@v0.1.0"
```

## Quick start
```python
from intel_planning import PlanOption, compare_options
from intel_planning.timeline import HashChain

result = compare_options([
    PlanOption("incremental", "Incremental", 5, 1200, 2, 1, 8),
    PlanOption("rewrite", "Rewrite", 9, 4000, 8, 4, 9),
])
print(result.render())

timeline = HashChain()
timeline.append("task.completed", {"task_id": "IP-001"})
print(timeline.verify())
```

## Docs
- docs/installation.md
- docs/planning.md
- docs/timeline-integrity.md
- docs/diagrams-and-tags.md
- docs/intelligence.md
- docs/versioning.md
- docs/publishing.md
- CONTRIBUTING.md

## Integrity limitation
Hash chaining detects edits and discontinuities relative to a trusted checkpoint. It does not prove actor identity, truthful timestamps, or decision correctness. Sign and independently store checkpoints for stronger audit guarantees.

## Status
Source installation from GitHub is supported. A package-registry release has not yet been published.
