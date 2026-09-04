from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class StoryPart:
    text: str
    part_number: int
    parts_total: int


def _sentences(script: str) -> list[str]:
    normalized = " ".join(str(script).split()).strip()
    if not normalized:
        raise ValueError("script is required")
    pieces = [piece.strip() for piece in re.split(r"(?<=[.!?])\s+", normalized) if piece.strip()]
    return pieces or [normalized]


def split_story_into_parts(script: str, *, max_words: int = 145) -> list[StoryPart]:
    """Split a story on sentence boundaries without squeezing oversized scripts into one Short."""
    if max_words < 50:
        raise ValueError("max_words must be at least 50")
    sentences = _sentences(script)
    chunks: list[list[str]] = []
    current: list[str] = []
    current_words = 0

    for sentence in sentences:
        sentence_words = len(sentence.split())
        if sentence_words > max_words:
            raise ValueError("a single sentence exceeds max_words; rewrite that sentence before segmentation")
        if current and current_words + sentence_words > max_words:
            chunks.append(current)
            current = []
            current_words = 0
        current.append(sentence)
        current_words += sentence_words
    if current:
        chunks.append(current)

    total = len(chunks)
    return [
        StoryPart(text=" ".join(chunk), part_number=index + 1, parts_total=total)
        for index, chunk in enumerate(chunks)
    ]
