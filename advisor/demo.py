"""Run a consultation automatically from a demo case (used by tests, the CLI and the UI)."""
from __future__ import annotations

import json

from .consultation import Consultation
from .kb import KnowledgeBase


def load_cases(kb: KnowledgeBase) -> list[dict]:
    path = kb.directory / "demo_cases.json"
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


def answer_from_case(c: Consultation, attr: str, answers: dict) -> str:
    value = answers.get(attr, "unknown")
    if value == "unknown":
        c.answer_unknown(attr)
    elif value == "skip":
        c.skip(attr)
    else:
        c.answer(attr, value)
    return value


def run_case(case: dict, kb: KnowledgeBase, strategy: str = "severity_first",
             goals: list[str] | None = None, max_steps: int = 50) -> tuple[Consultation, list[dict]]:
    c = Consultation(kb, goals=goals, strategy=strategy)
    asked = []
    for _ in range(max_steps):
        q = c.next_question()
        if q is None:
            break
        answer_from_case(c, q["attr"], case["answers"])
        asked.append(q)
    else:  # pragma: no cover
        raise RuntimeError("consultation did not terminate")
    return c, asked
