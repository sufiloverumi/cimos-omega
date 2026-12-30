"""Commit-to-render requests: the dispatch route for agents whose GitHub access can write files but cannot call
workflow_dispatch (ChatGPT's connector). A request is a JSON file under ops/render-requests/ on main.

  {"request_id": "R-20261130-001", "phase": "produce", "requested_by": "ChatGPT for <owner>", "max_jobs": 1,
   "jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"]}
  jobs may be "AUTO": the next eligible jobs from the queue manifest, only for channels whose unpublished reserve is below
  the cap, FIFO inside each channel, smallest reserve first.

Durable state lives in production_ledger.json on the `omega-ledger` branch (same compare-and-swap branch as the publish
ledger): every QA-verified render keyed by its original content_id with script and media SHA-256, and every request id that
has been fully handled. Each run evaluates ALL request files the ledger has not marked handled, so a run that GitHub
cancels while pending (concurrency) loses nothing; the next push picks the request up.

Budget (fail closed): repository variable OMEGA_RENDER_ENABLED must be "true" and OMEGA_RENDER_MONTHLY_MINUTES must be set.
Minutes already used this month are measured from the Actions API across ALL workflows in this repository (every job,
whatever its conclusion, each rounded up to a whole minute as GitHub bills). A video is admitted only if the worst case
(its 12-minute timeout plus run overhead) still fits. This is a workflow-level guard; the GitHub spending limit remains the
only true financial control and must be set by the owner.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REQ_DIR = "ops/render-requests/"
MAX_JOBS = 6
PRODUCE_TIMEOUT_MIN = 20          # must equal produce.timeout-minutes in the workflow
RUN_OVERHEAD_MIN = 12             # resolve (5) + record (5) + refusals (2) timeouts, reserved once per run
RESERVE_CAP_PER_CHANNEL = 4
RESERVE_CAP_TOTAL = 24
# Owner directive 2026-12-07: 48 publish-ready videos (rendered, not yet published), balanced across channels = 24 for the
# next 48 h of slots + 24 reserve; and 24 validated unrendered scripts. AUTO fills toward these targets.
INVENTORY_TARGET_PER_CHANNEL = 8
INVENTORY_TARGET_TOTAL = 48
SCRIPT_TARGET_TOTAL = 24
# No NEW renders (AUTO) or scripts for channels listed here; finished and scheduled videos still publish. DAAS-BUSINESS and
# MONEY-SYSTEMS were paused by the owner on 2026-12-23 and resumed by the owner on 2026-12-30 (30-day program, GROWTH_MODE 0).
PRODUCTION_PAUSED: frozenset[str] = frozenset()
# Owner 2026-12-30: "do not repeat previously unsuccessful content formats". These queued scripts are procedure or rule
# explainers, the format with 0 to 9 median views on the two resumed channels. AUTO never renders them and they do not
# count as scripts, so the writer replaces them. An explicit render request can still name one.
HELD_SCRIPTS = frozenset({"MON-20261222-004", "MON-20261223-001", "BIZ-20261223-001", "BIZ-20261223-002"})
MAX_JOBS_PER_REQUEST = MAX_JOBS   # a request stays within the validated per-request limit; file more requests for more
RID = re.compile(r"^R-\d{8}-\d{3}$")
CID = re.compile(r"^[A-Z]{3}-\d{8}-\d{3}$")
JOB_PATH = re.compile(r"^omega-one/(?:batch-[0-9A-Za-z_-]+|experiments/E[0-9]+)/jobs/([A-Z]{3}-\d{8}-\d{3})\.json$")
DEFAULT_QUEUE = "ALL"            # every omega-one/batch-*/batch_*_jobs_manifest.json, oldest batch first (FIFO across batches)
QUEUE_GLOB = "omega-one/batch-*/batch_*_jobs_manifest.json"
KEYS = {"request_id", "phase", "jobs", "requested_by", "max_jobs", "queue", "force_rerender", "rerender_reason", "notes",
        "budget_confirmed_by"}   # budget_confirmed_by accepted for old requests but never trusted
CONSUMED = {"SUBMITTED", "CONFIRMED"}   # publish-ledger states that take a video out of reserve


def empty_ledger() -> dict:
    return {"schema": 1, "produced": {}, "requests": {}}


# ---------------------------------------------------------------- validation
def _job_problems(path) -> tuple[list[str], str]:
    m = JOB_PATH.match(path) if isinstance(path, str) else None
    if not m or ".." in path:
        return [f"JOB_PATH_NOT_ALLOWED {path}"], ""
    if not Path(path).is_file():
        return [f"JOB_FILE_MISSING {path}"], ""
    try:
        job = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [f"JOB_FILE_UNREADABLE {path}"], ""
    cid = job.get("content_id", "") if isinstance(job, dict) else ""
    if cid != m.group(1):
        return [f"JOB_CONTENT_ID_MISMATCH {path} has {cid!r}"], ""
    from . import channel_registry as cr  # full validation before any minute is spent
    from . import job_spec as js
    probs = js.validate_job(job, cr.load_registry(js.REGISTRY))
    return ([f"JOB_INVALID {cid}: {'; '.join(probs)}"] if probs else []), cid


def validate(req: object, path: str) -> list[str]:
    if not isinstance(req, dict):
        return ["REQUEST_MUST_BE_A_JSON_OBJECT"]
    p: list[str] = []
    extra = set(req) - KEYS
    if extra:
        p.append(f"UNKNOWN_KEYS {sorted(extra)}")
    rid = req.get("request_id")
    if not isinstance(rid, str) or not RID.match(rid):
        p.append("REQUEST_ID_FORMAT R-YYYYMMDD-NNN")
    elif not Path(path).name.startswith(rid):
        p.append("FILENAME_MUST_START_WITH_REQUEST_ID")
    if req.get("phase") != "produce":
        p.append("ONLY_PHASE_PRODUCE_IS_ALLOWED_HERE")
    if not isinstance(req.get("requested_by"), str) or not req["requested_by"].strip():
        p.append("REQUESTED_BY_REQUIRED")
    mj = req.get("max_jobs", 1)
    if isinstance(mj, bool) or not isinstance(mj, int) or not 1 <= mj <= MAX_JOBS:
        p.append(f"MAX_JOBS_MUST_BE_INT_1_TO_{MAX_JOBS}")
    if req.get("force_rerender") not in (None, False, True):
        p.append("FORCE_RERENDER_MUST_BE_BOOLEAN")
    if req.get("force_rerender") is True and len(str(req.get("rerender_reason", "")).strip()) < 10:
        p.append("RERENDER_REASON_REQUIRED")
    jobs = req.get("jobs")
    if jobs == "AUTO":
        q = req.get("queue", DEFAULT_QUEUE)
        if q == "ALL":
            if not sorted(Path(".").glob(QUEUE_GLOB)):
                p.append("AUTO_QUEUE_MISSING")
        elif not isinstance(q, str) or not q.startswith("omega-one/") or ".." in q or not Path(q).is_file():
            p.append("AUTO_QUEUE_MISSING")
    elif not isinstance(jobs, list) or not jobs:
        p.append("JOBS_MUST_BE_A_LIST_OR_AUTO")
    else:
        if isinstance(mj, int) and not isinstance(mj, bool) and len(jobs) > mj:
            p.append(f"TOO_MANY_JOBS {len(jobs)}>{mj}")
        if len(jobs) > MAX_JOBS:
            p.append(f"TOO_MANY_JOBS {len(jobs)}>{MAX_JOBS}")
        if len({json.dumps(j) for j in jobs}) != len(jobs):
            p.append("DUPLICATE_JOB_IN_REQUEST")
        for j in jobs:
            p += _job_problems(j)[0]
    return p


# ---------------------------------------------------------------- reserve and AUTO
def held_by_editorial(ledger: dict, cid: str) -> bool:
    """The editorial policy looked at THIS render and did not pass it. A decision older than the current render was about
    earlier bytes: the new render is not held, it is waiting for its own review (ops_request.auto_candidates)."""
    e = (ledger.get("editorial") or {}).get(cid)
    if not e or e.get("decision") == "AUTO_PASS" or cid in (ledger.get("released") or {}):
        return False
    return not rendered_after(ledger, cid, e.get("at"))


def rendered_after(ledger: dict, cid: str, decided_at: str | None) -> bool:
    """True only when both timestamps are readable and the current render is newer than the decision."""
    try:
        made = dt.datetime.fromisoformat(str(ledger["produced"][cid]["at"]).replace("Z", "+00:00"))
        return made > dt.datetime.fromisoformat(str(decided_at).replace("Z", "+00:00"))
    except (KeyError, ValueError, TypeError):
        return False


def inventory_by_channel(ledger: dict, publish_ledger: dict, now: dt.datetime | None = None) -> dict[str, int]:
    """Publish-ready inventory: rendered videos that can still fill a slot. Scheduled-ahead videos count (they cover the
    coming slots) and so do renders waiting for review. Not counted (2026-12-23: 47 were reported, about half were usable):
    published, quarantined, retired or overdue items, and renders the editorial policy holds.
    This is the quantity AUTO fills toward INVENTORY_TARGET_PER_CHANNEL."""
    now = now or dt.datetime.now(dt.UTC)
    taken: set[str | None] = set()
    for i in (publish_ledger or {}).get("items", {}).values():
        if i.get("state") == "RELEASED_ABSENT":           # proven absent at the provider: free to schedule again
            continue
        if i.get("state") == "SUBMITTED":
            try:
                if dt.datetime.fromisoformat(str(i.get("due_at")).replace("Z", "+00:00")) > now:
                    continue
            except (ValueError, TypeError):
                pass
        taken |= {i.get("media_sha256"), i.get("content_id")}
    taken.discard(None)
    out: dict[str, int] = {}
    for cid, rec in ledger.get("produced", {}).items():
        if rec.get("media_sha256") not in taken and cid not in taken and not held_by_editorial(ledger, cid):
            out[rec.get("channel_key", "")] = out.get(rec.get("channel_key", ""), 0) + 1
    return out


def reserve_by_channel(ledger: dict, publish_ledger: dict) -> dict[str, int]:
    """Produced but not yet scheduled/published, per channel (media hash matched against the publish ledger)."""
    consumed = {i.get("media_sha256") for i in (publish_ledger or {}).get("items", {}).values() if i.get("state") in CONSUMED}
    out: dict[str, int] = {}
    for rec in ledger.get("produced", {}).values():
        if rec.get("media_sha256") not in consumed:
            out[rec.get("channel_key", "")] = out.get(rec.get("channel_key", ""), 0) + 1
    return out


def _auto_candidates(queue_path: str) -> list[dict]:
    """FIFO candidates. "ALL" = every batch manifest, oldest batch directory first, manifest order within a batch."""
    paths = [str(x) for x in sorted(Path(".").glob(QUEUE_GLOB))] if queue_path == "ALL" else [queue_path]
    out, seen = [], set()
    for qp in paths:
        q = json.loads(Path(qp).read_text(encoding="utf-8"))
        for it in q.get("items", []):
            cid = it.get("content_id", "")
            if cid in seen:
                continue                                  # a content id listed twice is rendered once
            seen.add(cid)
            out.append({"job": str(Path(qp).parent / "jobs" / f"{cid}.json"), "content_id": cid,
                        "channel_key": it.get("channel_key", ""), "fifo": len(out)})
    return out


# ---------------------------------------------------------------- resolution
def resolve(files: list[str], ledger: dict, *, enabled: bool, budget_minutes: int, used_minutes: int,
            publish_ledger: dict | None = None, extra_done: set[str] | None = None,
            reserve_cap: int = INVENTORY_TARGET_PER_CHANNEL, reserve_total: int = INVENTORY_TARGET_TOTAL) -> dict:
    """Never raises on bad input. Returns include (matrix), skipped, refused, handled (request ids fully handled now),
    and the budget arithmetic."""
    done = set(ledger.get("produced", {})) | set(extra_done or ())
    # A render that failed once is isolated from AUTO (a deterministic failure, e.g. narration too long even at the
    # speed clamp, would otherwise be re-picked first in its channel every cycle and starve that channel's FIFO).
    # An explicit request naming the job still retries it.
    failed_before = {c for r in ledger.get("requests", {}).values() for c in (r.get("not_rendered") or [])} - done
    handled_before = set(ledger.get("requests", {}))
    out = {"include": [], "skipped": [], "refused": [], "handled": [], "pending": [],
           "budget": {"enabled": enabled, "budget_minutes": budget_minutes, "used_minutes": used_minutes,
                      "worst_case_per_video": PRODUCE_TIMEOUT_MIN, "run_overhead": RUN_OVERHEAD_MIN}}
    room = budget_minutes - used_minutes - RUN_OVERHEAD_MIN
    slots = max(0, room // PRODUCE_TIMEOUT_MIN) if enabled else 0
    out["budget"]["videos_admissible_now"] = slots
    reserve = inventory_by_channel(ledger, publish_ledger or {})   # AUTO fills publish-ready inventory toward the target
    out["inventory_before"] = dict(reserve)
    seen_cids: set[str] = set()
    seen_rids: set[str] = set()
    for f in sorted(files):
        if not f.startswith(REQ_DIR) or not f.endswith(".json") or not Path(f).is_file():
            continue
        try:
            req = json.loads(Path(f).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            req, err = None, f"UNREADABLE {type(e).__name__}"
        else:
            err = None
        rid = req.get("request_id") if isinstance(req, dict) else None
        key = rid if isinstance(rid, str) and RID.match(rid) else Path(f).name[:14]
        if key in handled_before:
            continue                                         # durable: handled or refused in an earlier run; use a new id
        probs = [err] if err else validate(req, f)
        if not probs and rid in seen_rids:
            probs = ["DUPLICATE_REQUEST_ID_IN_PUSH"]
        if probs:
            out["refused"].append({"request": f, "request_id": key, "problems": probs})
            continue
        seen_rids.add(rid)
        if not enabled:
            out["skipped"].append({"request": f, "reason": "RENDER_DISABLED_BY_OWNER"}); continue
        force = req.get("force_rerender") is True
        limit = req.get("max_jobs", 1)
        pending = False
        if req["jobs"] == "AUTO":
            cands = [c for c in _auto_candidates(req.get("queue", DEFAULT_QUEUE))
                     if c["content_id"] not in done and c["content_id"] not in failed_before
                     and c["channel_key"] not in PRODUCTION_PAUSED and c["content_id"] not in HELD_SCRIPTS
                     and c["content_id"] not in seen_cids and not _job_problems(c["job"])[0]]
            picked = []
            while cands and len(picked) < limit:
                open_ = [c for c in cands if reserve.get(c["channel_key"], 0) < reserve_cap]
                if not open_ or sum(reserve.values()) >= reserve_total:
                    break
                c = min(open_, key=lambda x: (reserve.get(x["channel_key"], 0), x["fifo"]))
                cands.remove(c); picked.append(c); reserve[c["channel_key"]] = reserve.get(c["channel_key"], 0) + 1
            jobs = [(c["job"], c["content_id"]) for c in picked]
            if not jobs:
                out["skipped"].append({"request": f, "reason": "AUTO_NOTHING_ELIGIBLE (reserve full or queue done)"})
        else:
            jobs = [(j, _job_problems(j)[1]) for j in req["jobs"]]
        for path, cid in jobs:
            if cid in done and not force:
                out["skipped"].append({"job": path, "content_id": cid, "reason": "ALREADY_PRODUCED"}); continue
            if cid in seen_cids:
                out["skipped"].append({"job": path, "content_id": cid, "reason": "DUPLICATE_IN_THIS_RUN"}); continue
            if slots <= 0:
                out["skipped"].append({"job": path, "content_id": cid, "reason": "MINUTE_BUDGET_EXHAUSTED"}); pending = True; continue
            slots -= 1
            seen_cids.add(cid)
            out["include"].append({"job": path, "content_id": cid, "request_id": rid})
        if pending:
            out["pending"].append(rid)                        # budget ran out: evaluated again on a later push
        elif not any(x["request_id"] == rid for x in out["include"]):
            out["handled"].append(rid)                        # nothing left to do for it: never evaluate again
    return out


# ---------------------------------------------------------------- usage (Actions API) and ledger update
def billed_minutes(jobs: list[dict], now: dt.datetime) -> int:
    """GitHub bills each job rounded UP to the whole minute. Jobs still running count up to now (conservative)."""
    total = 0
    for j in jobs:
        s = j.get("started_at")
        if not s or j.get("conclusion") == "skipped":
            continue
        start = dt.datetime.fromisoformat(s)
        end = dt.datetime.fromisoformat(j["completed_at"]) if j.get("completed_at") else now
        total += max(1, math.ceil((end - start).total_seconds() / 60))
    return total


USAGE_WORKERS = 8    # read-only calls, one per run; counted one by one they outgrew the 5-minute resolve job on 2026-12-22


def fetch_usage(repo: str, month_start: dt.datetime, fetch: Callable[[str], dict], now: dt.datetime) -> int:
    """All jobs of ALL workflow runs in the repository created this month (failed, cancelled and retried included)."""
    def of_run(r: dict) -> int:
        used, jpage = 0, 1
        while True:
            jobs = fetch(f"repos/{repo}/actions/runs/{r['id']}/attempts/{r.get('run_attempt', 1)}/jobs?per_page=100&page={jpage}").get("jobs", [])
            used += billed_minutes(jobs, now)
            if len(jobs) < 100:
                break
            jpage += 1
        for a in range(1, int(r.get("run_attempt", 1))):    # earlier attempts (re-runs) are billed too
            used += billed_minutes(fetch(f"repos/{repo}/actions/runs/{r['id']}/attempts/{a}/jobs?per_page=100").get("jobs", []), now)
        return used

    runs, page = [], 1
    while True:
        got = fetch(f"repos/{repo}/actions/runs?per_page=100&page={page}&created=>={month_start:%Y-%m-%d}").get("workflow_runs", [])
        runs += got
        if len(got) < 100:
            break
        page += 1
    with ThreadPoolExecutor(USAGE_WORKERS) as pool:         # any failed read raises here: the budget stays fail-closed
        return sum(pool.map(of_run, runs))


def _music_summary(m: dict) -> dict:
    """E6 evidence kept in the production ledger: the arm actually rendered and the licensing/ducking proof."""
    arm = "music" if m.get("status") == "MUSIC_MIXED" else "none"
    return {"arm": arm, "assigned": m.get("arm"), "status": m.get("status", "NARRATION_ONLY"), "experiment": m.get("experiment"),
            "mood": (m.get("bed") or {}).get("mood") or m.get("mood"), "bed_sha256": m.get("bed_sha256"), "voice_over_bed_lu": m.get("voice_over_bed_lu")}


def record(ledger: dict, results_dir: Path, resolved: dict, run_id: str, now: str) -> dict:
    """Add every QA-verified render of this run to the ledger and mark handled requests. Returns a summary.
    A render whose media hash already belongs to a different content_id is NOT recorded and is reported."""
    summary = {"recorded": [], "duplicate_media": [], "handled": []}
    by_media = {r.get("media_sha256"): cid for cid, r in ledger.get("produced", {}).items()}
    for rec_path in sorted(results_dir.glob("produced-*/record.json")):
        r = json.loads(rec_path.read_text())
        cid = r.get("content_id", "")
        q = r.get("qa", {})
        if not CID.match(cid) or r.get("status") != "HOLD_EDITORIAL_REVIEW" or q.get("verdict") != "ELIGIBLE_FOR_EDITORIAL_REVIEW":
            continue
        other = by_media.get(r.get("sha256"))
        if other and other != cid:
            summary["duplicate_media"].append({"content_id": cid, "same_media_as": other}); continue
        req = next((x["request_id"] for x in resolved.get("include", []) if x["content_id"] == cid), "")
        ledger.setdefault("produced", {})[cid] = {"channel_key": r.get("channel_key"), "media_sha256": r.get("sha256"),
            "script_sha256": (r.get("spec") or {}).get("script_sha256"), "bytes": r.get("bytes"), "duration_s": r.get("duration_s"),
            "run_id": run_id, "request_id": req, "at": now,
            **({"music": _music_summary(r["music"])} if r.get("music") else {}),
            **({"style": {k: r["style"][k] for k in ("status", "policy", "error") if k in r["style"]}} if r.get("style") else {})}
        by_media[r.get("sha256")] = cid
        summary["recorded"].append(cid)
    b = resolved.get("budget") or {}
    if isinstance(b.get("used_minutes"), int) and not isinstance(b.get("used_minutes"), bool):   # T23 cost ledger
        ledger["usage"] = {"month": str(now)[:7], "actions_minutes_used": b["used_minutes"],
                           "budget_minutes": b.get("budget_minutes"), "measured_at": now, "run_id": run_id}
    reqs = ledger.setdefault("requests", {})
    for rid in resolved.get("handled", []):
        reqs.setdefault(rid, {"state": "HANDLED", "at": now, "run_id": run_id}); summary["handled"].append(rid)
    for x in resolved.get("refused", []):
        rid = x.get("request_id")
        if isinstance(rid, str) and rid:
            reqs.setdefault(rid, {"state": "REFUSED", "problems": x["problems"], "at": now, "run_id": run_id}); summary["handled"].append(rid)
    # A request whose jobs ran is handled whatever their outcome: a failed render is not retried automatically (one
    # explicit new request does that), so a broken job can never loop. Requests still waiting for budget stay open.
    for rid in sorted({x["request_id"] for x in resolved.get("include", [])} - set(resolved.get("pending", []))):
        mine = [y["content_id"] for y in resolved["include"] if y["request_id"] == rid]
        reqs.setdefault(rid, {"state": "HANDLED", "at": now, "run_id": run_id,
                              "rendered": [c for c in mine if c in ledger["produced"]],
                              "not_rendered": [c for c in mine if c not in ledger["produced"]]})
        summary["handled"].append(rid)
    return summary


# ---------------------------------------------------------------- CLI
def _transient(e: BaseException) -> bool:
    """Connection drops, timeouts and 5xx/429 are transient; 4xx (auth, permission, not found) are not."""
    import http.client
    if isinstance(e, urllib.error.HTTPError):
        return e.code >= 500 or e.code == 429
    return isinstance(e, (urllib.error.URLError, http.client.RemoteDisconnected, ConnectionError, TimeoutError))


def _api(path: str, *, attempts: int = 3, opener=urllib.request.urlopen, sleep=None) -> dict:
    """Read-only GitHub GET. A transient failure (one dropped connection broke the 2026-12-04 02:33 UTC scheduled
    resolve, run 47252474031) is retried a bounded number of times; anything else, or a persistent failure, raises."""
    import time
    sleep = sleep or time.sleep
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={
        "Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    for i in range(attempts):
        try:
            with opener(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001 - classified below
            if i == attempts - 1 or not _transient(e):
                raise
            sleep(2 * (i + 1))
    raise AssertionError("unreachable")


WRITE_BATCH_MAX = 12            # scripts per writer run: small, verifiable micro-batches; the writer is re-fired while short


def script_batch(need: dict[str, int], scripts: dict[str, int], inv: dict[str, int], limit: int = WRITE_BATCH_MAX) -> tuple[list[str], dict[str, int]]:
    """Which channels the next writer run serves, and how many scripts each. Priority: fewest unrendered scripts, then
    fewest publish-ready videos, then name. Round-robin one script at a time, so a short batch still spreads across the
    neediest channels instead of filling one channel first."""
    order = sorted((c for c in need if need[c] > 0), key=lambda c: (scripts.get(c, 0), inv.get(c, 0), c))
    alloc = {c: 0 for c in order}
    left = limit
    while left > 0 and any(alloc[c] < need[c] for c in order):
        for c in order:
            if left and alloc[c] < need[c]:
                alloc[c] += 1; left -= 1
    return order, {c: n for c, n in alloc.items() if n}


def plan(ledger: dict, publish_ledger: dict, queue: str = DEFAULT_QUEUE) -> dict:
    """Deterministic replenishment decision for the heartbeat / operator paths (no side effects).
    file_render: inventory below target and eligible scripts exist. write_scripts: unrendered scripts below target."""
    inv = inventory_by_channel(ledger, publish_ledger)
    done = set(ledger.get("produced", {}))
    try:
        cands = [c for c in _auto_candidates(queue) if c["content_id"] not in done and c["content_id"] not in HELD_SCRIPTS]
    except (OSError, ValueError):
        cands = []
    failed = {c for r in ledger.get("requests", {}).values() for c in (r.get("not_rendered") or [])} - done   # as AUTO
    scripts: dict[str, int] = {}
    for c in cands:
        if c["content_id"] not in failed:
            scripts[c["channel_key"]] = scripts.get(c["channel_key"], 0) + 1
    chans = sorted(set(inv) | set(scripts) | {c for c in ("DAAS-LUXURY", "DAAS-TECH", "DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS", "DAAS-FACTS")})
    active = [c for c in chans if c not in PRODUCTION_PAUSED]
    deficit = {c: max(0, INVENTORY_TARGET_PER_CHANNEL - inv.get(c, 0)) if c in active else 0 for c in chans}
    renderable = sum(min(deficit[c], scripts.get(c, 0)) for c in chans)
    per_channel = SCRIPT_TARGET_TOTAL // len(chans)
    need = {c: max(0, per_channel - scripts.get(c, 0)) if c in active else 0 for c in chans}
    order, batch = script_batch(need, scripts, inv)
    return {"inventory": {c: inv.get(c, 0) for c in chans}, "inventory_total": sum(inv.get(c, 0) for c in chans),
            "inventory_target": INVENTORY_TARGET_PER_CHANNEL * len(active), "paused_channels": sorted(PRODUCTION_PAUSED), "deficit": deficit, "unrendered_scripts": {c: scripts.get(c, 0) for c in chans},
            "unrendered_total": sum(scripts.values()), "script_target": per_channel * len(active),
            "file_render": renderable > 0, "max_jobs": min(MAX_JOBS_PER_REQUEST, renderable), "renderable_now": renderable,
            "requests_needed": -(-renderable // MAX_JOBS_PER_REQUEST),
            "write_scripts": any(need.values()),   # one empty channel is a shortage even if others have a surplus
            "scripts_needed_per_channel": need, "script_priority": order, "next_script_batch": batch,
            "scripts_needed_total": sum(need.values())}


def _load(path: str | None, default: dict) -> dict:
    return json.loads(Path(path).read_text()) if path and Path(path).is_file() else default


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--ledger"); r.add_argument("--publish-ledger")
    r.add_argument("--enabled", default=""); r.add_argument("--budget-minutes", default="")
    r.add_argument("--used-minutes", type=int, help="testing/offline; otherwise measured from the Actions API")
    r.add_argument("--live-produced", default="")
    pl = sub.add_parser("plan", help="replenishment decision: inventory vs 48 target, scripts vs 24 target (read-only)")
    pl.add_argument("--ledger", required=True); pl.add_argument("--publish-ledger", required=True)
    c = sub.add_parser("record")
    c.add_argument("--ledger", required=True); c.add_argument("--results", required=True); c.add_argument("--resolved", required=True)
    c.add_argument("--run-id", required=True)
    a = ap.parse_args(argv)
    now = dt.datetime.now(dt.UTC)
    if a.cmd == "plan":
        print(json.dumps(plan(_load(a.ledger, empty_ledger()), _load(a.publish_ledger, {})), indent=1))
        return 0
    if a.cmd == "resolve":
        try:
            budget = int(a.budget_minutes)
        except ValueError:
            budget = 0                                   # unset or garbage budget = nothing renders
        used = a.used_minutes if a.used_minutes is not None else fetch_usage(
            os.environ["GITHUB_REPOSITORY"], now.replace(day=1, hour=0, minute=0, second=0, microsecond=0), _api, now)
        files = sorted(str(p) for p in Path(REQ_DIR).glob("*.json"))
        res = resolve(files, _load(a.ledger, empty_ledger()), enabled=a.enabled.strip().lower() == "true",
                      budget_minutes=max(0, budget), used_minutes=used, publish_ledger=_load(a.publish_ledger, {}),
                      extra_done={x for x in a.live_produced.split(",") if CID.match(x)})
        print(json.dumps(res))
        return 0
    ledger = _load(a.ledger, empty_ledger())
    s = record(ledger, Path(a.results), json.loads(Path(a.resolved).read_text()), a.run_id, now.isoformat(timespec="seconds"))
    Path(a.ledger).write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n")
    print(json.dumps(s))
    return 1 if s["duplicate_media"] else 0


if __name__ == "__main__":
    sys.exit(main())
