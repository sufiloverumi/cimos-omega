from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

from .youtube_direct import refresh_access_token

YOUTUBE_ANALYTICS_API = "https://youtubeanalytics.googleapis.com/v2/reports"


class AnalyticsAuthorizationError(RuntimeError):
    pass


class AnalyticsQueryError(RuntimeError):
    pass


@dataclass(frozen=True)
class AnalyticsSnapshot:
    video_id: str
    age_hours: int
    views: int | None = None
    average_view_duration_seconds: float | None = None
    subscribers_gained: int | None = None


def checkpoint_hours(published_at: datetime, now: datetime | None = None) -> int | None:
    current = now or datetime.now(timezone.utc)
    if published_at.tzinfo is None:
        published_at = published_at.replace(tzinfo=timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    age = (current.astimezone(timezone.utc) - published_at.astimezone(timezone.utc)).total_seconds() / 3600
    if age < 1:
        return None
    if age < 24:
        return 1
    if age < 72:
        return 24
    if age < 168:
        return 72
    return 168


def report_query_url(*, channel_id: str, video_id: str, start_date: str, end_date: str) -> str:
    params = {
        "ids": f"channel=={channel_id}",
        "startDate": start_date,
        "endDate": end_date,
        "metrics": "views,averageViewDuration,subscribersGained",
        "filters": f"video=={video_id}",
    }
    return f"{YOUTUBE_ANALYTICS_API}?{urllib.parse.urlencode(params)}"


def parse_report_response(payload: dict[str, Any], *, video_id: str, age_hours: int) -> AnalyticsSnapshot:
    headers = [str(x.get("name", "")) for x in payload.get("columnHeaders") or [] if isinstance(x, dict)]
    rows = payload.get("rows") or []
    if not rows:
        return AnalyticsSnapshot(video_id=video_id, age_hours=age_hours)
    first = rows[0]
    if not isinstance(first, list):
        raise AnalyticsQueryError("YouTube Analytics returned a non-tabular row")
    values = {name: first[index] for index, name in enumerate(headers) if index < len(first)}

    def as_int(name: str) -> int | None:
        value = values.get(name)
        if value is None:
            return None
        return int(value)

    def as_float(name: str) -> float | None:
        value = values.get(name)
        if value is None:
            return None
        return float(value)

    return AnalyticsSnapshot(
        video_id=video_id,
        age_hours=age_hours,
        views=as_int("views"),
        average_view_duration_seconds=as_float("averageViewDuration"),
        subscribers_gained=as_int("subscribersGained"),
    )


def query_video_analytics(
    *,
    client_id: str,
    client_secret: str,
    refresh_token: str,
    channel_id: str,
    video_id: str,
    published_at: datetime,
    now: datetime | None = None,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> AnalyticsSnapshot:
    checkpoint = checkpoint_hours(published_at, now)
    current = now or datetime.now(timezone.utc)
    if checkpoint is None:
        return AnalyticsSnapshot(video_id=video_id, age_hours=0)
    access_token = refresh_access_token(
        client_id=client_id,
        client_secret=client_secret,
        refresh_token=refresh_token,
        opener=opener,
    )
    start_date = published_at.astimezone(timezone.utc).date().isoformat()
    end_date = current.astimezone(timezone.utc).date().isoformat()
    request = urllib.request.Request(
        report_query_url(channel_id=channel_id, video_id=video_id, start_date=start_date, end_date=end_date),
        headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"},
        method="GET",
    )
    try:
        with opener(request) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        lowered = body.lower()
        if exc.code in {401, 403} and (
            "insufficient" in lowered
            or "permission" in lowered
            or "scope" in lowered
            or "forbidden" in lowered
        ):
            raise AnalyticsAuthorizationError("ANALYTICS_SCOPE_REQUIRED") from exc
        raise AnalyticsQueryError(f"YouTube Analytics HTTP {exc.code}: {body[:1000]}") from exc
    age_hours = int(max(0, (current.astimezone(timezone.utc) - published_at.astimezone(timezone.utc)).total_seconds() // 3600))
    return parse_report_response(payload, video_id=video_id, age_hours=age_hours)
