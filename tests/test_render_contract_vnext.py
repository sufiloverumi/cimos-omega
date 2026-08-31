import pytest

from cimos_control.quality_contract import QUALITY_STANDARD
from cimos_control.render_contract import RenderContractError, RenderJob


def base_payload():
    return {
        "content_id": "CIMOS-TEST-001",
        "channel_key": "DAAS-CLIPS",
        "voice_url": "https://example.com/voice.wav",
        "script": "A valid script.",
        "scene_manifest": [],
        "visual_profile": {},
        "title": "A valid title #Shorts",
        "description": "A valid description",
        "publish_slot": "09:15",
        "attempt": 1,
        "claim_token": "claim-1",
    }


def test_legacy_payload_still_parses():
    job = RenderJob.from_dict(base_payload())
    assert job.vnext_required is False


def test_vnext_requires_exact_standard_and_pre_render_passes():
    payload = base_payload()
    payload["quality_standard"] = QUALITY_STANDARD
    payload["quality_evidence"] = {
        "INTENT_QA": "PASS",
        "SCRIPT_QA": "PASS",
        "VOICE_QA": "PASS",
        "VISUAL_QA": "PASS",
    }
    job = RenderJob.from_dict(payload)
    assert job.vnext_required is True


def test_vnext_missing_pre_render_gate_fails_closed():
    payload = base_payload()
    payload["quality_standard"] = QUALITY_STANDARD
    payload["quality_evidence"] = {"INTENT_QA": "PASS", "SCRIPT_QA": "PASS", "VOICE_QA": "PASS"}
    with pytest.raises(RenderContractError):
        RenderJob.from_dict(payload)


def test_wrong_quality_standard_fails():
    payload = base_payload()
    payload["quality_standard"] = "WRONG"
    payload["quality_evidence"] = {}
    with pytest.raises(RenderContractError):
        RenderJob.from_dict(payload)
