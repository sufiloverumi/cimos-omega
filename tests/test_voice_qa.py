from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

from cimos_control.voice_qa import analyze_voice_naturalness


def _write_wav(path: Path, signal: np.ndarray, sr: int = 24000) -> None:
    clipped = np.clip(signal, -1.0, 1.0)
    pcm = (clipped * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sr)
        handle.writeframes(pcm.tobytes())


def test_rejects_static_robotic_tone(tmp_path: Path) -> None:
    sr = 24000
    duration = 6.0
    t = np.arange(int(sr * duration)) / sr
    signal = 0.22 * np.sin(2 * math.pi * 220.0 * t)
    path = tmp_path / "robotic.wav"
    _write_wav(path, signal, sr)

    result = analyze_voice_naturalness(path)

    assert result.passed is False
    assert "pitch_variation_too_low" in result.reasons or "dynamics_too_flat" in result.reasons


def test_accepts_varied_speech_like_signal(tmp_path: Path) -> None:
    sr = 24000
    parts = []
    for idx, freq in enumerate((175.0, 215.0, 195.0, 245.0, 185.0, 225.0)):
        seconds = 0.75
        t = np.arange(int(sr * seconds)) / sr
        envelope = 0.12 + 0.09 * (0.5 + 0.5 * np.sin(2 * math.pi * (1.2 + idx * 0.1) * t))
        voiced = envelope * np.sin(2 * math.pi * freq * t)
        parts.append(voiced)
        if idx < 5:
            parts.append(np.zeros(int(sr * 0.18)))
    signal = np.concatenate(parts)
    path = tmp_path / "natural_like.wav"
    _write_wav(path, signal, sr)

    result = analyze_voice_naturalness(path)

    assert result.passed is True
    assert result.pitch_iqr_hz >= 20.0
    assert result.pause_count >= 4
