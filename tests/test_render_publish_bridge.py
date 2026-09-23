import json
from pathlib import Path

import pytest

from cimos_control.render_publish_bridge import prepare


def test_certified_ready_artifact_resolves_only_matching_rendered_claim(tmp_path: Path):
    outbox = tmp_path / "outbox"
    outbox.mkdir()
    metadata = {
        "status": "READY", "final_av_qa_status": "FINAL_AV_QA_PASS",
        "vnext_certified": True, "content_id": "CONTENT-1",
        "channel_key": "DAAS-FACTS", "claim_token": "CLAIM-1",
        "durable_key": "CONTENT-1--attempt-1",
        "durable_media_name": "CONTENT-1--attempt-1.mp4",
    }
    (outbox / "CONTENT-1--attempt-1.json").write_text(json.dumps(metadata))
    (outbox / metadata["durable_media_name"]).write_bytes(b"video")
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({"demands": [
        {"claim_token": "CLAIM-1", "channel_key": "DAAS-FACTS", "generation_state": "RENDERED_READY"}
    ]}))
    target = tmp_path / "publish.json"
    result = prepare(outbox, ledger, target)
    item = json.loads(target.read_text())["items"][0]
    assert result["claim_token"] == "CLAIM-1"
    assert item["media_url"] == (outbox / metadata["durable_media_name"]).resolve().as_uri()
    assert item["metadata_url"] == (outbox / "CONTENT-1--attempt-1.json").resolve().as_uri()
    metadata["status"] = "HOLD_QUALITY"
    (outbox / "CONTENT-1--attempt-1.json").write_text(json.dumps(metadata))
    with pytest.raises(ValueError, match="certified READY"):
        prepare(outbox, ledger, target)
    metadata.pop("status")
    metadata.pop("vnext_certified")
    (outbox / "CONTENT-1--attempt-1.json").write_text(json.dumps(metadata))
    with pytest.raises(ValueError, match="certified READY"):
        prepare(outbox, ledger, target)


def test_certified_ready_artifact_uses_verified_public_r2_urls(tmp_path: Path):
    outbox = tmp_path / "outbox"
    outbox.mkdir()
    metadata = {
        "status": "READY", "final_av_qa_status": "FINAL_AV_QA_PASS",
        "vnext_certified": True, "content_id": "CONTENT-2",
        "channel_key": "MONEY-SYSTEMS", "claim_token": "CLAIM-2",
        "durable_key": "CONTENT-2--attempt-1",
        "durable_media_name": "CONTENT-2--attempt-1.mp4",
        "media_url": "https://media.example/cimos/CONTENT-2/video.mp4",
        "metadata_url": "https://media.example/cimos/CONTENT-2/metadata.json",
        "r2_verified": True,
    }
    (outbox / "CONTENT-2--attempt-1.json").write_text(json.dumps(metadata))
    (outbox / metadata["durable_media_name"]).write_bytes(b"video")
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({"demands": [
        {"claim_token": "CLAIM-2", "channel_key": "MONEY-SYSTEMS", "generation_state": "RENDERED_READY"}
    ]}))
    target = tmp_path / "publish.json"

    prepare(outbox, ledger, target)

    item = json.loads(target.read_text())["items"][0]
    assert item["media_url"] == metadata["media_url"]
    assert item["metadata_url"] == metadata["metadata_url"]
