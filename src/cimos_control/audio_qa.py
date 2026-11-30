"""Narration-track QA: leading/trailing silence, speech ratio, abnormal internal gaps, and a noise-floor clarity proxy.

One ffmpeg decode (16 kHz mono PCM), then 20 ms frame energies in numpy. The silence threshold is adaptive
(35 dB below the loud end of the track, never below -50 dBFS) so it works for quiet and loud masters alike.

Limits, stated plainly: this measures energy, not intelligibility. Background music under the voice raises the
"speech" ratio and hides gaps. A PASS makes a file eligible for the human listening review; it never replaces it.
Thresholds are PROPOSED defaults for 50-60 s narrated Shorts and must be tuned against real approved/rejected files.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

SR = 16000
FRAME_S = 0.02
THRESHOLDS = {  # metric: (warn, fail). Silence/gap in seconds; ratio 0-1; snr in dB.
    "leading_silence_s": (0.5, 1.0),
    "trailing_silence_s": (1.5, 2.5),
    "longest_gap_s": (1.2, 2.0),
    "speech_ratio_min": (0.70, 0.55),
    "snr_db_min": (25.0, 15.0),
}


def decode_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-i", str(path), "-vn", "-ac", "1",
                          "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def frame_db(samples: np.ndarray, sr: int = SR) -> np.ndarray:
    n = int(sr * FRAME_S)
    usable = len(samples) // n * n
    if usable == 0:
        return np.array([], dtype=np.float32)
    rms = np.sqrt(np.mean(samples[:usable].reshape(-1, n) ** 2, axis=1))
    return 20 * np.log10(np.maximum(rms, 1e-5))  # floor -100 dBFS


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """[start, end) index runs where mask is True."""
    if mask.size == 0:
        return []
    d = np.diff(np.concatenate(([0], mask.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1), strict=True))


def measure(samples: np.ndarray, sr: int = SR) -> dict:
    db = frame_db(samples, sr)
    if db.size == 0:
        return {"duration_s": 0.0, "no_audio": True}
    loud = float(np.percentile(db, 95))
    floor = float(np.percentile(db, 10))  # quietest 10% of ALL frames: a constant hiss/music bed cannot hide itself as "speech"
    thr = max(-50.0, loud - 35.0, floor + 6.0)
    voiced = db > thr
    dur = db.size * FRAME_S
    if not voiced.any():
        return {"duration_s": round(dur, 3), "no_audio": True, "threshold_dbfs": round(thr, 1)}
    first, last = int(np.argmax(voiced)), int(len(voiced) - 1 - np.argmax(voiced[::-1]))
    inner = ~voiced[first:last + 1]
    gaps = [(e - s) * FRAME_S for s, e in _runs(inner)]
    speech = float(np.percentile(db[voiced], 50))
    return {
        "duration_s": round(dur, 3),
        "no_audio": False,
        "threshold_dbfs": round(thr, 1),
        "leading_silence_s": round(first * FRAME_S, 3),
        "trailing_silence_s": round((len(voiced) - 1 - last) * FRAME_S, 3),
        "speech_ratio": round(float(voiced.mean()), 3),
        "longest_gap_s": round(float(max(gaps, default=0.0)), 3),
        "gaps_over_1s": int(sum(g > 1.0 for g in gaps)),
        "speech_level_dbfs": round(speech, 1),
        "noise_floor_dbfs": round(floor, 1),
        "snr_db": round(min(speech - floor, 90.0), 1),
    }


def grade(m: dict, thresholds: dict = THRESHOLDS) -> dict:
    if m.get("no_audio"):
        return {"status": "FAIL", "reasons": ["NO_AUDIBLE_NARRATION"], "warnings": []}
    fails, warns = [], []

    def hi(metric, key):
        w, f = thresholds[key]
        v = m[metric]
        (fails if v > f else warns if v > w else []).append(f"{metric.upper()}={v}")

    def lo(metric, key):
        w, f = thresholds[key]
        v = m[metric]
        (fails if v < f else warns if v < w else []).append(f"{metric.upper()}={v}")

    hi("leading_silence_s", "leading_silence_s")
    hi("trailing_silence_s", "trailing_silence_s")
    hi("longest_gap_s", "longest_gap_s")
    lo("speech_ratio", "speech_ratio_min")
    lo("snr_db", "snr_db_min")
    return {"status": "FAIL" if fails else "WARN" if warns else "PASS", "reasons": fails, "warnings": warns}


def analyze(path: Path) -> dict:
    m = measure(decode_pcm(path))
    return {"metrics": m, **grade(m), "note": "energy-based; listening review still required"}
