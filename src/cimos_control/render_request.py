"""Commit-to-render requests: the dispatch route for agents whose GitHub access can write files but cannot call
workflow_dispatch (ChatGPT's connector). A request is a small JSON file under ops/render-requests/.

  {"request_id": "R-20261130-001", "phase": "produce",
   "jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"],
   "requested_by": "ChatGPT for <owner>", "budget_confirmed_by": "<owner name>", "max_jobs": 1}

Produce only: renders go to a review artifact. Delivery, scheduling and publishing stay in the manual omega-pilot
workflow behind named human approval. Resolution is pure and tested; the workflow only executes its output.

  python -m cimos_control.render_request resolve --changed FILE... [--done-content-ids ID,...]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQ_DIR = "ops/render-requests/"
JOB_ROOTS = ("omega-one/",)
MAX_JOBS = 6                  # hard cap per request: one batch, one render at a time
RID = re.compile(r"^R-\d{8}-\d{3}$")


def validate(req: dict, path: str) -> list[str]:
    p: list[str] = []
    if not RID.match(str(req.get("request_id", ""))):
        p.append("REQUEST_ID_FORMAT R-YYYYMMDD-NNN")
    elif not Path(path).name.startswith(req["request_id"]):
        p.append("FILENAME_MUST_START_WITH_REQUEST_ID")
    if req.get("phase") != "produce":
        p.append("ONLY_PHASE_PRODUCE_IS_ALLOWED_HERE")
    for k in ("requested_by", "budget_confirmed_by"):
        if not str(req.get(k, "")).strip():
            p.append(f"{k.upper()}_REQUIRED")
    jobs = req.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        p.append("JOBS_LIST_REQUIRED")
        return p
    cap = min(int(req.get("max_jobs", 1)), MAX_JOBS)
    if len(jobs) > cap:
        p.append(f"TOO_MANY_JOBS {len(jobs)}>{cap}")
    if len(set(jobs)) != len(jobs):
        p.append("DUPLICATE_JOB_IN_REQUEST")
    for j in jobs:
        if not isinstance(j, str) or ".." in j or not j.startswith(JOB_ROOTS) or not j.endswith(".json"):
            p.append(f"JOB_PATH_NOT_ALLOWED {j}")
        elif not Path(j).is_file():
            p.append(f"JOB_FILE_MISSING {j}")
    return p


def resolve(changed: list[str], done: set[str]) -> dict:
    """Return the matrix of jobs to produce, plus every skip/refusal with its reason. Never raises on bad input."""
    out = {"include": [], "skipped": [], "refused": []}
    seen: set[str] = set()
    for f in sorted(changed):
        if not f.startswith(REQ_DIR) or not f.endswith(".json") or not Path(f).is_file():
            continue                                   # deleted or unrelated files never trigger work
        try:
            req = json.loads(Path(f).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            out["refused"].append({"request": f, "problems": [f"UNREADABLE {type(e).__name__}"]}); continue
        probs = validate(req, f)
        if probs:
            out["refused"].append({"request": f, "problems": probs}); continue
        for j in req["jobs"]:
            cid = json.loads(Path(j).read_text(encoding="utf-8")).get("content_id", "")
            if cid in done:
                out["skipped"].append({"job": j, "content_id": cid, "reason": "ALREADY_PRODUCED_ARTIFACT_EXISTS"})
            elif cid in seen:
                out["skipped"].append({"job": j, "content_id": cid, "reason": "DUPLICATE_IN_THIS_PUSH"})
            else:
                seen.add(cid)
                out["include"].append({"job": j, "content_id": cid, "request_id": req["request_id"]})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["resolve"])
    ap.add_argument("--changed", nargs="*", default=[])
    ap.add_argument("--done-content-ids", default="")
    a = ap.parse_args(argv)
    r = resolve(a.changed, {x for x in a.done_content_ids.split(",") if x})
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
