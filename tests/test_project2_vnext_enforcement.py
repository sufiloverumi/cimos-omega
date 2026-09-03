import pytest

from cimos_control.render_contract import RenderContractError, RenderJob


def test_project2_jobs_require_vnext_evidence() -> None:
    with pytest.raises(RenderContractError, match="quality_standard is required"):
        RenderJob.from_dict({
            "content_id": "P2-VNEXT-001",
            "channel_key": "DAAS-BUSINESS",
            "voice_url": "https://example.com/voice.wav",
            "script": "A valid script.",
            "scene_manifest": [{"text": "Hook"}],
            "visual_profile": {},
            "title": "Valid title",
            "description": "Valid description",
            "publish_slot": "08:30",
            "attempt": 1,
            "claim_token": "claim-vnext",
        })
