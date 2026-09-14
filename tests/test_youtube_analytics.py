import json
import pytest

from cimos_control.youtube_analytics import (
    AnalyticsAuthRequired,
    AnalyticsSnapshot,
    parse_analytics_rows,
    raise_for_analytics_error,
)


def test_parse_analytics_rows_builds_measured_snapshot():
    payload = {
        "columnHeaders": [
            {"name": "video"},
            {"name": "views"},
            {"name": "averageViewDuration"},
            {"name": "subscribersGained"},
        ],
        "rows": [["abc123", 150, 40.5, 3]],
    }
    snap = parse_analytics_rows(payload, expected_video_id="abc123", age_hours=24)
    assert snap == AnalyticsSnapshot(
        video_id="abc123",
        age_hours=24,
        views=150,
        average_view_duration_seconds=40.5,
        subscribers_gained=3,
    )


def test_empty_rows_are_insufficient_data_not_zero():
    payload = {"columnHeaders": [{"name": "video"}, {"name": "views"}], "rows": []}
    snap = parse_analytics_rows(payload, expected_video_id="abc123", age_hours=24)
    assert snap.video_id == "abc123"
    assert snap.views is None
    assert snap.average_view_duration_seconds is None


def test_video_identity_mismatch_fails_closed():
    payload = {
        "columnHeaders": [{"name": "video"}, {"name": "views"}, {"name": "averageViewDuration"}],
        "rows": [["wrong", 10, 20]],
    }
    with pytest.raises(ValueError, match="video id mismatch"):
        parse_analytics_rows(payload, expected_video_id="abc123", age_hours=24)


def test_insufficient_scope_becomes_explicit_auth_blocker():
    body = json.dumps({"error": {"code": 403, "message": "Insufficient Permission", "errors": [{"reason": "insufficientPermissions"}]}})
    with pytest.raises(AnalyticsAuthRequired):
        raise_for_analytics_error(403, body)
