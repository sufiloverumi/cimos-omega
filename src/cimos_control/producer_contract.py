from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ProducerState(str, Enum):
    NEXT_REQUIRED = "NEXT_REQUIRED"
    PRODUCER_CLAIMED = "PRODUCER_CLAIMED"
    CREATIVE_READY = "CREATIVE_READY"
    ASSETS_READY = "ASSETS_READY"
    AUDIO_READY = "AUDIO_READY"
    PACKAGING_READY = "PACKAGING_READY"
    COMPLIANCE_READY = "COMPLIANCE_READY"
    RENDER_PENDING = "RENDER_PENDING"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class ProducerDemand:
    demand_id: str
    channel_key: str
    state: ProducerState
    target_publish_slot: str
    attempt: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProducerDemand":
        if not isinstance(data, dict):
            raise ValueError("producer demand must be an object")
        demand_id = str(data.get("demand_id", "")).strip()
        channel_key = str(data.get("channel_key", "")).strip().upper()
        target_publish_slot = str(data.get("target_publish_slot", "")).strip()
        raw_state = str(data.get("state", "")).strip().upper()
        attempt = data.get("attempt")
        if not demand_id or not channel_key or not target_publish_slot:
            raise ValueError("demand_id, channel_key, and target_publish_slot are required")
        if raw_state != ProducerState.NEXT_REQUIRED.value:
            raise ValueError("producer claim requires NEXT_REQUIRED state")
        if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
            raise ValueError("attempt must be a positive integer")
        return cls(
            demand_id=demand_id,
            channel_key=channel_key,
            state=ProducerState.NEXT_REQUIRED,
            target_publish_slot=target_publish_slot,
            attempt=attempt,
        )


@dataclass(frozen=True)
class ProducerContext:
    recent_titles: tuple[str, ...] = ()
    recent_topics: tuple[str, ...] = ()
    recent_scripts: tuple[str, ...] = ()
    recent_editorial_angles: tuple[str, ...] = ()
    recent_hooks: tuple[dict[str, object], ...] = ()
    recent_openings: tuple[dict[str, object], ...] = ()
    recent_performance: tuple[dict[str, object], ...] = ()
    series_state: dict[str, object] | None = None
