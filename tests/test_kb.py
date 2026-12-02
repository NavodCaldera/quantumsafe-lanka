import copy

from advisor.kb import KBError, load_kb


def test_shipped_kb_is_consistent(kb):
    assert kb.validate() == []
    assert len(kb.questions) == 14
    assert len(kb.diag_rules) >= 30
    assert len(kb.adv_rules) >= 35


def test_validation_catches_bad_rules(kb):
    bad = copy.deepcopy(kb)
    bad.diag_rules.append({"id": "X1", "hypothesis": "NOPE", "cf": 1.5,
                           "if": [{"attr": "colour", "in": ["red"]}]})
    bad.diag_rules.append(dict(bad.diag_rules[0]))  # duplicate id
    problems = bad.validate()
    text = " ".join(problems)
    assert "unknown hypothesis" in text
    assert "cf must be" in text
    assert "unknown attribute" in text
    assert "duplicate rule ids" in text


def test_validation_catches_invalid_values(kb):
    bad = copy.deepcopy(kb)
    bad.diag_rules[0]["if"] = [{"attr": "public_key_algo", "in": ["rsa_9999"]}]
    assert any("invalid values" in p for p in bad.validate())


def test_completeness_check(kb):
    bad = copy.deepcopy(kb)
    bad.diag_rules = [r for r in bad.diag_rules if r["hypothesis"] != "GROVER" or r["cf"] < 0]
    assert any("GROVER" in p and "no positive rule" in p for p in bad.validate())


def test_save_refuses_invalid_kb(kb, tmp_path):
    bad = copy.deepcopy(kb)
    bad.directory = tmp_path
    bad.diag_rules.append({"id": "Z", "hypothesis": "HNDL", "cf": 0.5, "if": []})
    try:
        bad.save_rules()
    except KBError as e:
        assert "no conditions" in str(e)
    else:
        raise AssertionError("expected KBError")


def test_save_roundtrip(kb, tmp_path):
    import shutil
    for f in kb.directory.glob("*.json"):
        shutil.copy(f, tmp_path / f.name)
    kb2 = load_kb(tmp_path)
    kb2.diag_rules.append({"id": "H99", "hypothesis": "HNDL", "cf": 0.3, "prior": 3,
                           "if": [{"attr": "sector", "in": ["telecom_ict"]}],
                           "because": "test", "source": "test"})
    kb2.save_rules()
    assert any(r["id"] == "H99" for r in load_kb(tmp_path).diag_rules)
