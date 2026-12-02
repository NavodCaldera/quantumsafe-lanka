"""Fact templates in the Experta working memory."""
from experta import Fact


class Goal(Fact):
    """A hypothesis the engine is trying to establish (goal-driven reasoning): Goal(hyp=...)."""


class Answer(Fact):
    """A user answer, assumption or ignored attribute: Answer(attr, value, cf)."""


class Need(Fact):
    """Emitted by the engine when a rule needs an unknown attribute: Need(attr, rule)."""


class Evidence(Fact):
    """A diagnostic rule fired: Evidence(rule, hyp, cf)."""


class Finding(Fact):
    """An established hypothesis (combined CF >= threshold): Finding(hyp, cf)."""


class PrimaryRisk(Fact):
    """The overall risk level selected after the risk stage: PrimaryRisk(level, cf)."""


class Conclusion(Fact):
    """An advisory rule fired: Conclusion(rule, kind, target, cf); kind is risk | recommend | strategy."""
