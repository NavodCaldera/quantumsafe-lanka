"""QuantumSafe Lanka: a post-quantum cryptography readiness expert system.

Architecture (lecture: anatomy of an expert system):
    UI                -> app.py (Streamlit) / cli.py
    Inference engine  -> advisor.shell_builder (Experta Rete engine), advisor.consultation,
                         advisor.strategies, advisor.certainty, advisor.explain
    Knowledge base    -> kb/*.json (domain knowledge only, editable without code changes)
"""
from .kb import KnowledgeBase, load_kb, KBError
from .consultation import Consultation

__all__ = ["KnowledgeBase", "load_kb", "KBError", "Consultation"]
