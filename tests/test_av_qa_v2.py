from cimos_control.av_qa_v2 import AVEvidence, evaluate_av_evidence


def good_evidence(**overrides):
    data = dict(
        duration_seconds=55.0,
        width=1080,
        height=1920,
        fps=30.0,
        integrated_lufs=-15.0,
        true_peak_dbfs=-1.2,
        clipping_fraction=0.0,
        max_silence_seconds=0.8,
        max_freeze_seconds=1.4,
        scene_change_count=12,
        motion_score=0.45,
        caption_event_count=28,
        max_caption_duration_seconds=2.2,
        max_caption_lines=2,
        caption_safe_zone_pass=True,
        visual_semantic_score=0.82,
        visual_duplicate_fraction=0.08,
        music_tonal_purity=0.18,
        narration_music_delta_db=15.0,
        voice_tempo_ratio=1.03,
    )
    data.update(overrides)
    return AVEvidence(**data)


def test_measured_av_evidence_passes_only_when_every_hard_gate_passes():
    result = evaluate_av_evidence(good_evidence())
    assert result.passed is True
    assert result.status == "FINAL_AV_QA_PASS"
    assert result.reasons == ()


def test_freeze_longer_than_two_seconds_fails():
    result = evaluate_av_evidence(good_evidence(max_freeze_seconds=2.3))
    assert result.passed is False
    assert "FREEZE_TOO_LONG" in result.reasons


def test_pure_tone_music_bed_fails():
    result = evaluate_av_evidence(good_evidence(music_tonal_purity=0.94))
    assert result.passed is False
    assert "MUSIC_TOO_TONAL" in result.reasons


def test_sparse_long_captions_fail_dynamic_caption_gate():
    result = evaluate_av_evidence(
        good_evidence(caption_event_count=7, max_caption_duration_seconds=7.8)
    )
    assert result.passed is False
    assert "CAPTIONS_NOT_DYNAMIC" in result.reasons


def test_excessive_voice_time_stretch_fails():
    result = evaluate_av_evidence(good_evidence(voice_tempo_ratio=1.18))
    assert result.passed is False
    assert "VOICE_TEMPO_STRETCH_EXCESSIVE" in result.reasons


def test_weak_semantic_visuals_fail():
    result = evaluate_av_evidence(good_evidence(visual_semantic_score=0.42))
    assert result.passed is False
    assert "VISUAL_SEMANTIC_SCORE_LOW" in result.reasons


def test_audio_mix_requires_music_to_sit_below_narration():
    result = evaluate_av_evidence(good_evidence(narration_music_delta_db=5.0))
    assert result.passed is False
    assert "MUSIC_TOO_LOUD_VS_NARRATION" in result.reasons
