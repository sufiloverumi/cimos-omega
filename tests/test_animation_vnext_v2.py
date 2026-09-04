import pytest

from cimos_control.animation_story import split_story_into_parts
from cimos_control.render_contract import RenderContractError, RenderJob


def _scene(index: int, start: float, end: float) -> dict:
    return {
        "start_seconds": start,
        "end_seconds": end,
        "caption": f"Story beat {index}",
        "visual_url": f"https://example.com/scene-{index:02d}.mp4",
        "visual_type": "video",
        "visual_match": "PASS",
        "motion_status": "PASS",
        "sfx_url": f"https://example.com/sfx-{index:02d}.wav" if index <= 7 else "",
    }


def _base_animation_job(**overrides):
    payload = {
        "content_id": "ANIM-V2-001",
        "channel_key": "DAAS-ANIMATIONS",
        "voice_url": "https://example.com/voice.wav",
        "script": "A tiny robot carried the last glowing seed through a dark city and reached the greenhouse before sunrise.",
        "scene_manifest": [_scene(i + 1, i * 5.5, (i + 1) * 5.5) for i in range(10)],
        "visual_profile": {"style": "cinematic_animation"},
        "title": "The Tiny Robot — Part 1 #Shorts",
        "description": "Original animated microdrama.",
        "publish_slot": "08:30",
        "attempt": 1,
        "claim_token": "claim-1",
        "bgm_url": "https://example.com/emotional-bed.wav",
        "bgm_status": "PASS",
        "sfx_status": "PASS",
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
    with pytest.raises(RenderContractError, match="bgm_url"):
        RenderJob.from_dict(_base_animation_job(bgm_url=""))


def test_animation_job_rejects_unaligned_voice_caption_timing():
    with pytest.raises(RenderContractError, match="sync_status"):
        RenderJob.from_dict(_base_animation_job(sync_status="FAIL"))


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
    with pytest.raises(RenderContractError, match="split into multiple parts"):
        RenderJob.from_dict(_base_animation_job(script=long_script))


def test_animation_job_requires_matching_sfx_on_most_scenes():
    payload = _base_animation_job()
    for scene in payload["scene_manifest"][4:]:
        scene["sfx_url"] = ""
    with pytest.raises(RenderContractError, match="60%"):
        RenderJob.from_dict(payload)


def test_animation_job_accepts_professional_scene_audio_sync_contract():
    job = RenderJob.from_dict(_base_animation_job())
    assert job.channel_key == "DAAS-ANIMATIONS"
    assert job.bgm_url.endswith("emotional-bed.wav")
    assert job.sync_status == "PASS"
    assert job.story_visual_status == "PASS"
    assert job.part_number == 1
    assert job.parts_total == 1


def test_long_story_is_split_on_sentence_boundaries_into_numbered_parts():
    script = " ".join(
        f"Scene {i} begins with a clear action and ends with a meaningful change."
        for i in range(1, 31)
    )
    parts = split_story_into_parts(script, max_words=145)
    assert len(parts) >= 2
    assert all(len(part.text.split()) <= 145 for part in parts)
    assert [part.part_number for part in parts] == list(range(1, len(parts) + 1))
    assert all(part.parts_total == len(parts) for part in parts)
    assert all(part.text.endswith(".") for part in parts)
