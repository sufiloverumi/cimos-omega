import pytest


def test_espeak_ng_is_never_production_approved():
    from cimos_control.quality_recovery import evaluate_production_quality

    result = evaluate_production_quality({
        "tts_engine": "espeak-ng",
        "voice_naturalness_status": "PASS",
        "visual_relevance_status": "PASS",
        "scene_variety_status": "PASS",
        "caption_status": "PASS",
        "audio_mix_status": "PASS",
        "final_av_qa_status": "FINAL_AV_QA_PASS",
    })

    assert result["publish_ready"] is False
    assert "VOICE_ENGINE_NOT_PRODUCTION_APPROVED" in result["hold_reasons"]


def test_missing_voice_naturalness_evidence_holds():
    from cimos_control.quality_recovery import evaluate_production_quality

    result = evaluate_production_quality({
        "tts_engine": "kokoro",
        "voice_naturalness_status": "UNKNOWN",
        "visual_relevance_status": "PASS",
        "scene_variety_status": "PASS",
        "caption_status": "PASS",
        "audio_mix_status": "PASS",
        "final_av_qa_status": "FINAL_AV_QA_PASS",
    })

    assert result["publish_ready"] is False
    assert "VOICE_NATURALNESS_NOT_PASS" in result["hold_reasons"]


def test_generic_visuals_hold_even_with_valid_media():
    from cimos_control.quality_recovery import evaluate_production_quality

    result = evaluate_production_quality({
        "tts_engine": "kokoro",
        "voice_naturalness_status": "PASS",
        "visual_relevance_status": "FAIL",
        "scene_variety_status": "FAIL",
        "caption_status": "PASS",
        "audio_mix_status": "PASS",
        "final_av_qa_status": "FINAL_AV_QA_PASS",
    })

    assert result["publish_ready"] is False
    assert "VISUAL_RELEVANCE_NOT_PASS" in result["hold_reasons"]
    assert "SCENE_VARIETY_NOT_PASS" in result["hold_reasons"]


def test_all_required_quality_evidence_passes():
    from cimos_control.quality_recovery import evaluate_production_quality

    result = evaluate_production_quality({
        "tts_engine": "kokoro",
        "voice_naturalness_status": "PASS",
        "visual_relevance_status": "PASS",
        "scene_variety_status": "PASS",
        "caption_status": "PASS",
        "audio_mix_status": "PASS",
        "final_av_qa_status": "FINAL_AV_QA_PASS",
    })

    assert result == {"publish_ready": True, "hold_reasons": []}
