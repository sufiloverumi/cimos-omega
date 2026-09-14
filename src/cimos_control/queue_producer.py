"""Deterministic, fail-closed queue replenishment for Project 2.

The producer may stage candidates but MUST NOT self-certify QA. A separate QA gate
promotes staged jobs to qa_approved=true.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping, Sequence

QUALITY = "CIMOS-QUALITY-VNEXT-1.0"
_REQUIRED_SOURCE_FIELDS = ("topic_id", "title", "script", "description", "post_text", "voice_url", "hook")


def _read_jobs(queue_dir: Path):
    for path in sorted(queue_dir.glob("*.json")):
        try:
            yield json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            continue


def queue_depth(queue_dir: Path, rendered_keys: Iterable[str] = ()) -> int:
    rendered = set(rendered_keys)
    count = 0
    for job in _read_jobs(queue_dir):
        if job.get("qa_approved") is True and job.get("output_key") not in rendered:
            count += 1
    return count


def used_topic_ids(queue_dir: Path) -> set[str]:
    used: set[str] = set()
    for job in _read_jobs(queue_dir):
        topic_id = str(job.get("producer_evidence", {}).get("topic_id", "")).strip()
        if topic_id:
            used.add(topic_id)
    return used


def _source_contract_valid(source: Mapping[str, object]) -> bool:
    if any(not str(source.get(key, "")).strip() for key in _REQUIRED_SOURCE_FIELDS):
        return False
    return 130 <= len(str(source.get("script", "")).split()) <= 150


def select_unused_source(catalog: Sequence[Mapping[str, object]], used_ids: Iterable[str]):
    used = set(used_ids)
    for source in catalog:
        topic_id = str(source.get("topic_id", "")).strip()
        if (
            source.get("active") is True
            and topic_id
            and topic_id not in used
            and _source_contract_valid(source)
        ):
            return source
    return None


def build_next_job(sequence: int, source: Mapping[str, str]) -> dict:
    missing = [k for k in _REQUIRED_SOURCE_FIELDS if not str(source.get(k, "")).strip()]
    if missing:
        raise ValueError("missing source fields: " + ", ".join(missing))
    words = str(source["script"]).split()
    if not 130 <= len(words) <= 150:
        raise ValueError("script must contain 130-150 words")
    content_id = f"VN-{sequence:03d}-AUTO"
    return {
        "content_id": content_id,
        "qa_approved": False,
        "voice_url": source["voice_url"],
        "script": source["script"].strip(),
        "hook": source["hook"].strip(),
        "title": source["title"].strip(),
        "description": source["description"].strip(),
        "post_text": source["post_text"].strip(),
        "output_key": f"vnext/{content_id}.mp4",
        "visual_profile": {"background": "111827", "foreground": "ffffff", "accent": "38bdf8"},
        "quality_standard": QUALITY,
        "producer_evidence": {
            "source": "deterministic_source_catalog",
            "topic_id": source["topic_id"],
            "self_approved": False,
        },
    }
