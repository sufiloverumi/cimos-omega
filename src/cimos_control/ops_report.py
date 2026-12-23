"""One consolidated operations report (REPORT.md on omega-ledger), rebuilt deterministically on every ledger push.

Inputs are the authoritative ledgers plus the derived views already on omega-ledger: no network calls, no AI.
It answers the owner's and the operator's questions in one place: what published, what is next, inventory, exceptions,
audience, cost. Unknown values are printed as UNKNOWN, never as zero.

CLI: python -m cimos_control.ops_report --production P --publish Q --registry R [--analytics A] [--manifest M ...] --out REPORT.md
"""
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import ops_state, render_request
from . import public_metrics as pm
from . import publish_ledger as pl
from .title_style import plain

PT = ZoneInfo("America/Los_Angeles")
OVERDUE_H = 2


def _t(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        return None


def _pt(t: datetime) -> str:
    return t.astimezone(PT).strftime("%a %b %d %H:%M PT")


def already_public(items: list[dict], released: dict, publish: dict, analytics: dict | None) -> dict[str, str]:
    """content_id -> video id for overdue/quarantined items whose exact released title is on the SAME channel's public feed
    exactly once, on a video no ledger item holds, published after the slot. Report only: the ledger state is not changed."""
    held = {i.get("youtube_video_id") for i in publish.get("items", {}).values() if i.get("youtube_video_id")}
    out: dict[str, str] = {}
    for i in items:
        title, due = plain(released.get(i.get("content_id"), {}).get("title")), _t(i.get("due_at"))
        hits = [v for v, r in ((analytics or {}).get("videos") or {}).items()
                if title and due and v not in held and r.get("channel_key") == i["channel_key"]
                and plain(r.get("title")) == title and (_t(r.get("published")) or due - timedelta(days=1)) >= due]
        if len(hits) == 1:
            out[i["content_id"]] = hits[0]
    return out


def build(production: dict, publish: dict, registry: dict, now: datetime, analytics: dict | None = None,
          manifests: list[dict] | None = None) -> dict:
    items = [i for i in publish.get("items", {}).values() if i.get("channel_key")]
    chans = [c["channel_key"] for c in registry["channels"]]
    confirmed = [i for i in items if i.get("state") == "CONFIRMED"]
    scheduled = [i for i in items if i.get("state") == "SUBMITTED" and _t(i.get("due_at"))]
    upcoming = sorted((i for i in scheduled if _t(i["due_at"]) > now), key=lambda i: i["due_at"])
    overdue = [i for i in scheduled if _t(i["due_at"]) <= now - timedelta(hours=OVERDUE_H)]
    pending = [i for i in scheduled if now - timedelta(hours=OVERDUE_H) < _t(i["due_at"]) <= now]
    quarantined = [i for i in items if i.get("state") == "QUARANTINED"]
    free = ops_state.free_slots(registry, publish, now, hours=48)
    produced = production.get("produced", {})
    planned = {x["content_id"]: x.get("channel_key") for m in (manifests or []) for x in m.get("items", [])}
    scripts_left = {c: sum(1 for cid, ch in planned.items() if ch == c and cid not in produced) for c in chans}
    released = production.get("released", {})
    unscheduled = {c: sum(1 for cid, r in released.items() if r.get("channel_key", "") == c
                          and not any(i.get("content_id") == cid and i.get("state") in ("SUBMITTED", "CONFIRMED", "INTENT")
                                      for i in items)) for c in chans}
    inventory = render_request.inventory_by_channel(production, publish, now)   # same count AUTO fills toward its target
    live = already_public(overdue + quarantined, released, publish, analytics)
    per = {}
    for c in chans:
        up = [i for i in upcoming if i["channel_key"] == c]
        last = max((_t(i["due_at"]) for i in up), default=None)
        per[c] = {"published": sum(1 for i in confirmed if i["channel_key"] == c), "scheduled_ahead": len(up),
                  "covered_until": _pt(last) if last else "NONE", "free_slots_48h": len(free.get(c, [])),
                  "unrendered_scripts": scripts_left[c], "released_unscheduled": unscheduled[c],
                  "publish_ready": inventory.get(c, 0)}
    active = [c for c in chans if c not in render_request.PRODUCTION_PAUSED]      # a paused channel running dry is intended
    low_s, low_i = sum(scripts_left[c] for c in active), sum(per[c]["publish_ready"] for c in active)
    aud = pm.summary(analytics) if analytics else {}
    exceptions = ([f"OVERDUE {i['content_id']} ({i['channel_key']}) due {_pt(_t(i['due_at']))}: no YouTube ID after {OVERDUE_H} h"
                   for i in overdue if i.get("content_id") not in live]
                  + [f"OWNER DECISION: QUARANTINED {i.get('content_id')} ({i['channel_key']}): {i.get('reason', 'see ledger')}"
                     + (f" (Buffer: {i['buffer_error']})" if i.get("buffer_error") else "") for i in quarantined if i.get("content_id") not in live]
                  + [f"EMPTY SLOTS {c}: {per[c]['free_slots_48h']} free in next 48 h" for c in active if per[c]["free_slots_48h"]]
                  + [f"LOW SCRIPTS: {low_s} unrendered scripts left (< {2 * len(active)})"] * (low_s < 2 * len(active))
                  + [f"LOW INVENTORY: {low_i} publish-ready videos (< {4 * len(active)}, half the target)"] * (low_i < 4 * len(active))
                  + [f"METRICS FEED {k}: {v['last_error']}" for k, v in (analytics or {}).get("channels", {}).items() if v.get("last_error")])
    recent = sorted((i for i in confirmed if _t(i.get("due_at")) and _t(i["due_at"]) > now - timedelta(hours=24)),
                    key=lambda i: i["due_at"])
    return {"generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "per_channel": per, "published_total": len(confirmed),
            "published_24h": [{"content_id": i.get("content_id"), "channel_key": i["channel_key"], "at": _pt(_t(i["due_at"])),
                               "youtube_video_id": i.get("youtube_video_id")} for i in recent],
            "next_24h": [{"content_id": i.get("content_id"), "channel_key": i["channel_key"], "at": _pt(_t(i["due_at"]))}
                         for i in upcoming if _t(i["due_at"]) <= now + timedelta(hours=24)],
            "awaiting_confirmation": [i.get("content_id") for i in pending], "exceptions": exceptions, "already_public": live,
            "audience": {c: aud.get(c, {}).get("latest_views", "UNKNOWN") for c in chans},
            "metrics_updated": (analytics or {}).get("updated", "UNKNOWN"), "usage": production.get("usage")}


def cost_line(u: dict | None) -> str:
    """T23: measured GitHub Actions minutes (from the render resolver, all workflows, billed rounding). R2 storage and
    the Buffer/Make plan fees are not measured by the repository, so they are UNKNOWN, never 0."""
    mins = "UNKNOWN"
    if isinstance(u, dict) and isinstance(u.get("actions_minutes_used"), int):
        mins = (f"{u['actions_minutes_used']} min in {u.get('month', 'UNKNOWN')} (measured {u.get('measured_at', 'UNKNOWN')}, "
                f"resolver cap {u.get('budget_minutes', 'UNKNOWN')}; $0 billed on a public repo)")
    return f"- Cost ledger: Actions {mins}; R2 storage UNKNOWN (not measured); Buffer/Make plan fees UNKNOWN (outside the repo)."


def render(r: dict) -> str:
    L = [f"# OMEGA ONE operations report", f"Generated {r['generated_at']} (deterministic, from omega-ledger). "
         f"Verified publications to date: **{r['published_total']}**.", "",
         "## Exceptions (handled automatically unless marked OWNER DECISION)", *([f"- {e}" for e in r["exceptions"]] or ["- none"]), "",
         "## Channels", "| Channel | Published | Scheduled ahead | Publish-ready (target 8) | Covered until | Free slots 48 h | Unrendered scripts (target 4) | Public views (latest feed) |",
         "|---|---|---|---|---|---|---|---|"]
    for c, p in r["per_channel"].items():
        L.append(f"| {c} | {p['published']} | {p['scheduled_ahead']} | {p['publish_ready']} | {p['covered_until']} | {p['free_slots_48h']} | "
                 f"{p['unrendered_scripts']} | {r['audience'].get(c, 'UNKNOWN')} |")
    L += ["", "## Published in the last 24 h", *([f"- {x['at']} {x['channel_key']} {x['content_id']}: "
          f"https://www.youtube.com/watch?v={x['youtube_video_id']}" for x in r["published_24h"]] or ["- none"])]
    if r.get("already_public"):
        L += ["", "## Already public (old Buffer failures later posted another way; never re-post)",
              *[f"- {c}: https://www.youtube.com/watch?v={v}" for c, v in r["already_public"].items()]]
    if r["awaiting_confirmation"]:
        L.append(f"- awaiting confirmation (due within {OVERDUE_H} h): {', '.join(r['awaiting_confirmation'])}")
    L += ["", "## Next 24 h", *([f"- {x['at']} {x['channel_key']} {x['content_id']}" for x in r["next_24h"]] or ["- nothing scheduled"]),
          "", "## Cost and revenue",
          "- Spend: no metered service is configured (public repo: Actions minutes free; Buffer/Make existing plans). Monthly ceiling $10.",
          cost_line(r.get("usage")),
          "- Revenue: UNKNOWN (no monetized channel yet; YPP thresholds in omega-one/MONETIZATION_READINESS.md).",
          f"- Public metrics updated: {r['metrics_updated']}"]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for a in ("--production", "--publish", "--registry", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--analytics")
    ap.add_argument("--manifest", action="append", default=[])
    a = ap.parse_args(argv)
    rd = lambda p: json.loads(Path(p).read_text())  # noqa: E731
    an = rd(a.analytics) if a.analytics and Path(a.analytics).is_file() else None
    r = build(rd(a.production), rd(a.publish), rd(a.registry), datetime.now(UTC), an, [rd(m) for m in a.manifest])
    Path(a.out).write_text(render(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
