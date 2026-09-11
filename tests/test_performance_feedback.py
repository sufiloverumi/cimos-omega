from cimos_control.performance_feedback import PerformanceSnapshot, classify_performance


def test_missing_analytics_never_becomes_zero_or_loser():
    d = classify_performance(PerformanceSnapshot(age_hours=24), 55)
    assert d.classification == "INSUFFICIENT_DATA"


def test_high_retention_breakout_is_winner():
    d = classify_performance(PerformanceSnapshot(age_hours=24, views=150, average_view_duration_seconds=40), 55)
    assert d.classification == "WINNER"
    assert d.action == "EXPAND_NEW_ANGLE"


def test_mature_low_view_low_retention_item_is_loser():
    d = classify_performance(PerformanceSnapshot(age_hours=72, views=5, average_view_duration_seconds=15), 55)
    assert d.classification == "LOSER"
    assert d.action == "SUPPRESS_SIMILAR"
