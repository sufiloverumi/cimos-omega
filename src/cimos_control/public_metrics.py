"""Read-only public YouTube metrics from each channel's RSS feed. No credential, no quota, no cost.

The feed (youtube.com/feeds/videos.xml?channel_id=...) lists a channel's latest 15 uploads with the public view count
and like count. Snapshots accumulate in omega-ledger/analytics.json so the system can measure growth at 24 h, 72 h and 7 d
after publication and rank topics by measured performance. Retention, CTR, watch time and subscribers need the OAuth
Analytics API (youtube_analytics.py); they stay UNKNOWN here, never estimated.

CLI:  python -m cimos_control.public_metrics collect --registry R --publish P --out analytics.json
      python -m cimos_control.public_metrics report  --analytics analytics.json
"""
from __future__ import annotations

import argparse
import json
import statistics
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
UA = "cimos-omega-metrics/1.0 (+https://github.com/sufiloverumi/cimos-omega)"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}
MAX_SAMPLES = 60          # per video; at 8 cycles/day that is about a week of every-3h samples
WINDOWS_H = (24, 72, 168)
MILESTONE_TOLERANCE_H = 12  # a milestone is only recorded from a sample taken within 12 h after it; later = UNKNOWN


def _iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_t(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def parse_feed(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    out = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", default="", namespaces=NS).strip()
        if not vid:
            continue
        stats = e.find("media:group/media:community/media:statistics", NS)
        rating = e.find("media:group/media:community/media:starRating", NS)
        views = int(stats.get("views")) if stats is not None and (stats.get("views") or "").isdigit() else None
        likes = int(rating.get("count")) if rating is not None and (rating.get("count") or "").isdigit() else None
        out.append({"video_id": vid, "title": e.findtext("a:title", default="", namespaces=NS),
                    "published": e.findtext("a:published", default="", namespaces=NS), "views": views, "likes": likes})
    return out


def _fetch(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:   # noqa: S310 (fixed https host)
        return r.read().decode("utf-8")


def content_ids_by_video(publish: dict) -> dict[str, str]:
    return {x["youtube_video_id"]: x.get("content_id", "") for x in publish.get("items", {}).values()
            if x.get("youtube_video_id")}


def collect(analytics: dict, registry: dict, publish: dict, now: datetime, fetch=_fetch) -> dict:
    """Merge one snapshot per channel into `analytics` (mutated and returned). A failing channel never blocks others."""
    analytics.setdefault("schema", 1)
    videos, channels = analytics.setdefault("videos", {}), analytics.setdefault("channels", {})
    cids, at = content_ids_by_video(publish), _iso(now)
    for c in registry["channels"]:
        key, yid = c["channel_key"], c.get("youtube_channel_id")
        if not yid:
            continue
        try:
            entries = parse_feed(fetch(FEED.format(yid)))
        except Exception as exc:  # noqa: BLE001 - recorded, never raised
            channels[key] = {**channels.get(key, {}), "last_error": f"{type(exc).__name__}: {str(exc)[:200]}", "error_at": at}
            continue
        channels[key] = {"youtube_channel_id": yid, "last_fetch": at, "feed_videos": len(entries)}
        for v in entries:
            rec = videos.setdefault(v["video_id"], {"channel_key": key, "samples": []})
            rec.update(title=v["title"], published=v["published"], channel_key=key)
            if cids.get(v["video_id"]):
                rec["content_id"] = cids[v["video_id"]]
            if v["views"] is not None:
                rec["samples"] = (rec["samples"] + [{"at": at, "views": v["views"], "likes": v["likes"]}])[-MAX_SAMPLES:]
                if v["published"]:
                    age_h = (now - _parse_t(v["published"])).total_seconds() / 3600
                    for h in WINDOWS_H:   # freeze each milestone at the first sample past it; trimming never loses it
                        if h <= age_h < h + MILESTONE_TOLERANCE_H and str(h) not in rec.setdefault("milestones", {}):
                            rec["milestones"][str(h)] = {"views": v["views"], "likes": v["likes"], "at": at}
    for rec in videos.values():   # drop any milestone not observed within tolerance (repairs data from earlier versions)
        if rec.get("published") and rec.get("milestones"):
            t0 = _parse_t(rec["published"])
            rec["milestones"] = {h: m for h, m in rec["milestones"].items()
                                 if int(h) <= (_parse_t(m["at"]) - t0).total_seconds() / 3600 < int(h) + MILESTONE_TOLERANCE_H}
    analytics["updated"] = at
    return analytics


def views_at(rec: dict, hours: int) -> int | None:
    """Views at the first sample taken at or after `hours` since publication (None until that age is reached)."""
    frozen = rec.get("milestones", {}).get(str(hours))
    if frozen:
        return frozen["views"]
    if not rec.get("published"):
        return None
    t0 = _parse_t(rec["published"])
    for s in rec.get("samples", []):
        age = (_parse_t(s["at"]) - t0).total_seconds() / 3600
        if hours <= age < hours + MILESTONE_TOLERANCE_H:
            return s["views"]
    return None   # never observed close enough to the milestone: UNKNOWN, not today's count


def summary(analytics: dict) -> dict:
    out = {}
    for vid, rec in analytics.get("videos", {}).items():
        ch = out.setdefault(rec["channel_key"], {"videos": 0, "latest_views": 0, "omega_videos": 0, "by_window": {}})
        ch["videos"] += 1
        ch["omega_videos"] += 1 if rec.get("content_id") else 0
        ch["latest_views"] += rec["samples"][-1]["views"] if rec.get("samples") else 0
        for h in WINDOWS_H:
            v = views_at(rec, h)
            if v is not None:
                ch["by_window"].setdefault(str(h), []).append(v)
    for ch in out.values():
        ch["median_views"] = {h: statistics.median(vs) for h, vs in ch.pop("by_window").items()}
    return out


def top(analytics: dict, hours: int = 72, n: int = 5) -> list[dict]:
    rows = [{"video_id": vid, "channel_key": r["channel_key"], "content_id": r.get("content_id", ""), "title": r.get("title", ""),
             "views": views_at(r, hours)} for vid, r in analytics.get("videos", {}).items()]
    return sorted([r for r in rows if r["views"] is not None], key=lambda r: -r["views"])[:n]


def report(analytics: dict) -> str:
    lines = [f"Public metrics (RSS, read-only), updated {analytics.get('updated', 'UNKNOWN')}", "",
             "| Channel | Feed videos | OMEGA videos | Latest total views | Median views 24h / 72h / 7d | Feed status |",
             "|---|---|---|---|---|---|"]
    s, chans = summary(analytics), analytics.get("channels", {})
    for key in sorted(set(s) | set(chans)):
        c, st = s.get(key, {}), chans.get(key, {})
        med = " / ".join(str(c.get("median_views", {}).get(str(h), "UNKNOWN")) for h in WINDOWS_H)
        status = "ok" if st.get("last_fetch") and not st.get("last_error") else st.get("last_error", "UNKNOWN")
        lines.append(f"| {key} | {c.get('videos', 0)} | {c.get('omega_videos', 0)} | {c.get('latest_views', 0)} | {med} | {status} |")
    t = top(analytics)
    if t:
        lines += ["", "Top videos by views at 72 h:"] + [f"- {r['channel_key']} {r['content_id'] or r['video_id']}: {r['views']} ({r['title'][:60]})" for r in t]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--registry", required=True)
    c.add_argument("--publish", required=True)
    c.add_argument("--out", required=True)
    r = sub.add_parser("report")
    r.add_argument("--analytics", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "collect":
        p = Path(a.out)
        cur = json.loads(p.read_text()) if p.is_file() else {}
        new = collect(cur, json.loads(Path(a.registry).read_text()), json.loads(Path(a.publish).read_text()),
                      datetime.now(timezone.utc))
        p.write_text(json.dumps(new, indent=1, sort_keys=True) + "\n")
        print(json.dumps(new["channels"], indent=1))
    else:
        print(report(json.loads(Path(a.analytics).read_text())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
