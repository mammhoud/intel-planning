"""Explainable comparison of alternative execution strategies."""
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class PlanOption:
    """Candidate strategy with measurable effort, cost, risk, dependencies, and benefits."""
    option_id: str
    name: str
    effort: float
    cost: float
    risk: float
    dependencies: float
    benefits: float
    notes: str = ""

    def __post_init__(self) -> None:
        """Validate IDs and numeric ranges."""
        if not self.option_id.strip() or not self.name.strip():
            raise ValueError("option_id and name must be non-empty")
        if min(self.effort, self.cost, self.risk, self.dependencies) < 0:
            raise ValueError("effort, cost, risk, and dependencies cannot be negative")
        if not 0 <= self.risk <= 10 or not 0 <= self.benefits <= 10:
            raise ValueError("risk and benefits must be between 0 and 10")


@dataclass(frozen=True)
class OptionComparison:
    """Ranked options and the rationale for the selected recommendation."""
    ranked: tuple[tuple[PlanOption, float], ...]
    recommendation_reason: str

    @property
    def recommended(self) -> PlanOption:
        """Return the highest-ranked option."""
        return self.ranked[0][0]

    def render(self) -> str:
        """Render the comparison as Markdown."""
        rows = ["| Rank | Option | Score | Effort | Cost | Risk | Dependencies | Benefits |",
                "|---:|---|---:|---:|---:|---:|---:|---:|"]
        for rank, (item, score) in enumerate(self.ranked, 1):
            rows.append(f"| {rank} | {item.name} | {score:.2f} | {item.effort:g} | "
                        f"{item.cost:g} | {item.risk:g} | {item.dependencies:g} | {item.benefits:g} |")
        rows.extend(["", f"**Recommendation:** {self.recommended.name}. {self.recommendation_reason}"])
        return "\n".join(rows)


def compare_options(options: Iterable[PlanOption]) -> OptionComparison:
    """Rank options using transparent default weights.

    Benefits: 40%, risk: 25%, effort: 15%, cost: 10%, dependencies: 10%.
    Effort, cost, and dependencies are normalized within the supplied options.
    """
    items = tuple(options)
    if not items:
        raise ValueError("at least one option is required")
    if len({item.option_id for item in items}) != len(items):
        raise ValueError("option IDs must be unique")
    max_effort = max((x.effort for x in items), default=1) or 1
    max_cost = max((x.cost for x in items), default=1) or 1
    max_deps = max((x.dependencies for x in items), default=1) or 1

    def score(x: PlanOption) -> float:
        return (x.benefits * .40 + (10 - x.risk) * .25
                + (10 - x.effort / max_effort * 10) * .15
                + (10 - x.cost / max_cost * 10) * .10
                + (10 - x.dependencies / max_deps * 10) * .10)

    ranked = tuple(sorted(((x, score(x)) for x in items), key=lambda pair: pair[1], reverse=True))
    __winner, value = ranked[0]
    rejected = ", ".join(x.name for x, _ in ranked[1:]) or "none"
    reason = (f"It has the strongest weighted score ({value:.2f}/10), balancing benefits, risk, "
              f"effort, cost, and dependencies. Lower-ranked alternatives: {rejected}. "
              "Adjust weights to match the project's approved decision policy.")
    return OptionComparison(ranked, reason)
