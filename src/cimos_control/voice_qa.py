from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math
import wave

import numpy as np


@dataclass(frozen=True)
class VoiceQAResult:
    passed: bool
    duration_seconds: float
    rms_db_std: float
    speech_fraction: float
    pause_count: int
    max_pause_seconds: float
    pitch_median_hz: float
    pitch_iqr_hz: float
    static_pitch_fraction: float
    clipping_fraction: float
    reasons: tuple[str, ...]


def _load_mono_pcm(path: Path) -> tuple[int, np.ndarray]:
    with wave.open(str(path), "rb") as handle:
        sample_rate = handle.getframerate()
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        frames = handle.readframes(handle.getnframes())
    if width != 2:
        raise ValueError("VOICE_QA supports 16-bit PCM WAV input")
    samples = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32767.0
    if channels > 1:
        samples = samples.reshape(-1, channels).mean(axis=1)
    return sample_rate, samples


def _pitch_hz(frame: np.ndarray, sample_rate: int) -> float:
    frame = frame - float(np.mean(frame))
    if float(np.sqrt(np.mean(frame * frame))) < 0.01:
        return math.nan
    windowed = frame * np.hanning(len(frame))
    autocorr = np.correlate(windowed, windowed, mode="full")[len(windowed) - 1 :]
    low = max(1, int(sample_rate / 350.0))
    high = min(len(autocorr) - 1, int(sample_rate / 80.0))
    if high <= low or autocorr[0] <= 0:
        return math.nan
    lag = low + int(np.argmax(autocorr[low : high + 1]))
    strength = float(autocorr[lag] / (autocorr[0] + 1e-12))
    if strength < 0.25:
        return math.nan
    return sample_rate / lag


def analyze_voice_naturalness(path: Path, *, min_duration_seconds: float = 5.0) -> VoiceQAResult:
    sample_rate, samples = _load_mono_pcm(path)
    duration = len(samples) / sample_rate

    frame_len = max(1, int(sample_rate * 0.02))
    usable = samples[: (len(samples) // frame_len) * frame_len]
    frames = usable.reshape(-1, frame_len)
    rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
    rms_db = 20.0 * np.log10(rms + 1e-9)
    active = rms_db > -40.0
    speech_fraction = float(np.mean(active)) if len(active) else 0.0
    rms_db_std = float(np.std(rms_db)) if len(rms_db) else 0.0

    pause_runs: list[float] = []
    i = 0
    silent = ~active
    while i < len(silent):
        if not silent[i]:
            i += 1
            continue
        j = i + 1
        while j < len(silent) and silent[j]:
            j += 1
        pause_seconds = (j - i) * 0.02
        if pause_seconds >= 0.12:
            pause_runs.append(pause_seconds)
        i = j

    pitch_frame = max(1, int(sample_rate * 0.04))
    pitch_hop = max(1, int(sample_rate * 0.02))
    pitches = np.array(
        [_pitch_hz(samples[start : start + pitch_frame], sample_rate)
         for start in range(0, max(0, len(samples) - pitch_frame), pitch_hop)],
        dtype=float,
    )
    voiced = pitches[np.isfinite(pitches)]
    if len(voiced):
        pitch_median = float(np.median(voiced))
        pitch_iqr = float(np.percentile(voiced, 75) - np.percentile(voiced, 25))
    else:
        pitch_median = 0.0
        pitch_iqr = 0.0

    sampled_pitch = pitches[::30]
    finite_indexes = np.where(np.isfinite(sampled_pitch))[0]
    small_changes: list[bool] = []
    for left, right in zip(finite_indexes[:-1], finite_indexes[1:]):
        if right != left + 1:
            continue
        cents = abs(1200.0 * math.log2(sampled_pitch[right] / sampled_pitch[left]))
        small_changes.append(cents < 10.0)
    static_pitch_fraction = float(np.mean(small_changes)) if small_changes else 1.0

    clipping_fraction = float(np.mean(np.abs(samples) >= 0.995)) if len(samples) else 1.0
    max_pause = max(pause_runs, default=0.0)

    reasons: list[str] = []
    if duration < min_duration_seconds:
        reasons.append("duration_too_short")
    if rms_db_std < 5.0:
        reasons.append("dynamics_too_flat")
    if not 0.55 <= speech_fraction <= 0.95:
        reasons.append("speech_fraction_out_of_range")
    if len(pause_runs) < 4:
        reasons.append("too_few_meaningful_pauses")
    if max_pause > 5.0:
        reasons.append("pause_too_long")
    if pitch_iqr < 20.0:
        reasons.append("pitch_variation_too_low")
    if static_pitch_fraction > 0.45:
        reasons.append("pitch_too_static")
    if clipping_fraction >= 0.02:
        reasons.append("excessive_clipping")

    return VoiceQAResult(
        passed=not reasons,
        duration_seconds=duration,
        rms_db_std=rms_db_std,
        speech_fraction=speech_fraction,
        pause_count=len(pause_runs),
        max_pause_seconds=max_pause,
        pitch_median_hz=pitch_median,
        pitch_iqr_hz=pitch_iqr,
        static_pitch_fraction=static_pitch_fraction,
        clipping_fraction=clipping_fraction,
        reasons=tuple(reasons),
    )
