from __future__ import annotations

from datetime import datetime
import json
import os
from pathlib import Path
import tempfile
from typing import Any

from .monetization_learning import decide_learning
from .performance_feedback import PerformanceSnapshot, classify_performance
from .youtube_analytics import AnalyticsSnapshot

CHECKPOINT_HOURS = (1, 24, 72, 168)


def checkpoint_due_hours(
    published_at: datetime,
    now: datetime,
    *,
    measured_hours: set[int] | None = None,
) -> list[int]:
    if published_at.tzinfo is None or now.tzinfo is None:
        raise ValueError("published_at and now must be timezone-aware")
    age_hours = max(0.0, (now - published_at).total_seconds() / 3600.0)
    measured = set(measured_hours or set())
    eligible = [hour for hour in CHECKPOINT_HOURS if age_hours >= hour]
    if not eligible:
        return []
    latest = eligible[-1]
    return [] if latest in measured else [latest]


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def persist_checkpoint(
    path: Path, *, content_id: str, snapshot: AnalyticsSnapshot
) -> dict[str, Any]:
    content_id = str(content_id).strip()
    if not content_id:
        raise ValueError("content_id is required")
    if snapshot.age_hours not in CHECKPOINT_HOURS:
        raise ValueError("snapshot age_hours must be a supported checkpoint")
    if path.exists():
        payload = json.loads(path.read_text(encoding="utf-8"))
    else:
        payload = {
            "content_id": content_id,
            "video_id": snapshot.video_id,
            "checkpoints": {},
        }
    if payload.get("content_id") != content_id or payload.get("video_id") != snapshot.video_id:
        raise ValueError("analytics identity collision")
    checkpoints = payload.setdefault("checkpoints", {})
    key = str(snapshot.age_hours)
    record = {
        "age_hours": snapshot.age_hours,
        "views": snapshot.views,
        "average_view_duration_seconds": snapshot.average_view_duration_seconds,
        "subscribers_gained": snapshot.subscribers_gained,
    }
    existing = checkpoints.get(key)
    if existing is not None:
        if existing != record:
            raise ValueError("analytics checkpoint collision")
        return payload
    checkpoints[key] = record
    _atomic_json(path, payload)
    return payload


def build_learning_record(
    *,
    content_id: str,
    snapshot: AnalyticsSnapshot,
    duration_seconds: float,
    opportunity_score: float | None,
    novelty_score: float | None,
    topic: str = "",
    editorial_angle: str = "",
) -> dict[str, Any]:
    performance = classify_performance(
        PerformanceSnapshot(
            age_hours=snapshot.age_hours,
            views=snapshot.views,
            average_view_duration_seconds=snapshot.average_view_duration_seconds,
            subscribers_gained=snapshot.subscribers_gained,
        ),
        duration_seconds,
    )
    if performance.classification == "LOSER":
        learning = decide_learning("LOSER", float(opportunity_score or 0.0), float(novelty_score or 0.0))
        disposition = learning.disposition
        reason = learning.reason
    elif opportunity_score is None or novelty_score is None:
        disposition = "HOLD"
        reason = "missing opportunity provenance"
    else:
        learning = decide_learning(performance.classification, float(opportunity_score), float(novelty_score))
        disposition = learning.disposition
        reason = learning.reason
    return {
        "content_id": str(content_id).strip(),
        "video_id": snapshot.video_id,
        "checkpoint_hours": snapshot.age_hours,
        "views": snapshot.views,
        "average_view_duration_seconds": snapshot.average_view_duration_seconds,
        "subscribers_gained": snapshot.subscribers_gained,
        "classification": performance.classification,
        "performance_action": performance.action,
        "disposition": disposition,
        "reason": reason,
        "opportunity_score": None if opportunity_score is None else float(opportunity_score),
        "novelty_score": None if novelty_score is None else float(novelty_score),
        "topic": str(topic).strip(),
        "editorial_angle": str(editorial_angle).strip(),
    }


def persist_learning(path: Path, record: dict[str, Any]) -> dict[str, Any]:
    required = ("content_id", "video_id", "classification", "disposition", "checkpoint_hours")
    missing = [key for key in required if record.get(key) in (None, "")]
    if missing:
        raise ValueError("learning record missing: " + ",".join(missing))
    if path.exists():
        current = json.loads(path.read_text(encoding="utf-8"))
        if current.get("content_id") != record.get("content_id") or current.get("video_id") != record.get("video_id"):
            raise ValueError("learning identity collision")
        if int(current.get("checkpoint_hours", -1)) > int(record["checkpoint_hours"]):
            return current
        if current == record:
            return current
    _atomic_json(path, record)
    return record
