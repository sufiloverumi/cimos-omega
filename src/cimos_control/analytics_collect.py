"""Read-only YouTube Analytics collection for the six channels (retention, watch time, subscribers per video).

Inert until the owner completes omega-one/YOUTUBE_ANALYTICS_SETUP.md once: per channel, a refresh token for the
read-only scopes (yt-analytics.readonly + youtube.readonly) in secret YT_ANALYTICS_REFRESH_<CHANNEL_KEY with _>, plus
YT_ANALYTICS_CLIENT_ID / YT_ANALYTICS_CLIENT_SECRET. A channel without a token is reported NOT_AUTHORIZED; one channel's failure never stops
the others. Every token is checked to belong to the expected channel id before any report is read. Nothing is written
to YouTube; no secret is ever printed or stored.

  PYTHONPATH=src python -m cimos_control.analytics_collect --registry <six_channel_registry.json> --out youtube_analytics.json
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.parse
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Callable

from .youtube_analytics import YOUTUBE_ANALYTICS_API, _authorized_channel, _column_names, _json_request
from .youtube_direct import ensure_authorized_channel, refresh_access_token

METRICS = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares"
SCOPES = ("https://www.googleapis.com/auth/yt-analytics.readonly", "https://www.googleapis.com/auth/youtube.readonly")


def secret_name(channel_key: str) -> str:
    return "YT_ANALYTICS_REFRESH_" + channel_key.replace("-", "_")


def collect_channel(ch: dict, env: dict, today: datetime, *, opener: Callable[..., Any] | None = None, days: int = 35) -> dict:
    key, expected = ch["channel_key"], ch.get("youtube_channel_id", "")
    refresh = env.get(secret_name(key), "")
    if not refresh or not env.get("YT_ANALYTICS_CLIENT_ID") or not env.get("YT_ANALYTICS_CLIENT_SECRET"):
        return {"status": "NOT_AUTHORIZED", "secret": secret_name(key)}
    kw = {"opener": opener} if opener else {}
    try:
        token = refresh_access_token(client_id=env["YT_ANALYTICS_CLIENT_ID"], client_secret=env["YT_ANALYTICS_CLIENT_SECRET"], refresh_token=refresh, **kw)
        ensure_authorized_channel(_authorized_channel(token, **kw), expected)
        q = urllib.parse.urlencode({"ids": "channel==MINE", "startDate": (today - timedelta(days=days)).strftime("%Y-%m-%d"),
                                    "endDate": today.strftime("%Y-%m-%d"), "metrics": METRICS, "dimensions": "video",
                                    "sort": "-views", "maxResults": 200})
        payload = _json_request(f"{YOUTUBE_ANALYTICS_API}?{q}", access_token=token, **kw)
    except Exception as exc:  # noqa: BLE001 (isolate the channel; message never contains the token)
        msg = str(exc)
        if isinstance(exc, urllib.error.HTTPError):               # Google puts the reason (e.g. invalid_grant) in the body
            try:
                msg += " " + exc.read().decode("utf-8", errors="replace")[:300]
            except Exception:  # noqa: BLE001
                pass
        status = ("AUTH_EXPIRED" if "invalid_grant" in msg else "SCOPE_MISSING" if "ANALYTICS_AUTH_REQUIRED" in msg
                  else "WRONG_CHANNEL" if "channel mismatch" in msg else "ERROR")
        return {"status": status, "error": msg[:300]}
    cols = _column_names(payload)
    videos = {}
    for row in payload.get("rows") or []:
        rec = dict(zip(cols, row))
        vid = rec.pop("video", None)
        if vid:
            videos[vid] = rec
    return {"status": "OK", "window_days": days, "videos": videos}


def collect(registry: dict, env: dict, now: datetime | None = None, **kw) -> dict:
    now = now or datetime.now(UTC)
    return {"schema": 1, "collected_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "metrics": METRICS.split(","),
            "note": "YouTube Analytics data is delayed by up to about 2 days; values are cumulative over the window.",
            "channels": {c["channel_key"]: collect_channel(c, env, now, **kw) for c in registry["channels"]}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--registry", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = collect(json.loads(Path(a.registry).read_text()), dict(os.environ))
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v["status"] for k, v in out["channels"].items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
