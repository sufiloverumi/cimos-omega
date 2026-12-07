"""Smart Community growth: weekly plan, promo posts, posting times and performance-based frequency (owner directive
2026-12-07). Deterministic, offline, $0. It extends community.py (packs, gates, graphics) and never publishes.

Why no automatic publishing: YouTube's posts.insert is a closed pilot (approved Cloud projects, general availability
planned for 2027), text/image only, immediate publish, and needs a write scope. Buffer does not post to Community.
Browser automation of Studio is excluded (YouTube terms). So posts are scheduled natively in YouTube Studio in one
weekly session from STUDIO_SESSION.md, and everything else is automatic.

Frequency starts at 2 posts per channel per day and moves weekly by measured engagement, never by volume:
  +1 (max 4)  if the channel published >= 10 posts last week, the median engagement per post is >= MIN_ENGAGEMENT,
              engagement per post did not fall more than 20 % week over week, and net subscribers were >= 0;
  -1 (min 1)  if the median engagement per post was 0 for two consecutive weeks;
  hold        otherwise (and always while a week has no recorded metrics: UNKNOWN is not zero).

  PYTHONPATH=src python -m cimos_control.community_plan plan --week 2026-W51 --publish <publish_ledger.json> \
      [--metrics omega-one/community/community_ledger.json] --out omega-one/community/2026-W51
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import statistics
from pathlib import Path

POLICY = Path("omega-one/policy/community_policy.json")
CHANNELS = ("DAAS-LUXURY", "DAAS-TECH", "DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS", "DAAS-FACTS")
PREFIX = {"DAAS-LUXURY": "LUX", "DAAS-TECH": "TEC", "DAAS-FINANCE": "FIN", "DAAS-BUSINESS": "BIZ", "MONEY-SYSTEMS": "MON", "DAAS-FACTS": "FAC"}
# Shorts slots (PT). Posts sit 1 h after a Short (promotes it while it is fresh) and between Shorts (curiosity, polls).
SHORT_SLOTS = {"DAAS-LUXURY": (3, 15), "DAAS-TECH": (6, 18), "DAAS-FINANCE": (9, 21), "DAAS-BUSINESS": (10, 22),
               "MONEY-SYSTEMS": (0, 12), "DAAS-FACTS": (1, 13)}
AWAKE = range(7, 22)          # post only when the US audience is awake (07:00-21:59 PT)
MIN_ENGAGEMENT = 3            # likes + comments + poll/quiz votes per post (Studio); raised as channels grow
MIX = ("image", "poll", "quiz", "promo", "image", "text", "quiz", "image", "poll", "promo", "image", "quiz", "promo", "poll")


def load_policy(path: Path = POLICY) -> dict:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return {"posts_per_day": {c: 2 for c in CHANNELS}}


def times_for(channel: str, n: int) -> list[str]:
    """n posting times (HH:MM PT) inside waking hours, anchored to the channel's Shorts slots."""
    a, b = SHORT_SLOTS[channel]
    cands = [(a + 1) % 24, (b + 1) % 24, (a + 4) % 24, (b - 3) % 24, 12, 18, 9]
    out = []
    for h in cands:
        h = h if h in AWAKE else (h + 8) % 24 if (h + 8) % 24 in AWAKE else 12
        if h not in out:
            out.append(h)
        if len(out) == n:
            break
    return [f"{h:02d}:00" for h in sorted(out)]


def week_days(week: str) -> list[dt.date]:
    y, w = week.split("-W")
    monday = dt.date.fromisocalendar(int(y), int(w), 1)
    return [monday + dt.timedelta(days=i) for i in range(7)]


def promo_candidates(channel: str, publish: dict, before: dt.date, k: int) -> list[dict]:
    """Most recent verified publications of the channel (YouTube id known), newest first; never a future video."""
    items = [i for i in publish.get("items", {}).values() if i.get("channel_key") == channel and i.get("state") == "CONFIRMED"
             and i.get("youtube_video_id") and (i.get("due_at") or "")[:10] < before.isoformat()]
    items.sort(key=lambda i: i.get("due_at", ""), reverse=True)
    return [{"video_id": i["youtube_video_id"], "content_id": i.get("content_id"), "title": i.get("title", "")} for i in items[:k]]


def _job(content_id: str) -> dict:
    for f in glob.glob(f"omega-one/batch-*/jobs/{content_id}.json") + glob.glob(f"omega-one/experiments/*/jobs/{content_id}.json"):
        return json.loads(Path(f).read_text())
    return {}


def promo_post(channel: str, video: dict, day: dt.date, time_local: str, post_id: str) -> dict:
    """A promo built only from the video's own approved script and metadata: its hook line plus a reason to watch."""
    job = _job(video.get("content_id") or "")
    hook = (job.get("script", "").split(". ")[0].strip().rstrip(".") + ".") if job.get("script") else ""
    title = video.get("title") or job.get("title", "")
    text = f"{hook}\n\nThe full answer in under a minute: {title}".strip() if hook else f"New Short: {title}"
    return {"post_id": post_id, "day": day.isoformat(), "time_local": time_local, "type": "promo", "text": text,
            "video_id": video["video_id"], "hashtags": [f"#{channel.replace('-', '').title().replace('Daas', 'DAAS')}"],
            # the video's own cited sources travel with it, so every figure stays traceable (community gate)
            "sources": [{"url": x.get("url", ""), "title": x.get("title", ""), "supports": x.get("supports", "")} for x in job.get("sources", [])]
                       + [{"url": f"https://www.youtube.com/watch?v={video['video_id']}", "title": "our own Short", "supports": ""}],
            "computed": [c for c in (job.get("fact_check") or {}).get("computed", []) if isinstance(c, dict) and "expr" in c],
            "auto": True}


def next_frequency(current: int, history: list[dict]) -> tuple[int, str]:
    """history: newest last; each {"posts": n, "engagement": [per post], "net_subscribers": int|None}."""
    if not history or not history[-1].get("engagement"):
        return current, "HOLD (no recorded metrics: UNKNOWN, not zero)"
    last = history[-1]
    med = statistics.median(last["engagement"])
    if len(history) >= 2 and history[-2].get("engagement") and med == 0 and statistics.median(history[-2]["engagement"]) == 0:
        return max(1, current - 1), "DOWN (no engagement two weeks running)"
    prev = statistics.mean(history[-2]["engagement"]) if len(history) >= 2 and history[-2].get("engagement") else None
    falling = prev is not None and statistics.mean(last["engagement"]) < 0.8 * prev
    if last.get("posts", 0) >= 10 and med >= MIN_ENGAGEMENT and not falling and (last.get("net_subscribers") or 0) >= 0:
        return min(4, current + 1), f"UP (median engagement {med} >= {MIN_ENGAGEMENT}, not falling, subscribers not lost)"
    return current, f"HOLD (median engagement {med})"


def plan(week: str, publish: dict, metrics: dict | None = None, policy: dict | None = None) -> dict:
    policy = policy or load_policy()
    days = week_days(week)
    out = {"week": week, "channels": {}}
    for ch in CHANNELS:
        cur = int(policy.get("posts_per_day", {}).get(ch, 2))
        ppd, why = next_frequency(cur, ((metrics or {}).get("weekly", {}) or {}).get(ch, []))
        times = times_for(ch, ppd)
        n = ppd * 7
        types = [MIX[i % len(MIX)] for i in range(n)]
        from .community import lint_post                     # only promos that pass the same gates as written posts
        vids = []
        for cand in promo_candidates(ch, publish, days[0], types.count("promo") * 4):
            probe = promo_post(ch, cand, days[0], "12:00", "probe")
            if not lint_post(probe, ch) and len(vids) < types.count("promo"):
                vids.append(cand)
        slots, promos, v = [], [], 0
        for i in range(n):
            day, t = days[i // ppd], times[i % ppd]
            pid = f"{PREFIX[ch]}-P-{week.replace('-', '')}-{i + 1:02d}"
            kind = types[i]
            if kind == "promo" and v < len(vids):
                promos.append(promo_post(ch, vids[v], day, t, pid)); v += 1
            elif kind == "promo":                               # nothing verified to promote: a type unlike its neighbours
                prev = slots[-1]["type"] if slots else None
                nxt = types[i + 1] if i + 1 < n else None
                kind = next(k for k in ("text", "quiz", "poll", "image") if k not in (prev, nxt))
            slots.append({"post_id": pid, "day": day.isoformat(), "time_local": t, "type": kind})
        out["channels"][ch] = {"posts_per_day": ppd, "frequency_decision": why, "slots": slots, "auto_promos": promos,
                               "to_write": [s for s in slots if s["type"] != "promo"]}
    return out


def post_day_effect(daily: dict, post_days: set[str]) -> dict:
    """Mean daily views, subscribers gained and likes+comments on days with a Community post vs days without.
    A correlation over a short window, never proof; UNKNOWN until both sides have >= 5 days."""
    cols, rows = daily.get("columns") or [], daily.get("rows") or []
    if daily.get("status") != "OK" or "day" not in cols:
        return {"status": "UNKNOWN"}
    ix = {c: i for i, c in enumerate(cols)}
    def agg(sel):
        return {"days": len(sel), "views": round(statistics.mean(r[ix["views"]] for r in sel), 2),
                "subscribers_gained": round(statistics.mean(r[ix["subscribersGained"]] for r in sel), 2),
                "engagement": round(statistics.mean(r[ix["likes"]] + r[ix["comments"]] for r in sel), 2)} if sel else {"days": 0}
    on = [r for r in rows if r[ix["day"]] in post_days]
    off = [r for r in rows if r[ix["day"]] not in post_days]
    status = "CORRELATION_ONLY" if len(on) >= 5 and len(off) >= 5 else "INSUFFICIENT_DATA"
    return {"status": status, "post_days": agg(on), "other_days": agg(off)}


def session_md(p: dict) -> str:
    """One page for the weekly Studio session: what to schedule, where the packs are, how to record results."""
    L = [f"# Community posts: Studio session for {p['week']}", "",
         "Native YouTube Studio scheduling (Create → Create post → arrow next to Post → Schedule post, time zone "
         "America/Los_Angeles). Each channel's posts, text, options and images are in `<CHANNEL>/SCHEDULE.md`.", "",
         "| Channel | Posts/day | Posts this week | Frequency decision |", "|---|---|---|---|"]
    for ch, c in p["channels"].items():
        L.append(f"| {ch} | {c['posts_per_day']} | {len(c['slots'])} | {c['frequency_decision']} |")
    L += ["", "After the week, record each post's link, likes, comments and poll/quiz votes in "
          "`omega-one/community/community_ledger.json` (or paste Studio's Posts table to Claude). The next plan uses them.", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("plan")
    pl.add_argument("--week", required=True); pl.add_argument("--publish", required=True)
    pl.add_argument("--metrics"); pl.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    m = json.loads(Path(a.metrics).read_text()) if a.metrics and Path(a.metrics).is_file() else None
    p = plan(a.week, json.loads(Path(a.publish).read_text()), m)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "PLAN.json").write_text(json.dumps(p, indent=1) + "\n")
    (out / "STUDIO_SESSION.md").write_text(session_md(p))
    print(json.dumps({ch: [c["posts_per_day"], len(c["auto_promos"]), len(c["to_write"])] for ch, c in p["channels"].items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
