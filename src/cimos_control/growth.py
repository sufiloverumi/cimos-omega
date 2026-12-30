"""GROWTH MODE: experiment features, growth lint and the measure -> learn -> guide loop.

Deterministic and free: reads omega-ledger/analytics.json (public feed samples, milestones at 24 h / 72 h / 7 d),
omega-ledger/publish_ledger.json (content_id <-> YouTube id) and the batch job specs. No API calls, no spending.

  PYTHONPATH=src python -m cimos_control.growth report --analytics A --publish P --out-md omega-one/GROWTH_REPORT.md \
      --out-json omega-one/growth_findings.json
  PYTHONPATH=src python -m cimos_control.growth lint omega-one/batch-<n>-<date>/jobs

Findings are correlations from small samples, never proof. An arm is only called a winner with enough videos on
both sides (MIN_N) and a clear gap (WIN_RATIO and WIN_ABS); everything else is INSUFFICIENT_DATA. 30-day views and
retention ("stayed to watch") are not in the public feed: they stay UNKNOWN until YouTube Analytics access exists.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import statistics
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .spoken import FIRST_TAKE_S, estimate_seconds
from .title_style import RULE_FROM, plain, rule_problems, title_frame

MILESTONES = ("24", "72", "168")          # hours; 720 (30 d) is not observable from the public feed (15 newest videos)
MIN_N, WIN_RATIO, WIN_ABS = 5, 1.5, 3
NUM_WORDS = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|percent)"
NUMBER = re.compile(rf"\d|\$|%|\b{NUM_WORDS}\b", re.I)
QUESTION_OPENER = re.compile(r"^(?:why|how|what|is|are|do|does|did|can|could|should|would|when|where|who|if|which|have|has|ever)\b", re.I)
CONTRAST = re.compile(r"\b(?:not|isn't|doesn't|don't|never|nothing|wrong|myth|actually|all along|hidden|without|yet|but|instead)\b", re.I)
STAKES = re.compile(r"\b(?:cost|costs|penalt\w*|lose|loses|lost|uninsured|risk\w*|fine|fines|deadline|mistake\w*|scam\w*)\b", re.I)
# channel-first openers lose the feed viewer before the payoff (technique adopted from AgriciDaniel/claude-youtube, MIT, 84c3fa6)
GREETING = re.compile(r"^(?:hey|hi|hello|welcome|what's up|whats up)\b|^(?:in this (?:video|short)|today (?:we|i)(?:'re| are|'ll| will)? ?(?:going to |gonna )?(?:talk|look|discuss))", re.I)
STOPWORDS = set("a an the of to in on for and or is are was it its this that with by at as be you your we our".split())
GENERIC_CTA = re.compile(r"^follow (?:daas|the money systems)[\w ]* for more\.?$", re.I)

# T22: a follow reason must name a concrete theme of the channel. Words that fit any video of any channel do not count.
CTA_FOLLOW = re.compile(r"^follow (?:daas (?:luxury|tech|finance|business|facts)|the money systems)\b(.*)$", re.I)
CTA_FILLER = STOPWORDS | set("more clear plain simple english rules rule ways way tips facts money business finance tech luxury "
                             "videos video sources every day daily worth knowing use useful guides stuff things content "
                             "before from each per one new next explained decoded made learn see get follow".split())


def _before_cta_rule(content_id: str) -> bool:
    """Scripts with ids dated up to 2026-12-12 shipped before T22; approved scripts are never rewritten for growth rules."""
    m = re.match(r"[A-Z]+-(\d{8})-", content_id)
    return bool(m) and m.group(1) <= "20261212"


def cta_is_vague(script: str) -> bool:
    """True when the closing follow line names no theme ('Follow The Money Systems for clear money rules.')."""
    last = [x for x in re.split(r"(?<=[.?!])\s+", (script or "").strip()) if x][-1:]
    m = CTA_FOLLOW.match(last[0].rstrip(" .!?")) if last else None
    return bool(m) and not [w for w in re.findall(r"[a-z0-9'-]+", m.group(1).lower()) if w not in CTA_FILLER]


def first_sentence(script: str) -> str:
    parts = re.split(r"(?<=[.?!])\s+", (script or "").strip(), maxsplit=1)
    return parts[0] if parts and parts[0] else ""


def hook_type(script: str) -> str:
    """One label per hook (first sentence), checked in this order: question, stakes, contrast, number, statement."""
    h = first_sentence(script)
    if not h:
        return "unknown"
    if h.endswith("?"):
        return "question"
    if STAKES.search(h):
        return "stakes"
    if CONTRAST.search(h):
        return "contrast"
    if NUMBER.search(h):
        return "number"
    return "statement"


def title_style(title: str) -> str:
    t = plain(re.sub(r"#\w+", "", title or ""))
    if not t:
        return "unknown"
    if "?" in t:
        return "question"
    if re.search(r"\d|\$|%", t):
        return "number"
    if len(t.split()) <= 4:
        return "bare_label"
    if re.search(r"[:|.]\s", t):
        return "payoff"
    return "descriptive"


def ending_type(script: str) -> str:
    """E7 (measured, not mandated): 'loop' when the last sentence calls back to the hook (shared content words), so a replay
    reads as continuous; otherwise 'payoff', 'follow' or 'question'."""
    s = [x for x in re.split(r"(?<=[.?!])\s+", (script or "").strip()) if x]
    if len(s) < 2:
        return "unknown"
    words = lambda x: {w for w in re.findall(r"[a-z]{4,}", x.lower()) if w not in STOPWORDS}
    # editorial requires a closing "Follow <channel>..." line, so the content ending is the sentence before it
    follow = bool(re.match(r"^(?:follow|subscribe)\b", s[-1], re.I))
    last = s[-2] if follow and len(s) >= 3 else s[-1]
    kind = "loop" if len(words(s[0]) & words(last)) >= 2 else "question" if last.endswith("?") else "payoff"
    return kind


def length_bucket(script: str) -> str:
    n = len((script or "").split())
    return "unknown" if not n else "<110w" if n < 110 else "110-129w" if n < 130 else "130-138w" if n <= 138 else ">138w"


def features(title: str, script: str | None, channel_key: str, fmt: str | None = None) -> dict:
    f = {"channel": channel_key, "title_style": title_style(title), "title_frame": title_frame(title)}
    if script:
        f.update(hook_type=hook_type(script), length=length_bucket(script), format=fmt or "standard", ending=ending_type(script))
    return f


# ------------------------------------------------------------------ lint (pre-render; warnings, never an approval)
def lint_job(job: dict) -> list[str]:
    out = []
    title, script = job.get("title", ""), job.get("script", "")
    hook = first_sentence(script)
    style = title_style(title)
    if style == "bare_label":
        out.append("TITLE_BARE_LABEL (state the payoff or the surprising number)")
    if len(title) > 60:
        out.append("TITLE_OVER_60_CHARS")
    out += rule_problems(job)
    if hook.endswith("?") and QUESTION_OPENER.match(hook) and not NUMBER.search(hook):
        out.append("HOOK_GENERIC_QUESTION (open on the surprising fact, stake or number instead)")
    if len(hook.split()) > 20:
        out.append("HOOK_OVER_20_WORDS")
    if GREETING.match(hook.strip()):
        out.append("HOOK_CHANNEL_GREETING (open on the fact, stake or number; no greeting or 'in this video')")
    sentences = re.split(r"(?<=[.?!])\s+", script.strip())
    if sentences and GENERIC_CTA.match(sentences[-1]):
        out.append("CTA_GENERIC (end on the payoff or a reason to follow)")
    elif cta_is_vague(script) and not _before_cta_rule(job.get("content_id", "")):
        out.append("CTA_VAGUE (name the channel theme the viewer gets next, e.g. 'for payroll deadlines that keep you compliant')")
    # narration length: a script outside this range fails its render twice, after the minutes are spent
    if script and (job.get("format") or "standard") == "standard" and job.get("content_id", "")[4:12] >= RULE_FROM:
        est, (lo, hi) = estimate_seconds(script), FIRST_TAKE_S
        if est > hi:
            out.append(f"NARRATION_TOO_LONG about {est:.0f} s, limit {hi:.0f} (say fewer long figures; put them on screen)")
        elif est < lo:
            out.append(f"NARRATION_TOO_SHORT about {est:.0f} s, minimum {lo:.0f} (use fuller words or add a sourced detail)")
    # packaging accuracy (directive section 2/5): only the blocking flags fail a batch; soft advice stays in lint_batch
    from .packaging_score import check_job
    pk = check_job(job)
    out += [w for w in pk["warnings"] if w in pk["blocking"] or w.startswith("PKG_TITLE_NOT_BEST_CANDIDATE")]
    # advertiser suitability (YouTube advertiser-friendly guidelines): only BLOCK fails a batch; REVIEW goes to advice
    from .advertiser_suitability import lint as ad_lint
    out += [w for w in ad_lint(job) if w.startswith("AD_SUITABILITY_BLOCK")]
    return out


def lint_batch(jobs: list[dict]) -> dict:
    """Per-job warnings plus batch-level sameness checks (YouTube's inauthentic-content policy targets templated,
    mass-produced uploads, so one hook shape or one title shape across a batch is itself a risk)."""
    per = {j.get("content_id", f"#{i}"): lint_job(j) for i, j in enumerate(jobs)}
    batch = []
    for name, fn in (("HOOK_TYPE", lambda j: hook_type(j.get("script", ""))), ("TITLE_STYLE", lambda j: title_style(j.get("title", ""))),
                     ("TITLE_FRAME", lambda j: title_frame(j.get("title", "")))):
        counts: dict[str, int] = {}
        for j in jobs:
            counts[fn(j)] = counts.get(fn(j), 0) + 1
        if jobs and max(counts.values()) / len(jobs) > 0.5:
            top = max(counts, key=counts.get)
            batch.append(f"{name}_MONOCULTURE {top} {counts[top]}/{len(jobs)} (vary it across the batch)")
    ctas = [re.split(r"(?<=[.?!])\s+", j.get("script", "").strip())[-1] for j in jobs if j.get("script")]
    if ctas and sum(bool(GENERIC_CTA.match(c)) for c in ctas) / len(ctas) > 0.5:
        batch.append("CTA_MONOCULTURE (most scripts end on the same follow line)")
    from .packaging_score import check_job
    from .advertiser_suitability import lint as ad_lint
    advice = {j.get("content_id", f"#{i}"): [w for w in check_job(j)["warnings"] + [x for x in ad_lint(j) if x.startswith("AD_SUITABILITY_REVIEW")]
                                             if w not in per.get(j.get("content_id", f"#{i}"), [])]
              for i, j in enumerate(jobs)}
    return {"jobs": per, "batch": batch, "warnings": sum(map(len, per.values())) + len(batch),
            "packaging_advice": {k: v for k, v in advice.items() if v}}


# ------------------------------------------------------------------ measure + learn
def job_index(pattern: str = "omega-one/batch-*/jobs/*.json|omega-one/experiments/*/jobs/*.json") -> dict[str, dict]:
    out = {}
    for p in sorted(x for g in pattern.split("|") for x in glob.glob(g)):
        try:
            j = json.loads(Path(p).read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if j.get("content_id"):
            out[j["content_id"]] = j
    return out


def rows(analytics: dict, publish: dict, jobs: dict[str, dict], youtube: dict | None = None, produced: dict | None = None) -> list[dict]:
    yt = {v: m for ch in (youtube or {}).get("channels", {}).values() if ch.get("status") == "OK" for v, m in ch.get("videos", {}).items()}
    by_vid = {it["youtube_video_id"]: it for it in publish.get("items", {}).values() if it.get("youtube_video_id")}
    out = []
    for vid, rec in sorted(analytics.get("videos", {}).items(), key=lambda x: x[1].get("published", "")):
        it = by_vid.get(vid, {})
        job = jobs.get(it.get("content_id", ""), {})
        ms = rec.get("milestones", {})
        out.append({"video_id": vid, "content_id": it.get("content_id"), "channel": rec.get("channel_key"), "title": rec.get("title", ""),
                    "published": rec.get("published"), "omega": bool(job),
                    "features": {**features(rec.get("title", ""), job.get("script"), rec.get("channel_key", ""), job.get("format")),
                                 # E6: the arm actually rendered (production ledger); videos rendered before E6 are not in either arm
                                 **({"music": ((produced or {}).get(it.get("content_id", "")) or {})["music"]["arm"]}
                                    if ((produced or {}).get(it.get("content_id", "")) or {}).get("music") else {})},
                    "views": {h: (ms.get(h) or {}).get("views") for h in MILESTONES},
                    "latest_views": (rec.get("samples") or [{}])[-1].get("views"),
                    "retention_pct": (yt.get(vid) or {}).get("averageViewPercentage"),
                    "subscribers_gained": (yt.get(vid) or {}).get("subscribersGained")})
    return out


def _median(xs: list[int]) -> float | None:
    return statistics.median(xs) if xs else None


def learn(rs: list[dict]) -> dict:
    """Per milestone and feature dimension: n and median views per arm, and a verdict."""
    out: dict = {}
    for h in MILESTONES:
        dims: dict = {}
        for r in rs:
            v = r["views"].get(h)
            if v is None:
                continue
            for dim, arm in r["features"].items():
                dims.setdefault(dim, {}).setdefault(arm, []).append(v)
        res = {}
        for dim, arms in dims.items():
            stats = {a: {"n": len(v), "median": _median(v), "mean": round(sum(v) / len(v), 1)} for a, v in arms.items()}
            ok = {a: s for a, s in stats.items() if s["n"] >= MIN_N}
            verdict = {"status": "INSUFFICIENT_DATA"}
            if len(ok) >= 2:
                best = max(ok, key=lambda a: ok[a]["median"])
                rest = max(s["median"] for a, s in ok.items() if a != best)
                if ok[best]["median"] >= WIN_RATIO * max(rest, 1) and ok[best]["median"] - rest >= WIN_ABS:
                    verdict = {"status": "WINNER", "arm": best, "median": ok[best]["median"], "next_best_median": rest}
                else:
                    verdict = {"status": "NO_CLEAR_DIFFERENCE"}
            res[dim] = {"arms": stats, "verdict": verdict}
        out[h] = res
    ret: dict = {}                                    # YouTube Analytics (owner-authorized): average percentage viewed per arm
    for r in rs:
        if r.get("retention_pct") is not None:
            for dim, arm in r["features"].items():
                ret.setdefault(dim, {}).setdefault(arm, []).append(r["retention_pct"])
    out["retention_pct"] = {d: {"arms": {a: {"n": len(v), "median": _median(v)} for a, v in arms.items()}} for d, arms in ret.items()}
    return out


# Decided only by the paired comparison (E4, E6); length is E4's arm under another name. A pooled winner here is channel mix.
PAIRED_ONLY = {"format", "length", "music"}


def guidance(findings: dict) -> list[str]:
    """What the next batch must do. Winners (72 h first, then 24 h) are exploited in 2 of 4 scripts per channel;
    the other 2 keep exploring, so a small-sample winner can never lock the whole factory into one template."""
    g = []
    for h in ("72", "24"):
        for dim, d in findings.get(h, {}).items():
            if dim != "channel" and dim not in PAIRED_ONLY and d["verdict"]["status"] == "WINNER":
                g.append(f"{dim}={d['verdict']['arm']} won at {h} h (median {d['verdict']['median']} vs {d['verdict']['next_best_median']}): "
                         "use it in 2 of 4 scripts per channel, keep 2 exploring other arms")
        if g:
            break
    p = plan_batch(findings)
    g.append("Batch plan (growth.plan_batch, enforced by check_plan): " + "; ".join(
        f"{d} winner={v['winner'] or 'none'} slots={v['slots']}" for d, v in p.items()))
    g.append("Every batch: no hook type or title style in more than half the batch (lint_batch); no bare-label titles; "
             "first sentence is the surprising fact, stake or number, under 20 words; the payoff is delivered in the video")
    return g


PLAN_DIMS = ("hook_type", "title_style")
EXPLORE = {"hook_type": ["number", "stakes", "contrast", "statement"], "title_style": ["number", "payoff", "question", "descriptive"]}


def winners(findings: dict) -> dict[str, str]:
    """Winning arm per plannable dimension, preferring the 72 h verdict over the 24 h one."""
    out: dict[str, str] = {}
    for h in ("168", "72", "24"):
        for dim in PLAN_DIMS:
            v = findings.get(h, {}).get(dim, {}).get("verdict", {})
            if dim not in out and v.get("status") == "WINNER":
                out[dim] = v["arm"]
    return out


def plan_batch(findings: dict, per_channel: int = 4) -> dict:
    """Arm quota per channel for the next batch: each measured winner fills 2 of 4 slots (exploit); the other slots
    rotate through the remaining arms (explore). Without a winner every slot explores."""
    plan = {}
    for dim in PLAN_DIMS:
        win = winners(findings).get(dim)
        explore = [a for a in EXPLORE[dim] if a != win]
        slots = ([win] * (per_channel // 2) if win else []) + explore
        plan[dim] = {"winner": win, "min_count": {win: per_channel // 2} if win else {}, "slots": slots[:per_channel]}
    return plan


def check_plan(jobs: list[dict], plan: dict) -> list[str]:
    """PLAN_MISMATCH when a channel's scripts under-use a measured winner (fewer than its exploit quota)."""
    out = []
    by_ch: dict[str, list[dict]] = {}
    for j in jobs:
        by_ch.setdefault(j.get("channel_key", "?"), []).append(j)
    for ch, js in sorted(by_ch.items()):
        for dim, p in plan.items():
            for arm, need in p["min_count"].items():
                fn = hook_type if dim == "hook_type" else title_style
                have = sum(fn(j.get("script" if dim == "hook_type" else "title", "")) == arm for j in js)
                if have < min(need, len(js)):
                    out.append(f"PLAN_MISMATCH {ch} {dim}={arm} {have}/{need}")
    return out


def compare_paired(rs: list[dict], hours: str, arm_key: str = "format", a: str = "short_30_45", b: str = "standard",
                   min_pairs: int = 10, alpha: float = 0.05) -> dict:
    """E4-style comparison at ONE milestone: pair an `a` video with a `b` video on the same channel and same Pacific
    day, compare views at the same age, and apply an exact two-sided sign test. Ties are dropped."""
    from collections import defaultdict
    from math import comb
    cells: dict[tuple, dict[str, list[int]]] = defaultdict(lambda: {a: [], b: []})
    for r in rs:
        arm, v = r["features"].get(arm_key), r["views"].get(hours)
        if arm in (a, b) and v is not None and r.get("published"):
            day = datetime.fromisoformat(r["published"].replace("Z", "+00:00"))
            if day.tzinfo is not None:                  # the 18:00-22:00 PT slots fall on the next UTC date
                day = day.astimezone(ZoneInfo("America/Los_Angeles"))
            cells[(r["channel"], day.date().isoformat())][arm].append(v)
    pairs = []
    for key, c in sorted(cells.items()):
        for x, y in zip(sorted(c[a]), sorted(c[b])):
            pairs.append({"cell": list(key), a: x, b: y})
    wins = sum(p[a] > p[b] for p in pairs); losses = sum(p[a] < p[b] for p in pairs); n = wins + losses
    p_value = min(1.0, 2 * sum(comb(n, k) for k in range(max(wins, losses), n + 1)) / 2 ** n) if n else None
    out = {"milestone_h": hours, "pairs": len(pairs), "decisive": n, f"{a}_wins": wins, f"{b}_wins": losses, "p_value": p_value,
           "median_diff": _median([p[a] - p[b] for p in pairs]), "status": "INSUFFICIENT_DATA"}
    if len(pairs) >= min_pairs and p_value is not None:
        out["status"] = (f"WINNER {a}" if wins > losses else f"WINNER {b}") if p_value < alpha else "NO_CLEAR_DIFFERENCE"
    return out


def report_md(rs: list[dict], findings: dict, now: str) -> str:
    L = [f"# OMEGA ONE growth report", "Medians, ratios, milestones and verdicts are OMEGA calculations, not YouTube metrics "
         "(YouTube API Developer Policies III.E.4.h).", f"Generated {now} by `cimos_control.growth` (deterministic, from omega-ledger). "
         "Correlations from small samples, not proof. Public feed only: 30-day views and retention are UNKNOWN.", ""]
    om = [r for r in rs if r["omega"]]
    L += ["## Experiment arms by milestone", ""]
    ret = findings.get("retention_pct", {})
    L.append("### Average percentage viewed (YouTube Analytics)")
    L += [f"- **{d}**: " + ", ".join(f"{a} n={s['n']} median={s['median']}%" for a, s in sorted(v["arms"].items())) for d, v in sorted(ret.items())] \
        or ["- UNKNOWN until the owner completes omega-one/YOUTUBE_ANALYTICS_SETUP.md"]
    L.append("")
    for h in MILESTONES:
        L.append(f"### {h} h")
        any_ = False
        for dim, d in sorted(findings.get(h, {}).items()):
            arms = ", ".join(f"{a} n={s['n']} median={s['median']}" for a, s in sorted(d["arms"].items()))
            v = d["verdict"]
            L.append(f"- **{dim}**: {arms}; verdict {v['status']}" + (f" ({v['arm']})" if v.get("arm") else ""))
            any_ = True
        if not any_:
            L.append("- no video has reached this milestone inside the measurement window yet")
        L.append("")
    L += ["## Randomized experiments paired by channel and Pacific day", "",
          "Use these, not the pooled medians above, for E4 and E6: pooled arms mix channels with very different view levels.", ""]
    for name, key, a, b in (("E4 length", "format", "short_30_45", "standard"), ("E6 music bed", "music", "music", "none")):
        for h in MILESTONES:
            p = compare_paired(rs, str(h), key, a, b)
            pv = "n/a" if p["p_value"] is None else f"{p['p_value']:.2f}"
            L.append(f"- **{name}**, {h} h: {p['pairs']} pairs, {a} ahead in {p[f'{a}_wins']}, {b} ahead in {p[f'{b}_wins']}, "
                     f"p={pv}; {p['status']}")
    L.append("")
    L += ["## Next-batch guidance", ""] + [f"- {x}" for x in guidance(findings)] + [""]
    L += ["## OMEGA videos (latest public views)", "", "| Published | Channel | Content | Title style | Hook | 24 h | 72 h | 7 d | Latest |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in om:
        f, v = r["features"], r["views"]
        cell = lambda x: "UNKNOWN" if x is None else x  # noqa: E731
        L.append(f"| {r['published'][:16]} | {r['channel']} | {r['content_id']} | {f['title_style']} | {f.get('hook_type', 'UNKNOWN')} | "
                 f"{cell(v['24'])} | {cell(v['72'])} | {cell(v['168'])} | {cell(r['latest_views'])} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report"); r.add_argument("--analytics", required=True); r.add_argument("--publish", required=True)
    r.add_argument("--jobs", default="omega-one/batch-*/jobs/*.json|omega-one/experiments/*/jobs/*.json"); r.add_argument("--youtube"); r.add_argument("--production", help="production_ledger.json: E6 music arm per rendered video"); r.add_argument("--out-md"); r.add_argument("--out-json")
    li = sub.add_parser("lint"); li.add_argument("jobs_dir")
    a = ap.parse_args(argv)
    if a.cmd == "lint":
        jobs = [json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(Path(a.jobs_dir) / "*.json")))]
        res = lint_batch(jobs)
        print(json.dumps(res, indent=2))
        return 1 if res["batch"] or any(any(w.startswith(("TITLE_BARE", "TITLE_NO_VIRAL", "TITLE_FAKE", "DESC_NO_VIRAL", "HOOK_GENERIC", "HOOK_CHANNEL_GREETING", "PKG_", "AD_SUITABILITY_BLOCK")) for w in ws) for ws in res["jobs"].values()) else 0
    yt = json.loads(Path(a.youtube).read_text()) if a.youtube and Path(a.youtube).is_file() else None
    prod = json.loads(Path(a.production).read_text()).get("produced", {}) if a.production and Path(a.production).is_file() else None
    rs = rows(json.loads(Path(a.analytics).read_text()), json.loads(Path(a.publish).read_text()), job_index(a.jobs), yt, prod)
    findings = learn(rs)
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.out_json:
        Path(a.out_json).write_text(json.dumps({"schema": 1, "generated_at": now, "findings": findings, "guidance": guidance(findings),
                                                "videos": rs}, indent=1) + "\n")
    md = report_md(rs, findings, now)
    if a.out_md:
        Path(a.out_md).write_text(md)
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
