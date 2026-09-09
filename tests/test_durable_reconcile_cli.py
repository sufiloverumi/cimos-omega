from pathlib import Path

from cimos_control.durable_control import DurableOutbox
from cimos_control import durable_reconcile_cli


def test_reconciler_replays_pending_and_acks(tmp_path, monkeypatch):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video")
    outbox = DurableOutbox(tmp_path / "outbox")
    staged = outbox.stage({"content_id": "CID-1", "attempt": 1}, media)

    delivered = []

    def fake_post(url, secret, metadata, file_path):
        delivered.append((url, secret, metadata["content_id"], Path(file_path).name))

    monkeypatch.setenv("CIMOS_DURABLE_OUTBOX_DIR", str(outbox.root))
    monkeypatch.setenv("CIMOS_RENDER_COMPLETE_URL", "https://example.invalid/callback")
    monkeypatch.setenv("CIMOS_RENDER_SHARED_SECRET", "secret")
    monkeypatch.setattr(durable_reconcile_cli, "_post_completion", fake_post)

    assert durable_reconcile_cli.main() == 0
    assert delivered == [("https://example.invalid/callback", "secret", "CID-1", staged.media_path.name)]
    assert outbox.pending() == []


def test_reconciler_leaves_failed_delivery_pending(tmp_path, monkeypatch):
    media = tmp_path / "video.mp4"
    media.write_bytes(b"video")
    outbox = DurableOutbox(tmp_path / "outbox")
    outbox.stage({"content_id": "CID-2", "attempt": 1}, media)

    def fail(*_args, **_kwargs):
        raise RuntimeError("callback unavailable")

    monkeypatch.setenv("CIMOS_DURABLE_OUTBOX_DIR", str(outbox.root))
    monkeypatch.setenv("CIMOS_RENDER_COMPLETE_URL", "https://example.invalid/callback")
    monkeypatch.setenv("CIMOS_RENDER_SHARED_SECRET", "secret")
    monkeypatch.setattr(durable_reconcile_cli, "_post_completion", fail)

    try:
        durable_reconcile_cli.main()
    except RuntimeError as exc:
        assert "callback unavailable" in str(exc)
    else:
        raise AssertionError("expected callback failure")

    assert [item.metadata["content_id"] for item in outbox.pending()] == ["CID-2"]
