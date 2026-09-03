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


def _parse_completion(payload: dict) -> RenderCompletionPayload:
    return RenderCompletionPayload.from_dict(
        payload, allowed_r2_public_base="https://assets.example.test"
    )


def _completion_payload() -> dict:
    return {
        "content_id": "P2-001",
        "claim_token": "claim-001",
        "voice_url": "https://example.test/voice.mp3",
        "script": "A valid production script.",
        "title": "A valid production title",
        "description": "A valid production description.",
        "visual_profile": {"theme": "project2"},
        "quality_gates": _quality_gates(),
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
    completion = _parse_completion(_completion_payload())

    assert completion.evidence.is_project2_master
    assert completion.r2_url == "https://assets.example.test/P2-001.mp4"

    invalid = _completion_payload()
    invalid["evidence"]["duration_seconds"] = 59.9
    with pytest.raises(RenderContractError, match="Project 2 master"):
        _parse_completion(invalid)


def test_completion_payload_rejects_mismatched_r2_verification_url():
    payload = _completion_payload()
    payload["public_r2_verification"]["url"] = "https://assets.example.test/other.mp4"

    with pytest.raises(RenderContractError, match="must match r2_url"):
        _parse_completion(payload)


@pytest.mark.parametrize("field", ("claim_token", "voice_url", "script", "title", "description"))
def test_claim_payload_rejects_blank_required_metadata(field: str):
    payload = _claim_payload()
    payload[field] = " "

    with pytest.raises(RenderContractError, match=field):
        RenderClaimPayload.from_dict(payload)


@pytest.mark.parametrize("field", ("voice_url", "script", "title", "description"))
def test_completion_payload_rejects_missing_source_metadata(field: str):
    payload = _completion_payload()
    payload.pop(field)

    with pytest.raises(RenderContractError, match=field):
        _parse_completion(payload)


def test_completion_payload_requires_all_quality_gates_to_pass():
    payload = _completion_payload()
    payload["quality_gates"]["RIGHTS_QA"] = "FAIL"

    with pytest.raises(RenderContractError, match="RIGHTS_QA"):
        _parse_completion(payload)


@pytest.mark.parametrize("status_code", (403, "200", True))
def test_completion_payload_rejects_non_200_or_noninteger_public_r2_status(status_code):
    payload = _completion_payload()
    payload["public_r2_verification"]["status_code"] = status_code

    with pytest.raises(RenderContractError, match="status_code|HTTP 200"):
        _parse_completion(payload)


@pytest.mark.parametrize(
    ("r2_url", "error"),
    (
        ("http://assets.example.test/P2-001.mp4", "HTTPS"),
        ("https://outside.example.test/P2-001.mp4", "configured public R2 origin"),
    ),
)
def test_completion_payload_rejects_non_https_or_nonallowed_r2_origin(r2_url: str, error: str):
    payload = _completion_payload()
    payload["r2_url"] = r2_url
    payload["public_r2_verification"]["url"] = r2_url

    with pytest.raises(RenderContractError, match=error):
        _parse_completion(payload)


def test_completion_payload_honors_configured_r2_public_origin():
    payload = _completion_payload()
    payload["r2_url"] = "https://project2.r2.example/P2-001.mp4"
    payload["public_r2_verification"]["url"] = payload["r2_url"]

    completion = RenderCompletionPayload.from_dict(
        payload, allowed_r2_public_base="https://project2.r2.example"
    )

    assert completion.r2_url == payload["r2_url"]


@pytest.mark.parametrize(
    ("field", "value"),
    (
        ("width", 720),
        ("height", 1280),
        ("video_codec", "vp9"),
        ("audio_codec", "opus"),
    ),
)
def test_completion_payload_rejects_wrong_project2_codecs_or_dimensions(field: str, value):
    payload = _completion_payload()
    payload["evidence"][field] = value

    with pytest.raises(RenderContractError, match="Project 2 master"):
        _parse_completion(payload)


def test_completion_payload_rejects_canary_content():
    payload = _completion_payload()
    payload["content_id"] = "P2-CANARY-002"

    with pytest.raises(RenderContractError, match="canary"):
        _parse_completion(payload)


@pytest.mark.parametrize("configured_base", (None, "", "http://assets.example.test", "https://assets.example.test/not-an-origin"))
def test_completion_payload_requires_explicit_well_formed_r2_public_base(
    configured_base: str | None, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("CIMOS_PROJECT2_R2_PUBLIC_BASE", raising=False)

    with pytest.raises(RenderContractError, match="configured R2 public base"):
        RenderCompletionPayload.from_dict(
            _completion_payload(), allowed_r2_public_base=configured_base
        )


def test_completion_payload_uses_configured_r2_public_base_environment(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("CIMOS_PROJECT2_R2_PUBLIC_BASE", "https://assets.example.test")

    completion = RenderCompletionPayload.from_dict(_completion_payload())

    assert completion.r2_url == "https://assets.example.test/P2-001.mp4"
