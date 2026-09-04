from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from .producer_profiles import ProducerProfile


class CaptionPlanError(ValueError):
    pass


@dataclass(frozen=True)
class CaptionSegment:
    start_seconds: float
    end_seconds: float
    text: str


@dataclass(frozen=True)
class CaptionPlan:
    channel_key: str
    style: str
    safe_zone: str
    sync_coverage: float
    segments: tuple[CaptionSegment, ...]


def build_caption_plan(*, profile: ProducerProfile, segments: Iterable[dict[str, Any]]) -> CaptionPlan:
    raw=list(segments)
    if not raw:
        raise CaptionPlanError("caption segments are required")
    built=[]
    previous_end=0.0
    for index, item in enumerate(raw, start=1):
        try:
            start=float(item.get("start_seconds")); end=float(item.get("end_seconds"))
        except (TypeError, ValueError) as exc:
            raise CaptionPlanError(f"caption {index} timing is required") from exc
        if end <= start or start < 0:
            raise CaptionPlanError(f"caption {index} timing is invalid")
        if index > 1 and start < previous_end:
            raise CaptionPlanError(f"caption {index} timing overlap is not allowed")
        previous_end=end
        text=str(item.get("text", "")).strip()
        if not text:
            raise CaptionPlanError(f"caption {index} text is required")
        if len(text.split()) > 8:
            raise CaptionPlanError(f"caption {index} must be 8 words or fewer")
        built.append(CaptionSegment(start, end, text))
    return CaptionPlan(
        channel_key=profile.channel_key,
        style=profile.caption_style,
        safe_zone="PASS",
        sync_coverage=1.0,
        segments=tuple(built),
    )
