"""Conflict-resolution strategies (problem-solving knowledge, independent of the domain).

Lecture: "Conflict resolution: arrange rules in priority order (simple first, critical first,
most common first, cheapest, ...)". The same strategies are used to:
  1. choose which rule in the diagnostic conflict set to pursue next (i.e. which question to ask), and
  2. order the Experta agenda, i.e. the firing order of advisory rules (recommendation order).

Every rule carries a `meta` dict: index, severity, prior, n_conds, cf, cost, and optionally
remaining (the number of unanswered conditions, used during diagnosis).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from experta.strategies import DepthStrategy


@dataclass(frozen=True)
class ResolutionStrategy:
    name: str
    label: str
    description: str
    key: Callable[[dict], tuple]  # larger key = higher priority


STRATEGIES: dict[str, ResolutionStrategy] = {
    s.name: s
    for s in [
        ResolutionStrategy(
            "severity_first", "Critical first",
            "Pursue the rule whose conclusion is most severe first (a doctor rules out the dangerous disease first).",
            lambda m: (m["severity"], abs(m["cf"]))),
        ResolutionStrategy(
            "most_common_first", "Most common first",
            "Pursue the pattern the expert sees most often in Sri Lankan organisations first.",
            lambda m: (m["prior"], m["severity"])),
        ResolutionStrategy(
            "simplest_first", "Simplest first",
            "Pursue the rule with the fewest conditions first.",
            lambda m: (-m["n_conds"], m["severity"])),
        ResolutionStrategy(
            "certainty_first", "Strongest evidence first",
            "Pursue the rule with the largest certainty factor first.",
            lambda m: (abs(m["cf"]), m["severity"])),
        ResolutionStrategy(
            "cheapest_first", "Cheapest first",
            "Diagnosis: the rule needing the fewest remaining questions. Advice: the lowest-cost action first.",
            lambda m: (-(m["remaining"] if "remaining" in m else m["cost"]), m["severity"])),
    ]
}

DEFAULT_STRATEGY = "severity_first"


def rank(metas: list[dict], strategy: str) -> list[dict]:
    """Order rule metas by a strategy (highest priority first; KB order breaks ties)."""
    key = STRATEGIES[strategy].key
    return sorted(metas, key=lambda m: (tuple(-x for x in key(m)), m["index"]))


def experta_strategy(strategy: str) -> type:
    """Build an Experta agenda Strategy class that implements the given conflict resolution."""
    keyfn = STRATEGIES[strategy].key

    class _Strategy(DepthStrategy):
        def get_key(self, activation):  # rightmost (largest) activation fires first
            meta = getattr(activation.rule, "meta", None) or {
                "index": 10**6, "severity": 0, "prior": 0, "n_conds": 0, "cf": 0, "cost": 0}
            facts = sorted((f["__factid__"] for f in activation.facts), reverse=True)
            # The rule name makes every key unique: Experta's agenda removal (bisect + neighbour
            # check) silently fails when several activations share an equal key.
            return (tuple(keyfn(meta)), -meta["index"], getattr(activation.rule, "__name__", ""), facts)

    _Strategy.__name__ = f"{strategy}_Strategy"
    return _Strategy
