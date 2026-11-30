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
    "DAAS-Facts": 2,
}
KNOWN_CHANNELS = set(CHANNEL_CAPS) | {"DAAS-Business", "The Money Systems"}
READY = {"SCRIPT_APPROVED", "RENDER_READY"}

def plan(backlog, provider, jobs, resources):
    items = backlog["items"]
    ids = [i["content_id"] for i in items]
    if len(items) != 42 or len(ids) != len(set(ids)):
        return {"dispatch_allowed": False, "reason": "invalid_authoritative_backlog"}
    if any(i["channel"] not in KNOWN_CHANNELS for i in items):
        return {"dispatch_allowed": False, "reason": "unauthorized_channel"}
    items = [i for i in items if i["channel"] in CHANNEL_CAPS]
    if not provider.get("both_organizations_reconciled") or not provider.get("sent_history_reconciled") or not provider.get("media_hashes_reconciled"):
        return {"dispatch_allowed": False, "reason": "provider_reconciliation_incomplete"}
    if not jobs.get("repository_wide_reconciled") or jobs.get("active_render_count") != 0:
        return {"dispatch_allowed": False, "reason": "jobs_unreconciled_or_active"}
    if not resources.get("billing_current_verified") or not resources.get("storage_bytes_verified") or not resources.get("zero_paid_overage_enforced"):
        return {"dispatch_allowed": False, "reason": "resource_headroom_unverified"}
    active = provider.get("active_content_ids", [])
    if len(active) != len(set(active)):
        return {"dispatch_allowed": False, "reason": "duplicate_active_content_ids"}
    scoped_ids = {i["content_id"] for i in items}
    outstanding = set(active) & scoped_ids
    for item in items:
        if item["status"] in {"RENDERED_REVIEW_REQUIRED", "RENDERING", "READY_TO_SCHEDULE", "SCHEDULED"}:
            outstanding.add(item["content_id"])
    if len(outstanding) >= sum(CHANNEL_CAPS.values()):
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
        if type(item.get("render_attempts")) is not int or not 0 <= item["render_attempts"] <= 1 or item.get("publish_authorized") is True:
            continue
        if any(item.get(k) for k in ("media_url", "r2_public_url", "render_artifact_id", "media_sha256")):
            continue
        eligible.append(item)
    if not eligible:
        return {"dispatch_allowed": False, "reason": "no_approved_unique_render_candidate", "outstanding": len(outstanding)}
    # Rendering FIFO permits already rendered predecessors; publishing FIFO remains external.
    # A later render must not overtake an earlier unrendered or in-flight identity.
    eligible = [item for item in eligible if not any(
        earlier["channel"] == item["channel"]
        and earlier["sequence"] < item["sequence"]
        and earlier["status"] not in {"PUBLISHED", "CANCELLED", "RENDERED_REVIEW_REQUIRED", "READY_TO_SCHEDULE", "SCHEDULED"}
        for earlier in items
    )]
    if not eligible:
        return {"dispatch_allowed": False, "reason": "fifo_predecessor_not_complete", "outstanding": len(outstanding)}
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
