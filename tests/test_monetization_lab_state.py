from datetime import datetime, timezone
from pathlib import Path

import pytest

from cimos_control.monetization_lab_state import (
    checkpoint_due_hours,
    persist_checkpoint,
    build_learning_record,
)
from cimos_control.youtube_analytics import AnalyticsSnapshot


def test_checkpoint_scheduler_returns_only_due_unmeasured_windows():
    published = datetime(2026, 9, 11, 16, 0, tzinfo=timezone.utc)
    now = datetime(2026, 9, 14, 17, 0, tzinfo=timezone.utc)
    due = checkpoint_due_hours(published, now, measured_hours={1, 24})
    assert due == [72]


def test_checkpoint_scheduler_never_backfills_missed_windows_with_later_data():
    published = datetime(2026, 9, 11, 16, 0, tzinfo=timezone.utc)
    now = datetime(2026, 9, 14, 17, 0, tzinfo=timezone.utc)
    assert checkpoint_due_hours(published, now, measured_hours=set()) == [72]


def test_persist_checkpoint_is_idempotent_and_collision_safe(tmp_path: Path):
    snap = AnalyticsSnapshot("vid1", 24, 100, 35.0, 2)
    path = tmp_path / "analytics.json"
    first = persist_checkpoint(path, content_id="cid1", snapshot=snap)
    second = persist_checkpoint(path, content_id="cid1", snapshot=snap)
    assert first == second
    with pytest.raises(ValueError, match="collision"):
        persist_checkpoint(path, content_id="cid1", snapshot=AnalyticsSnapshot("vid2", 24, 100, 35.0, 2))


def test_real_snapshot_builds_learning_decision():
    snap = AnalyticsSnapshot("vid1", 24, 150, 40.0, 3)
    record = build_learning_record(
        content_id="cid1",
        snapshot=snap,
        duration_seconds=55.0,
        opportunity_score=90.0,
        novelty_score=0.9,
    )
    assert record["classification"] == "WINNER"
    assert record["disposition"] == "PROMOTE_LONGFORM"


def test_missing_metrics_remain_insufficient_data():
    snap = AnalyticsSnapshot("vid1", 24, None, None, None)
    record = build_learning_record(
        content_id="cid1",
        snapshot=snap,
        duration_seconds=55.0,
        opportunity_score=90.0,
        novelty_score=0.9,
    )
    assert record["classification"] == "INSUFFICIENT_DATA"
    assert record["disposition"] == "HOLD"


def test_legacy_item_without_opportunity_provenance_is_measured_but_not_promoted():
    snap = AnalyticsSnapshot("vid1", 72, 1000, 45.0, 20)
    record = build_learning_record(
        content_id="cid1",
        snapshot=snap,
        duration_seconds=55.0,
        opportunity_score=None,
        novelty_score=None,
    )
    assert record["classification"] == "WINNER"
    assert record["disposition"] == "HOLD"
    assert record["reason"] == "missing opportunity provenance"


def test_legacy_loser_without_opportunity_provenance_still_suppresses_similar():
    snap = AnalyticsSnapshot("vid1", 72, 7, 8.0, 0)
    record = build_learning_record(
        content_id="cid1",
        snapshot=snap,
        duration_seconds=55.0,
        opportunity_score=None,
        novelty_score=None,
        topic="why stars twinkle",
        editorial_angle="atmospheric scintillation",
    )
    assert record["classification"] == "LOSER"
    assert record["performance_action"] == "SUPPRESS_SIMILAR"
    assert record["disposition"] == "SUPPRESS_SIMILAR"
