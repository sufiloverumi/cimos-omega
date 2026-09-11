from __future__ import annotations


def chunk_caption(text: str, *, words_per_chunk: int = 4) -> list[str]:
    words = text.split()
    return [" ".join(words[i : i + words_per_chunk]) for i in range(0, len(words), words_per_chunk)]


def fit_headline_layout(text: str) -> dict[str, object]:
    """Return a balanced, max-two-line headline layout for 1080x1920 Shorts."""
    words = str(text).strip().upper().split()
    if not words:
        return {"lines": [""], "font_size": 64}

    # Find the most balanced one/two-line split while keeping each line concise.
    joined = " ".join(words)
    if len(joined) <= 22:
        lines = [joined]
    else:
        candidates: list[tuple[int, list[str]]] = []
        for i in range(1, len(words)):
            left = " ".join(words[:i])
            right = " ".join(words[i:])
            if len(left) <= 30 and len(right) <= 30:
                candidates.append((abs(len(left) - len(right)), [left, right]))
        if candidates:
            lines = min(candidates, key=lambda item: item[0])[1]
        else:
            midpoint = max(1, len(words) // 2)
            lines = [" ".join(words[:midpoint]), " ".join(words[midpoint:])]

    longest = max(len(line) for line in lines)
    if longest <= 18:
        size = 64
    elif longest <= 22:
        size = 58
    elif longest <= 26:
        size = 52
    else:
        size = 44
    return {"lines": lines[:2], "font_size": size}


def caption_style_v2() -> dict[str, int]:
    """Readable Shorts caption defaults with bottom-platform-UI clearance."""
    return {
        "font_size": 30,
        "margin_v": 260,
        "outline": 4,
        "max_words_per_chunk": 4,
    }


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
