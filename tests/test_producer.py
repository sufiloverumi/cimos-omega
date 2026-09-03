import json
from pathlib import Path

from cimos_control.producer import build_job, next_content_id, replenish


def test_next_content_id_increments_existing_queue(tmp_path):
    (tmp_path / "VN-003-AUTO.json").write_text("{}")
    assert next_content_id(tmp_path) == "VN-004-AUTO"


def test_build_job_is_vnext_qa_approved():
    job = build_job("VN-004-AUTO", {
        "script": "word " * 135,
        "hook": "Three things to verify before your next small-business decision.",
        "title": "Small Business Verification Checklist",
        "description": "Evidence-first checklist.",
        "post_text": "Verify before acting. #SmallBusiness",
        "voice_url": "https://example.com/voice.wav"
    })
    assert job["qa_approved"] is True
    assert job["quality_standard"] == "CIMOS-QUALITY-VNEXT-1.0"
    assert job["output_key"].endswith(".mp4")


def test_replenish_creates_only_needed_jobs(tmp_path):
    source = [{
        "script": "word " * 135,
        "hook": "Three things to verify before your next small-business decision.",
        "title": "Small Business Verification Checklist",
        "description": "Evidence-first checklist.",
        "post_text": "Verify before acting. #SmallBusiness",
        "voice_url": "https://example.com/voice.wav"
    }]
    created = replenish(tmp_path, source, target_unrendered=1)
    assert len(created) == 1
    data = json.loads(created[0].read_text())
    assert data["qa_approved"] is True
