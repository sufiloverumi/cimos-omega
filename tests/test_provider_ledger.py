import json
from pathlib import Path

import pytest

from cimos_control.provider_ledger import ProviderLedger


def provider_evidence(**overrides):
    payload = {
        "channel_key": "DAAS-FACTS",
        "content_id": "CIMOS-FACTS-CANARY-001",
        "expected_channel_id": "UC_DAAS_FACTS",
        "state": "PROVIDER_VERIFIED",
        "video_id": "yt-video-123",
        "media_url": "https://media.example/canary.mp4",
        "metadata_url": "https://media.example/canary.json",
        "readback": {
            "id": "yt-video-123",
            "snippet": {"channelId": "UC_DAAS_FACTS", "title": "Canary"},
            "status": {"privacyStatus": "private", "uploadStatus": "uploaded"},
            "processingDetails": {"processingStatus": "succeeded"},
        },
    }
    payload.update(overrides)
    return payload


def test_records_provider_verified_result_atomically(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")

    path = ledger.record_verified(provider_evidence())

    assert path == tmp_path / "provider-ledger" / "DAAS-FACTS" / "CIMOS-FACTS-CANARY-001.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    assert record["provider"] == "youtube"
    assert record["provider_state"] == "PROVIDER_VERIFIED"
    assert record["video_id"] == "yt-video-123"
    assert record["actual_channel_id"] == "UC_DAAS_FACTS"
    assert record["privacy_status"] == "private"
    assert record["upload_status"] == "uploaded"
    assert record["processing_status"] == "succeeded"
    assert record["idempotent_reuse"] is False
    assert record["verified_at"].endswith("Z")


def test_exact_provider_replay_is_idempotent(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")
    first = ledger.record_verified(provider_evidence())

    second = ledger.record_verified(
        provider_evidence(state="ALREADY_PROVIDER_VERIFIED")
    )

    assert second == first
    record = json.loads(second.read_text(encoding="utf-8"))
    assert record["video_id"] == "yt-video-123"


def test_rejects_non_verified_provider_state(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")

    with pytest.raises(RuntimeError, match="provider state is not verified"):
        ledger.record_verified(provider_evidence(state="SENT"))


def test_rejects_provider_readback_channel_mismatch(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")
    evidence = provider_evidence()
    evidence["readback"]["snippet"]["channelId"] = "UC_WRONG"

    with pytest.raises(RuntimeError, match="provider channel mismatch"):
        ledger.record_verified(evidence)


def test_rejects_provider_readback_video_mismatch(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")
    evidence = provider_evidence()
    evidence["readback"]["id"] = "yt-other-video"

    with pytest.raises(RuntimeError, match="provider video mismatch"):
        ledger.record_verified(evidence)


def test_rejects_provider_readback_before_processing_succeeds(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")
    evidence = provider_evidence()
    evidence["readback"]["processingDetails"]["processingStatus"] = "processing"

    with pytest.raises(RuntimeError, match="processing is not complete"):
        ledger.record_verified(evidence)


def test_rejects_content_id_collision_with_different_video(tmp_path: Path):
    ledger = ProviderLedger(tmp_path / "provider-ledger")
    ledger.record_verified(provider_evidence())
    collision = provider_evidence(video_id="yt-video-999")
    collision["readback"]["id"] = "yt-video-999"

    with pytest.raises(RuntimeError, match="provider ledger collision"):
        ledger.record_verified(collision)
