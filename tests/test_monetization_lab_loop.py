import pytest

from cimos_control.monetization_lab_loop import (
    LearningStateCollision,
    evaluate_video,
    merge_learning_state,
)
from cimos_control.youtube_analytics import AnalyticsSnapshot


def test_missing_analytics_remains_hold_and_never_suppresses():
    result = evaluate_video(
        snapshot=AnalyticsSnapshot(video_id="vid1", age_hours=72),
        duration_seconds=55,
        opportunity_score=92,
        novelty_score=0.92,
        topic="why stars twinkle",
        editorial_angle="atmospheric scintillation",
    )
    assert result["performance_classification"] == "INSUFFICIENT_DATA"
    assert result["learning_disposition"] == "HOLD"
    assert result["learning_signal"] is None


def test_strong_winner_emits_longform_promotion_signal():
    result = evaluate_video(
        snapshot=AnalyticsSnapshot(
            video_id="vid2",
            age_hours=24,
            views=150,
            average_view_duration_seconds=40,
            subscribers_gained=3,
        ),
        duration_seconds=55,
        opportunity_score=90,
        novelty_score=0.90,
        topic="why sound travels faster underwater",
        editorial_angle="particle spacing and compressibility",
    )
    assert result["performance_classification"] == "WINNER"
    assert result["learning_disposition"] == "PROMOTE_LONGFORM"
    assert result["learning_signal"]["type"] == "PROMOTE_LONGFORM"


def test_mature_loser_emits_suppression_signal():
    result = evaluate_video(
        snapshot=AnalyticsSnapshot(
            video_id="vid3",
            age_hours=72,
            views=5,
            average_view_duration_seconds=15,
            subscribers_gained=0,
        ),
        duration_seconds=55,
        opportunity_score=88,
        novelty_score=0.86,
        topic="why ocean tides rise and fall",
        editorial_angle="gravity gradients",
    )
    assert result["performance_classification"] == "LOSER"
    assert result["learning_disposition"] == "SUPPRESS_SIMILAR"
    assert result["learning_signal"] == {
        "type": "SUPPRESS_SIMILAR",
        "video_id": "vid3",
        "topic": "why ocean tides rise and fall",
        "editorial_angle": "gravity gradients",
    }


def test_learning_state_merge_is_idempotent_but_rejects_conflicting_video_signal():
    base = {"signals": []}
    signal = {
        "type": "SUPPRESS_SIMILAR",
        "video_id": "vid3",
        "topic": "why ocean tides rise and fall",
        "editorial_angle": "gravity gradients",
    }
    first = merge_learning_state(base, signal)
    second = merge_learning_state(first, signal)
    assert second == first

    conflict = dict(signal, type="PROMOTE_LONGFORM")
    with pytest.raises(LearningStateCollision):
        merge_learning_state(first, conflict)
