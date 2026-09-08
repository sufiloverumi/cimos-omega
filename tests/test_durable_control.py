from pathlib import Path

from cimos_control.durable_control import DurableOutbox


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
