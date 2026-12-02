"""Inference-engine behaviour: chaining, conflict resolution, incomplete information, explanations."""
import random

import pytest

from advisor import Consultation
from advisor.demo import run_case
from advisor.explain import how, rule_status, why_not
from advisor.kb import IGNORED
from advisor.strategies import STRATEGIES


# ---------------------------------------------------------------- backward chaining
def test_goal_driven_asks_only_relevant_questions(kb, cases):
    """Goal = HNDL only: the ES never asks about budget, hashes, vendor, etc."""
    c, asked = run_case(cases["bank"], kb, goals=["HNDL"])
    attrs = {q["attr"] for q in asked if q["phase"] == "diagnosis"}
    assert attrs <= {"public_key_algo", "internet_exposed", "data_sensitivity", "secrecy_years", "system_type"}
    assert "budget" not in attrs and "hash_algo" not in attrs
    full, _ = run_case(cases["bank"], kb)
    assert len(asked) < len(full.answers)


def test_failed_premise_prunes_later_questions(kb):
    """If the key exchange is already PQC, the HNDL rules fail at their first condition."""
    c = Consultation(kb, goals=["HNDL"])
    c.answer("public_key_algo", "pqc_hybrid")
    pending = [r for r in c.conflict_set() if r["status"] == "pending"]
    assert all(r["id"] not in {"H1", "H2", "H3"} for r in pending)
    assert {r["id"]: r["status"] for r in c.conflict_set()}["H5"] == "fired"


def test_engine_and_explanation_agree(kb):
    """The Experta engine's Need/Evidence facts agree with the explanation module's rule matcher."""
    rng = random.Random(7)
    for _ in range(15):
        c = Consultation(kb)
        for attr, q in kb.questions.items():
            if rng.random() < 0.6:
                c.answer(attr, rng.choice(list(q["options"])))
        for row in c.conflict_set():
            st = rule_status(kb.rule(row["id"]), c.answers)["status"]
            assert (row["status"] in ("failed", "ignored") and st == "failed") or row["status"] == st


def test_consultation_terminates_and_answers_each_question_once(kb, cases):
    for case in cases.values():
        c, asked = run_case(case, kb)
        attrs = [q["attr"] for q in asked]
        assert len(attrs) == len(set(attrs))
        assert c.next_question() is None


# ------------------------------------------------------------- conflict resolution
def test_strategies_change_question_order(kb):
    firsts = {s: Consultation(kb, strategy=s).next_question()["rule"] for s in STRATEGIES}
    assert firsts["severity_first"] == "C1"      # most severe hypothesis first
    assert firsts["most_common_first"] == "H1"   # most common pattern first


def test_strategies_give_different_interviews(kb, cases):
    seqs = {s: tuple(q["attr"] for q in run_case(cases["bank"], kb, strategy=s)[1]) for s in STRATEGIES}
    assert len(set(seqs.values())) >= 3


def test_strategies_change_recommendation_order(kb, cases):
    c1, _ = run_case(cases["bank"], kb, strategy="severity_first")
    c2, _ = run_case(cases["bank"], kb, strategy="cheapest_first")
    o1 = [x["target"] for x in c1.results()["recommendations"]]
    o2 = [x["target"] for x in c2.results()["recommendations"]]
    assert sorted(o1) == sorted(o2) and o1 != o2
    assert o1[0] == "REC_HYBRID_TLS"  # priority 9


def test_advice_agenda_is_ordered_by_strategy(kb, cases):
    c, _ = run_case(cases["bank"], kb, strategy="severity_first")
    agenda = c.results()["advice_agenda"]
    sev = [a["severity"] for a in agenda]
    assert sev == sorted(sev, reverse=True)


# ---------------------------------------------------------- incomplete information
def test_unknown_answer_is_assumed_with_lower_cf(kb):
    c = Consultation(kb)
    u = c.answer_unknown("public_key_algo")
    a = c.answers["public_key_algo"]
    assert a["mode"] == "assumed" and a["value"] == u["value"] and a["cf"] < 1


def test_essential_question_cannot_be_unknown_or_skipped(kb):
    c = Consultation(kb)
    with pytest.raises(ValueError):
        c.answer_unknown("sector")
    with pytest.raises(ValueError):
        c.skip("public_key_algo")


def test_skip_ignores_attribute(kb):
    c = Consultation(kb)
    c.skip("symmetric_algo")
    assert c.answers["symmetric_algo"]["value"] == IGNORED
    statuses = {r["id"]: r["status"] for r in c.conflict_set()}
    assert statuses["C2"] == "ignored" and statuses["G1"] == "ignored"


def test_finish_now_concludes_with_partial_information(kb):
    c = Consultation(kb)
    c.answer("public_key_algo", "rsa_2048")
    c.answer("internet_exposed", "yes")
    c.finish_now()
    assert c.next_question() is None
    r = c.results()
    assert not r["complete"] and r["not_evaluated"]


def test_user_confidence_propagates(kb, cases):
    c = Consultation(kb, goals=["HNDL"])
    for attr in ["public_key_algo", "internet_exposed", "data_sensitivity"]:
        c.answer(attr, cases["bank"]["answers"][attr])
    c.answer("secrecy_years", "10_25", cf=0.5)  # "fairly unsure"
    hndl = next(f for f in c.findings() if f["id"] == "HNDL")
    assert hndl["cf"] == pytest.approx(0.45)    # 0.9 x min(1, 1, 1, 0.5)


def test_undo(kb):
    c = Consultation(kb)
    q = c.next_question()
    c.answer(q["attr"], list(q["question"]["options"])[0])
    assert c.undo() == q["attr"]
    assert c.answers == {}
    assert c.next_question()["attr"] == q["attr"]


def test_invalid_answer_rejected(kb):
    with pytest.raises(ValueError):
        Consultation(kb).answer("sector", "mars")


# --------------------------------------------------------------- explanations
def test_why_how_why_not(kb, cases):
    c = Consultation(kb)
    q = c.next_question()
    assert q["rule"] in q["why"] and "goal" in q["why"]
    c2, _ = run_case(cases["bank"], kb)
    hndl = next(f for f in c2.findings() if f["id"] == "HNDL")
    text = how(kb, hndl, c2.answers)
    assert "H1" in text and "MYCIN" in text
    assert "S1" in why_not(kb, "SIGFORGE", c2.answers)


def test_alternative_solutions_present(kb, cases):
    c, _ = run_case(cases["bank"], kb)
    r = c.results()
    assert len(r["alternative_risks"]) >= 1
    assert len(r["strategies"]) >= 2
    assert r["rejected_strategies"]
