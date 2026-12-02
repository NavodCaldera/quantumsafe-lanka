"""A consultation session: the expert's interview, end to end.

Cycle (lecture: "How expert systems work"):
  client information -> conflict set (rules related to the information) -> conflict resolution
  -> consider the top rule:
       missing information  -> ASK (or ASSUME / IGNORE if the user cannot answer)
       uncertainty          -> certainty factors (MYCIN)
       alternative solution -> keep the other rules / strategies ranked
       explanation          -> refer to the conditions of the rule (WHY / HOW / WHY-NOT)

Phase 1  diagnosis : goal-driven (backward) chaining over the diagnostic KB.
Phase 2  advice    : data-driven (forward) chaining, risk stage then advice stage.
"""
from __future__ import annotations

from .certainty import combine_all, combine_steps, describe
from .explain import cond_holds, rule_status, why
from .facts import Answer, Evidence, Finding, Goal, Need, PrimaryRisk, Conclusion
from .kb import IGNORED, KnowledgeBase, load_kb
from .mosca import assess as mosca_assess
from .shell_builder import adv_meta, build_advisory_engine, build_diagnostic_engine, diag_meta
from .strategies import DEFAULT_STRATEGY, STRATEGIES, rank


class Consultation:
    def __init__(self, kb: KnowledgeBase | None = None, goals: list[str] | None = None,
                 strategy: str = DEFAULT_STRATEGY):
        self.kb = kb or load_kb()
        self.goals = list(goals) if goals else list(self.kb.hypotheses)
        unknown = [g for g in self.goals if g not in self.kb.hypotheses]
        if unknown:
            raise ValueError(f"unknown goals {unknown}")
        if strategy not in STRATEGIES:
            raise ValueError(f"unknown strategy {strategy}")
        self.strategy = strategy
        self.answers: dict[str, dict] = {}
        self.history: list[str] = []
        self.ended_early = False
        self._run_diagnosis()

    # ================================================================ user input
    def answer(self, attr: str, value: str, cf: float = 1.0) -> None:
        q = self.kb.questions[attr]
        if value not in q["options"]:
            raise ValueError(f"'{value}' is not a valid answer for {attr}")
        if not 0 < cf <= 1:
            raise ValueError("answer confidence must be in (0, 1]")
        self._set(attr, value, cf, "given", None)

    def answer_unknown(self, attr: str) -> dict:
        """Incomplete information: ASSUME the expert's conservative default, at reduced certainty."""
        u = self.kb.questions[attr].get("unknown")
        if not u:
            raise ValueError(f"'{attr}' is essential: the expert cannot proceed without it")
        self._set(attr, u["value"], u["cf"], "assumed", u["reason"])
        return u

    def skip(self, attr: str) -> None:
        """Incomplete information: IGNORE the attribute; rules that need it are dropped."""
        if not self.kb.questions[attr].get("skippable"):
            raise ValueError(f"'{attr}' cannot be ignored")
        self._set(attr, IGNORED, 0.0, "ignored", None)

    def finish_now(self) -> None:
        """Stop asking and conclude from what is known (remaining unknowns are ignored)."""
        self.ended_early = True

    def undo(self) -> str | None:
        if not self.history:
            return None
        attr = self.history.pop()
        self.answers.pop(attr, None)
        self.ended_early = False
        self._run_diagnosis()
        return attr

    def set_strategy(self, strategy: str) -> None:
        if strategy not in STRATEGIES:
            raise ValueError(strategy)
        self.strategy = strategy
        self._run_diagnosis()

    def _set(self, attr, value, cf, mode, note):
        if attr in self.history:
            self.history.remove(attr)
        self.history.append(attr)
        self.answers[attr] = {"value": value, "cf": cf, "mode": mode, "note": note}
        self._run_diagnosis()

    # ============================================================ diagnosis phase
    def _answer_facts(self) -> list:
        return [Answer(attr=attr, value=a["value"], cf=a["cf"]) for attr, a in self.answers.items()]

    def _run_diagnosis(self) -> None:
        eng = build_diagnostic_engine(self.kb, self.goals, self.strategy)
        eng.reset()
        # one batch: the agenda is computed once from the complete working memory
        eng.declare(*self._answer_facts(), *[Goal(hyp=g) for g in self.goals])
        eng.run()
        facts = list(eng.facts.values())
        self._needs = [(f["attr"], f["rule"]) for f in facts if isinstance(f, Need)]
        self._evidence = [dict(f) for f in facts if isinstance(f, Evidence)]
        self._diag_trace = eng.trace

    def conflict_set(self) -> list[dict]:
        """All diagnostic rules for the active goals, with status. Pending rules are ranked by the strategy."""
        pending_ids = {r for _, r in self._needs}
        fired_ids = {e["rule"] for e in self._evidence}
        rows = []
        for idx, r in enumerate(self.kb.diag_rules):
            if r["hypothesis"] not in self.goals:
                continue
            st = rule_status(r, self.answers)
            meta = diag_meta(self.kb, r, idx)
            meta["remaining"] = st["remaining"]
            if r["id"] in fired_ids:
                status = "fired"
            elif r["id"] in pending_ids:
                status = "pending"
            else:
                status = "failed"
            ignored = status == "failed" and self.answers.get(st["attr"], {}).get("mode") == "ignored"
            rows.append({**meta, "status": "ignored" if ignored else status,
                         "waiting_for": st["attr"] if status == "pending" else None,
                         "hypothesis": r["hypothesis"]})
        pending = rank([r for r in rows if r["status"] == "pending"], self.strategy)
        for i, r in enumerate(pending, 1):
            r["rank"] = i
        rest = [r for r in rows if r["status"] != "pending"]
        return pending + rest

    def next_question(self) -> dict | None:
        """Conflict resolution decides which rule to pursue, and so which question to ask next."""
        if self.ended_early:
            return None
        pending = [r for r in self.conflict_set() if r["status"] == "pending"]
        if pending:
            top = pending[0]
            rule = self.kb.rule(top["id"])
            return {"phase": "diagnosis", "attr": top["waiting_for"], "rule": top["id"],
                    "question": self.kb.questions[top["waiting_for"]],
                    "why": why(self.kb, rule, self.answers, top["waiting_for"]),
                    "candidates": len(pending)}
        return self._advisory_question()

    # =============================================================== findings
    def findings(self) -> list[dict]:
        out = []
        for h in self.goals:
            hyp = self.kb.hypotheses[h]
            ev = [t for t in self._diag_trace if t["conclusion"] == h]
            cf = combine_all(e["cf"] for e in ev)
            out.append({"id": h, "name": hyp["name"], "description": hyp["description"],
                        "severity": hyp["severity"], "cf": cf, "level": describe(cf),
                        "established": cf >= self.kb.threshold,
                        "evidence": ev, "steps": combine_steps([e["cf"] for e in ev])})
        return sorted(out, key=lambda f: (-f["cf"], -f["severity"]))

    def _established(self) -> dict:
        return {f["id"]: f["cf"] for f in self.findings() if f["established"]}

    # ============================================================== advice phase
    def _risk_stage(self, established: dict):
        eng = build_advisory_engine(self.kb, "risk", self.strategy)
        eng.reset()
        eng.declare(*self._answer_facts(), *[Finding(hyp=h, cf=cf) for h, cf in established.items()])
        eng.run()
        concl = [dict(f) for f in eng.facts.values() if isinstance(f, Conclusion)]
        risks = self._group(concl, eng.trace)
        for r in risks:
            lvl = self.kb.risk_levels[r["target"]]
            r.update(name=lvl["name"], severity=lvl["severity"], colour=lvl["colour"],
                     summary=lvl["summary"], level=describe(r["cf"]))
        risks.sort(key=lambda r: (-r["cf"], -r["severity"]))
        positive = [r for r in risks if r["cf"] >= self.kb.threshold]
        # Heuristic (kb: primary_risk_rule): critical-first when probable, else the most certain level.
        probable = [r for r in positive if r["cf"] >= self.kb.primary_min_cf]
        if probable:
            primary = max(probable, key=lambda r: (r["severity"], r["cf"]))
        else:
            primary = positive[0] if positive else None
        return risks, primary, eng.trace

    @staticmethod
    def _group(conclusions: list[dict], trace: list[dict]) -> list[dict]:
        order = {t["rule"]: i for i, t in enumerate(trace)}
        groups: dict[str, dict] = {}
        for c in sorted(conclusions, key=lambda c: order.get(c["rule"], 0)):
            g = groups.setdefault(c["target"], {"target": c["target"], "kind": c["kind"],
                                                "rules": [], "cfs": [], "first": order.get(c["rule"], 0)})
            g["rules"].append(c["rule"])
            g["cfs"].append(c["cf"])
        for g in groups.values():
            g["cf"] = combine_all(g["cfs"])
            g["steps"] = combine_steps(g["cfs"])
        return list(groups.values())

    def _advisory_question(self) -> dict | None:
        """Forward chaining needs its data up front: ask attributes that a still-possible advisory rule needs."""
        established = self._established()
        _, primary, _ = self._risk_stage(established)
        primary_level = primary["target"] if primary else None
        candidates = []
        for idx, r in enumerate(self.kb.adv_rules):
            missing = None
            ok = True
            for c in r["if"]:
                if "finding" in c:
                    ok = established.get(c["finding"], -1) >= float(c.get("min_cf", 0.2))
                elif "no_finding" in c:
                    ok = c["no_finding"] not in established
                elif "risk" in c:
                    ok = primary_level in c["risk"] if r["stage"] == "advice" else True
                else:
                    h = cond_holds(c, self.answers)
                    if h is None:
                        missing = c["attr"]
                        break
                    ok = h
                if not ok:
                    break
            if ok and missing:
                meta = adv_meta(self.kb, r, idx)
                meta["attr"] = missing
                candidates.append(meta)
        if not candidates:
            return None
        top = rank(candidates, self.strategy)[0]
        rule = self.kb.rule(top["id"])
        from .explain import rule_text
        why_text = (f"To decide on advice I am applying rule **{rule['id']}**:\n\n```\n{rule_text(self.kb, rule)}\n```\n"
                    f"*Rationale:* {rule['because']}")
        return {"phase": "advice", "attr": top["attr"], "rule": top["id"],
                "question": self.kb.questions[top["attr"]], "why": why_text,
                "candidates": len(candidates)}

    # ================================================================ results
    def results(self) -> dict:
        findings = self.findings()
        established = {f["id"]: f["cf"] for f in findings if f["established"]}
        risks, primary, risk_trace = self._risk_stage(established)

        eng = build_advisory_engine(self.kb, "advice", self.strategy)
        eng.reset()
        facts = self._answer_facts() + [Finding(hyp=h, cf=cf) for h, cf in established.items()]
        if primary:
            facts.append(PrimaryRisk(level=primary["target"], cf=primary["cf"]))
        eng.declare(*facts)
        agenda = eng.conflict_set()  # conflict set as ordered by the chosen strategy
        eng.run()
        concl = [dict(f) for f in eng.facts.values() if isinstance(f, Conclusion)]

        recs = [g for g in self._group([c for c in concl if c["kind"] == "recommend"], eng.trace)
                if g["cf"] >= self.kb.threshold]
        recs.sort(key=lambda g: g["first"])  # firing order = conflict-resolution order
        for g in recs:
            g.update(self.kb.recommendations[g["target"]])
            g["level"] = describe(g["cf"])

        strats = self._group([c for c in concl if c["kind"] == "strategy"], eng.trace)
        for g in strats:
            g.update(self.kb.strategies[g["target"]])
            g["level"] = describe(g["cf"])
        strats.sort(key=lambda g: -g["cf"])
        suitable = [s for s in strats if s["cf"] >= self.kb.threshold]
        rejected = [s for s in strats if s["cf"] < self.kb.threshold]

        sec = self.answers.get("secrecy_years", {}).get("value")
        mig = self.answers.get("migration_years", {}).get("value")
        return {
            "findings": findings,
            "risks": risks,
            "primary_risk": primary,
            "alternative_risks": [r for r in risks if r is not primary and r["cf"] >= self.kb.threshold],
            "recommendations": recs,
            "strategies": suitable,
            "rejected_strategies": rejected,
            "advice_agenda": agenda,
            "trace": self._diag_trace + risk_trace + eng.trace,
            "assumptions": {a: v for a, v in self.answers.items() if v["mode"] == "assumed"},
            "ignored": [a for a, v in self.answers.items() if v["mode"] == "ignored"],
            "not_evaluated": sorted({r for _, r in self._needs}) if self.ended_early else [],
            "mosca": mosca_assess(self.kb.mosca, sec if sec != IGNORED else None,
                                  mig if mig != IGNORED else None),
            "questions_asked": len(self.answers),
            "questions_total": len(self.kb.questions),
            "complete": not self.ended_early,
        }
