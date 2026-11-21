#!/usr/bin/env python3
"""Read-only DAAS manifest integrity and production admission gate. Stdlib only."""
import argparse
import json
from collections import Counter
from pathlib import Path
import re
from urllib.parse import urlparse

CHANNELS = ("DAAS-Luxury", "DAAS-Tech", "DAAS-Finance",
            "DAAS-Business", "The Money Systems", "DAAS-Facts")
LIMITS = {"DAAS-Luxury": 5, "DAAS-Tech": 5, "DAAS-Finance": 5,
          "DAAS-Business": 2, "The Money Systems": 2, "DAAS-Facts": 2}
READY = {"EDITORIAL_APPROVED", "SCHEDULED", "PUBLISHED"}
REQUIRES_MEDIA = {"RENDERED_REVIEW_REQUIRED", "EDITORIAL_APPROVED", "SCHEDULED", "PUBLISHED"}

def validate(manifest):
    errors = []
    items = manifest.get("items", [])
    ids = [i.get("content_id") for i in items]
    if len(items) != 42: errors.append("expected exactly 42 backlog entries")
    if len(set(ids)) != len(ids): errors.append("duplicate content_id")
    counts = Counter(i.get("channel") for i in items)
    if set(counts) != set(CHANNELS) or any(counts[c] != 7 for c in CHANNELS):
        errors.append("expected seven items for each of six approved channels")
    for channel in CHANNELS:
        seq = sorted(i.get("sequence") for i in items if i.get("channel") == channel)
        if seq != list(range(1, 8)): errors.append(f"{channel}: noncontiguous FIFO sequences")
    media_owners = {}
    provider_owners = {}
    for i in items:
        cid = i.get("content_id")
        status = i.get("status")
        if not cid or not i.get("topic") or not status:
            errors.append(f"{cid}: missing identity, topic or status")
        if i.get("publish_authorized") and status not in READY:
            errors.append(f"{cid}: publishing authorized before editorial approval")
        if status in {"EDITORIAL_APPROVED", "SCHEDULED", "PUBLISHED"} and not (i.get("media_sha256") and i.get("public_mp4_url")):
            errors.append(f"{cid}: approved/scheduled without verified media hash and URL")
        if status in REQUIRES_MEDIA:
            digest = i.get("media_sha256")
            url = i.get("public_mp4_url")
            if digest and not re.fullmatch(r"[0-9a-fA-F]{64}", str(digest)):
                errors.append(f"{cid}: invalid SHA-256 format")
            if url and (urlparse(str(url)).scheme != "https" or not urlparse(str(url)).netloc):
                errors.append(f"{cid}: media URL must be absolute HTTPS")
            if digest:
                prior = media_owners.setdefault(str(digest).lower(), cid)
                if prior != cid:
                    errors.append(f"{cid}: duplicate media hash already assigned to {prior}")
        provider_id = i.get("provider_post_id")
        if provider_id:
            prior = provider_owners.setdefault(str(provider_id), cid)
            if prior != cid:
                errors.append(f"{cid}: duplicate provider post ID already assigned to {prior}")
        if status in {"EDITORIAL_APPROVED", "SCHEDULED", "PUBLISHED"} and not i.get("publish_authorized"):
            errors.append(f"{cid}: provider state without editorial publish authorization")
        if status == "SCHEDULED" and not (i.get("provider_post_id") and i.get("scheduled_at")):
            errors.append(f"{cid}: scheduled without provider confirmation")
        if status == "PUBLISHED" and not (i.get("publication_url") and i.get("provider_post_id")):
            errors.append(f"{cid}: published without publication URL")
    active = [i for i in items if i.get("status") in {"EDITORIAL_APPROVED", "SCHEDULED", "RENDERED_REVIEW_REQUIRED", "RENDERING"}]
    if len(active) > 21: errors.append("21-item concurrent inventory cap exceeded")
    # Enforce FIFO admission: later entries cannot become approved or scheduled
    # while an earlier entry remains in research, rendering or editorial review.
    # Published predecessors are allowed because they have completed the queue.
    admitted = {"EDITORIAL_APPROVED", "SCHEDULED", "PUBLISHED"}
    for channel in CHANNELS:
        ordered = sorted((i for i in items if i.get("channel") == channel),
                         key=lambda i: i["sequence"])
        blocked_predecessors = []
        for item in ordered:
            if item.get("status") in admitted and blocked_predecessors:
                errors.append(f"{item.get('content_id')}: FIFO admission blocked by "
                              + ", ".join(blocked_predecessors))
            if item.get("status") not in admitted:
                blocked_predecessors.append(item.get("content_id"))
    for channel in CHANNELS:
        n = sum(i.get("channel") == channel for i in active)
        if n > LIMITS[channel]:
            errors.append(f"{channel}: provisional allocation {LIMITS[channel]} exceeded")
    return errors, counts, active

def main():
    p = argparse.ArgumentParser()
    p.add_argument("manifest", nargs="?", default="ops/daas-production-queue-v1.json")
    args = p.parse_args()
    data = json.loads(Path(args.manifest).read_text())
    errors, counts, active = validate(data)
    print(json.dumps({"ok": not errors, "backlog": sum(counts.values()),
                      "active_inventory": len(active), "channel_counts": dict(counts),
                      "errors": errors}, indent=2))
    raise SystemExit(1 if errors else 0)

if __name__ == "__main__":
    main()
