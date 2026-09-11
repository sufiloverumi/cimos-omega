from __future__ import annotations

from typing import Iterable


def chunk_caption(text: str, *, words_per_chunk: int = 4) -> list[str]:
    words = text.split()
    return [" ".join(words[i : i + words_per_chunk]) for i in range(0, len(words), words_per_chunk)]


def validate_voice_tempo_ratio(ratio: float) -> float:
    ratio = float(ratio)
    if not 0.90 <= ratio <= 1.10:
        raise ValueError(f"VOICE_TEMPO_STRETCH_EXCESSIVE: {ratio:.4f}")
    return ratio


def music_note_plan(duration_seconds: float) -> list[tuple[float, float, float, float]]:
    """Return an original zero-cost ambient note plan: start, end, Hz, gain."""
    roots = (220.00, 246.94, 196.00, 261.63)
    intervals = (1.0, 1.25, 1.5)
    beat = 2.5
    events: list[tuple[float, float, float, float]] = []
    t = 0.0
    idx = 0
    while t < duration_seconds:
        root = roots[idx % len(roots)]
        for j, mult in enumerate(intervals):
            start = t + j * 0.08
            end = min(duration_seconds, t + beat * 0.92)
            if start < end:
                events.append((start, end, root * mult, 0.08 if j == 0 else 0.045))
        t += beat
        idx += 1
    return events
