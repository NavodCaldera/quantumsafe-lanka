"""Headless UI tests using Streamlit's AppTest (no browser needed)."""
from pathlib import Path

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")
APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app():
    at = st_testing.AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    return at


def _button(at, label_start):
    exact = [b for b in at.button if b.label == label_start]
    return exact[0] if exact else next(b for b in at.button if b.label.startswith(label_start))


def test_first_question_renders():
    at = _app()
    assert at.radio[0].label == "Your answer"
    assert any("Conflict set" in m.value for m in at.markdown)


def test_answer_unknown_and_skip_flow():
    at = _app()
    at.radio[0].set_value("rsa_2048")  # first question under critical-first is public_key_algo
    at.run()
    _button(at, "Answer").click().run()
    assert not at.exception
    _button(at, "I don't know").click().run()
    assert not at.exception
    assert any("assumed" in w.value for w in at.warning)


def test_run_demo_case_to_results():
    at = _app()
    _button(at, "Run all").click().run()
    assert not at.exception, at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "Overall quantum risk" in text
    assert "Mosca" in " ".join(s.value for s in at.subheader)


def test_conclude_now():
    at = _app()
    _button(at, "Conclude now").click().run()
    assert not at.exception, at.exception


def test_results_show_propose_revise_and_reject():
    at = _app()
    _button(at, "Run all").click().run()
    assert not at.exception, at.exception
    assert any("Propose and revise" in s.value for s in at.subheader)
    assert any("Verified proposal" in s.value for s in at.success)
    _button(at, "Reject and revise").click().run()
    assert not at.exception, at.exception
    assert any("Withdraw last rejection" == b.label for b in at.button)


def test_knowledge_engineer_role_shows_editor():
    at = _app()
    assert not any(b.label == "Validate & save rule" for b in at.button)
    at.sidebar.button_group[0].set_value("Knowledge engineer").run()
    assert not at.exception, at.exception
    assert any(b.label == "Validate & save rule" for b in at.button)
