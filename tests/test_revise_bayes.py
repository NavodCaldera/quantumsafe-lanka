"""Propose-and-revise (SALT) and the Bayes comparison."""
import pytest

from advisor.bayes import compare, posterior
from advisor.demo import run_case
from advisor.revise import applicable_reasons, propose_and_revise


def _run(kb, case):
    c, _ = run_case(case, kb)
    return c, c.results()


def test_kb_has_revise_and_bayes_knowledge(kb):
    assert kb.revise and kb.bayes
    assert set(kb.revise["strategy_properties"]) == set(kb.strategies)


def test_bank_proposal_matches_rules(kb, cases):
    c, r = _run(kb, cases["bank"])
    pr = propose_and_revise(kb, r, c.answers)
    assert pr["proposal"]["id"] == r["strategies"][0]["target"] == "GATEWAY"
    assert "ACCEPT" in pr["log"][-1]


def test_verification_revises_rules_choice_on_low_budget(kb, cases):
    # legacy university: rules prefer HYBRID, but DC3 (low budget -> cost <= 1) rejects it
    c, r = _run(kb, cases["legacy"])
    assert r["strategies"][0]["target"] == "HYBRID"
    pr = propose_and_revise(kb, r, c.answers)
    assert pr["proposal"]["id"] == "GATEWAY"
    assert any("DC3" in line and "REVISE" in line for line in pr["log"])


def test_user_rejection_revises_proposal(kb, cases):
    c, r = _run(kb, cases["bank"])
    pr = propose_and_revise(kb, r, c.answers, [{"strategy": "GATEWAY", "reason": "need_full"}])
    assert pr["proposal"]["id"] == "HYBRID"
    assert pr["proposal"]["props"]["coverage"] == "full"


def test_conflicting_constraints_are_relaxed_lowest_priority_first(kb, cases):
    # land registry: low budget, signatures and a Mosca deadline cannot all be met
    c, r = _run(kb, cases["land"])
    pr = propose_and_revise(kb, r, c.answers)
    assert pr["proposal"]["id"] == "HYBRID"
    assert [x["id"] for x in pr["relaxed"]] == ["DC3"]


def test_negative_cf_strategy_never_proposed(kb, cases):
    c, r = _run(kb, cases["bank"])
    rej = [{"strategy": s, "reason": "other"} for s in ("GATEWAY", "HYBRID", "VENDOR_LED", "FULL_PQC")]
    pr = propose_and_revise(kb, r, c.answers, rej)
    assert pr["proposal"] is None  # MONITOR has CF -0.8 at CRITICAL risk


def test_applicable_reasons_filter(kb):
    assert "need_full" not in applicable_reasons(kb, "HYBRID")
    assert "need_full" in applicable_reasons(kb, "GATEWAY")
    assert "vendor_wont" in applicable_reasons(kb, "VENDOR_LED")


def test_bayes_worked_example_matches_hand_calculation(kb):
    answers = {"internet_exposed": {"value": "yes", "mode": "given"}}
    b = posterior(kb, "HNDL", answers)
    # P(H|e) = 0.85 * 0.30 / (0.85 * 0.30 + 0.45 * 0.70) = 0.255 / 0.57
    assert b["posterior"] == pytest.approx(0.255 / 0.57)


def test_bayes_agrees_with_cf_direction(kb, cases):
    for cid in ("bank", "land", "legacy"):
        c, r = _run(kb, cases[cid])
        for b in compare(kb, r["findings"], c.answers):
            if b["cf"] >= 0.5:
                assert b["posterior"] > b["prior"], (cid, b["hyp"])
            if b["cf"] <= -0.5:
                assert b["posterior"] < b["prior"], (cid, b["hyp"])


def test_bayes_skips_ignored_attributes(kb):
    b = posterior(kb, "HNDL", {})
    assert b["posterior"] == b["prior"]
    assert all(s["skipped"] for s in b["steps"])
