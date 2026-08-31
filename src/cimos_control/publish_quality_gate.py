from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .quality_contract import MANDATORY_GATES, QUALITY_STANDARD


@dataclass(frozen=True)
class PublishQualityDecision:
    allowed: bool
    status: str
    reasons: tuple[str, ...]


def evaluate_publish_quality(
    row: Mapping[str, Any],
    *,
    grandfathered: bool = False,
    post_cutover: bool = True,
) -> PublishQualityDecision:
    status = str(row.get("status") or "").strip().upper()
    if status != "READY":
        return PublishQualityDecision(False, "HOLD_QUALITY", ("status must be READY",))

    if grandfathered:
        return PublishQualityDecision(True, "READY", ())

    standard = row.get("quality_standard")
    if post_cutover and standard != QUALITY_STANDARD:
        return PublishQualityDecision(False, "HOLD_QUALITY", ("quality_standard must equal CIMOS-QUALITY-VNEXT-1.0",))

    gates = row.get("quality_gates")
    if not isinstance(gates, Mapping):
        return PublishQualityDecision(False, "HOLD_QUALITY", ("quality_gates are missing",))

    reasons: list[str] = []
    for gate in MANDATORY_GATES:
        value = gates.get(gate)
        normalized = value.strip().upper() if isinstance(value, str) else "UNKNOWN"
        if normalized != "PASS":
            reasons.append(f"{gate} must be PASS")

    certified = row.get("vnext_certified") is True
    if not certified:
        reasons.append("VNEXT_CERTIFIED must be true")

    if reasons:
        return PublishQualityDecision(False, "HOLD_QUALITY", tuple(reasons))
    return PublishQualityDecision(True, "READY", ())
