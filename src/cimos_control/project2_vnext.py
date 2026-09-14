from __future__ import annotations

import textwrap
from typing import Any, Iterable

from .av_render_v2 import chunk_caption


def _balanced_chunks(words: list[str], count: int) -> list[str]:
    if count <= 0:
        raise ValueError("count must be positive")
    if len(words) < count:
        raise ValueError("not enough words for distinct scenes")
    base, extra = divmod(len(words), count)
    chunks: list[str] = []
    start = 0
    for index in range(count):
        size = base + (1 if index < extra else 0)
        chunk = " ".join(words[start : start + size]).strip()
        chunks.append(chunk)
        start += size
    return chunks


def wrap_caption_safe(text: str, *, width: int = 32, max_lines: int = 2) -> list[str]:
    value = " ".join(str(text or "").split())
    if not value:
        raise ValueError("caption is required")
    if width <= 0 or max_lines <= 0:
        raise ValueError("caption safe zone dimensions must be positive")
    if any(len(token) > width for token in value.split()):
        raise ValueError("caption token exceeds safe zone width")
    lines = textwrap.wrap(
        value,
        width=width,
        break_long_words=False,
        break_on_hyphens=False,
        replace_whitespace=True,
        drop_whitespace=True,
    )
    if len(lines) > max_lines or any(len(line) > width for line in lines):
        raise ValueError("caption exceeds safe zone")
    return lines


def build_project2_vnext_plan(job: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(job, dict):
        raise ValueError("job must be an object")
    if job.get("qa_approved") is not True:
        raise ValueError("qa_approved must be true")
    if job.get("quality_standard") != "CIMOS-QUALITY-VNEXT-1.0":
        raise ValueError("quality_standard must be CIMOS-QUALITY-VNEXT-1.0")

    script = str(job.get("script", "")).strip()
    words = script.split()
    if not 130 <= len(words) <= 150:
        raise ValueError("script must contain 130-150 words")

    content_id = str(job.get("content_id", "")).strip()
    title = str(job.get("title", "")).strip()
    hook = str(job.get("hook", "")).strip()
    if not content_id or not title or not hook:
        raise ValueError("content_id, title and hook are required")

    scenes = _balanced_chunks(words, 14)
    raw_captions = chunk_caption(script, words_per_chunk=4)
    if len(raw_captions) < 18:
        raise ValueError("VNext requires at least 18 caption events")
    captions = ["\n".join(wrap_caption_safe(caption)) for caption in raw_captions]

    return {
        "content_id": content_id,
        "title": title,
        "hook": hook,
        "scenes": scenes,
        "captions": captions,
        "scene_count": len(scenes),
        "caption_event_count": len(captions),
        "words_per_caption_max": max(len(chunk.split()) for chunk in captions),
        "target_duration_seconds": 55.0,
        "quality_standard": "CIMOS-QUALITY-VNEXT-1.0",
        "render_profile": "PROJECT2_AV_V2",
    }


def select_certifiable_project2_job(
    jobs: Iterable[dict[str, Any]],
    *,
    final_pass_ids: set[str] | frozenset[str] | None = None,
) -> dict[str, Any] | None:
    certified = set(final_pass_ids or ())
    for job in jobs:
        if not isinstance(job, dict):
            continue
        content_id = str(job.get("content_id", "")).strip()
        if not content_id or content_id in certified:
            continue
        try:
            build_project2_vnext_plan(job)
        except (TypeError, ValueError):
            continue
        return job
    return None
