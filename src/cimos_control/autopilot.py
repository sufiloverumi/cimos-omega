"""OMEGA autopilot: the deterministic part of the old Claude "ops heartbeat", run by GitHub Actions (no AI tokens).

Every 3 h (omega-autopilot.yml) it:
  1. cycles: GitHub drops most cron firings (Dec 2026: the 3-hourly ops cron fired about 2 times a day), so when the ops
     or render cycle is overdue and a render is needed, it dispatches them (render AUTO = the render workflow's own
     scheduled replenishment). It never commits: GITHUB_TOKEN pushes would not trigger workflows anyway;
  2. AI health: detects that the Claude side is unavailable (usage limit, outage) from its symptoms, and degrades
     gracefully: Shorts keep rendering from the script reserve and publishing from inventory, and the owner is told
     the runway once (a GitHub issue, which GitHub emails), then the issue closes itself on recovery.

Claude is only needed for writing scripts, research, coordination replies and engineering. Publishing, scheduling,
reconciliation, rendering and analytics never depend on it.

  python -m cimos_control.autopilot decide --plan plan.json --ledger production_ledger.json --requests-dir ops/render-requests \
      --writer-activity <iso utc|''> --coord-open-hours <float> --now <iso utc>
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

DAILY_PUBLICATIONS = 12
WRITER_STALE_H = 8          # the writer runs every 4 h; two missed cycles with scripts short = AI unavailable
COORD_STALE_H = 6           # the responder runs every 2 h; a message open this long = replies are not happening
MAX_REQUESTS_PER_RUN = 2
REQ_NAME = re.compile(r"^R-(\d{8})-(\d{3})-auto\.json$")


def unhandled_requests(request_files: list[str], ledger: dict) -> list[str]:
    handled = set(ledger.get("requests", {}))
    out = []
    for f in request_files:
        try:
            rid = json.loads(Path(f).read_text()).get("request_id")
        except (OSError, ValueError):
            continue
        if rid and rid not in handled:
            out.append(rid)
    return out


def next_request_ids(existing_names: list[str], day: str, n: int) -> list[str]:
    used = {int(m.group(2)) for m in (REQ_NAME.match(x) for x in existing_names) if m and m.group(1) == day}
    start = max([700] + list(used)) + 1       # 7xx = autopilot-filed (Claude-filed ids stay below 700)
    return [f"R-{day}-{start + i:03d}" for i in range(n)]


def render_requests(plan: dict, pending: list[str], render_running: bool, day: str, existing_names: list[str]) -> list[dict]:
    if not plan.get("file_render") or pending or render_running:
        return []
    k = min(MAX_REQUESTS_PER_RUN, int(plan.get("requests_needed", 1)))
    return [{"request_id": rid, "phase": "produce", "jobs": "AUTO", "max_jobs": int(plan["max_jobs"]),
             "requested_by": f"omega-autopilot (GitHub Actions, no AI): inventory {plan['inventory_total']}/{plan.get('inventory_target', 48)}"}
            for rid in next_request_ids(existing_names, day, k)]


def ai_health(plan: dict, writer_activity: dt.datetime | None, coord_open_hours: float, now: dt.datetime) -> dict:
    """AI_DEGRADED when the Claude side should have acted and did not. Runway = days the business keeps publishing
    with no AI at all: publish-ready videos, plus the scripts the render workflow can still turn into videos."""
    scripts, inv = int(plan.get("unrendered_total", 0)), int(plan.get("inventory_total", 0))
    stale_h = None if writer_activity is None else (now - writer_activity).total_seconds() / 3600
    reasons = []
    target = int(plan.get("script_target", 24))
    short = int(plan.get("scripts_needed_total", max(0, target - scripts)))      # paused channels need none
    if short and (stale_h is None or stale_h > WRITER_STALE_H):
        reasons.append(f"{short} scripts short of the {target} target and no script-writer activity for "
                       f"{'UNKNOWN' if stale_h is None else f'{stale_h:.1f}'} h")
    if coord_open_hours > COORD_STALE_H:
        reasons.append(f"a coordination message to Claude has been open {coord_open_hours:.1f} h")
    runway = round((inv + scripts) / DAILY_PUBLICATIONS, 1)
    return {"status": "AI_DEGRADED" if reasons else "OK", "reasons": reasons, "inventory": inv, "scripts": scripts,
            "runway_days_without_ai": runway, "writer_idle_hours": None if stale_h is None else round(stale_h, 1)}


def issue_body(h: dict) -> str:
    return "\n".join([
        "The Claude side of OMEGA ONE looks unavailable (usage limit or outage). Nothing is broken on the GitHub side.",
        "", "Why: " + "; ".join(h["reasons"]),
        f"Runway without any AI: about {h['runway_days_without_ai']} days of Shorts publishing "
        f"({h['inventory']} publish-ready + {h['scripts']} scripts, 12 a day).",
        "Still running without AI: publishing, scheduling, reconciliation, renders from the script reserve, analytics.",
        "Paused until Claude is back: new scripts, coordination replies, research, long-form.",
        "Recovery is automatic: Claude's scheduled tasks resume after the usage reset, and this issue closes itself.",
        "Owner action only if this stays open more than 24 h: check Claude usage in Settings."])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["decide"])
    ap.add_argument("--plan", required=True); ap.add_argument("--ledger", required=True)
    ap.add_argument("--requests-dir", default="ops/render-requests")
    ap.add_argument("--render-running", default="false")
    ap.add_argument("--writer-activity", default="")
    ap.add_argument("--coord-open-hours", type=float, default=0.0)
    ap.add_argument("--now", default="")
    a = ap.parse_args(argv)
    now = dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else dt.datetime.now(dt.UTC)
    plan, ledger = json.loads(Path(a.plan).read_text()), json.loads(Path(a.ledger).read_text())
    files = sorted(str(p) for p in Path(a.requests_dir).glob("*.json"))
    pending = unhandled_requests(files, ledger)
    wa = dt.datetime.fromisoformat(a.writer_activity.replace("Z", "+00:00")) if a.writer_activity else None
    out = {"now": now.isoformat(timespec="seconds"), "pending_render_requests": pending,
           "new_render_requests": render_requests(plan, pending, a.render_running.lower() == "true",
                                                  now.strftime("%Y%m%d"), [Path(f).name for f in files]),
           "ai": ai_health(plan, wa, a.coord_open_hours, now)}
    out["ai"]["issue_body"] = issue_body(out["ai"]) if out["ai"]["status"] != "OK" else ""
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
