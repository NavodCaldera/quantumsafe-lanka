"""Bayes' theorem view of the diagnosis, for comparison with the MYCIN certainty factors.

Lecture: P(D|S) = P(S|D) P(D) / P(S). Here D is a hypothesis H (e.g. HNDL) and S the evidence
(the user's answers). Evidence is applied one piece at a time (naive Bayes); the posterior after
one step becomes the prior of the next:

    P(e)   = P(e|H) P(H) + P(e|not H) P(not H)
    P(H|e) = P(e|H) P(H) / P(e)

All probabilities in kb/bayes.json are illustrative. Real values would need survey data
(joint probability tables), which an expert does not have; that is why the ES itself reasons
with certainty factors.
"""
from __future__ import annotations

from .kb import IGNORED, KnowledgeBase


def posterior(kb: KnowledgeBase, hyp: str, answers: dict) -> dict | None:
    spec = kb.bayes.get("hypotheses", {}).get(hyp)
    if not spec:
        return None
    p = spec["prior"]
    steps = []
    for e in spec["evidence"]:
        a = answers.get(e["attr"])
        if not a or a["value"] == IGNORED:
            steps.append({"attr": e["attr"], "label": e["label"], "skipped": True, "posterior": p})
            continue
        present = a["value"] in e["values"]
        l_h = e["p_e_h"] if present else 1 - e["p_e_h"]
        l_not = e["p_e_not_h"] if present else 1 - e["p_e_not_h"]
        p_e = l_h * p + l_not * (1 - p)
        new = l_h * p / p_e
        steps.append({"attr": e["attr"], "label": e["label"], "present": present, "skipped": False,
                      "mode": a["mode"], "prior": p, "p_e_h": l_h, "p_e_not_h": l_not, "p_e": p_e,
                      "posterior": new})
        p = new
    return {"hyp": hyp, "prior": spec["prior"], "prior_note": spec.get("prior_note", ""),
            "posterior": p, "steps": steps}


def compare(kb: KnowledgeBase, findings: list[dict], answers: dict) -> list[dict]:
    """Bayes posterior next to the MYCIN CF for each hypothesis that has Bayes knowledge."""
    out = []
    for f in findings:
        b = posterior(kb, f["id"], answers)
        if b:
            out.append({**b, "name": f["name"], "cf": f["cf"], "established": f["established"]})
    return out
