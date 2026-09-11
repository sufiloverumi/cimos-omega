from pathlib import Path

from cimos_control.av_policy_lock import (
    CANONICAL_AV_PROFILE,
    REQUIRED_EVIDENCE_FIELDS,
    validate_production_workflow_text,
)


def test_canonical_profile_is_v2_and_fail_closed():
    assert CANONICAL_AV_PROFILE == "CIMOS_AV_QA_V2"
    assert {
        "freeze_max_seconds",
        "caption_event_count",
        "voice_tempo_ratio",
        "music_is_pure_tone",
        "semantic_visual_score",
        "duplicate_visual_ratio",
        "integrated_lufs",
        "true_peak_dbfs",
    }.issubset(REQUIRED_EVIDENCE_FIELDS)


def test_rejects_legacy_av_workflow_patterns():
    legacy = """
    if not 0.5 <= r <= 2.0: raise SystemExit('unsafe atempo ratio')
    ffmpeg -f lavfi -i "sine=frequency=96:sample_rate=44100:duration=55" bgm.wav
    'final_av_qa_status':'FINAL_AV_QA_PASS'
    """
    result = validate_production_workflow_text(legacy)
    assert result.passed is False
    assert "LEGACY_TEMPO_RANGE" in result.hold_reasons
    assert "LEGACY_PURE_TONE_MUSIC" in result.hold_reasons
    assert "SELF_DECLARED_FINAL_AV_PASS" in result.hold_reasons


def test_active_daas_facts_workflow_is_v2_compliant():
    workflow = Path('.github/workflows/daas-facts-autonomous-cell.yml').read_text()
    result = validate_production_workflow_text(workflow)
    assert result.passed, result.hold_reasons
    assert "av-evidence.json" in workflow
    assert "evaluate_av_evidence" in workflow
    assert "0.90 <= r <= 1.10" in workflow
