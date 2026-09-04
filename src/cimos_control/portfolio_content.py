from __future__ import annotations

from typing import Any, Mapping

from .channel_dna import CHANNEL_DNA


CONTENT_CLASSES = ("SHORT", "COMMUNITY_TEXT", "COMMUNITY_IMAGE", "POLL")
COMMUNITY_CLASSES = {"COMMUNITY_TEXT", "COMMUNITY_IMAGE", "POLL"}


class PortfolioPolicyError(ValueError):
    pass


_BASE_PLAN = {
    "SHORT": {"max_per_day": 3, "min_spacing_minutes": 180},
    "COMMUNITY_TEXT": {"max_per_day": 1, "min_spacing_minutes": 360},
    "COMMUNITY_IMAGE": {"max_per_day": 1, "min_spacing_minutes": 360},
    "POLL": {"max_per_day": 1, "min_spacing_minutes": 720},
}


def channel_daily_plan(channel_key: str) -> dict[str, dict[str, int]]:
    key = str(channel_key).strip().upper()
    if key not in CHANNEL_DNA:
        raise PortfolioPolicyError(f"unknown channel: {channel_key}")
    plan = {name: dict(values) for name, values in _BASE_PLAN.items()}
    genre = str(CHANNEL_DNA[key]["genre"])
    if genre in {"podcast_commentary", "first_person_vlog", "live_event_highlights"}:
        plan["SHORT"]["max_per_day"] = 2
    if genre in {"cinematic_animation", "narrative_storytelling"}:
        plan["POLL"]["min_spacing_minutes"] = 1440
    return plan


def staggered_slot_minutes(channel_index: int, channel_count: int = 15, window_minutes: int = 45) -> int:
    if channel_count < 1:
        raise PortfolioPolicyError("channel_count must be positive")
    if not 0 <= channel_index < channel_count:
        raise PortfolioPolicyError("channel_index out of range")
    if channel_count == 1:
        return 0
    return round(channel_index * (window_minutes - 1) / (channel_count - 1))


def validate_content_item(item: Mapping[str, Any]) -> dict[str, Any]:
    channel_key = str(item.get("channel_key") or "").strip().upper()
    if channel_key not in CHANNEL_DNA:
        raise PortfolioPolicyError(f"unknown channel: {channel_key}")
    content_class = str(item.get("content_class") or "").strip().upper()
    if content_class not in CONTENT_CLASSES:
        raise PortfolioPolicyError(f"unsupported content_class: {content_class}")

    qa_status = str(item.get("qa_status") or "").strip().upper()
    dna_status = str(item.get("channel_dna_status") or "").strip().upper()
    duplicate_status = str(item.get("duplicate_status") or "").strip().upper()
    platform_path = str(item.get("platform_path") or "").strip().upper()

    if any(value != "PASS" for value in (qa_status, dna_status, duplicate_status)):
        return {
            "channel_key": channel_key,
            "content_class": content_class,
            "publish_state": "HOLD_QUALITY",
            "platform_path": platform_path,
        }

    if content_class == "SHORT":
        if platform_path != "YOUTUBE_API":
            raise PortfolioPolicyError("SHORT requires YOUTUBE_API platform_path")
        state = "READY_TO_SCHEDULE"
    else:
        if platform_path == "YOUTUBE_API":
            raise PortfolioPolicyError("community publishing is not supported by the current YouTube Data API")
        if platform_path != "YOUTUBE_STUDIO_NATIVE":
            raise PortfolioPolicyError("community content requires YOUTUBE_STUDIO_NATIVE platform_path")
        state = "READY_FOR_NATIVE_POST"

    return {
        "channel_key": channel_key,
        "content_class": content_class,
        "publish_state": state,
        "platform_path": platform_path,
    }
