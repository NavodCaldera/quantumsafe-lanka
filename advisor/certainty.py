"""MYCIN certainty-factor calculus (Shortliffe & Buchanan).

* A rule's conclusion CF = rule CF x min(CF of premises)   (AND of premises -> min)
* Several rules for the same hypothesis are combined incrementally:
      both > 0 : a + b(1 - a)
      both < 0 : a + b(1 + a)
      mixed    : (a + b) / (1 - min(|a|, |b|))
"""
from __future__ import annotations

from typing import Iterable


def premise_cf(cfs: Iterable[float]) -> float:
    """CF of a conjunction of premises = the weakest premise."""
    cfs = list(cfs)
    return min(cfs) if cfs else 1.0


def conclude(rule_cf: float, premise: float) -> float:
    """CF contributed by one rule firing."""
    return round(rule_cf * max(premise, 0.0), 4)


def combine(a: float, b: float) -> float:
    """Combine two CFs for the same hypothesis (MYCIN parallel combination)."""
    if a >= 0 and b >= 0:
        r = a + b * (1 - a)
    elif a < 0 and b < 0:
        r = a + b * (1 + a)
    else:
        denom = 1 - min(abs(a), abs(b))
        r = 0.0 if denom == 0 else (a + b) / denom
    return round(max(-1.0, min(1.0, r)), 4)


def combine_all(cfs: Iterable[float]) -> float:
    """Combine any number of CFs; returns the combined CF and is order independent."""
    total = None
    for cf in cfs:
        total = cf if total is None else combine(total, cf)
    return 0.0 if total is None else total


def combine_steps(cfs: list[float]) -> list[str]:
    """Human-readable arithmetic for the HOW explanation."""
    steps, total = [], None
    for cf in cfs:
        if total is None:
            total = cf
            steps.append(f"start with {cf:+.2f}")
        else:
            new = combine(total, cf)
            steps.append(f"combine({total:+.2f}, {cf:+.2f}) = {new:+.2f}")
            total = new
    return steps


def describe(cf: float) -> str:
    """Verbal level of assurance, in the spirit of MYCIN's 'suggestive evidence'."""
    if cf >= 0.8:
        return "almost certain"
    if cf >= 0.6:
        return "probable"
    if cf >= 0.4:
        return "suggestive evidence"
    if cf >= 0.2:
        return "weak evidence"
    if cf > -0.2:
        return "unknown / inconclusive"
    if cf > -0.6:
        return "probably not"
    return "almost certainly not"
