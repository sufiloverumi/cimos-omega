#!/usr/bin/env python3
"""Read-only production admission plan. Never starts a render or grants approval."""
import argparse
import json
from collections import Counter
from pathlib import Path

CHANNELS = ("DAAS-Luxury", "DAAS-Tech", "DAAS-Finance",
            "DAAS-Business", "The Money Systems", "DAAS-Facts")
LIMITS = dict(zip(CHANNELS, (5, 5, 5, 2, 2, 2)))
ACTIVE = {"RENDERING", "RENDERED_REVIEW_REQUIRED", "EDITORIAL_APPROVED", "SCHEDULED"}
ELIGIBLE = {"SCRIPT_APPROVED", "READY_TO_RENDER"}

def plan(manifest):
    items = manifest["items"]
    active = [x for x in items if x.get("status") in ACTIVE]
    counts = Counter(x["channel"] for x in active)
    blockers = []
    if len(items) != 42 or len({x["content_id"] for x in items}) != 42:
        return {"selected": None, "blockers": ["invalid backlog identity count"]}
    if len(active) >= 21:
        blockers.append("21-item outstanding inventory cap reached")
    if any(x.get("status") == "RENDERING" for x in items):
        blockers.append("existing active render: reconcile GitHub jobs first")
    if blockers:
        return {"selected": None, "blockers": blockers, "active_inventory": len(active)}
    candidates = []
    for channel in CHANNELS:
        if counts[channel] >= LIMITS[channel]:
            continue
        pending = sorted((x for x in items if x["channel"] == channel
                          and x.get("status") not in {"PUBLISHED", "SCHEDULED",
                              "EDITORIAL_APPROVED", "RENDERED_REVIEW_REQUIRED"}),
                         key=lambda x: x["sequence"])
        if not pending:
            continue
        first = pending[0]
        if first.get("status") not in ELIGIBLE:
            continue
        if not first.get("script_sha256") or not first.get("sources") or not first.get("script_review_approved"):
            continue
        candidates.append((counts[channel], CHANNELS.index(channel), first))
    selected = min(candidates, default=None, key=lambda x: (x[0], x[1]))
    if not selected:
        blockers.append("no FIFO item has sourced, reviewed script and render-ready state")
    return {"selected": selected[2]["content_id"] if selected else None,
            "active_inventory": len(active), "channel_inventory": dict(counts),
            "blockers": blockers,
            "external_preflight_required": ["GitHub in-flight jobs", "current billing and storage",
                "render authorization", "unique media hash", "existing Buffer/provider identities"]}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("manifest", nargs="?", default="ops/daas-production-queue-v1.json")
    a = p.parse_args()
    print(json.dumps(plan(json.loads(Path(a.manifest).read_text())), indent=2))
