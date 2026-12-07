"""Per-channel monetization dashboard and rolling YouTube Partner Program eligibility tracker (directive section 6).

Inputs (all on the omega-ledger branch, all read-only): publish_ledger.json (verified uploads), analytics.json (public
feed samples) and youtube_analytics.json (owner-authorized YouTube Analytics, including the channel totals, 90-day
window, engaged views and retention curves that analytics_collect adds).

Rules:
- A value that was not retrieved is UNKNOWN, never 0.
- Public-feed views are never used as qualified views. YPP counts qualified (engaged) Shorts-feed views; the closest API
  figure is engagedViews, shown separately and labelled. YouTube Studio > Earn remains the authority.
- Shorts-feed watch time never counts toward the long-form watch-hours path, so that path is UNKNOWN unless long-form
  watch hours are measured.
- Realized revenue needs the monetary scope (not requested; no channel is in YPP), so it is UNKNOWN until a channel
  joins YPP and the owner adds that scope.

Thresholds (YouTube Help 72851 and 13429240, checked 2026-12-04):
  Expanded YPP: 500 subscribers + 3 public uploads in 90 days + (3M qualified Shorts views in 90 days or 3,000 long-form watch hours in 12 months)
  Full YPP:     1,000 subscribers + (10M qualified Shorts views in 90 days or 4,000 long-form watch hours in 12 months)
  From 2027-02-01 a share of the Shorts Creator Pool also needs 10M qualified Shorts views in the last 90 days, each month
  (YouTube Help 12504220, checked 2026-12-04). YouTube Help 72851: updated YPP terms start 2027-02-01; a channel already in
  YPP must accept them in YouTube Studio by 2027-01-31 to keep full monetization (none of the six is in YPP today).

  PYTHONPATH=src python -m cimos_control.channel_dashboard --publish P --analytics A --youtube Y --out-md omega-one/CHANNEL_DASHBOARD.md --out-json omega-one/channel_dashboard.json
"""
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

CHANNELS = ("DAAS-LUXURY", "DAAS-TECH", "DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS", "DAAS-FACTS")
TIERS = {"expanded": {"subs": 500, "uploads_90d": 3, "shorts_views_90d": 3_000_000, "watch_hours_12m": 3_000},
         "full": {"subs": 1_000, "uploads_90d": 0, "shorts_views_90d": 10_000_000, "watch_hours_12m": 4_000}}
U = "UNKNOWN"
LIVE_STATES = ("CONFIRMED", "PUBLISHED")


def _pct(have, need):
    if have is None:
        return None
    return round(min(100.0, 100.0 * have / need), 1) if need else 100.0


def _parse(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def channel_row(key: str, publish: dict, analytics: dict, youtube: dict, now: datetime) -> dict:
    items = [it for it in publish.get("items", {}).values() if it.get("channel_key") == key]
    live = [it for it in items if it.get("state") in LIVE_STATES and it.get("youtube_video_id")]
    cutoff = now - timedelta(days=90)
    up90 = [it for it in live if (_parse(it.get("due_at")) or now) >= cutoff]
    feed = [v for v in analytics.get("videos", {}).values() if v.get("channel_key") == key]
    feed_views = sum(((v.get("samples") or [{}])[-1].get("views") or 0) for v in feed) if feed else None
    ch = (youtube.get("channels") or {}).get(key, {})
    ok = ch.get("status") == "OK"
    tot = (ch.get("channel_totals") or {}).get("values", {}) if ok and (ch.get("channel_totals") or {}).get("status") == "OK" else {}
    w90 = (ch.get("window_90d") or {}).get("values", {}) if ok and (ch.get("window_90d") or {}).get("status") == "OK" else {}
    eng = (ch.get("engaged_90d") or {}).get("values", {}) if ok and (ch.get("engaged_90d") or {}).get("status") == "OK" else {}
    subs = tot.get("subscriberCount")
    views90 = w90.get("views")
    engaged = eng.get("engagedViews")
    gained, lost = w90.get("subscribersGained"), w90.get("subscribersLost")
    row = {
        "channel": key, "analytics_status": ch.get("status", "NOT_COLLECTED"),
        "verified_uploads_total": len(live), "verified_uploads_90d": len(up90),
        "subscribers": subs, "net_subscribers_90d": (gained - lost) if gained is not None and lost is not None else None,
        "views_90d_all": views90, "engaged_views_90d": engaged,
        "watch_hours_90d_all_formats": round(w90["estimatedMinutesWatched"] / 60, 1) if w90.get("estimatedMinutesWatched") is not None else None,
        "long_form_watch_hours_12m": None,   # not separable from Shorts-feed time with the current queries: UNKNOWN by rule
        "avg_view_duration_s": w90.get("averageViewDuration"), "avg_pct_viewed": w90.get("averageViewPercentage"),
        "likes_90d": w90.get("likes"), "comments_90d": w90.get("comments"), "shares_90d": w90.get("shares"),
        "subscriber_conversion_pct": round(100 * gained / views90, 3) if gained is not None and views90 else None,
        "viewed_vs_swiped": None, "impressions_ctr": None, "returning_viewers": None,   # YouTube Studio only; not in the Analytics API
        "public_feed_views_latest15": feed_views, "realized_revenue_usd": None,
    }
    for tier, req in TIERS.items():
        gaps, parts = {}, {}
        parts["subs"] = _pct(subs, req["subs"]); gaps["subs"] = None if subs is None else max(0, req["subs"] - subs)
        if req["uploads_90d"]:
            parts["uploads"] = _pct(len(up90), req["uploads_90d"]); gaps["uploads"] = max(0, req["uploads_90d"] - len(up90))
        parts["shorts_views"] = _pct(engaged, req["shorts_views_90d"])
        gaps["shorts_views"] = None if engaged is None else max(0, req["shorts_views_90d"] - engaged)
        known = [v for v in parts.values() if v is not None]
        # overall = the binding constraint (lowest requirement); UNKNOWN while any required part is unmeasured
        row[f"{tier}_ypp_pct"] = min(known) if len(known) == len(parts) else None
        row[f"{tier}_ypp_parts_pct"] = parts
        row[f"{tier}_ypp_gap"] = gaps
    return row


def build(publish: dict, analytics: dict, youtube: dict | None, now: datetime | None = None) -> dict:
    now = now or datetime.now(UTC)
    rows = [channel_row(k, publish, analytics, youtube or {}, now) for k in CHANNELS]
    return {"schema": 1, "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "thresholds": TIERS,
            "thresholds_checked": "2026-12-04 (YouTube Help 72851, 13429240)", "channels": rows}


def drop_off(curve: dict) -> dict | None:
    """From an audienceWatchRatio curve: share still watching at ~5 %, 25 %, 50 %, 90 % of the video and the steepest drop."""
    cols, rows = curve.get("columns") or [], curve.get("rows") or []
    if curve.get("status") != "OK" or "elapsedVideoTimeRatio" not in cols or "audienceWatchRatio" not in cols or len(rows) < 3:
        return None
    x, y = cols.index("elapsedVideoTimeRatio"), cols.index("audienceWatchRatio")
    pts = sorted((float(r[x]), float(r[y])) for r in rows)

    def at(p):
        return round(min(pts, key=lambda q: abs(q[0] - p))[1], 3)
    drops = [(pts[i][0], pts[i - 1][1] - pts[i][1]) for i in range(1, len(pts))]
    worst = max(drops, key=lambda d: d[1])
    res = {"at_5pct": at(0.05), "at_25pct": at(0.25), "at_50pct": at(0.5), "at_90pct": at(0.9),
           "steepest_drop_at": round(worst[0], 2), "steepest_drop": round(worst[1], 3)}
    return {**res, "diagnosis": diagnose(res)}


def diagnose(r: dict) -> str:
    """Curve shape label (from the retention-graph patterns in AgriciDaniel/claude-youtube, MIT). Heuristic and UNCALIBRATED:
    a label points the next batch at a fix to test, never a conclusion. Shorts watch ratio can exceed 1.0 when viewers replay."""
    if r["at_90pct"] >= 1.0:
        return "LOOPING (replays: keep the ending's callback)"
    if r["at_25pct"] < 0.5 or (r["steepest_drop_at"] <= 0.15 and r["steepest_drop"] >= 0.2):
        return "HOOK_CLIFF (rebuild the first sentence and scene 1)"
    if 0.35 <= r["steepest_drop_at"] <= 0.65 and r["steepest_drop"] >= 0.1:
        return "MID_VALLEY (pacing: add a visual change or reorder at the dip)"
    return "STEADY_DECLINE (normal; optimize pacing)"


def _f(v, suffix=""):
    return U if v is None else f"{v:,}{suffix}" if isinstance(v, int) else f"{v}{suffix}"


def report_md(d: dict, youtube: dict | None) -> str:
    L = [f"# OMEGA channel monetization dashboard", "",
         f"Generated {d['generated_at']} by `cimos_control.channel_dashboard` from the ledger. UNKNOWN = not retrieved (never 0). "
         "Public-feed views are not qualified views. YouTube Studio > Earn is the authority on eligibility.", "",
         "Percentages, gaps, conversion rates and drop-off labels are OMEGA calculations, not YouTube metrics "
         "(YouTube API Developer Policies III.E.4.h). Raw values are YouTube Analytics data, refreshed daily.", "",
         "## YPP eligibility (rolling)", "",
         "| Channel | Verified uploads (90 d) | Subscribers | Engaged views 90 d | Expanded YPP | Gap to Expanded | Full YPP |",
         "|---|---|---|---|---|---|---|"]
    for r in d["channels"]:
        g = r["expanded_ypp_gap"]
        gap = "; ".join(f"{k} {_f(v)}" for k, v in g.items() if v) or ("met" if r["expanded_ypp_pct"] == 100 else U)
        L.append(f"| {r['channel']} | {r['verified_uploads_total']} ({r['verified_uploads_90d']}) | {_f(r['subscribers'])} | {_f(r['engaged_views_90d'])} | "
                 f"{_f(r['expanded_ypp_pct'], '%')} | {gap} | {_f(r['full_ypp_pct'], '%')} |")
    L += ["", "## Audience (90 days, YouTube Analytics)", "",
          "| Channel | Analytics | Views (all) | Watch h (all formats) | Avg view s | Avg % viewed | Net subs | Sub conv. % | Likes | Comments | Shares | Public-feed views (latest 15) | Revenue |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in d["channels"]:
        L.append(f"| {r['channel']} | {r['analytics_status']} | {_f(r['views_90d_all'])} | {_f(r['watch_hours_90d_all_formats'])} | {_f(r['avg_view_duration_s'])} | "
                 f"{_f(r['avg_pct_viewed'])} | {_f(r['net_subscribers_90d'])} | {_f(r['subscriber_conversion_pct'])} | {_f(r['likes_90d'])} | {_f(r['comments_90d'])} | "
                 f"{_f(r['shares_90d'])} | {_f(r['public_feed_views_latest15'])} | {_f(r['realized_revenue_usd'])} |")
    L += ["", "Viewed vs swiped away, impressions/CTR and returning viewers are YouTube Studio metrics with no Analytics API "
          "equivalent for Shorts; they stay UNKNOWN here (ChatGPT can export them from Studio).", ""]
    curves = []
    for key, ch in ((youtube or {}).get("channels") or {}).items():
        for vid, c in (ch.get("retention_curves") or {}).items():
            dd = drop_off(c)
            if dd:
                curves.append((key, vid, dd))
    L += ["## Drop-off (retention curves, most-viewed videos)", ""]
    if curves:
        L += ["| Channel | Video | Watching at 5% | 25% | 50% | 90% | Steepest drop at | Shape (heuristic) |", "|---|---|---|---|---|---|---|---|"]
        L += [f"| {k} | {v} | {d['at_5pct']} | {d['at_25pct']} | {d['at_50pct']} | {d['at_90pct']} | {int(d['steepest_drop_at'] * 100)}% (-{d['steepest_drop']}) | {d['diagnosis']} |" for k, v, d in curves]
    else:
        L.append("UNKNOWN until the owner completes `omega-one/YOUTUBE_ANALYTICS_SETUP.md` (read-only OAuth).")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", required=True); ap.add_argument("--analytics", required=True); ap.add_argument("--youtube")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    a = ap.parse_args(argv)
    yt = json.loads(Path(a.youtube).read_text()) if a.youtube and Path(a.youtube).is_file() else None
    d = build(json.loads(Path(a.publish).read_text()), json.loads(Path(a.analytics).read_text()), yt)
    if a.out_json:
        Path(a.out_json).write_text(json.dumps(d, indent=1) + "\n")
    md = report_md(d, yt)
    if a.out_md:
        Path(a.out_md).write_text(md)
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
