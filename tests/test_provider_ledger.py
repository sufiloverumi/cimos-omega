import json
from pathlib import Path
import pytest
from cimos_control.provider_ledger import ProviderLedger


def evidence(**overrides):
    payload={"channel_key":"DAAS-FACTS","content_id":"CIMOS-FACTS-CANARY-001","expected_channel_id":"UC_DAAS_FACTS","state":"PROVIDER_VERIFIED","video_id":"yt-video-123","media_url":"https://media.example/canary.mp4","metadata_url":"https://media.example/canary.json","readback":{"id":"yt-video-123","snippet":{"channelId":"UC_DAAS_FACTS"},"status":{"privacyStatus":"private","uploadStatus":"uploaded"},"processingDetails":{"processingStatus":"succeeded"}}}
    payload.update(overrides); return payload


def test_records_verified_provider_state(tmp_path: Path):
    path=ProviderLedger(tmp_path).record_verified(evidence())
    record=json.loads(path.read_text())
    assert record["video_id"]=="yt-video-123"
    assert record["processing_status"]=="succeeded"


def test_exact_replay_is_idempotent(tmp_path: Path):
    ledger=ProviderLedger(tmp_path); first=ledger.record_verified(evidence())
    second=ledger.record_verified(evidence(state="ALREADY_PROVIDER_VERIFIED"))
    assert first==second


def test_wrong_channel_fails_closed(tmp_path: Path):
    item=evidence(); item["readback"]["snippet"]["channelId"]="UC_WRONG"
    with pytest.raises(RuntimeError, match="channel mismatch"):
        ProviderLedger(tmp_path).record_verified(item)


def test_incomplete_processing_fails_closed(tmp_path: Path):
    item=evidence(); item["readback"]["processingDetails"]["processingStatus"]="processing"
    with pytest.raises(RuntimeError, match="processing is not complete"):
        ProviderLedger(tmp_path).record_verified(item)


def test_content_id_collision_fails_closed(tmp_path: Path):
    ledger=ProviderLedger(tmp_path); ledger.record_verified(evidence())
    other=evidence(video_id="yt-video-999"); other["readback"]["id"]="yt-video-999"
    with pytest.raises(RuntimeError, match="ledger collision"):
        ledger.record_verified(other)
