import json
from pathlib import Path

from cimos_control.live_command_center import build_dashboard_snapshot


def test_dashboard_snapshot_contains_registered_fleet_and_fails_closed_without_evidence(tmp_path):
    channels_dir = tmp_path / "channels"
    channels_dir.mkdir()
    (channels_dir / "one.json").write_text(json.dumps({"channel_key": "DAAS-FACTS"}), encoding="utf-8")
    (channels_dir / "two.json").write_text(json.dumps({"channel_key": "MONEY-SYSTEMS"}), encoding="utf-8")

    snapshot = build_dashboard_snapshot(channels_dir=channels_dir, evidence_dir=tmp_path / "evidence")

    assert snapshot["fleet"]["registered"] == 2
    assert snapshot["fleet"]["proven"] == 0
    assert snapshot["fleet"]["unverified"] == 2
    assert [item["channel_key"] for item in snapshot["channels"]] == ["DAAS-FACTS", "MONEY-SYSTEMS"]
    assert all(item["status"] == "UNVERIFIED" for item in snapshot["channels"])
    assert all(item["public_verified"] is False for item in snapshot["channels"])


def test_dashboard_snapshot_only_marks_provider_verified_evidence_proven(tmp_path):
    channels_dir = tmp_path / "channels"
    evidence_dir = tmp_path / "evidence"
    channels_dir.mkdir()
    evidence_dir.mkdir()
    (channels_dir / "facts.json").write_text(json.dumps({"channel_key": "DAAS-FACTS"}), encoding="utf-8")
    (evidence_dir / "facts.json").write_text(json.dumps({
        "channel_key": "DAAS-FACTS",
        "state": "PROVIDER_VERIFIED",
        "privacy_status": "public",
        "processing_status": "succeeded",
        "video_id": "abc123",
        "content_id": "CID-1"
    }), encoding="utf-8")

    snapshot = build_dashboard_snapshot(channels_dir=channels_dir, evidence_dir=evidence_dir)
    channel = snapshot["channels"][0]

    assert channel["status"] == "PROVEN"
    assert channel["public_verified"] is True
    assert channel["video_id"] == "abc123"
    assert channel["content_id"] == "CID-1"
    assert snapshot["fleet"]["proven"] == 1
