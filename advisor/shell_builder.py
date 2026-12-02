"""Compile the JSON knowledge base into Experta (Rete) rules at runtime.

This is the shell idea from the lecture: the inference engine is fixed, and the knowledge base is
plugged in. Change kb/*.json and the engine reasons differently, with no code change.

Diagnostic KB -> goal-driven (backward) chaining, implemented the standard CLIPS way with goal facts:
  for rule R: IF c1 AND ... AND cn THEN hyp (cf)
    need_R_k : Goal(hyp) & c1..c(k-1) hold & no Answer for ck   ->  declare Need(attr_k, R)
    fire_R   : Goal(hyp) & c1..cn hold                          ->  declare Evidence(R, hyp, cf)
  So a question is only raised when a rule for an active goal needs it AND the rule's earlier
  conditions are already satisfied (MYCIN behaviour: irrelevant questions are never asked).

Advisory KB -> data-driven (forward) chaining: Finding/Answer/PrimaryRisk facts -> Conclusion facts.
"""
from __future__ import annotations

from experta import MATCH, NOT, KnowledgeEngine, P, Rule

from .certainty import conclude, premise_cf
from .facts import Answer, Conclusion, Evidence, Finding, Goal, Need, PrimaryRisk
from .kb import IGNORED, KnowledgeBase
from .strategies import DEFAULT_STRATEGY, experta_strategy


class TracingEngine(KnowledgeEngine):
    """KnowledgeEngine that records the order in which rules fire (for the HOW explanation)."""

    def __init__(self):
        super().__init__()
        self.trace: list[dict] = []

    def conflict_set(self) -> list[dict]:
        """Current agenda (conflict set), in firing order, before run()."""
        acts = list(reversed(self.agenda.activations))
        return [dict(getattr(a.rule, "meta", {}) or {}) for a in acts]


# ---------------------------------------------------------------- condition patterns
def _value_constraint(cond: dict):
    if "in" in cond:
        vals = frozenset(cond["in"])
        return P(lambda v, vals=vals: v in vals)
    vals = frozenset(cond["not_in"])
    return P(lambda v, vals=vals: v not in vals and v != IGNORED)


def _answer_pattern(cond: dict, i: int):
    return Answer(attr=cond["attr"], value=_value_constraint(cond), cf=getattr(MATCH, f"cf{i}"))


def _advisory_pattern(cond: dict, i: int):
    """Returns (pattern, binds_cf)."""
    if "attr" in cond:
        return _answer_pattern(cond, i), True
    if "finding" in cond:
        lo = float(cond.get("min_cf", 0.2))
        return Finding(hyp=cond["finding"],
                       cf=getattr(MATCH, f"cf{i}") & P(lambda v, lo=lo: v >= lo)), True
    if "no_finding" in cond:
        return NOT(Finding(hyp=cond["no_finding"])), False
    if "risk" in cond:
        levels = frozenset(cond["risk"])
        return PrimaryRisk(level=P(lambda v, levels=levels: v in levels),
                           cf=getattr(MATCH, f"cf{i}")), True
    raise ValueError(f"unknown condition {cond}")


def _make_rule(patterns: list, fn, meta: dict) -> Rule:
    """Wrap fn as an Experta Rule carrying conflict-resolution metadata.

    The meta is stored on the *function*: Experta's matcher rebuilds Rule objects
    (Rule.new_conditions), and functools.update_wrapper copies the function's __dict__
    onto every rebuilt Rule, so the metadata survives.
    """
    fn.meta = meta
    return Rule(*patterns)(fn)


# ----------------------------------------------------------------- diagnostic engine
def diag_meta(kb: KnowledgeBase, rule: dict, index: int) -> dict:
    return {
        "id": rule["id"], "index": index, "kind": "diagnostic",
        "severity": kb.hypotheses[rule["hypothesis"]]["severity"],
        "prior": rule.get("prior", 3), "n_conds": len(rule["if"]),
        "cf": rule["cf"], "cost": len(rule["if"]),
    }


def build_diagnostic_engine(kb: KnowledgeBase, goals: list[str],
                            strategy: str = DEFAULT_STRATEGY) -> TracingEngine:
    members: dict = {"__strategy__": experta_strategy(strategy)}

    for index, rule in enumerate(kb.diag_rules):
        if rule["hypothesis"] not in goals:
            continue
        conds, rid, hyp = rule["if"], rule["id"], rule["hypothesis"]
        meta = diag_meta(kb, rule, index)

        for k, cond in enumerate(conds):
            def need(engine, _attr=cond["attr"], _rid=rid, **_):
                engine.declare(Need(attr=_attr, rule=_rid))
            need.__name__ = f"need_{rid}_{k}"
            patterns = [Goal(hyp=hyp)] + [_answer_pattern(c, i) for i, c in enumerate(conds[:k])]
            patterns.append(NOT(Answer(attr=cond["attr"])))
            members[need.__name__] = _make_rule(patterns, need, dict(meta, kind="need"))

        def fire(engine, _rule=rule, **kw):
            pcf = premise_cf(kw[f"cf{i}"] for i in range(len(_rule["if"])))
            cf = conclude(_rule["cf"], pcf)
            engine.declare(Evidence(rule=_rule["id"], hyp=_rule["hypothesis"], cf=cf))
            engine.trace.append({"rule": _rule["id"], "stage": "diagnosis", "premise_cf": pcf,
                                 "cf": cf, "conclusion": _rule["hypothesis"]})
        fire.__name__ = f"fire_{rid}"
        patterns = [Goal(hyp=hyp)] + [_answer_pattern(c, i) for i, c in enumerate(conds)]
        members[fire.__name__] = _make_rule(patterns, fire, meta)

    cls = type("DiagnosticEngine", (TracingEngine,), members)
    return cls()


# ------------------------------------------------------------------- advisory engine
def adv_meta(kb: KnowledgeBase, rule: dict, index: int) -> dict:
    then = rule["then"]
    if "recommend" in then:
        rec = kb.recommendations[then["recommend"]]
        severity, cost = rec["priority"], rec["cost"] + rec["effort"]
    elif "risk" in then:
        severity, cost = kb.risk_levels[then["risk"]]["severity"], 1
    else:
        severity, cost = 5, 1
    return {"id": rule["id"], "index": index, "kind": rule["stage"], "severity": severity,
            "prior": rule.get("prior", 3), "n_conds": len(rule["if"]), "cf": rule["cf"],
            "cost": cost}


def build_advisory_engine(kb: KnowledgeBase, stage: str,
                          strategy: str = DEFAULT_STRATEGY) -> TracingEngine:
    members: dict = {"__strategy__": experta_strategy(strategy)}
    for index, rule in enumerate(kb.adv_rules):
        if rule["stage"] != stage:
            continue
        built = [_advisory_pattern(c, i) for i, c in enumerate(rule["if"])]
        patterns = [p for p, _ in built]
        cf_slots = [i for i, (_, binds) in enumerate(built) if binds]
        kind, target = next(iter(rule["then"].items()))

        def fire(engine, _rule=rule, _slots=tuple(cf_slots), _kind=kind, _target=target, **kw):
            pcf = premise_cf(kw[f"cf{i}"] for i in _slots)
            cf = conclude(_rule["cf"], pcf)
            engine.declare(Conclusion(rule=_rule["id"], kind=_kind, target=_target, cf=cf))
            engine.trace.append({"rule": _rule["id"], "stage": _rule["stage"], "premise_cf": pcf,
                                 "cf": cf, "conclusion": f"{_kind}: {_target}"})
        fire.__name__ = f"fire_{rule['id']}"
        members[fire.__name__] = _make_rule(patterns, fire, adv_meta(kb, rule, index))

    cls = type(f"Advisory_{stage}_Engine", (TracingEngine,), members)
    return cls()
