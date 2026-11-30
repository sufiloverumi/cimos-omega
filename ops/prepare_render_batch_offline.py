#!/usr/bin/env python3
"""Fail-closed manifest render dispatch preparation; never starts compute."""
import argparse
import json
import math
from urllib.parse import urlsplit
from pathlib import Path
try:
    from .plan_bounded_production import plan
except ImportError:  # Support direct invocation: python ops/prepare_render_batch_offline.py
    from plan_bounded_production import plan

def prepare(manifest, posts, jobs, resources):
    # An empty jobs list is not proof that all repository runs were inspected.
    if resources.get("repository_jobs_reconciled") is not True:
        raise ValueError("Complete repository-wide in-flight jobs reconciliation required")
    if not isinstance(jobs, list) or any(not isinstance(j, dict) or "status" not in j for j in jobs):
        raise ValueError("Malformed or incomplete jobs snapshot")
    if any(j.get("status") in ("queued", "in_progress", "waiting", "pending", "requested") for j in jobs):
        raise ValueError("Active render job exists; do not start another batch")
    from datetime import datetime, timezone
    try:
        checked = datetime.fromisoformat(resources["verified_at"].replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        fresh = checked.tzinfo is not None and 0 <= (now - checked).total_seconds() <= 3600
    except (KeyError, AttributeError, TypeError, ValueError):
        fresh = False
    if not fresh or resources.get("billing_month") != now.strftime("%Y-%m"):
        raise ValueError("Current-month live billing verification required")
    if type(resources.get("net_billable_usd")) not in (int, float) or not math.isfinite(resources["net_billable_usd"]) or resources["net_billable_usd"] != 0:
        raise ValueError("Zero paid spend not verified")
    if type(resources.get("remaining_included_compute_usd")) not in (int, float) or not math.isfinite(resources["remaining_included_compute_usd"]) or resources["remaining_included_compute_usd"] <= 0:
        raise ValueError("Included compute headroom not verified")
    if type(resources.get("remaining_storage_bytes")) is not int or resources["remaining_storage_bytes"] <= 0:
        raise ValueError("Storage byte headroom not verified")
    if type(resources.get("enforced_spending_limit_usd")) not in (int, float) or not math.isfinite(resources["enforced_spending_limit_usd"]) or not 0 <= resources["enforced_spending_limit_usd"] <= 10:
        raise ValueError("GitHub spending ceiling not verified")
    # Remaining free capacity must cover the *estimated next job*, not merely be positive.
    # Unknown estimates fail closed; no paid overage is permitted.
    estimate_compute = resources.get("next_job_estimated_compute_usd")
    estimate_storage = resources.get("next_job_estimated_storage_bytes")
    if type(estimate_compute) not in (int, float) or not math.isfinite(estimate_compute) or not 0 < estimate_compute <= resources["remaining_included_compute_usd"]:
        raise ValueError("Next render compute estimate missing or exceeds free headroom")
    if type(estimate_storage) is not int or not 0 < estimate_storage <= resources["remaining_storage_bytes"]:
        raise ValueError("Next render storage estimate missing or exceeds free headroom")
    result = plan(manifest, posts)
    by_id = {x["content_id"]: x for x in manifest["items"]}
    candidates = []
    for candidate in result["selected"]:
        item = by_id[candidate["content_id"]]
        script_path = item.get("script_path")
        source_urls = item.get("source_urls")
        if not isinstance(script_path, str) or not script_path.startswith("scripts/") or not script_path.endswith(".md") or ".." in Path(script_path).parts:
            continue
        if not isinstance(source_urls, list) or not source_urls or any(not isinstance(url, str) or urlsplit(url).scheme != "https" or not urlsplit(url).hostname for url in source_urls):
            continue
        if item.get("script_editorial_approved") is not True or item.get("visual_rights_verified") is not True:
            continue
        # Do not rerender delivered candidates, including the successful Facts canary.
        # Missing or malformed attempt counters cannot be treated as a fresh attempt.
        attempts = item.get("render_attempts")
        if type(attempts) is not int or attempts < 0 or attempts > 1:
            continue
        if item.get("status") not in ("SCRIPT_APPROVED", "RENDER_READY"):
            continue
        if item.get("render_artifact_id") or item.get("media_sha256") or item.get("r2_public_url"):
            continue
        candidates.append({"content_id": item["content_id"], "channel": item["channel"],
                           "script_path": item["script_path"], "action": "MANUAL_DISPATCH_REVIEW"})
    return {"dry_run": True, "cloud_job_triggered": False, "publishing_authorized": False,
            "candidates": candidates[:1], "inventory_cap": 21,
            "blocked_without_approval": len(result["selected"]) - len(candidates)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--provider-snapshot", required=True)
    ap.add_argument("--jobs-snapshot", required=True)
    ap.add_argument("--resource-snapshot", required=True)
    args = ap.parse_args()
    read = lambda p: json.loads(Path(p).read_text())
    print(json.dumps(prepare(read(args.manifest), read(args.provider_snapshot)["posts"],
                             read(args.jobs_snapshot)["jobs"], read(args.resource_snapshot)), indent=2))

if __name__ == "__main__":
    main()
