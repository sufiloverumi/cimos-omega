import pytest


def _base_payload():
    return {
        "title": "Fresh fact",
        "description": "Original description",
        "final_av_qa_status": "FINAL_AV_QA_PASS",
        "vnext_certification_candidate": True,
        "tts_engine": "kokoro",
        "voice_naturalness_status": "PASS",
        "visual_relevance_status": "PASS",
        "scene_variety_status": "PASS",
        "caption_status": "PASS",
        "audio_mix_status": "PASS",
    }


def test_certified_metadata_rejects_robotic_voice_even_when_final_av_passes():
    from cimos_control.youtube_direct import certified_metadata

    payload = _base_payload()
    payload["tts_engine"] = "espeak-ng"

    with pytest.raises(RuntimeError, match="production quality HOLD"):
        certified_metadata(payload)


def test_certified_metadata_rejects_generic_visuals():
    from cimos_control.youtube_direct import certified_metadata

    payload = _base_payload()
    payload["visual_relevance_status"] = "FAIL"

    with pytest.raises(RuntimeError, match="production quality HOLD"):
        certified_metadata(payload)


def test_certified_metadata_accepts_full_quality_recovery_evidence():
    from cimos_control.youtube_direct import certified_metadata

    assert certified_metadata(_base_payload()) == ("Fresh fact", "Original description")
