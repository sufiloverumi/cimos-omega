import pytest

from cimos_control.quality_contract import QUALITY_STANDARD
from cimos_control.render_contract import RenderContractError, RenderJob


REGISTRY_CHANNEL_KEYS = (
    "DAAS-CLIPS",
    "DAAS-BUSINESS",
    "DAAS-STORIES",
    "DAAS-LUXURY",
    "DAAS-VLOGS",
    "DAAS-TECH",
    "DAAS-ANIMATIONS",
    "DAAS-PODCAST",
    "DAAS-FINANCE",
    "DAAS-SIDEHUSTLES",
    "DAAS-REVIEWS",
    "DAAS-FACTS",
    "DAAS-LIVE",
    "DAAS-REACTS",
    "DAAS-LIVE-MEDIA-GROUP",
)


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
        "publish_slot": "08:30",
        "attempt": 1,
        "claim_token": "claim-1",
    }


def animation_payload():
    payload = base_payload()
    payload["channel_key"] = "DAAS-ANIMATIONS"
    payload["scene_manifest"] = [
        {
            "start_seconds": i * 5.5,
            "end_seconds": (i + 1) * 5.5,
            "caption": f"Beat {i + 1}",
            "visual_url": f"https://example.com/scene-{i + 1}.mp4",
            "visual_type": "video",
            "visual_match": "PASS",
            "motion_status": "PASS",
            "sfx_url": f"https://example.com/sfx-{i + 1}.wav" if i < 7 else "",
        }
        for i in range(10)
    ]
    payload.update(
        {
            "bgm_url": "https://example.com/bgm.wav",
            "bgm_status": "PASS",
            "sfx_status": "PASS",
            "sync_status": "PASS",
            "story_visual_status": "PASS",
            "series_id": "test-series",
            "part_number": 1,
            "parts_total": 1,
        }
    )
    return payload


def vnext_payload():
    payload = base_payload()
    payload["quality_standard"] = QUALITY_STANDARD
    payload["quality_evidence"] = {
        "INTENT_QA": "PASS",
        "SCRIPT_QA": "PASS",
        "VOICE_QA": "PASS",
        "VISUAL_QA": "PASS",
    }
    payload["viewer_intent"] = "Understand why small engineered systems are satisfying to watch"
    payload["seo_primary_query"] = "satisfying engineering systems"
    payload["thumbnail_promise"] = "3 tiny systems working perfectly"
    return payload


def test_legacy_payload_still_parses():
    job = RenderJob.from_dict(base_payload())
    assert job.vnext_required is False


def test_all_15_registry_channels_are_allowed_by_render_contract():
    for channel_key in REGISTRY_CHANNEL_KEYS:
        payload = animation_payload() if channel_key == "DAAS-ANIMATIONS" else base_payload()
        payload["channel_key"] = channel_key
        assert RenderJob.from_dict(payload).channel_key == channel_key


def test_new_publish_slots_are_allowed():
    for slot in ("08:30", "10:00", "11:30"):
        payload = base_payload()
        payload["publish_slot"] = slot
        assert RenderJob.from_dict(payload).publish_slot == slot


def test_old_publish_slots_are_rejected():
    for slot in ("09:15", "13:15", "18:15"):
        payload = base_payload()
        payload["publish_slot"] = slot
        with pytest.raises(RenderContractError):
            RenderJob.from_dict(payload)


def test_vnext_requires_exact_standard_pre_render_passes_and_intent_metadata():
    job = RenderJob.from_dict(vnext_payload())
    assert job.vnext_required is True
    assert job.viewer_intent.startswith("Understand why")
    assert job.seo_primary_query == "satisfying engineering systems"
    assert job.thumbnail_promise == "3 tiny systems working perfectly"


def test_vnext_missing_pre_render_gate_fails_closed():
    payload = vnext_payload()
    payload["quality_evidence"] = {"INTENT_QA": "PASS", "SCRIPT_QA": "PASS", "VOICE_QA": "PASS"}
    with pytest.raises(RenderContractError):
        RenderJob.from_dict(payload)


def test_vnext_missing_viewer_intent_fails_closed():
    payload = vnext_payload()
    payload.pop("viewer_intent")
    with pytest.raises(RenderContractError):
        RenderJob.from_dict(payload)


def test_vnext_missing_seo_query_fails_closed():
    payload = vnext_payload()
    payload.pop("seo_primary_query")
    with pytest.raises(RenderContractError):
        RenderJob.from_dict(payload)


def test_wrong_quality_standard_fails():
    payload = vnext_payload()
    payload["quality_standard"] = "WRONG"
    with pytest.raises(RenderContractError):
        RenderJob.from_dict(payload)
