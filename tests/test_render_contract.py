import pytest

from cimos_control.quality_contract import MANDATORY_GATES
from cimos_control.render_contract import (
    RenderClaimPayload,
    RenderCompletionPayload,
    RenderContractError,
)


def _quality_gates() -> dict[str, str]:
    return {gate: "PASS" for gate in MANDATORY_GATES}


def _claim_payload() -> dict:
    return {
        "content_id": "P2-001",
        "claim_token": "claim-001",
        "voice_url": "https://example.test/voice.mp3",
        "script": "A valid production script.",
        "title": "A valid production title",
        "description": "A valid production description.",
        "quality_gates": _quality_gates(),
    }


def _evidence() -> dict:
    return {
        "width": 1080,
        "height": 1920,
        "video_codec": "h264",
        "audio_codec": "aac",
        "has_audio": True,
        "duration_seconds": 60.0,
        "file_size": 1234,
        "output_path": "/tmp/P2-001.mp4",
    }


def _completion_payload() -> dict:
    return {
        "content_id": "P2-001",
        "claim_token": "claim-001",
        "evidence": _evidence(),
        "r2_url": "https://assets.example.test/P2-001.mp4",
        "public_r2_verification": {
            "url": "https://assets.example.test/P2-001.mp4",
            "status_code": 200,
        },
    }


def test_claim_payload_requires_qa_pass_and_metadata():
    with pytest.raises(RenderContractError, match="quality_gates"):
        RenderClaimPayload.from_dict({"content_id": "P2-001"})

    payload = _claim_payload()
    payload["quality_gates"]["VOICE_QA"] = "FAIL"
    with pytest.raises(RenderContractError, match="VOICE_QA"):
        RenderClaimPayload.from_dict(payload)


def test_claim_payload_rejects_publish_canary():
    payload = _claim_payload()
    payload["content_id"] = "P2-CANARY-1"

    with pytest.raises(RenderContractError, match="canary"):
        RenderClaimPayload.from_dict(payload)


def test_claim_payload_accepts_a_fully_qa_approved_job():
    claim = RenderClaimPayload.from_dict(_claim_payload())

    assert claim.content_id == "P2-001"
    assert claim.claim_token == "claim-001"
    assert all(value == "PASS" for value in claim.quality_gates.values())


def test_completion_payload_requires_exact_project2_evidence_and_public_https_r2_url():
    completion = RenderCompletionPayload.from_dict(_completion_payload())

    assert completion.evidence.is_project2_master
    assert completion.r2_url == "https://assets.example.test/P2-001.mp4"

    invalid = _completion_payload()
    invalid["evidence"]["duration_seconds"] = 59.9
    with pytest.raises(RenderContractError, match="Project 2 master"):
        RenderCompletionPayload.from_dict(invalid)


def test_completion_payload_rejects_mismatched_r2_verification_url():
    payload = _completion_payload()
    payload["public_r2_verification"]["url"] = "https://assets.example.test/other.mp4"

    with pytest.raises(RenderContractError, match="must match r2_url"):
        RenderCompletionPayload.from_dict(payload)
