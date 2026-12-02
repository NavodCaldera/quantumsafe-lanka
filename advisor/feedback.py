"""User feedback log (lecture: the UI collects feedback; MOLE step 2 = refine the KB with the expert).

Every consultation can end with a usefulness rating, a comment, and the strategy the user finally
accepted after propose-and-revise. The knowledge engineer reviews the log to refine rules.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .kb import KnowledgeBase


def log_path(kb: KnowledgeBase) -> Path:
    return kb.directory.parent / "data" / "feedback.jsonl"


def record(kb: KnowledgeBase, entry: dict) -> None:
    path = log_path(kb)
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), **entry}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def load(kb: KnowledgeBase) -> list[dict]:
    path = log_path(kb)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
