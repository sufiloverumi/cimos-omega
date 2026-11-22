#!/usr/bin/env python3
"""Read-only Buffer/manifest reconciliation. Never approves or publishes media.

Input: JSON with "posts" array of provider records (id, channel, status,
content_id, media_sha256, scheduled_at, publication_url). Missing identity
is reported as unverified, never inferred from title or media URL.
"""
import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CHANNELS = ("DAAS-Luxury", "DAAS-Tech", "DAAS-Finance",
            "DAAS-Business", "The Money Systems", "DAAS-Facts")
PACIFIC = ZoneInfo("America/Los_Angeles")
ACTIVE = {"scheduled", "sending"}
OUTSTANDING = {"RENDERING", "RENDERED_REVIEW_REQUIRED", "EDITORIAL_APPROVED", "SCHEDULED"}

def reconcile(manifest, posts, now):
    items_by_id = {item["content_id"]: item for item in manifest["items"]}
    ids = set(items_by_id)
    errors, warnings = [], []
    future = defaultdict(list)
    approved_future = defaultdict(list)
    seen_provider = set()
    seen_content = defaultdict(list)
    seen_hash = defaultdict(list)
    for post in posts:
        pid = post.get("id")
        if not pid or pid in seen_provider:
            errors.append("missing_or_duplicate_provider_id")
            continue
        seen_provider.add(pid)
        channel = post.get("channel")
        if channel not in CHANNELS:
            errors.append({"post_id": pid, "reason": "active_unknown_channel"}) if post.get("status") in ACTIVE else warnings.append({"post_id": pid, "reason": "unknown_channel"})
            continue
        cid, digest = post.get("content_id"), post.get("media_sha256")
        if not cid or cid not in ids:
            warnings.append({"post_id": pid, "reason": "backlog_identity_unverified"})
        else:
            seen_content[cid].append(pid)
            if items_by_id[cid].get("channel") != channel:
                errors.append({"post_id": pid, "content_id": cid, "reason": "manifest_channel_mismatch"})
            if post.get("status") in ACTIVE and (items_by_id[cid].get("status") != "SCHEDULED" or not items_by_id[cid].get("publish_authorized", False)):
                errors.append({"post_id": pid, "content_id": cid, "reason": "active_post_without_manifest_publish_approval"})
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            warnings.append({"post_id": pid, "reason": "media_hash_unverified"})
        else:
            seen_hash[digest].append(pid)
        if post.get("status") in ACTIVE:
            try:
                scheduled_raw = datetime.fromisoformat(post["scheduled_at"].replace("Z", "+00:00"))
                if scheduled_raw.tzinfo is None or scheduled_raw.utcoffset() is None:
                    raise ValueError("schedule lacks timezone")
                scheduled = scheduled_raw.astimezone(PACIFIC)
                if scheduled > now:
                    future[channel].append((scheduled, pid))
                    if (cid in ids and items_by_id[cid].get("channel") == channel
                            and items_by_id[cid].get("status") == "SCHEDULED"
                            and items_by_id[cid].get("publish_authorized") is True
                            and isinstance(digest, str) and len(digest) == 64
                            and all(c in "0123456789abcdef" for c in digest)
                            and items_by_id[cid].get("media_sha256") == digest):
                        approved_future[channel].append((scheduled, pid))
            except (KeyError, ValueError, AttributeError):
                warnings.append({"post_id": pid, "reason": "invalid_schedule"})
        if post.get("status") == "sent" and not post.get("publication_url"):
            warnings.append({"post_id": pid, "reason": "youtube_url_unverified"})
    for cid, pids in seen_content.items():
        if len(pids) > 1:
            warnings.append({"content_id": cid, "post_ids": pids, "reason": "duplicate_content_id"})
    for digest, pids in seen_hash.items():
        if len(pids) > 1:
            warnings.append({"sha256": digest, "post_ids": pids, "reason": "duplicate_media_bytes"})
    # A repeated content identity or byte-identical video must never fill
    # multiple approved slots, even if Buffer reports separate post IDs.
    duplicated_content = {cid for cid, pids in seen_content.items() if len(pids) > 1}
    duplicated_hashes = {digest for digest, pids in seen_hash.items() if len(pids) > 1}
    if duplicated_content or duplicated_hashes:
        for post in posts:
            if post.get("status") in ACTIVE and (post.get("content_id") in duplicated_content
                                                  or post.get("media_sha256") in duplicated_hashes):
                errors.append({"post_id": post.get("id"), "reason": "duplicate_active_inventory_identity"})
        # Isolate conflicting identities: unrelated approved slots remain valid.
        for channel in CHANNELS:
            approved_future[channel] = [(dt, pid) for dt, pid in approved_future[channel]
                if not any(p.get("id") == pid and
                    (p.get("content_id") in duplicated_content or p.get("media_sha256") in duplicated_hashes)
                    for p in posts)]
    slots = {}
    for channel in CHANNELS:
        times = defaultdict(list)
        for dt, pid in future[channel]:
            times[dt.isoformat()].append(pid)
        for timestamp, pids in times.items():
            if len(pids) > 1:
                warnings.append({"channel": channel, "scheduled_at": timestamp,
                                 "post_ids": pids, "reason": "same_channel_slot_collision"})
        occupied = {dt.date().isoformat() for dt, _ in approved_future[channel] if dt.hour == 9 and dt.minute == 0}
        provider_occupied = {dt.date().isoformat() for dt, _ in future[channel] if dt.hour == 9 and dt.minute == 0}
        days = [(now + timedelta(days=n)).date().isoformat() for n in range(1, 8)]
        slots[channel] = {"nine_am_filled": sum(d in occupied for d in days),
                          "missing_dates": [d for d in days if d not in occupied],
                          "future_scheduled": len(future[channel]),
                          "provider_nine_am_present": len(provider_occupied),
                          "approved_future_scheduled": len(approved_future[channel])}
    # A provider-supplied digest alone is not trusted: it must match the
    # independently recorded manifest fingerprint before a slot counts.
    for post in posts:
        cid = post.get("content_id")
        if post.get("status") in ACTIVE and cid in ids and items_by_id[cid].get("publish_authorized") is True:
            if not items_by_id[cid].get("media_sha256") or items_by_id[cid].get("media_sha256") != post.get("media_sha256"):
                errors.append({"post_id": post.get("id"), "content_id": cid,
                               "reason": "manifest_media_hash_missing_or_mismatch"})
    manifest_ids = [item.get("content_id") for item in manifest["items"]]
    if len(manifest_ids) != len(set(manifest_ids)):
        errors.append("duplicate_manifest_content_ids")
    if any(item.get("channel") not in CHANNELS for item in manifest["items"]):
        errors.append("unknown_manifest_channel")
    outstanding = sum(item.get("status") in OUTSTANDING for item in manifest["items"])
    # Provider-scheduled records without an approved manifest identity cannot be
    # counted as approved inventory; flag them rather than inventing approval.
    unverified_active = [p.get("id") for p in posts
                         if p.get("status") in ACTIVE and
                         p.get("content_id") not in ids]
    if unverified_active:
        warnings.append({"post_ids": unverified_active,
                         "reason": "active_provider_identity_unverified"})
    return {"read_only": True, "publish_authorized": False,
            "inventory_cap": 21, "manifest_outstanding": outstanding,
            "inventory_cap_exceeded": outstanding > 21,
            "active_provider_identity_unverified_count": len(unverified_active),
            "provider_posts_checked": len(seen_provider),
            "slots": slots, "errors": errors, "warnings": warnings}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="ops/daas-production-queue-v1.json")
    parser.add_argument("--provider-snapshot", required=True)
    parser.add_argument("--now", required=True, help="ISO8601 timestamp with offset")
    args = parser.parse_args()
    now = datetime.fromisoformat(args.now)
    if now.tzinfo is None:
        parser.error("--now must have timezone offset")
    result = reconcile(json.loads(Path(args.manifest).read_text()),
                       json.loads(Path(args.provider_snapshot).read_text())["posts"],
                       now.astimezone(PACIFIC))
    print(json.dumps(result, indent=2))
    return 2 if result["errors"] or result["inventory_cap_exceeded"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
