import json
from pathlib import Path

import pytest

from cimos_control.autonomous_channel_cell import (
    CellError,
    classify_failure,
    evaluate_quality_score,
    record_failure,
    validate_cell_config,
)


def _config():
    return {
        "channel_key": "DAAS-FACTS",
        "provider": "youtube",
        "expected_channel_id": "UCR4q_DkHfNK6GlRFBRmjMgg",
        "cadence_local": ["09:15", "15:00", "21:00"],
        "timezone": "America/Los_Angeles",
        "quality": {
            "min_score": 90,
            "script_words_min": 130,
            "script_words_max": 150,
            "duration_min": 50,
            "duration_max": 60,
            "scene_count": 7,
            "source_evidence_min": 2,
            "required_passes": [
                "originality_status", "source_verification_status",
                "voice_naturalness_status", "visual_relevance_status",
                "scene_variety_status", "caption_status", "audio_mix_status",
                "final_av_qa_status"
            ]
        }
    }


def _evidence():
    return {
        "word_count": 140, "duration_seconds": 55, "scene_count": 7,
        "source_evidence_count": 2, "hook_words": 9,
        "originality_status": "PASS", "source_verification_status": "PASS",
        "voice_naturalness_status": "PASS", "visual_relevance_status": "PASS",
        "scene_variety_status": "PASS", "caption_status": "PASS",
        "audio_mix_status": "PASS", "final_av_qa_status": "FINAL_AV_QA_PASS"
    }


def test_cell_config_is_provider_and_timezone_scoped():
    cfg = validate_cell_config(_config())
    assert cfg["channel_key"] == "DAAS-FACTS"
    assert cfg["timezone"] == "America/Los_Angeles"
    assert len(cfg["cadence_local"]) == 3


def test_quality_score_requires_all_hard_gates():
    result = evaluate_quality_score(_config(), _evidence())
    assert result["publish_ready"] is True
    assert result["score"] == 100


def test_quality_score_fails_closed_on_audio_regression():
    evidence = _evidence(); evidence["audio_mix_status"] = "FAIL"
    result = evaluate_quality_score(_config(), evidence)
    assert result["publish_ready"] is False
    assert "audio_mix_status" in result["hold_reasons"]


def test_failure_classification_and_dead_letter(tmp_path: Path):
    assert classify_failure("youtube 429 quota exceeded") == "PROVIDER_RETRYABLE"
    assert classify_failure("wrong channel identity") == "PROVIDER_FATAL"
    path = tmp_path / "failures.json"
    for attempt in range(1, 4):
        record_failure(path, "JOB-1", "youtube 429 quota exceeded", attempt=attempt, max_attempts=3)
    payload = json.loads(path.read_text())
    assert payload["jobs"]["JOB-1"]["state"] == "DEAD_LETTER"
    assert payload["jobs"]["JOB-1"]["attempts"] == 3


def test_invalid_quality_threshold_is_rejected():
    cfg = _config(); cfg["quality"]["min_score"] = 101
    with pytest.raises(CellError):
        validate_cell_config(cfg)
