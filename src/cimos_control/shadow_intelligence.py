from __future__ import annotations

from collections import Counter
from typing import Any


def build_command_brief(rows: list[dict[str, Any]], *, run_id: str) -> dict[str, Any]:
    """Build a read-only, fail-closed command brief from CIMOS state rows."""
    status_counts = Counter(row.get("status", "UNKNOWN") for row in rows)
    scheduled = status_counts["YOUTUBE_SCHEDULED"]
    render_pending = status_counts["RENDER_PENDING"]
    held = sum(count for status, count in status_counts.items() if status not in {"YOUTUBE_SCHEDULED", "RENDER_PENDING", "PUBLISHED"})

    recommendations: list[dict[str, Any]] = []
    if scheduled:
        recommendations.append({"action": "PUBLISH", "count": scheduled, "approval_required": False})
    if render_pending:
        recommendations.append({"action": "PRODUCE", "count": render_pending, "approval_required": False})
    if held:
        recommendations.append({"action": "HOLD", "count": held, "approval_required": True})

    return {
        "run_id": run_id,
        "authority": "READ_ONLY",
        "inventory": {"scheduled": scheduled, "render_pending": render_pending, "published": status_counts["PUBLISHED"]},
        "financial": {"monetization": "UNVERIFIED", "revenue": "UNKNOWN"},
        "visual_qa": {"text_safe_zone": "UNVERIFIED"},
        "recommendations": recommendations,
    }
