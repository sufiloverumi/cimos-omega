from datetime import datetime, timezone

from cimos_control.youtube_analytics import (
    AnalyticsSnapshot,
    checkpoint_hours,
    parse_report_response,
    report_query_url,
)


def test_parse_report_response_uses_header_names_not_column_positions():
    payload = {
        "columnHeaders": [
            {"name": "averageViewDuration"},
            {"name": "views"},
            {"name": "subscribersGained"},
        ],
        "rows": [[41.5, 123, 4]],
    }
    snap = parse_report_response(payload, video_id="abc123", age_hours=24)
    assert snap == AnalyticsSnapshot(
        video_id="abc123",
        age_hours=24,
        views=123,
        average_view_duration_seconds=41.5,
        subscribers_gained=4,
    )


def test_empty_report_rows_are_missing_metrics_not_zero():
    payload = {
        "columnHeaders": [{"name": "views"}, {"name": "averageViewDuration"}],
        "rows": [],
    }
    snap = parse_report_response(payload, video_id="abc123", age_hours=72)
    assert snap.views is None
    assert snap.average_view_duration_seconds is None
    assert snap.subscribers_gained is None


def test_report_query_is_exactly_filtered_to_provider_video():
    url = report_query_url(
        channel_id="UCR4q_DkHfNK6GlRFBRmjMgg",
        video_id="CxEPsR8jbNQ",
        start_date="2026-09-11",
        end_date="2026-09-14",
    )
    assert "ids=channel%3D%3DUCR4q_DkHfNK6GlRFBRmjMgg" in url
    assert "filters=video%3D%3DCxEPsR8jbNQ" in url
    assert "metrics=views%2CaverageViewDuration%2CsubscribersGained" in url


def test_checkpoint_selection_uses_highest_due_checkpoint_only():
    published = datetime(2026, 9, 11, 16, 28, tzinfo=timezone.utc)
    assert checkpoint_hours(published, datetime(2026, 9, 11, 17, 40, tzinfo=timezone.utc)) == 1
    assert checkpoint_hours(published, datetime(2026, 9, 12, 18, 0, tzinfo=timezone.utc)) == 24
    assert checkpoint_hours(published, datetime(2026, 9, 15, 18, 0, tzinfo=timezone.utc)) == 72
    assert checkpoint_hours(published, datetime(2026, 9, 19, 18, 0, tzinfo=timezone.utc)) == 168
