import pytest

from advisor.certainty import combine, combine_all, conclude, describe, premise_cf


def test_both_positive():
    assert combine(0.6, 0.5) == pytest.approx(0.8)


def test_both_negative():
    assert combine(-0.6, -0.5) == pytest.approx(-0.8)


def test_mixed():
    assert combine(0.9, -0.5) == pytest.approx(0.8)  # (0.9 - 0.5) / (1 - 0.5)


def test_total_contradiction_is_zero():
    assert combine(1.0, -1.0) == 0.0


def test_combination_is_order_independent():
    cfs = [0.9, -0.3, 0.4, 0.2]
    assert combine_all(cfs) == pytest.approx(combine_all(list(reversed(cfs))), abs=1e-3)


def test_premise_is_min_and_conclusion_scales():
    assert premise_cf([1.0, 0.6, 0.8]) == 0.6
    assert conclude(0.9, 0.6) == pytest.approx(0.54)
    assert conclude(0.9, -0.2) == 0.0  # a false premise contributes nothing


def test_verbal_levels():
    assert describe(0.95) == "almost certain"
    assert describe(0.0) == "unknown / inconclusive"
    assert describe(-0.9) == "almost certainly not"
