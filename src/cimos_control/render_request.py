"""Commit-to-render requests: the dispatch route for agents whose GitHub access can write files but cannot call
workflow_dispatch (ChatGPT's connector). A request is a NEW JSON file under ops/render-requests/ on main.

  {"request_id": "R-20261130-001", "phase": "produce", "requested_by": "ChatGPT for <owner>", "max_jobs": 1,
   "jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"]}

  jobs may instead be "AUTO": the next eligible jobs from the queue manifest (default: batch 18), FIFO within each
  channel and balanced across channels (the channel with the fewest produced videos goes first).

Controls (all fail closed):
  * Owner-only repository variables: OMEGA_RENDER_ENABLED must be "true" (kill switch) and OMEGA_RENDER_MONTHLY_CAP
    caps videos rendered per calendar month (UTC). Only repo admins can set variables, so this is verified owner
    confirmation, unlike a name typed into a file. Usage is counted from the workflow's own run history.
  * Produce only, <= 6 jobs per request, one render at a time, per-job timeout in the workflow.
  * Durable duplicate prevention: a content_id with a SUCCESSFUL produce job in run history (kept after artifacts
    expire) or a live produced-* artifact is never re-rendered, unless force_rerender is true with a written reason.
  * Only newly ADDED request files trigger work; edits to old requests do nothing.
Resolution is pure; the workflow passes in what it fetched from the GitHub API.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQ_DIR = "ops/render-requests/"
MAX_JOBS = 6
RID = re.compile(r"^R-\d{8}-\d{3}$")
CID = re.compile(r"^[A-Z]{3}-\d{8}-\d{3}$")
JOB_PATH = re.compile(r"^omega-one/batch-[0-9A-Za-z_-]+/jobs/([A-Z]{3}-\d{8}-\d{3})\.json$")
DEFAULT_QUEUE = "omega-one/batch-18-2026-11-30/batch_18_jobs_manifest.json"
KEYS = {"request_id", "phase", "jobs", "requested_by", "max_jobs", "queue", "force_rerender", "rerender_reason", "notes",
        "budget_confirmed_by"}   # budget_confirmed_by is accepted for old requests but no longer trusted


def _job_problems(path: str) -> tuple[list[str], str]:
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
    from . import channel_registry as cr, job_spec as js   # full spec validation before any minute is spent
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
        if not isinstance(q, str) or not q.startswith("omega-one/") or ".." in q or not Path(q).is_file():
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


def _auto_candidates(queue_path: str) -> list[dict]:
    """Queue manifest order = FIFO. Returns [{job, content_id, channel_key, fifo}]."""
    q = json.loads(Path(queue_path).read_text(encoding="utf-8"))
    out = []
    for i, it in enumerate(q.get("items", [])):
        cid = it.get("content_id", "")
        path = str(Path(queue_path).parent / "jobs" / f"{cid}.json")
        out.append({"job": path, "content_id": cid, "channel_key": it.get("channel_key", ""), "fifo": i})
    return out


def resolve(added: list[str], done: set[str], *, enabled: bool, monthly_cap: int, used_this_month: int,
            produced_by_channel: dict[str, int] | None = None) -> dict:
    """Matrix of jobs to produce plus every refusal/skip with its reason. Never raises on bad input."""
    out = {"include": [], "skipped": [], "refused": [], "budget": {"enabled": enabled, "monthly_cap": monthly_cap,
                                                                    "used_this_month": used_this_month}}
    remaining = max(0, monthly_cap - used_this_month) if enabled else 0
    seen_cids: set[str] = set()
    seen_rids: set[str] = set()
    counts = dict(produced_by_channel or {})
    for f in sorted(added):
        if not f.startswith(REQ_DIR) or not f.endswith(".json") or not Path(f).is_file():
            continue                                    # deleted or unrelated files never trigger work
        try:
            req = json.loads(Path(f).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            out["refused"].append({"request": f, "problems": [f"UNREADABLE {type(e).__name__}"]}); continue
        probs = validate(req, f)
        if not probs and req["request_id"] in seen_rids:
            probs = ["DUPLICATE_REQUEST_ID_IN_PUSH"]
        if probs:
            out["refused"].append({"request": f, "problems": probs}); continue
        seen_rids.add(req["request_id"])
        if not enabled:
            out["refused"].append({"request": f, "problems": ["RENDER_DISABLED_BY_OWNER (repo variable OMEGA_RENDER_ENABLED != true)"]})
            continue
        force = req.get("force_rerender") is True
        limit = req.get("max_jobs", 1)
        if req["jobs"] == "AUTO":
            cands = [c for c in _auto_candidates(req.get("queue", DEFAULT_QUEUE))
                     if c["content_id"] not in done and c["content_id"] not in seen_cids and not _job_problems(c["job"])[0]]
            picked = []
            while cands and len(picked) < limit:         # balance channels, FIFO inside each channel
                c = min(cands, key=lambda x: (counts.get(x["channel_key"], 0), x["fifo"]))
                cands.remove(c); picked.append(c); counts[c["channel_key"]] = counts.get(c["channel_key"], 0) + 1
            jobs = [(c["job"], c["content_id"]) for c in picked]
            if not jobs:
                out["skipped"].append({"request": f, "reason": "AUTO_NOTHING_ELIGIBLE"})
        else:
            jobs = [(j, _job_problems(j)[1]) for j in req["jobs"]]
        for path, cid in jobs:
            if cid in done and not force:
                out["skipped"].append({"job": path, "content_id": cid, "reason": "ALREADY_PRODUCED"}); continue
            if cid in seen_cids:
                out["skipped"].append({"job": path, "content_id": cid, "reason": "DUPLICATE_IN_THIS_PUSH"}); continue
            if remaining <= 0:
                out["skipped"].append({"job": path, "content_id": cid, "reason": "MONTHLY_CAP_REACHED"}); continue
            remaining -= 1
            seen_cids.add(cid)
            out["include"].append({"job": path, "content_id": cid, "request_id": req["request_id"]})
    return out


def history_summary(runs_jobs: list[dict], month_prefix: str) -> dict:
    """runs_jobs: [{"created_at": ISO, "jobs": [{"name": ..., "conclusion": ...}]}] from the Actions API.
    A produce job's name is 'produce <CONTENT_ID>'. Successful ones are durable 'done'; every completed one
    (success/failure/timed_out) consumed minutes and counts against the monthly cap."""
    done, used, by_channel = set(), 0, {}
    for run in runs_jobs:
        for j in run.get("jobs", []):
            m = re.match(r"^produce ([A-Z]{3}-\d{8}-\d{3})$", str(j.get("name", "")))
            if not m:
                continue
            if j.get("conclusion") == "success":
                done.add(m.group(1))
            if j.get("conclusion") in ("success", "failure", "timed_out") and str(run.get("created_at", "")).startswith(month_prefix):
                used += 1
    for cid in done:
        by_channel[cid[:3]] = by_channel.get(cid[:3], 0) + 1
    return {"done": sorted(done), "used_this_month": used, "produced_by_prefix": by_channel}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["resolve"])
    ap.add_argument("--added", nargs="*", default=[])
    ap.add_argument("--history", required=True, help="JSON file: list of runs with their jobs (from the Actions API)")
    ap.add_argument("--live-produced", default="", help="comma-separated content_ids with live produced-* artifacts")
    ap.add_argument("--enabled", default="")
    ap.add_argument("--monthly-cap", default="")
    ap.add_argument("--month", required=True, help="YYYY-MM (UTC)")
    a = ap.parse_args(argv)
    h = history_summary(json.loads(Path(a.history).read_text()), a.month)
    done = set(h["done"]) | {x for x in a.live_produced.split(",") if CID.match(x)}
    try:
        cap = int(a.monthly_cap)
    except ValueError:
        cap = 0                                          # unset or garbage cap = nothing renders
    prefix_to_channel = {"LUX": "DAAS-LUXURY", "TEC": "DAAS-TECH", "FIN": "DAAS-FINANCE", "BIZ": "DAAS-BUSINESS",
                         "MON": "MONEY-SYSTEMS", "FAC": "DAAS-FACTS"}
    by_channel = {prefix_to_channel.get(k, k): v for k, v in h["produced_by_prefix"].items()}
    r = resolve(a.added, done, enabled=a.enabled.strip().lower() == "true", monthly_cap=max(0, cap),
                used_this_month=h["used_this_month"], produced_by_channel=by_channel)
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
