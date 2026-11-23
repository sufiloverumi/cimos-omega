#!/usr/bin/env python3
"""Fail-closed, offline DAAS dispatch planner. Never renders or publishes.
Reads the authoritative 42-ID ledger and emits one eligible identity at most.
Approval and provider reconciliation are external prerequisites, never inferred.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

CHANNEL_CAPS = {
    "DAAS-Tech": 5, "DAAS-Luxury": 5, "DAAS-Finance": 5,
    "DAAS-Business": 2, "The Money Systems": 2, "DAAS-Facts": 2,
}
READY = {"RENDER_APPROVED", "READY_TO_RENDER"}

def plan(backlog, provider, jobs, resources):
    items = backlog["items"]
    ids = [i["content_id"] for i in items]
    if len(items) != 42 or len(ids) != len(set(ids)):
        return {"dispatch_allowed": False, "reason": "invalid_authoritative_backlog"}
    if any(i["channel"] not in CHANNEL_CAPS for i in items):
        return {"dispatch_allowed": False, "reason": "unauthorized_channel"}
    if not provider.get("both_organizations_reconciled") or not provider.get("sent_history_reconciled") or not provider.get("media_hashes_reconciled"):
        return {"dispatch_allowed": False, "reason": "provider_reconciliation_incomplete"}
    if not jobs.get("repository_wide_reconciled") or jobs.get("active_render_count") != 0:
        return {"dispatch_allowed": False, "reason": "jobs_unreconciled_or_active"}
    if not resources.get("billing_current_verified") or not resources.get("storage_bytes_verified") or not resources.get("zero_paid_overage_enforced"):
        return {"dispatch_allowed": False, "reason": "resource_headroom_unverified"}
    active = provider.get("active_content_ids", [])
    if len(active) != len(set(active)):
        return {"dispatch_allowed": False, "reason": "duplicate_active_content_ids"}
    outstanding = set(active)
    for item in items:
        if item["status"] in {"RENDERED_REVIEW_REQUIRED", "RENDER_APPROVED", "READY_TO_RENDER", "RENDERING", "READY_TO_SCHEDULE"}:
            outstanding.add(item["content_id"])
    if len(outstanding) >= 21:
        return {"dispatch_allowed": False, "reason": "inventory_cap_reached"}
    counts = Counter()
    for item in items:
        if item["content_id"] in outstanding:
            counts[item["channel"]] += 1
    eligible = []
    for item in items:
        if item["status"] not in READY or item["content_id"] in active:
            continue
        if counts[item["channel"]] >= CHANNEL_CAPS[item["channel"]]:
            continue
        if not (item.get("script_editorial_approved") is True and item.get("visual_rights_verified") is True):
            continue
        if not item.get("script_path") or not item.get("source_urls"):
            continue
        if item.get("render_attempts", 0) > 1 or item.get("publish_authorized") is True:
            continue
        eligible.append(item)
    if not eligible:
        return {"dispatch_allowed": False, "reason": "no_approved_unique_render_candidate", "outstanding": len(outstanding)}
    eligible.sort(key=lambda i: (counts[i["channel"]], i["sequence"], i["content_id"]))
    chosen = eligible[0]
    return {"dispatch_allowed": False, "reason": "offline_candidate_only_requires_atomic_lease_and_fresh_provider_check",
            "candidate_content_id": chosen["content_id"], "channel": chosen["channel"], "outstanding": len(outstanding)}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--backlog", default="ops/daas-production-queue-v1.json")
    p.add_argument("--provider-snapshot", required=True)
    p.add_argument("--jobs-snapshot", required=True)
    p.add_argument("--resources-snapshot", required=True)
    args = p.parse_args()
    read = lambda path: json.loads(Path(path).read_text())
    print(json.dumps(plan(read(args.backlog), read(args.provider_snapshot),
                          read(args.jobs_snapshot), read(args.resources_snapshot)), indent=2))

if __name__ == "__main__":
    main()
