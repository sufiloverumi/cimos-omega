from pathlib import Path

import pytest

from cimos_control.durable_control import DurableOutbox, replay_pending


def test_stage_is_idempotent_for_same_content_attempt(tmp_path: Path):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video-bytes")
    outbox = DurableOutbox(tmp_path / "outbox")
    metadata = {"content_id": "CIMOS-TEST-001", "attempt": 1, "channel_key": "DAAS-FACTS"}

    first = outbox.stage(metadata, media)
    second = outbox.stage(metadata, media)

    assert first.manifest_path == second.manifest_path
    assert first.media_path == second.media_path
    assert len(outbox.pending()) == 1


def test_acknowledged_item_is_not_pending(tmp_path: Path):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video-bytes")
    outbox = DurableOutbox(tmp_path / "outbox")
    metadata = {"content_id": "CIMOS-TEST-002", "attempt": 1, "channel_key": "DAAS-TECH"}

    staged = outbox.stage(metadata, media)
    outbox.acknowledge(staged.key)

    assert outbox.pending() == []


def test_replay_uses_same_stable_key(tmp_path: Path):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video-bytes")
    outbox = DurableOutbox(tmp_path / "outbox")
    metadata = {"content_id": "CIMOS-TEST-003", "attempt": 2, "channel_key": "DAAS-LUXURY"}

    staged = outbox.stage(metadata, media)
    replayed = outbox.load(staged.key)

    assert replayed.key == "CIMOS-TEST-003--attempt-2"
    assert replayed.metadata["content_id"] == "CIMOS-TEST-003"
    assert replayed.media_path.read_bytes() == b"video-bytes"


def test_replay_pending_acknowledges_only_after_successful_delivery(tmp_path: Path):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video-bytes")
    outbox = DurableOutbox(tmp_path / "outbox")
    staged = outbox.stage(
        {"content_id": "CIMOS-TEST-004", "attempt": 1, "channel_key": "DAAS-STORIES"},
        media,
    )
    delivered = []

    def deliver(metadata, media_path):
        delivered.append((metadata["durable_key"], media_path.read_bytes()))

    result = replay_pending(outbox, deliver)

    assert result == [staged.key]
    assert delivered == [(staged.key, b"video-bytes")]
    assert outbox.pending() == []


def test_replay_pending_leaves_item_unacked_when_delivery_fails(tmp_path: Path):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video-bytes")
    outbox = DurableOutbox(tmp_path / "outbox")
    staged = outbox.stage(
        {"content_id": "CIMOS-TEST-005", "attempt": 1, "channel_key": "DAAS-REACTS"},
        media,
    )

    def fail_delivery(metadata, media_path):
        raise RuntimeError("callback unavailable")

    with pytest.raises(RuntimeError, match="callback unavailable"):
        replay_pending(outbox, fail_delivery)

    assert [item.key for item in outbox.pending()] == [staged.key]
