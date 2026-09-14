from __future__ import annotations

from dataclasses import dataclass
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

from .youtube_direct import refresh_access_token, ensure_authorized_channel

YOUTUBE_ANALYTICS_API = "https://youtubeanalytics.googleapis.com/v2/reports"
YOUTUBE_DATA_API = "https://www.googleapis.com/youtube/v3"


class AnalyticsAuthRequired(RuntimeError):
    """Raised when the stored OAuth grant does not include Analytics access."""


@dataclass(frozen=True)
class AnalyticsSnapshot:
    video_id: str
    age_hours: int
    views: int | None = None
    average_view_duration_seconds: float | None = None
    subscribers_gained: int | None = None


def raise_for_analytics_error(status: int, body: str) -> None:
    text = str(body or "")
    lowered = text.lower()
    if status in {401, 403} and (
        "insufficientpermissions" in lowered
        or "insufficient permission" in lowered
        or "insufficient authentication scopes" in lowered
        or "access_not_configured" in lowered
    ):
        raise AnalyticsAuthRequired("ANALYTICS_AUTH_REQUIRED")
    raise RuntimeError(f"YouTube Analytics request failed: HTTP {status}: {text[:1000]}")


def _column_names(payload: dict[str, Any]) -> list[str]:
    headers = payload.get("columnHeaders") or []
    names = [str(item.get("name", "")).strip() for item in headers if isinstance(item, dict)]
    if not names and payload.get("rows"):
        raise ValueError("analytics response has rows but no columnHeaders")
    return names


def parse_analytics_rows(
    payload: dict[str, Any], *, expected_video_id: str, age_hours: int
) -> AnalyticsSnapshot:
    if age_hours < 0:
        raise ValueError("age_hours must be non-negative")
    expected_video_id = str(expected_video_id).strip()
    if not expected_video_id:
        raise ValueError("expected_video_id is required")
    names = _column_names(payload)
    rows = payload.get("rows") or []
    if not rows:
        return AnalyticsSnapshot(video_id=expected_video_id, age_hours=age_hours)
    if len(rows) != 1:
        raise ValueError(f"expected at most one video analytics row; got {len(rows)}")
    row = rows[0]
    if not isinstance(row, list) or len(row) != len(names):
        raise ValueError("analytics row/column shape mismatch")
    values = dict(zip(names, row))
    actual_video = str(values.get("video", expected_video_id)).strip()
    if actual_video != expected_video_id:
        raise ValueError(
            f"video id mismatch: expected {expected_video_id}, got {actual_video or '<none>'}"
        )

    def as_int(name: str) -> int | None:
        value = values.get(name)
        if value is None or value == "":
            return None
        result = int(value)
        if result < 0:
            raise ValueError(f"analytics metric {name} must be non-negative")
        return result

    def as_float(name: str) -> float | None:
        value = values.get(name)
        if value is None or value == "":
            return None
        result = float(value)
        if result < 0:
            raise ValueError(f"analytics metric {name} must be non-negative")
        return result

    return AnalyticsSnapshot(
        video_id=expected_video_id,
        age_hours=age_hours,
        views=as_int("views"),
        average_view_duration_seconds=as_float("averageViewDuration"),
        subscribers_gained=as_int("subscribersGained"),
    )


def _json_request(
    url: str,
    *,
    access_token: str,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"},
    )
    try:
        with opener(request, timeout=30) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise_for_analytics_error(exc.code, body)
    return json.loads(body) if body else {}


def _authorized_channel(
    access_token: str, *, opener: Callable[..., Any] = urllib.request.urlopen
) -> dict[str, Any]:
    query = urllib.parse.urlencode({"part": "id", "mine": "true"})
    return _json_request(f"{YOUTUBE_DATA_API}/channels?{query}", access_token=access_token, opener=opener)


def fetch_video_snapshot(
    *,
    client_id: str,
    client_secret: str,
    refresh_token: str,
    expected_channel_id: str,
    video_id: str,
    start_date: str,
    end_date: str,
    age_hours: int,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> AnalyticsSnapshot:
    access_token = refresh_access_token(
        client_id=client_id,
        client_secret=client_secret,
        refresh_token=refresh_token,
        opener=opener,
    )
    ensure_authorized_channel(
        _authorized_channel(access_token, opener=opener), expected_channel_id
    )
    params = urllib.parse.urlencode(
        {
            "ids": "channel==MINE",
            "startDate": start_date,
            "endDate": end_date,
            "metrics": "views,averageViewDuration,subscribersGained",
            "dimensions": "video",
            "filters": f"video=={video_id}",
        }
    )
    payload = _json_request(
        f"{YOUTUBE_ANALYTICS_API}?{params}",
        access_token=access_token,
        opener=opener,
    )
    return parse_analytics_rows(payload, expected_video_id=video_id, age_hours=age_hours)
