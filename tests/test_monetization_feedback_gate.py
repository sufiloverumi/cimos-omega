from cimos_control.monetization_feedback_gate import should_suppress_candidate


def test_mature_loser_suppresses_materially_similar_candidate():
    records = [
        {
            "classification": "LOSER",
            "disposition": "SUPPRESS_SIMILAR",
            "topic": "Why ocean tides rise and fall",
            "editorial_angle": "Explain gravity gradients and Earth rotation",
        }
    ]
    result = should_suppress_candidate(
        "Why ocean tides rise and fall every day",
        "Explain gravity gradients with Earth rotation and the Moon",
        records,
    )
    assert result.suppress is True
    assert result.reason == "MATURE_LOSER_SIMILARITY"


def test_insufficient_or_winner_records_do_not_suppress():
    records = [
        {"classification": "INSUFFICIENT_DATA", "disposition": "HOLD", "topic": "tides", "editorial_angle": "gravity"},
        {"classification": "WINNER", "disposition": "EXPAND_NEW_ANGLE", "topic": "stars", "editorial_angle": "atmosphere"},
    ]
    assert should_suppress_candidate("ocean tides", "gravity", records).suppress is False


def test_distinct_candidate_survives_loser_history():
    records = [
        {
            "classification": "LOSER",
            "disposition": "SUPPRESS_SIMILAR",
            "topic": "Why ocean tides rise and fall",
            "editorial_angle": "Explain gravity gradients and Earth rotation",
        }
    ]
    assert should_suppress_candidate("Why leaves change color", "pigments and daylight", records).suppress is False
