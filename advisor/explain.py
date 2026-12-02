"""Explanation facility: WHY (a question is asked), HOW (a conclusion was reached), WHY-NOT.

Lecture: "Explanations: referring to the conditions part of the rule."
"""
from __future__ import annotations

from .certainty import combine_steps, describe
from .kb import IGNORED, KnowledgeBase


def cond_text(kb: KnowledgeBase, c: dict) -> str:
    if "attr" in c:
        q = kb.questions[c["attr"]]
        name = c["attr"].replace("_", " ")
        if "in" in c:
            vals = " or ".join(q["options"][v] for v in c["in"])
            return f"{name} is {vals}"
        vals = " or ".join(q["options"][v] for v in c["not_in"])
        return f"{name} is NOT {vals}"
    if "finding" in c:
        return f"finding '{kb.hypotheses[c['finding']]['name']}' (CF >= {c.get('min_cf', 0.2)})"
    if "no_finding" in c:
        return f"NOT finding '{kb.hypotheses[c['no_finding']]['name']}'"
    if "risk" in c:
        return "overall risk is " + " or ".join(x.upper() for x in c["risk"])
    return str(c)


def conclusion_text(kb: KnowledgeBase, rule: dict) -> str:
    if "hypothesis" in rule:
        return kb.hypotheses[rule["hypothesis"]]["name"]
    kind, target = next(iter(rule["then"].items()))
    if kind == "risk":
        return f"overall risk is {target.upper()}"
    if kind == "recommend":
        return f"recommend: {kb.recommendations[target]['title']}"
    return f"strategy: {kb.strategies[target]['title']}"


def rule_text(kb: KnowledgeBase, rule: dict) -> str:
    conds = "\n   AND ".join(cond_text(kb, c) for c in rule["if"])
    return f"{rule['id']}: IF {conds}\n   THEN {conclusion_text(kb, rule)}  (CF {rule['cf']:+.2f})"


def cond_holds(c: dict, answers: dict) -> bool | None:
    """True / False, or None if the attribute is not yet known."""
    a = answers.get(c["attr"])
    if a is None:
        return None
    v = a["value"]
    if "in" in c:
        return v in c["in"]
    return v not in c["not_in"] and v != IGNORED


def rule_status(rule: dict, answers: dict) -> dict:
    """Mirror of the engine's matching, used for display and WHY-NOT.

    status: fired | pending (waiting for attr) | failed (condition k false)
    """
    remaining = sum(1 for c in rule["if"] if c["attr"] not in answers)
    for k, c in enumerate(rule["if"]):
        h = cond_holds(c, answers)
        if h is None:
            return {"status": "pending", "at": k, "attr": c["attr"], "remaining": remaining}
        if h is False:
            return {"status": "failed", "at": k, "attr": c["attr"], "remaining": remaining}
    return {"status": "fired", "at": None, "attr": None, "remaining": 0}


def why(kb: KnowledgeBase, rule: dict, answers: dict, attr: str) -> str:
    """WHY is this question being asked?"""
    hyp = kb.hypotheses[rule["hypothesis"]]
    lines = [f"I am trying to establish **{hyp['name']}** (goal).",
             f"Rule **{rule['id']}** in the conflict set says:", ""]
    for c in rule["if"]:
        h = cond_holds(c, answers)
        mark = "✅ known" if h else ("❓ **asking now**" if c["attr"] == attr else "… later")
        lines.append(f"- {cond_text(kb, c)}  ({mark})")
    lines += ["", f"THEN {hyp['name']} with CF {rule['cf']:+.2f}.",
              f"*Expert rationale:* {rule['because']}  _(source: {rule.get('source', 'expert')})_"]
    return "\n".join(lines)


def how(kb: KnowledgeBase, finding: dict, answers: dict) -> str:
    """HOW was this finding concluded?"""
    lines = [f"**{finding['name']}**: combined CF **{finding['cf']:+.2f}** ({describe(finding['cf'])})", ""]
    if not finding["evidence"]:
        return lines[0] + "\n\nNo rule for this hypothesis fired."
    for ev in finding["evidence"]:
        r = kb.rule(ev["rule"])
        prem = "; ".join(
            f"{c['attr'].replace('_', ' ')} = {kb.option_label(c['attr'], answers[c['attr']]['value'])}"
            + (" (assumed)" if answers[c['attr']]['mode'] == 'assumed' else "")
            for c in r["if"])
        lines.append(f"- Rule **{r['id']}** fired: {prem} → CF {r['cf']:+.2f} × premise {ev['premise_cf']:.2f} "
                     f"= **{ev['cf']:+.2f}**  \n  _{r['because']}_")
    lines += ["", "MYCIN combination: " + " → ".join(combine_steps([e["cf"] for e in finding["evidence"]]))]
    return "\n".join(lines)


def why_not(kb: KnowledgeBase, hyp_id: str, answers: dict) -> str:
    """WHY NOT: which conditions blocked each rule for this hypothesis."""
    out = []
    for r in kb.rules_for(hyp_id):
        st = rule_status(r, answers)
        if st["status"] == "failed":
            c = r["if"][st["at"]]
            got = kb.option_label(c["attr"], answers[c["attr"]]["value"])
            out.append(f"- **{r['id']}** failed: needs {cond_text(kb, c)}, but the answer was *{got}*.")
        elif st["status"] == "pending":
            out.append(f"- **{r['id']}** not evaluated: '{st['attr']}' is unknown (consultation ended early).")
    return "\n".join(out) or "All rules for this hypothesis fired."
