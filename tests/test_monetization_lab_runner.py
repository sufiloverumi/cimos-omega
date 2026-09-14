from datetime import datetime, timezone
from pathlib import Path

from cimos_control.monetization_lab_runner import (
    PublishedItem,
    measure_published_item,
    closed_loop_evidence_exists,
)
from cimos_control.youtube_analytics import AnalyticsSnapshot


def test_measure_published_item_persists_latest_due_checkpoint_and_learning(tmp_path: Path):
    item = PublishedItem(
        content_id="cid1",
        video_id="vid1",
        published_at=datetime(2026, 9, 11, 16, 0, tzinfo=timezone.utc),
        duration_seconds=55.0,
        opportunity_score=90.0,
        novelty_score=0.9,
        topic="why stars twinkle",
        editorial_angle="atmospheric scintillation",
    )

    def fetcher(published_item, checkpoint):
        assert published_item.video_id == "vid1"
        assert checkpoint == 72
        return AnalyticsSnapshot("vid1", 72, 150, 40.0, 3)

    result = measure_published_item(
        item,
        root=tmp_path,
        now=datetime(2026, 9, 14, 17, 0, tzinfo=timezone.utc),
        fetcher=fetcher,
    )
    assert result["status"] == "MEASURED"
    assert result["checkpoint_hours"] == 72
    assert result["classification"] == "WINNER"
    assert (tmp_path / "analytics" / "cid1.json").is_file()
    assert (tmp_path / "learning" / "cid1.json").is_file()


def test_measure_published_item_does_not_repeat_same_checkpoint(tmp_path: Path):
    item = PublishedItem(
        content_id="cid1",
        video_id="vid1",
        published_at=datetime(2026, 9, 11, 16, 0, tzinfo=timezone.utc),
        duration_seconds=55.0,
        opportunity_score=90.0,
        novelty_score=0.9,
        topic="why stars twinkle",
        editorial_angle="atmospheric scintillation",
    )
    calls = []

    def fetcher(published_item, checkpoint):
        calls.append(checkpoint)
        return AnalyticsSnapshot("vid1", checkpoint, 150, 40.0, 3)

    now = datetime(2026, 9, 14, 17, 0, tzinfo=timezone.utc)
    assert measure_published_item(item, root=tmp_path, now=now, fetcher=fetcher)["status"] == "MEASURED"
    assert measure_published_item(item, root=tmp_path, now=now, fetcher=fetcher)["status"] == "NO_DUE_CHECKPOINT"
    assert calls == [72]


def test_closed_loop_evidence_requires_matching_analytics_and_learning(tmp_path: Path):
    root = tmp_path / "lab"
    assert closed_loop_evidence_exists(root) is False
    (root / "analytics").mkdir(parents=True)
    (root / "analytics" / "cid1.json").write_text('{"content_id":"cid1","video_id":"vid1","checkpoints":{"72":{"views":7}}}\n')
    assert closed_loop_evidence_exists(root) is False
    (root / "learning").mkdir(parents=True)
    (root / "learning" / "cid1.json").write_text('{"content_id":"cid1","video_id":"vid1","classification":"LOSER","disposition":"SUPPRESS_SIMILAR","checkpoint_hours":72}\n')
    assert closed_loop_evidence_exists(root) is True
