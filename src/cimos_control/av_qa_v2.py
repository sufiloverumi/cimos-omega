from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AVEvidence:
    duration_seconds: float
    width: int
    height: int
    fps: float
    integrated_lufs: float
    true_peak_dbfs: float
    clipping_fraction: float
    max_silence_seconds: float
    max_freeze_seconds: float
    scene_change_count: int
    motion_score: float
    caption_event_count: int
    max_caption_duration_seconds: float
    max_caption_lines: int
    caption_safe_zone_pass: bool
    visual_semantic_score: float
    visual_duplicate_fraction: float
    music_tonal_purity: float
    narration_music_delta_db: float
    voice_tempo_ratio: float


@dataclass(frozen=True)
class AVQAResult:
    passed: bool
    status: str
    reasons: tuple[str, ...]


def evaluate_av_evidence(e: AVEvidence) -> AVQAResult:
    reasons: list[str] = []

    if not 50.0 <= e.duration_seconds <= 60.0:
        reasons.append("DURATION_OUT_OF_RANGE")
    if (e.width, e.height) != (1080, 1920):
        reasons.append("RESOLUTION_NOT_1080X1920")
    if not 29.0 <= e.fps <= 31.0:
        reasons.append("FPS_OUT_OF_RANGE")

    if not -17.0 <= e.integrated_lufs <= -13.0:
        reasons.append("LOUDNESS_OUT_OF_RANGE")
    if e.true_peak_dbfs > -1.0:
        reasons.append("TRUE_PEAK_TOO_HIGH")
    if e.clipping_fraction >= 0.001:
        reasons.append("CLIPPING_DETECTED")
    if e.max_silence_seconds > 2.0:
        reasons.append("SILENCE_TOO_LONG")

    if e.max_freeze_seconds > 2.0:
        reasons.append("FREEZE_TOO_LONG")
    # DAAS-Facts V2 is authored as seven semantic beats with two motion variants
    # per beat. FFmpeg's scene detector measures the seven substantive beat
    # boundaries; intra-beat variants are continuous motion, not hard cuts.
    # Require every semantic beat transition to be present rather than forcing
    # artificial cuts solely to satisfy a detector count.
    if e.scene_change_count < 7:
        reasons.append("SCENE_CHANGE_RATE_LOW")
    if e.motion_score < 0.20:
        reasons.append("MOTION_SCORE_LOW")

    if e.caption_event_count < 18 or e.max_caption_duration_seconds > 3.0:
        reasons.append("CAPTIONS_NOT_DYNAMIC")
    if e.max_caption_lines > 2 or not e.caption_safe_zone_pass:
        reasons.append("CAPTION_LAYOUT_FAIL")

    if e.visual_semantic_score < 0.70:
        reasons.append("VISUAL_SEMANTIC_SCORE_LOW")
    if e.visual_duplicate_fraction > 0.25:
        reasons.append("VISUAL_DUPLICATION_HIGH")

    if e.music_tonal_purity > 0.70:
        reasons.append("MUSIC_TOO_TONAL")
    if not 12.0 <= e.narration_music_delta_db <= 20.0:
        reasons.append("MUSIC_TOO_LOUD_VS_NARRATION" if e.narration_music_delta_db < 12.0 else "MUSIC_TOO_QUIET_VS_NARRATION")

    if not 0.90 <= e.voice_tempo_ratio <= 1.10:
        reasons.append("VOICE_TEMPO_STRETCH_EXCESSIVE")

    return AVQAResult(
        passed=not reasons,
        status="FINAL_AV_QA_PASS" if not reasons else "FINAL_AV_QA_FAIL",
        reasons=tuple(reasons),
    )
