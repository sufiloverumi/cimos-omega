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

from .youtube_analytics import YOUTUBE_ANALYTICS_API, YOUTUBE_DATA_API, _authorized_channel, _column_names, _json_request
from . import oauth_diagnostics as od
from .youtube_direct import ensure_authorized_channel

METRICS = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares"
CHANNEL_90D = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,comments,shares"
RETENTION_VIDEOS = 6           # per channel and run: the most-viewed videos get a drop-off curve (free quota, bounded)
SCOPES = ("https://www.googleapis.com/auth/yt-analytics.readonly", "https://www.googleapis.com/auth/youtube.readonly")


def secret_name(channel_key: str) -> str:
    return "YT_ANALYTICS_REFRESH_" + channel_key.replace("-", "_")


def collect_channel(ch: dict, env: dict, today: datetime, *, opener: Callable[..., Any] | None = None, days: int = 35) -> dict:
    key, expected = ch["channel_key"], ch.get("youtube_channel_id", "")
    refresh = od.clean(env.get(secret_name(key), ""))        # paste artifacts (spaces, quotes, newlines) are stripped
    cid, csec = od.clean(env.get("YT_ANALYTICS_CLIENT_ID")), od.clean(env.get("YT_ANALYTICS_CLIENT_SECRET"))
    if not refresh or not cid or not csec:
        return {"status": "NOT_AUTHORIZED", "secret": secret_name(key)}
    kw = {"opener": opener} if opener else {}
    ex = od.exchange(cid, csec, refresh, **kw)
    if ex["status"] != "OK":                                  # precise cause + the one fix, never the credential
        return {"status": ex["status"], "secret": secret_name(key), "error": ex.get("error", ""),
                **({"missing_scopes": ex["missing_scopes"]} if ex.get("missing_scopes") else {}), "fix": od.FIX.get(ex["status"], "")}
    token = ex["access_token"]
    try:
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
        status = ("TOKEN_REVOKED_OR_EXPIRED" if "invalid_grant" in msg else "SCOPE_MISSING" if "ANALYTICS_AUTH_REQUIRED" in msg
                  else "WRONG_CHANNEL" if "channel mismatch" in msg else "ERROR")
        return {"status": status, "error": msg[:300]}
    cols = _column_names(payload)
    videos = {}
    for row in payload.get("rows") or []:
        rec = dict(zip(cols, row))
        vid = rec.pop("video", None)
        if vid:
            videos[vid] = rec
    out = {"status": "OK", "window_days": days, "videos": videos}
    # Dashboard and drop-off extras. Each is isolated: a failure is recorded on that extra only, never on the channel.
    q90 = {"ids": "channel==MINE", "startDate": (today - timedelta(days=90)).strftime("%Y-%m-%d"), "endDate": today.strftime("%Y-%m-%d")}
    out["channel_totals"] = _extra(lambda: _channel_totals(token, **kw))
    out["window_90d"] = _extra(lambda: _single_row(_json_request(f"{YOUTUBE_ANALYTICS_API}?{urllib.parse.urlencode({**q90, 'metrics': CHANNEL_90D})}", access_token=token, **kw)))
    # engaged views are the closest API figure to YPP "qualified Shorts views"; asked separately so an unsupported metric cannot hide the rest
    out["engaged_90d"] = _extra(lambda: _single_row(_json_request(f"{YOUTUBE_ANALYTICS_API}?{urllib.parse.urlencode({**q90, 'metrics': 'engagedViews'})}", access_token=token, **kw)))
    # daily channel series (Community effect: post days vs other days; subscriber growth; returning-viewer proxy)
    q28 = {"ids": "channel==MINE", "startDate": (today - timedelta(days=28)).strftime("%Y-%m-%d"), "endDate": today.strftime("%Y-%m-%d"),
           "metrics": "views,estimatedMinutesWatched,subscribersGained,subscribersLost,likes,comments,shares", "dimensions": "day"}
    out["daily_28d"] = _extra(lambda: _rows(_json_request(f"{YOUTUBE_ANALYTICS_API}?{urllib.parse.urlencode(q28)}", access_token=token, **kw)))
    # distribution diagnostics (read-only): where views come from (SHORTS feed vs channel pages, search, external) and how
    # YouTube classifies the uploads (SHORTS vs VIDEO_ON_DEMAND). Zero SHORTS-feed views = the feed is not testing us.
    for name, dim, start in (("traffic_28d", "insightTrafficSourceType", 28), ("traffic_7d", "insightTrafficSourceType", 7),
                             ("content_type_28d", "creatorContentType", 28)):
        qd = {"ids": "channel==MINE", "startDate": (today - timedelta(days=start)).strftime("%Y-%m-%d"),
              "endDate": today.strftime("%Y-%m-%d"), "metrics": "views,estimatedMinutesWatched", "dimensions": dim}
        out[name] = _extra(lambda qd=qd: _rows(_json_request(f"{YOUTUBE_ANALYTICS_API}?{urllib.parse.urlencode(qd)}", access_token=token, **kw)))
    # Community posts API watch (read-only): daily evidence of whether YouTube's posts resource is open to OUR Google
    # Cloud project. 404 "Method not found" or 403 = pilot-gated (not a launch partner). 200 = available: owner decision.
    out["community_api_probe"] = {host: _extra(lambda host=host: _probe_posts(host, token, expected, **kw))
                                  for host in ("https://www.googleapis.com", "https://youtube.googleapis.com")}
    out["retention_curves"] = {}
    for vid in list(videos)[:RETENTION_VIDEOS]:          # videos are sorted by views, most-viewed first
        q = {"ids": "channel==MINE", "startDate": (today - timedelta(days=days)).strftime("%Y-%m-%d"), "endDate": today.strftime("%Y-%m-%d"),
             "metrics": "audienceWatchRatio,relativeRetentionPerformance", "dimensions": "elapsedVideoTimeRatio", "filters": f"video=={vid}"}
        out["retention_curves"][vid] = _extra(lambda q=q: _rows(_json_request(f"{YOUTUBE_ANALYTICS_API}?{urllib.parse.urlencode(q)}", access_token=token, **kw)))
    return out


def _probe_posts(host: str, token: str, channel_id: str, **kw) -> dict:
    url = f"{host}/youtube/v3/posts?{urllib.parse.urlencode({'part': 'snippet', 'channelId': channel_id, 'maxResults': 1})}"
    try:
        body = _json_request(url, access_token=token, **kw)
        return {"available": True, "items": len(body.get("items") or [])}
    except Exception as exc:  # noqa: BLE001  (the error text is Google's, never a credential)
        msg = str(exc)
        code = next((c for c in ("404", "403", "400", "401") if c in msg), "other")
        return {"available": False, "http": code, "detail": msg[:160]}


def community_api_status(channels: dict) -> str:
    """AVAILABLE if any channel's probe saw the posts resource, NOT_AVAILABLE if all probes were refused, else UNKNOWN."""
    seen = [p for ch in channels.values() for p in (ch.get("community_api_probe") or {}).values() if p.get("status") == "OK"]
    if any(p.get("available") for p in seen):
        return "AVAILABLE"
    return "NOT_AVAILABLE" if seen else "UNKNOWN"


def _extra(fn) -> dict:
    try:
        return {"status": "OK", **fn()}
    except Exception as exc:  # noqa: BLE001
        return {"status": "ERROR", "error": str(exc)[:200]}


def _rows(payload: dict) -> dict:
    return {"columns": _column_names(payload), "rows": payload.get("rows") or []}


def _single_row(payload: dict) -> dict:
    cols, rows = _column_names(payload), payload.get("rows") or []
    return {"values": dict(zip(cols, rows[0])) if rows else {}}


def _channel_totals(token: str, **kw) -> dict:
    q = urllib.parse.urlencode({"part": "statistics", "mine": "true"})
    items = _json_request(f"{YOUTUBE_DATA_API}/channels?{q}", access_token=token, **kw).get("items") or []
    st = (items[0].get("statistics") or {}) if items else {}
    return {"values": {"subscriberCount": None if st.get("hiddenSubscriberCount") else _int(st.get("subscriberCount")),
                       "viewCount": _int(st.get("viewCount")), "videoCount": _int(st.get("videoCount"))}}


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def collect(registry: dict, env: dict, now: datetime | None = None, **kw) -> dict:
    now = now or datetime.now(UTC)
    channels = {c["channel_key"]: collect_channel(c, env, now, **kw) for c in registry["channels"]}
    for ch in channels.values():
        if ch.get("status") == "WRONG_CHANNEL":
            ch["fix"] = od.FIX["WRONG_CHANNEL"]
    diag = od.credential_report(env, {c["channel_key"]: secret_name(c["channel_key"]) for c in registry["channels"]})
    if any(ch.get("status") != "OK" for ch in channels.values()) and diag["client_id"]["cleaned_length"]:
        diag["client_probe"] = od.probe_client(od.clean(env.get("YT_ANALYTICS_CLIENT_ID")), od.clean(env.get("YT_ANALYTICS_CLIENT_SECRET")), **kw)
    ok = sum(ch.get("status") == "OK" for ch in channels.values())
    return {"schema": 1, "collected_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "metrics": METRICS.split(","),
            "note": "YouTube Analytics data is delayed by up to about 2 days; values are cumulative over the window.",
            "authenticated": f"{ok}/{len(channels)}", "community_api": community_api_status(channels),
            "channels": channels, "diagnostics": diag}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--registry", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = collect(json.loads(Path(a.registry).read_text()), dict(os.environ))
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"authenticated": out["authenticated"], "community_api": out["community_api"], **{k: v["status"] for k, v in out["channels"].items()},
                      "client_probe": out["diagnostics"].get("client_probe", "not run")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
