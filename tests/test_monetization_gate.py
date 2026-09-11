import pytest
from cimos_control.monetization_gate import OpportunityEvidence, score_opportunity


def evidence(**overrides):
    values = dict(demand=100, hook=100, utility=100, novelty=100, source_authority=100, visual_potential=100, channel_fit=100)
    values.update(overrides)
    return OpportunityEvidence(**values)


def test_perfect_candidate_scores_100_and_produces():
    d = score_opportunity(evidence())
    assert d.score == 100
    assert d.decision == "PRODUCE"


def test_thresholds_are_fail_closed():
    assert score_opportunity(evidence(demand=0)).decision == "BACKLOG_TEST"
    assert score_opportunity(evidence(demand=0, hook=50)).decision == "REJECT"


def test_out_of_range_evidence_is_rejected():
    with pytest.raises(ValueError):
        score_opportunity(evidence(novelty=101))
