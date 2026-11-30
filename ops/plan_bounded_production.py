#!/usr/bin/env python3
"""Offline, fail-closed DAAS production planner. Never renders or publishes."""
import argparse
import json
from collections import Counter
from pathlib import Path

QUOTAS = {"DAAS-Tech": 5, "DAAS-Luxury": 5, "DAAS-Finance": 5,
          "DAAS-Business": 2, "The Money Systems": 2, "DAAS-Facts": 2}
OUTSTANDING = {"RENDERING", "RENDERED_REVIEW_REQUIRED", "EDITORIAL_APPROVED", "SCHEDULED"}
READY = {"SCRIPT_APPROVED", "RENDER_READY"}

def plan(manifest, provider_posts):
    items = manifest["items"]
    ids = [x["content_id"] for x in items]
    if len(ids) != 42 or len(set(ids)) != 42:
        raise ValueError("Authoritative 42 identities missing or duplicated")
    if any(x["channel"] not in QUOTAS for x in items):
        raise ValueError("Unexpected channel in authoritative manifest")
    counts = Counter(x["channel"] for x in items if x["status"] in OUTSTANDING)
    outstanding = sum(counts.values())
    if outstanding > 21:
        raise ValueError("Outstanding inventory exceeds 21")
    active = [p for p in provider_posts if p.get("status") in ("scheduled", "sending")]
    if any(not p.get("content_id") or not p.get("media_sha256") for p in active):
        raise ValueError("Unverified active provider identity; reconcile before production")
    active_ids = [p["content_id"] for p in active]
    active_hashes = [p["media_sha256"] for p in active]
    if len(active_ids) != len(set(active_ids)) or len(active_hashes) != len(set(active_hashes)):
        raise ValueError("Duplicate active provider inventory")
    if any(p["content_id"] not in ids for p in active):
        raise ValueError("Active provider post not mapped to backlog")
    if any(p.get("channel") != next(x["channel"] for x in items if x["content_id"] == p["content_id"]) for p in active):
        raise ValueError("Provider channel mismatch")
    by_id = {x["content_id"]: x for x in items}
    for p in active:
        item = by_id[p["content_id"]]
        if item["status"] not in OUTSTANDING or item.get("publish_authorized") is not True:
            raise ValueError("Active provider post lacks manifest publication approval")
        if item.get("media_sha256") != p["media_sha256"]:
            raise ValueError("Active provider media fingerprint mismatch")
    remaining = 21 - outstanding
    selected = []
    for channel, quota in sorted(QUOTAS.items(), key=lambda entry: (counts[entry[0]], -entry[1], entry[0])):
        for item in sorted((x for x in items if x["channel"] == channel), key=lambda x: x["sequence"]):
            if len(selected) >= remaining or counts[channel] >= quota:
                break
            if item["status"] not in READY or item["content_id"] in active_ids:
                continue
            if item.get("publish_authorized") is True and item["status"] != "EDITORIAL_APPROVED":
                raise ValueError("Contradictory publication authorization")
            selected.append({"content_id": item["content_id"], "channel": channel,
                             "status": item["status"], "action": "PREPARE_ONLY"})
            counts[channel] += 1
    return {"dry_run": True, "render_triggered": False, "publish_triggered": False,
            "inventory_cap": 21, "existing_outstanding": outstanding,
            "selected": selected, "remaining_capacity_after_selection": remaining-len(selected),
            "channel_allocation": dict(counts)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="ops/daas-production-queue-v1.json")
    ap.add_argument("--provider-snapshot", required=True)
    args = ap.parse_args()
    result = plan(json.loads(Path(args.manifest).read_text()),
                  json.loads(Path(args.provider_snapshot).read_text())["posts"])
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
