"""Validation against the expert's expected conclusions for the local demo cases."""
import pytest

from advisor.demo import run_case

CASE_IDS = ["bank", "land", "hospital", "sme", "legacy"]


@pytest.mark.parametrize("case_id", CASE_IDS)
def test_case_matches_expert(kb, cases, case_id):
    case = cases[case_id]
    exp = case["expected"]
    c, _ = run_case(case, kb)
    r = c.results()

    assert r["primary_risk"]["target"] == exp["primary_risk"]
    established = {f["id"] for f in r["findings"] if f["established"]}
    assert set(exp["findings"]) <= established
    if not exp["findings"]:
        assert established == set()
    recs = [x["target"] for x in r["recommendations"]]
    for rec in exp["recommend"]:
        assert rec in recs
    if exp.get("first_recommendation"):
        assert recs[0] == exp["first_recommendation"]
    if exp.get("best_strategy"):
        assert r["strategies"][0]["target"] == exp["best_strategy"]
    for alt in exp.get("alternative_risks", []):
        assert alt in {a["target"] for a in r["alternative_risks"]}


def test_sme_low_risk_recommends_monitoring_only(kb, cases):
    c, _ = run_case(cases["sme"], kb)
    r = c.results()
    assert [x["target"] for x in r["recommendations"]] == ["REC_MONITOR"]
    assert r["mosca"]["p_exposed"] < 0.05


def test_mosca_inequality_for_land_registry(kb, cases):
    c, _ = run_case(cases["land"], kb)
    m = c.results()["mosca"]
    assert m["x_plus_y"] == 37
    assert all(s["exposed"] for s in m["scenarios"].values())


def test_assumptions_reduce_certainty(kb, cases):
    """The same case with answers known vs 'I don't know' -> lower CF for HNDL."""
    known = dict(cases["hospital"])
    known["answers"] = {**cases["hospital"]["answers"], "internet_exposed": "yes",
                        "public_key_algo": "rsa_2048", "symmetric_algo": "aes_128", "hash_algo": "sha256",
                        "migration_years": "3_5", "crypto_inventory": "no", "crypto_agility": "no"}
    c1, _ = run_case(cases["hospital"], kb)
    c2, _ = run_case(known, kb)
    f1 = {f["id"]: f["cf"] for f in c1.findings()}
    f2 = {f["id"]: f["cf"] for f in c2.findings()}
    assert f1["HNDL"] < f2["HNDL"]
    assert c2.results()["primary_risk"]["target"] == "critical"
