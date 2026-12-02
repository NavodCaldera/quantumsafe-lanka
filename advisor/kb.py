"""Knowledge-base loading, validation and saving.

The knowledge base is pure domain knowledge stored as JSON (lecture: "ES philosophy":
domain knowledge is kept separate from problem-solving knowledge). The engine works with ANY
knowledge base that passes validation, which is what makes this a shell.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

KB_DIR = Path(__file__).resolve().parent.parent / "kb"
IGNORED = "__ignored__"


class KBError(ValueError):
    """Raised when the knowledge base is inconsistent."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass
class KnowledgeBase:
    questions: dict
    hypotheses: dict
    diag_rules: list
    adv_rules: list
    recommendations: dict
    strategies: dict
    risk_levels: dict
    threshold: float = 0.2
    primary_min_cf: float = 0.5
    mosca: dict = field(default_factory=dict)
    revise: dict = field(default_factory=dict)   # propose-and-revise knowledge (SALT)
    bayes: dict = field(default_factory=dict)    # Bayes' theorem comparison (illustrative probabilities)
    directory: Path = KB_DIR

    # ------------------------------------------------------------------ helpers
    def question(self, attr: str) -> dict:
        return self.questions[attr]

    def option_label(self, attr: str, value: str) -> str:
        if value == IGNORED:
            return "(ignored)"
        return self.questions.get(attr, {}).get("options", {}).get(value, value)

    def rule(self, rule_id: str) -> dict:
        for r in self.diag_rules + self.adv_rules:
            if r["id"] == rule_id:
                return r
        raise KeyError(rule_id)

    def rules_for(self, hyp: str) -> list:
        return [r for r in self.diag_rules if r["hypothesis"] == hyp]

    # --------------------------------------------------------------- validation
    def validate(self) -> list[str]:
        """Consistency and completeness checks (the knowledge-maintenance task MOLE-like tools support)."""
        p: list[str] = []
        ids = [r["id"] for r in self.diag_rules + self.adv_rules]
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            p.append(f"duplicate rule ids: {sorted(dup)}")

        def check_attr_cond(rid, c):
            attr = c.get("attr")
            if attr not in self.questions:
                p.append(f"{rid}: unknown attribute '{attr}'")
                return
            vals = c.get("in", c.get("not_in"))
            if not vals:
                p.append(f"{rid}: condition on '{attr}' needs 'in' or 'not_in'")
                return
            bad = [v for v in vals if v not in self.questions[attr]["options"]]
            if bad:
                p.append(f"{rid}: invalid values {bad} for '{attr}'")

        for r in self.diag_rules:
            rid = r.get("id", "?")
            if r.get("hypothesis") not in self.hypotheses:
                p.append(f"{rid}: unknown hypothesis '{r.get('hypothesis')}'")
            if not -1 <= float(r.get("cf", 2)) <= 1:
                p.append(f"{rid}: cf must be in [-1, 1]")
            if not r.get("if"):
                p.append(f"{rid}: rule has no conditions")
            for c in r.get("if", []):
                check_attr_cond(rid, c)

        for r in self.adv_rules:
            rid = r.get("id", "?")
            if r.get("stage") not in ("risk", "advice"):
                p.append(f"{rid}: stage must be 'risk' or 'advice'")
            if not -1 <= float(r.get("cf", 2)) <= 1:
                p.append(f"{rid}: cf must be in [-1, 1]")
            then = r.get("then", {})
            if "risk" in then and then["risk"] not in self.risk_levels:
                p.append(f"{rid}: unknown risk level '{then['risk']}'")
            if "recommend" in then and then["recommend"] not in self.recommendations:
                p.append(f"{rid}: unknown recommendation '{then['recommend']}'")
            if "strategy" in then and then["strategy"] not in self.strategies:
                p.append(f"{rid}: unknown strategy '{then['strategy']}'")
            if not then:
                p.append(f"{rid}: rule has no conclusion")
            for c in r.get("if", []):
                if "attr" in c:
                    check_attr_cond(rid, c)
                elif "finding" in c or "no_finding" in c:
                    h = c.get("finding", c.get("no_finding"))
                    if h not in self.hypotheses:
                        p.append(f"{rid}: unknown hypothesis '{h}'")
                elif "risk" in c:
                    bad = [x for x in c["risk"] if x not in self.risk_levels]
                    if bad:
                        p.append(f"{rid}: unknown risk levels {bad}")
                else:
                    p.append(f"{rid}: unrecognised condition {c}")

        # completeness: every hypothesis needs at least one positive rule
        for h in self.hypotheses:
            if not any(r["hypothesis"] == h and r["cf"] > 0 for r in self.diag_rules):
                p.append(f"hypothesis '{h}' has no positive rule (can never be concluded)")
        # unknown-answer defaults must be valid options
        for attr, q in self.questions.items():
            u = q.get("unknown")
            if u and u["value"] not in q["options"]:
                p.append(f"question '{attr}': default '{u['value']}' is not an option")
        p += self._validate_revise() + self._validate_bayes()
        return p

    def _validate_revise(self) -> list[str]:
        p: list[str] = []
        if not self.revise:
            return p
        props = self.revise.get("properties", {})
        sp = self.revise.get("strategy_properties", {})
        for s in self.strategies:
            if s not in sp:
                p.append(f"revise: strategy '{s}' has no properties")
        for s, vals in sp.items():
            if s not in self.strategies:
                p.append(f"revise: unknown strategy '{s}'")
            missing = [x for x in props if x not in vals]
            if missing:
                p.append(f"revise: strategy '{s}' is missing properties {missing}")
        reqs = [(d.get("id", "?"), d.get("require")) for d in self.revise.get("design_constraints", [])]
        reqs += [(k, v.get("require")) for k, v in self.revise.get("revise_reasons", {}).items()]
        for rid, req in reqs:
            if req is None:
                continue
            if req.get("prop") not in props:
                p.append(f"revise {rid}: unknown property '{req.get('prop')}'")
            if req.get("op") not in ("<", "<=", "==", "!=", ">=", ">"):
                p.append(f"revise {rid}: unknown operator '{req.get('op')}'")
        for d in self.revise.get("design_constraints", []):
            for c in d.get("when", []):
                if "finding" in c and c["finding"] not in self.hypotheses:
                    p.append(f"revise {d['id']}: unknown hypothesis '{c['finding']}'")
                elif "attr" in c and c["attr"] not in self.questions:
                    p.append(f"revise {d['id']}: unknown attribute '{c['attr']}'")
                elif "risk" in c and any(x not in self.risk_levels for x in c["risk"]):
                    p.append(f"revise {d['id']}: unknown risk level in {c['risk']}")
        return p

    def _validate_bayes(self) -> list[str]:
        p: list[str] = []
        for h, spec in self.bayes.get("hypotheses", {}).items():
            if h not in self.hypotheses:
                p.append(f"bayes: unknown hypothesis '{h}'")
            if not 0 < spec.get("prior", -1) < 1:
                p.append(f"bayes {h}: prior must be in (0, 1)")
            for e in spec.get("evidence", []):
                if e.get("attr") not in self.questions:
                    p.append(f"bayes {h}: unknown attribute '{e.get('attr')}'")
                    continue
                bad = [v for v in e.get("values", []) if v not in self.questions[e["attr"]]["options"]]
                if bad:
                    p.append(f"bayes {h}: invalid values {bad} for '{e['attr']}'")
                for key in ("p_e_h", "p_e_not_h"):
                    if not 0 < e.get(key, -1) < 1:
                        p.append(f"bayes {h}/{e['attr']}: {key} must be in (0, 1)")
        return p

    # ------------------------------------------------------------------- saving
    def save_rules(self) -> None:
        """Write rules back to disk (used by the knowledge-acquisition page)."""
        problems = self.validate()
        if problems:
            raise KBError(problems)
        dpath = self.directory / "diagnostic_kb.json"
        data = json.loads(dpath.read_text(encoding="utf-8"))
        data["rules"] = self.diag_rules
        dpath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        apath = self.directory / "advisory_kb.json"
        data = json.loads(apath.read_text(encoding="utf-8"))
        data["rules"] = self.adv_rules
        apath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_kb(directory: Path | str = KB_DIR, validate: bool = True) -> KnowledgeBase:
    d = Path(directory)
    q = json.loads((d / "questions.json").read_text(encoding="utf-8"))
    diag = json.loads((d / "diagnostic_kb.json").read_text(encoding="utf-8"))
    adv = json.loads((d / "advisory_kb.json").read_text(encoding="utf-8"))
    mosca_path = d / "mosca.json"
    mosca = json.loads(mosca_path.read_text(encoding="utf-8")) if mosca_path.exists() else {}

    def optional(name: str) -> dict:
        path = d / name
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    kb = KnowledgeBase(
        questions={x["attr"]: x for x in q["questions"]},
        hypotheses={h["id"]: h for h in diag["hypotheses"]},
        diag_rules=diag["rules"],
        adv_rules=adv["rules"],
        recommendations=adv["recommendations"],
        strategies=adv["strategies"],
        risk_levels={r["id"]: r for r in adv["risk_levels"]},
        threshold=diag.get("threshold", 0.2),
        primary_min_cf=adv.get("primary_min_cf", 0.5),
        mosca=mosca,
        revise=optional("revise_kb.json"),
        bayes=optional("bayes.json"),
        directory=d,
    )
    if validate:
        problems = kb.validate()
        if problems:
            raise KBError(problems)
    return kb
