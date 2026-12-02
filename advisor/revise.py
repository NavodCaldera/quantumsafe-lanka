"""Propose-and-revise (SALT, Marcus & McDermott 1989; Design Advisor accept/reject).

Choosing a migration strategy is a SYNTHESIS (design) task, so after the rule-based advice we run
the role-limiting method lectured for design problems:

    PROPOSE  the most suitable candidate (ranked by the advisory rules' certainty factors)
    VERIFY   it against the design constraints that apply to this system (kb/revise_kb.json)
             and against the constraints the user gave when REJECTING earlier proposals
    REVISE   a violation by proposing the next candidate; if no candidate satisfies everything,
             relax the lowest-priority soft constraint and say so

The user is the "other expert" giving feedback (lecture: propose-and-revise = an expert getting
feedback from another expert or a client). Every step is logged for the explanation.
"""
from __future__ import annotations

import operator

from .kb import IGNORED, KnowledgeBase

OPS = {"<": operator.lt, "<=": operator.le, "==": operator.eq, "!=": operator.ne,
       ">=": operator.ge, ">": operator.gt}
USER_PRIORITY = 10  # a client's explicit objection outranks any built-in design constraint


def _when_holds(cond: dict, findings: dict, answers: dict, risk: str | None) -> bool:
    if "finding" in cond:
        return findings.get(cond["finding"], -1) >= float(cond.get("min_cf", 0.2))
    if "risk" in cond:
        return risk in cond["risk"]
    a = answers.get(cond["attr"])
    return bool(a) and a["value"] != IGNORED and a["value"] in cond["in"]


def _describe(kb: KnowledgeBase, req: dict) -> str:
    return f"{req['prop']} {req['op']} {req['value']}"


def active_constraints(kb: KnowledgeBase, results: dict, answers: dict,
                       rejections: list[dict]) -> list[dict]:
    """Design constraints whose conditions hold, plus one constraint per user rejection."""
    findings = {f["id"]: f["cf"] for f in results["findings"]}
    risk = results["primary_risk"]["target"] if results["primary_risk"] else None
    props = kb.revise["strategy_properties"]
    out = []
    for d in kb.revise.get("design_constraints", []):
        if all(_when_holds(c, findings, answers, risk) for c in d["when"]):
            out.append({"id": d["id"], "name": d["name"], "source": "design constraint",
                        "priority": d.get("priority", 1), "require": d["require"],
                        "exclude": None, "because": d["because"], "text": _describe(kb, d["require"])})
    for i, rj in enumerate(rejections, 1):
        reason = kb.revise["revise_reasons"][rj["reason"]]
        req = reason["require"]
        if req is not None and req["value"] == "$rejected":
            req = {**req, "value": props[rj["strategy"]][req["prop"]]}
        title = kb.strategies[rj["strategy"]]["title"]
        out.append({"id": f"U{i}", "name": f"User rejected {rj['strategy']}", "source": "user feedback",
                    "priority": USER_PRIORITY, "require": req, "exclude": rj["strategy"],
                    "because": f"{reason['label']} (rejected: {title})",
                    "text": (f"not {rj['strategy']}" + (f" and {_describe(kb, req)}" if req else ""))})
    return out


def _violated(c: dict, sid: str, props: dict) -> bool:
    if c["exclude"] == sid:
        return True
    req = c["require"]
    return req is not None and not OPS[req["op"]](props[sid][req["prop"]], req["value"])


def candidates(kb: KnowledgeBase, results: dict) -> list[dict]:
    """Rule-advised strategies first (by CF), then strategies no rule spoke about.
    Strategies the rules argue AGAINST (negative CF) are never proposed."""
    seen = {s["target"]: s for s in results["strategies"] + results["rejected_strategies"]}
    out = [{"id": s["target"], "cf": s["cf"], "advised": True} for s in results["strategies"]]
    for sid in kb.strategies:
        if sid not in seen:
            out.append({"id": sid, "cf": 0.0, "advised": False})
        elif seen[sid]["cf"] >= 0 and sid not in [o["id"] for o in out]:
            out.append({"id": sid, "cf": seen[sid]["cf"], "advised": False})
    return out


def propose_and_revise(kb: KnowledgeBase, results: dict, answers: dict,
                       rejections: list[dict] | None = None) -> dict:
    if not kb.revise:
        return {"proposal": None, "log": ["No propose-and-revise knowledge loaded."],
                "constraints": [], "relaxed": []}
    rejections = rejections or []
    props = kb.revise["strategy_properties"]
    cons = active_constraints(kb, results, answers, rejections)
    cands = candidates(kb, results)
    ruled_out = [s["target"] for s in results["rejected_strategies"] if s["cf"] < 0]
    log = []
    if ruled_out:
        log.append("Rules argue against " + ", ".join(ruled_out) + " (negative CF), so they are never proposed.")
    relaxed: list[dict] = []
    active = list(cons)
    first_round = True
    while True:
        still_broken = []
        for cand in cands:
            sid = cand["id"]
            tag = f"CF {cand['cf']:.2f}" if cand["advised"] else "not advised by the rules"
            broken = [c for c in active if _violated(c, sid, props)]
            if broken:
                still_broken.append(sid)
                if first_round:
                    log.append(f"PROPOSE {sid} ({tag}) → VERIFY fails: " + "; ".join(
                        f"{c['id']} {c['name']} ({c['text']})" for c in broken) + " → REVISE")
                continue
            if not first_round and still_broken:
                log.append(f"Re-check: still blocked by a constraint: {', '.join(still_broken)}")
            log.append(f"PROPOSE {sid} ({tag}) → VERIFY: satisfies all {len(active)} active constraint(s) → ACCEPT")
            s = kb.strategies[sid]
            proposal = {"id": sid, **s, "cf": cand["cf"], "advised": cand["advised"], "props": props[sid]}
            return {"proposal": proposal, "log": log, "constraints": cons, "relaxed": relaxed}
        first_round = False
        soft = [c for c in active if c["priority"] < USER_PRIORITY]
        if not soft:
            log.append("No strategy satisfies your objections. Withdraw a rejection to continue.")
            return {"proposal": None, "log": log, "constraints": cons, "relaxed": []}
        drop = min(soft, key=lambda c: c["priority"])
        active.remove(drop)
        relaxed.append(drop)
        log.append(f"No candidate satisfies every constraint → RELAX the lowest-priority constraint "
                   f"{drop['id']} {drop['name']} (priority {drop['priority']}) and try again")


def applicable_reasons(kb: KnowledgeBase, sid: str) -> dict:
    """Rejection reasons that make sense for this strategy: the strategy itself must violate the
    requirement, and at least one other strategy must satisfy it."""
    props = kb.revise["strategy_properties"]
    out = {}
    for key, r in kb.revise.get("revise_reasons", {}).items():
        req = r["require"]
        if req is None:
            out[key] = r["label"]
            continue
        value = props[sid][req["prop"]] if req["value"] == "$rejected" else req["value"]
        ok = lambda s2: OPS[req["op"]](props[s2][req["prop"]], value)  # noqa: E731
        if not ok(sid) and any(ok(o) for o in props if o != sid):
            out[key] = r["label"]
    return out
