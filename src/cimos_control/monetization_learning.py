from dataclasses import dataclass


@dataclass(frozen=True)
class LearningDecision:
    disposition: str
    reason: str


def decide_learning(performance_classification: str, opportunity_score: float, novelty_score: float) -> LearningDecision:
    if performance_classification == "WINNER" and opportunity_score >= 85 and novelty_score >= 0.85:
        return LearningDecision("PROMOTE_LONGFORM", "proven demand with strong novelty")
    if performance_classification == "WINNER" and novelty_score >= 0.75:
        return LearningDecision("EXPAND_NEW_ANGLE", "winner requires a distinct follow-up angle")
    if performance_classification == "LOSER":
        return LearningDecision("SUPPRESS_SIMILAR", "mature low-performance pattern")
    return LearningDecision("HOLD", "collect more evidence before expansion")
