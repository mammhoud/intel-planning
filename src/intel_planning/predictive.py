"""Evidence-aware heuristic impact forecasts."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Forecast:
    """A heuristic forecast, not a verified implementation result."""
    feature: str
    paths: tuple[str, ...]
    evidence: tuple[str, ...]
    confidence: str
    risks: tuple[str, ...]
    tests: tuple[str, ...]

    def render(self) -> str:
        """Render the forecast and explicitly label its limitations."""
        lines = [f"# Predictive report: {self.feature}",
                 "> Heuristic forecast only. Not proof of implementation or test success.",
                 f"**Confidence:** {self.confidence}", "## Paths",
                 *[f"- {p}" for p in self.paths], "## Evidence",
                 *[f"- {x}" for x in self.evidence], "## Risks",
                 *[f"- {x}" for x in self.risks], "## Suggested tests",
                 *[f"- {x}" for x in self.tests]]
        return "\n".join(lines)


def forecast(root: str | Path, feature: str, paths: list[str]) -> Forecast:
    """Inspect requested paths and create a conservative evidence-linked forecast."""
    base = Path(root).resolve()
    evidence, missing = [], []
    for value in paths:
        candidate = (base / value).resolve()
        if base not in candidate.parents and candidate != base:
            raise ValueError(f"path escapes root: {value}")
        if candidate.exists():
            evidence.append(f"Existing path: {value}")
        else:
            missing.append(value)
            evidence.append(f"Requested but not found: {value}")
    confidence = "low" if missing or not paths else "medium"
    risks = ["May miss indirect callers, runtime configuration, external consumers, or data effects."]
    if missing:
        risks.append("Some candidate paths do not exist yet.")
    tests = ("Run focused unit tests.", "Run the complete test suite.",
             "Add regression tests for public behaviour and failure paths.")
    return Forecast(feature, tuple(paths), tuple(evidence), confidence, tuple(risks), tests)
