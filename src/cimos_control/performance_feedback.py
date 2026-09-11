from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PerformanceSnapshot:
    age_hours: int
    views: Optional[int] = None
    average_view_duration_seconds: Optional[float] = None
    subscribers_gained: Optional[int] = None


@dataclass(frozen=True)
class PerformanceDecision:
    classification: str
    action: str


def classify_performance(snapshot: PerformanceSnapshot, duration_seconds: float) -> PerformanceDecision:
    if snapshot.views is None or snapshot.average_view_duration_seconds is None or duration_seconds <= 0:
        return PerformanceDecision("INSUFFICIENT_DATA", "WAIT_FOR_MEASURED_ANALYTICS")
    retention = snapshot.average_view_duration_seconds / duration_seconds
    # Pilot rules intentionally use relative quality signals, not fabricated YPP metrics.
    if snapshot.views >= 100 and retention >= 0.65:
        return PerformanceDecision("WINNER", "EXPAND_NEW_ANGLE")
    if snapshot.views < 10 and snapshot.age_hours >= 72 and retention < 0.40:
        return PerformanceDecision("LOSER", "SUPPRESS_SIMILAR")
    return PerformanceDecision("NEUTRAL", "HOLD_AND_MEASURE")
