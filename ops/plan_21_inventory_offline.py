#!/usr/bin/env python3
"""Read-only DAAS FIFO inventory planner. Never schedules, renders or approves media."""
import argparse
import datetime as dt
import json
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

CHANNELS = ("DAAS-Tech", "DAAS-Luxury", "DAAS-Finance",
            "DAAS-Business", "The Money Systems", "DAAS-Facts")
CAP = dict(zip(CHANNELS, (5, 5, 5, 2, 2, 2)))
READY = {"APPROVED", "QA_APPROVED", "SCHEDULED", "RENDERED_REVIEW_REQUIRED"}

def plan(queue, now=None):
    items = queue["items"]
    ids = [x["content_id"] for x in items]
    if len(items) != 42 or len(set(ids)) != 42:
        raise ValueError("authoritative backlog must contain 42 unique IDs")
    if Counter(x["channel"] for x in items) != Counter({c: 7 for c in CHANNELS}):
        raise ValueError("backlog channel distribution changed")
    if any(x.get("publish_authorized") and x.get("status") not in {"APPROVED", "QA_APPROVED", "SCHEDULED"} for x in items):
        raise ValueError("publication flag contradicts editorial state")
    hashes = [x.get("media_sha256") for x in items if x.get("media_sha256")]
    if len(hashes) != len(set(hashes)):
        raise ValueError("duplicate media SHA-256 across backlog identities")
    selected = []
    for channel in CHANNELS:
        fifo = sorted((x for x in items if x["channel"] == channel), key=lambda x: x["sequence"])
        if [x["sequence"] for x in fifo] != list(range(1, 8)):
            raise ValueError("invalid FIFO sequence: " + channel)
        selected.extend(fifo[:CAP[channel]])
    if len(selected) != 21:
        raise ValueError("inventory cap mismatch")
    now = now or dt.datetime.now(ZoneInfo("America/Los_Angeles"))
    if now.tzinfo is None:
        raise ValueError("now must be timezone aware")
    local = now.astimezone(ZoneInfo("America/Los_Angeles"))
    slots = []
    day = 0
    while len(slots) < 7 * len(CHANNELS):
        date = local.date() + dt.timedelta(days=day)
        day += 1
        at = dt.datetime.combine(date, dt.time(9), ZoneInfo("America/Los_Angeles"))
        if at <= local:
            continue
        for channel in CHANNELS:
            slots.append({"channel": channel, "at": at.isoformat(), "content_id": None,
                          "provider_confirmed": False})
    # Selection is a planning ceiling, not 21 produced or approved videos.
    # Fail closed: only explicit editorial authorization counts as publish-ready.
    approved = [x["content_id"] for x in selected
                if x.get("publish_authorized") is True and x["status"] in {"APPROVED", "QA_APPROVED"}]
    outstanding = [x["content_id"] for x in selected
                   if x["status"] in {"APPROVED", "QA_APPROVED", "SCHEDULED", "RENDERED_REVIEW_REQUIRED"}]
    return {"inventory_cap": 21, "selected_ids": [x["content_id"] for x in selected],
            "planned_not_produced_count": len(selected) - len(outstanding),
            "outstanding_candidate_count": len(outstanding),
            "editorially_authorized_count": len(approved),
            "editorially_authorized_ids": approved,
            "review_required": [x["content_id"] for x in selected if x["status"] == "RENDERED_REVIEW_REQUIRED"],
            "authorized_for_publication": [x["content_id"] for x in selected if x.get("publish_authorized") is True],
            "slots_unverified": slots,
            "warning": "Proposed reference slots only. Reconcile both Buffer organizations, sent IDs, media hashes, active GitHub jobs and billing before dispatch."}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", default="ops/daas-production-queue-v1.json")
    args = parser.parse_args()
    print(json.dumps(plan(json.loads(Path(args.queue).read_text())), indent=2))

if __name__ == "__main__":
    main()
