import json
import sys
from pathlib import Path

import pytest

import cimos_control.youtube_direct_cli as cli


def provider_result():
    return {
        "state": "PROVIDER_VERIFIED",
        "video_id": "yt-video-123",
        "readback": {
            "id": "yt-video-123",
            "snippet": {"channelId": "UC_DAAS_FACTS", "title": "Canary"},
            "status": {"privacyStatus": "private", "uploadStatus": "uploaded"},
            "processingDetails": {"processingStatus": "succeeded"},
        },
    }


def configure_cli(monkeypatch, tmp_path: Path):
    evidence = tmp_path / "provider-evidence.json"
    ledger = tmp_path / "provider-ledger"
    monkeypatch.setenv("YT_CLIENT_ID", "client")
    monkeypatch.setenv("YT_CLIENT_SECRET", "secret")
    monkeypatch.setenv("YT_REFRESH_TOKEN", "refresh")
    monkeypatch.setattr(cli, "load_certified_metadata", lambda url: ("Canary", "Verified description"))
    monkeypatch.setattr(cli, "publish_from_r2", lambda **kwargs: provider_result())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "youtube_direct_cli",
            "--channel-key",
            "DAAS-FACTS",
            "--expected-channel-id",
            "UC_DAAS_FACTS",
            "--content-id",
            "CIMOS-FACTS-CANARY-001",
            "--media-url",
            "https://media.example/canary.mp4",
            "--metadata-url",
            "https://media.example/canary.json",
            "--privacy-status",
            "private",
            "--evidence",
            str(evidence),
            "--ledger-dir",
            str(ledger),
        ],
    )
    return evidence, ledger


def test_cli_persists_provider_ledger_before_returning_success(monkeypatch, tmp_path: Path):
    evidence, ledger = configure_cli(monkeypatch, tmp_path)

    assert cli.main() == 0

    evidence_payload = json.loads(evidence.read_text(encoding="utf-8"))
    assert evidence_payload["state"] == "PROVIDER_VERIFIED"
    record = ledger / "DAAS-FACTS" / "CIMOS-FACTS-CANARY-001.json"
    assert record.is_file()
    ledger_payload = json.loads(record.read_text(encoding="utf-8"))
    assert ledger_payload["video_id"] == "yt-video-123"


def test_cli_fails_if_provider_result_is_not_reconcilable(monkeypatch, tmp_path: Path):
    _, _ = configure_cli(monkeypatch, tmp_path)
    broken = provider_result()
    broken["readback"]["snippet"]["channelId"] = "UC_WRONG"
    monkeypatch.setattr(cli, "publish_from_r2", lambda **kwargs: broken)

    with pytest.raises(RuntimeError, match="provider channel mismatch"):
        cli.main()
