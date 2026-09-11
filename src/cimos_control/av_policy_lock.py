from __future__ import annotations

from dataclasses import dataclass

CANONICAL_AV_PROFILE = "CIMOS_AV_QA_V2"

REQUIRED_EVIDENCE_FIELDS = frozenset(
    {
        "freeze_max_seconds",
        "caption_event_count",
        "voice_tempo_ratio",
        "music_is_pure_tone",
        "semantic_visual_score",
        "duplicate_visual_ratio",
        "integrated_lufs",
        "true_peak_dbfs",
    }
)


@dataclass(frozen=True)
class AVPolicyResult:
    passed: bool
    hold_reasons: tuple[str, ...]


_FORBIDDEN_SIGNATURES = (
    ("LEGACY_TEMPO_RANGE", "0.5 <= r <= 2.0"),
    ("LEGACY_PURE_TONE_MUSIC", "sine=frequency=96"),
    ("SELF_DECLARED_FINAL_AV_PASS", "'final_av_qa_status':'FINAL_AV_QA_PASS'"),
    ("SELF_DECLARED_FINAL_AV_PASS", '"final_av_qa_status":"FINAL_AV_QA_PASS"'),
)

_REQUIRED_WORKFLOW_SIGNATURES = (
    ("MISSING_MEASURED_AV_EVIDENCE", "av-evidence.json"),
    ("MISSING_MEASURED_AV_EVALUATOR", "evaluate_av_evidence"),
    ("MISSING_BOUNDED_TEMPO_VALIDATOR", "validate_voice_tempo_ratio"),
)


def validate_production_workflow_text(text: str) -> AVPolicyResult:
    body = str(text)
    holds: list[str] = []
    for reason, signature in _FORBIDDEN_SIGNATURES:
        if signature in body:
            holds.append(reason)
    for reason, signature in _REQUIRED_WORKFLOW_SIGNATURES:
        if signature not in body:
            holds.append(reason)
    unique = tuple(sorted(set(holds)))
    return AVPolicyResult(passed=not unique, hold_reasons=unique)


def normalize_av_profile(value: str | None) -> str:
    if value is None or not str(value).strip():
        return CANONICAL_AV_PROFILE
    profile = str(value).strip().upper()
    if profile != CANONICAL_AV_PROFILE:
        raise ValueError(f"unsupported AV profile: {profile}; canonical={CANONICAL_AV_PROFILE}")
    return profile
