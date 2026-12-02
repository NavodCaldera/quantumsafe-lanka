"""Plain-text / Markdown consultation report (download from the UI, printed by the CLI)."""
from __future__ import annotations

from datetime import date

from .bayes import compare as bayes_compare
from .consultation import Consultation
from .revise import propose_and_revise
from .strategies import STRATEGIES


def markdown_report(c: Consultation, rejections: list[dict] | None = None) -> str:
    kb, r = c.kb, c.results()
    pr = r["primary_risk"]
    out = ["# QuantumSafe Lanka: Quantum-Readiness Assessment", f"_Date: {date.today().isoformat()}_", ""]
    out.append("## System profile")
    for attr, a in c.answers.items():
        tag = {"assumed": " **(assumed)**", "ignored": " (ignored)"}.get(a["mode"], "")
        conf = f" [confidence {a['cf']:.1f}]" if a["mode"] == "given" and a["cf"] < 1 else ""
        out.append(f"- {kb.questions[attr]['text']}: {kb.option_label(attr, a['value'])}{tag}{conf}")
    out.append("")
    if pr:
        out.append(f"## Overall quantum risk: **{pr['name']}** (CF {pr['cf']:.2f}, {pr['level']})")
        out.append(pr["summary"])
        out.append(f"(Critical-first heuristic: the most severe level with CF >= {kb.primary_min_cf}.)")
        if r["alternative_risks"]:
            out.append("Alternatives: " + ", ".join(f"{a['name']} (CF {a['cf']:.2f})" for a in r["alternative_risks"]))
    else:
        out.append("## Overall quantum risk: undetermined (not enough information)")
    out += ["", "## Findings"]
    for f in r["findings"]:
        mark = "✔" if f["established"] else "✘"
        out.append(f"- {mark} **{f['name']}**: CF {f['cf']:+.2f} ({f['level']}); rules: "
                   + (", ".join(e["rule"] for e in f["evidence"]) or "none"))
    if r["mosca"]:
        m = r["mosca"]
        out += ["", "## Mosca's inequality (x + y > z)",
                f"x = {m['x']} yrs, y = {m['y']} yrs, x + y = {m['x_plus_y']} yrs; "
                f"P(CRQC before x + y) ≈ {m['p_exposed']:.0%} (illustrative assumption)"]
        for name, s in m["scenarios"].items():
            out.append(f"- {name} z = {s['z']} yrs → {'EXPOSED' if s['exposed'] else 'safe'} (margin {s['margin']:+} yrs)")
    out += ["", f"## Recommended actions (ordered by: {STRATEGIES[c.strategy].label})"]
    for i, rec in enumerate(r["recommendations"], 1):
        out.append(f"{i}. **{rec['title']}** (CF {rec['cf']:.2f}): {rec['detail']}")
    out += ["", "## Migration strategies (alternative solutions)"]
    for i, s in enumerate(r["strategies"], 1):
        out.append(f"{i}. **{s['title']}** (suitability CF {s['cf']:.2f}). Pros: {s['pros']} Cons: {s['cons']}")
    for s in r["rejected_strategies"]:
        out.append(f"- Not advised: {s['title']} (CF {s['cf']:+.2f})")
    if kb.revise and r["strategies"]:
        pr = propose_and_revise(kb, r, c.answers, rejections)
        out += ["", "## Verified design (propose-and-revise)"]
        p = pr["proposal"]
        out.append(f"**{p['title']}**" if p else "No strategy satisfies every objection.")
        for i, line in enumerate(pr["log"], 1):
            out.append(f"{i}. {line}")
    bayes = bayes_compare(kb, r["findings"], c.answers)
    if bayes:
        out += ["", "## Bayes' theorem comparison (illustrative probabilities)"]
        for b in bayes:
            out.append(f"- {b['name']}: P(H) {b['prior']:.2f} -> P(H | answers) {b['posterior']:.2f}; MYCIN CF {b['cf']:+.2f}")
    if r["assumptions"]:
        out += ["", "## Assumptions made (incomplete information)"]
        for attr, a in r["assumptions"].items():
            out.append(f"- {attr}: assumed *{kb.option_label(attr, a['value'])}* (CF {a['cf']}): {a['note']}")
    if r["ignored"]:
        out.append("\nIgnored attributes: " + ", ".join(r["ignored"]))
    out += ["", "_This is decision support from an expert system. Confirm the findings with a qualified security professional._"]
    return "\n".join(out)
