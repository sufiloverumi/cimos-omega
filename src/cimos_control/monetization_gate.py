from dataclasses import dataclass


@dataclass(frozen=True)
class OpportunityEvidence:
    demand: float
    hook: float
    utility: float
    novelty: float
    source_authority: float
    visual_potential: float
    channel_fit: float


@dataclass(frozen=True)
class OpportunityDecision:
    score: float
    decision: str


_WEIGHTS = {
    "demand": 25,
    "hook": 20,
    "utility": 15,
    "novelty": 15,
    "source_authority": 10,
    "visual_potential": 10,
    "channel_fit": 5,
}


def score_opportunity(evidence: OpportunityEvidence) -> OpportunityDecision:
    values = {name: float(getattr(evidence, name)) for name in _WEIGHTS}
    if any(value < 0 or value > 100 for value in values.values()):
        raise ValueError("opportunity evidence must be between 0 and 100")
    score = round(sum(values[name] * weight / 100 for name, weight in _WEIGHTS.items()), 2)
    if score >= 85:
        decision = "PRODUCE"
    elif score >= 75:
        decision = "BACKLOG_TEST"
    else:
        decision = "REJECT"
    return OpportunityDecision(score=score, decision=decision)
