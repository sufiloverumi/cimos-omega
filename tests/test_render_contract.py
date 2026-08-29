import pytest

from cimos_control.render_contract import RenderContractError, RenderEvidence, RenderJob


VALID_JOB = {
    "content_id": "P2-RENDER-001",
    "channel_key": "DAAS-BUSINESS",
    "voice_url": "https://example.com/voice.wav",
    "script": "A short privacy script.",
    "scene_manifest": [{"text": "Check app permissions"}],
    "visual_profile": {"background": "#08111f", "foreground": "#ffffff"},
    "title": "3 Privacy Settings to Check",
    "description": "Practical privacy tips.",
    "publish_slot": "09:15",
    "attempt": 1,
    "claim_token": "claim-abc",
}


def test_render_job_requires_content_id():
    payload = dict(VALID_JOB)
    payload.pop("content_id")
    with pytest.raises(RenderContractError, match="content_id"):
        RenderJob.from_dict(payload)


def test_render_job_requires_claim_token():
    payload = dict(VALID_JOB)
    payload["claim_token"] = ""
    with pytest.raises(RenderContractError, match="claim_token"):
        RenderJob.from_dict(payload)


def test_render_job_rejects_unknown_channel_key():
    payload = dict(VALID_JOB)
    payload["channel_key"] = "UNKNOWN"
    with pytest.raises(RenderContractError, match="channel_key"):
        RenderJob.from_dict(payload)


def test_render_job_rejects_invalid_publish_slot():
    payload = dict(VALID_JOB)
    payload["publish_slot"] = "10:10"
    with pytest.raises(RenderContractError, match="publish_slot"):
        RenderJob.from_dict(payload)


def test_valid_render_job_parses():
    job = RenderJob.from_dict(VALID_JOB)
    assert job.content_id == "P2-RENDER-001"
    assert job.publish_slot == "09:15"
    assert job.attempt == 1


def test_render_evidence_requires_1080x1920_h264_audio_and_nonzero_output():
    evidence = RenderEvidence(
        width=1080,
        height=1920,
        video_codec="h264",
        audio_codec="aac",
        has_audio=True,
        duration_seconds=56.5,
        file_size=4_000_000,
        output_path="/tmp/final.mp4",
    )
    assert evidence.passed


@pytest.mark.parametrize(
    "field,value",
    [
        ("width", 720),
        ("height", 1280),
        ("video_codec", "vp9"),
        ("has_audio", False),
        ("duration_seconds", 0.0),
        ("file_size", 0),
    ],
)
def test_invalid_render_evidence_fails_gate(field, value):
    kwargs = dict(
        width=1080,
        height=1920,
        video_codec="h264",
        audio_codec="aac",
        has_audio=True,
        duration_seconds=56.5,
        file_size=4_000_000,
        output_path="/tmp/final.mp4",
    )
    kwargs[field] = value
    assert not RenderEvidence(**kwargs).passed
