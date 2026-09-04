import pytest

from cimos_control.render_contract import RenderContractError, RenderJob


def _base_animation_job(**overrides):
    payload = {
        "content_id": "ANIM-V2-001",
        "channel_key": "DAAS-ANIMATIONS",
        "voice_url": "https://example.com/voice.wav",
        "script": "A tiny robot carried the last glowing seed through a dark city and reached the greenhouse before sunrise.",
        "scene_manifest": [
            {
                "start_seconds": 0.0,
                "end_seconds": 5.0,
                "caption": "Every light went dark.",
                "visual_url": "https://example.com/scene-01.mp4",
                "visual_match": "PASS",
                "motion_status": "PASS",
                "sfx_url": "https://example.com/power-down.wav",
            },
            {
                "start_seconds": 5.0,
                "end_seconds": 10.0,
                "caption": "One tiny robot still had a light.",
                "visual_url": "https://example.com/scene-02.mp4",
                "visual_match": "PASS",
                "motion_status": "PASS",
                "sfx_url": "https://example.com/robot-step.wav",
            },
        ],
        "visual_profile": {"style": "cinematic_animation"},
        "title": "The Tiny Robot — Part 1 #Shorts",
        "description": "Original animated microdrama.",
        "publish_slot": "08:30",
        "attempt": 1,
        "claim_token": "claim-1",
        "bgm_url": "https://example.com/emotional-bed.wav",
        "bgm_status": "PASS",
        "sync_status": "PASS",
        "story_visual_status": "PASS",
        "series_id": "tiny-robot",
        "part_number": 1,
        "parts_total": 1,
    }
    payload.update(overrides)
    return payload


def test_animation_job_rejects_text_card_scene_without_visual_asset():
    payload = _base_animation_job()
    payload["scene_manifest"][0].pop("visual_url")

    with pytest.raises(RenderContractError, match="visual_url"):
        RenderJob.from_dict(payload)


def test_animation_job_rejects_missing_bgm():
    payload = _base_animation_job(bgm_url="")

    with pytest.raises(RenderContractError, match="bgm_url"):
        RenderJob.from_dict(payload)


def test_animation_job_rejects_unaligned_voice_caption_timing():
    payload = _base_animation_job(sync_status="FAIL")

    with pytest.raises(RenderContractError, match="sync_status"):
        RenderJob.from_dict(payload)


def test_animation_job_rejects_scene_that_does_not_match_story():
    payload = _base_animation_job()
    payload["scene_manifest"][1]["visual_match"] = "FAIL"

    with pytest.raises(RenderContractError, match="visual_match"):
        RenderJob.from_dict(payload)


def test_animation_job_rejects_static_scene_motion_status():
    payload = _base_animation_job()
    payload["scene_manifest"][1]["motion_status"] = "FAIL"

    with pytest.raises(RenderContractError, match="motion_status"):
        RenderJob.from_dict(payload)


def test_animation_job_rejects_oversized_single_part_script():
    long_script = " ".join(["story"] * 170)
    payload = _base_animation_job(script=long_script, part_number=1, parts_total=1)

    with pytest.raises(RenderContractError, match="split into multiple parts"):
        RenderJob.from_dict(payload)


def test_animation_job_accepts_professional_scene_audio_sync_contract():
    job = RenderJob.from_dict(_base_animation_job())

    assert job.channel_key == "DAAS-ANIMATIONS"
    assert job.bgm_url.endswith("emotional-bed.wav")
    assert job.sync_status == "PASS"
    assert job.story_visual_status == "PASS"
    assert job.part_number == 1
    assert job.parts_total == 1
