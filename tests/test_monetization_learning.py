from cimos_control.monetization_learning import decide_learning


def test_strong_novel_winner_promotes_longform():
    assert decide_learning("WINNER", 90, 0.9).disposition == "PROMOTE_LONGFORM"


def test_winner_followup_requires_distinct_angle():
    assert decide_learning("WINNER", 80, 0.8).disposition == "EXPAND_NEW_ANGLE"


def test_loser_suppresses_similar_topics():
    assert decide_learning("LOSER", 90, 1.0).disposition == "SUPPRESS_SIMILAR"
