"""Read-only reconciliation of known Buffer post IDs against provider state. Never creates, edits or deletes a post."""
from __future__ import annotations

import re
from typing import Callable

from . import publish_ledger as pl

ID_RE = re.compile(r"^[0-9a-f]{24}$")
SENT = {"sent", "published"}
SCHEDULED = {"scheduled", "queued", "sending", "processing", "pending", "buffer"}
FAILED = {"error", "failed", "rejected", "cancelled", "canceled"}


def posts_from_manifest(manifest: dict) -> list[dict]:
    posts = []
    for a in manifest["assets"]:
        posts.append({"post_id": a["buffer_post_id"], "channel_key": a["channel_key"], "filename": a["filename"], "hold": False})
    for d in manifest.get("held_duplicates", []):
        posts.append({"post_id": d["buffer_post_id"], "channel_key": d["channel_key"], "filename": d["filename"], "hold": True})
    return posts


def _state(post: dict) -> str:
    s = str(post.get("status") or "").lower()
    if s in SENT:
        return "SENT" if post.get("externalLink") else "SENT_NO_LINK"
    if s in SCHEDULED:
        return "SCHEDULED"
    if s in FAILED:
        return "FAILED"
    if s == "draft":
        return "DRAFT"
    return "UNKNOWN_STATUS"


def reconcile(posts: list[dict], lookup: Callable[[str], dict], *, expected_channel_ids: dict[str, str] | None = None) -> dict:
    """lookup(post_id) -> provider post dict ({} if not found). Exceptions are recorded, never retried."""
    expected = expected_channel_ids or {}
    rows, by_channel = [], {}
    seen_ids: set[str] = set()
    for p in posts:
        row = {**p, "state": None, "problems": []}
        pid = p["post_id"]
        if not ID_RE.match(pid or ""):
            row["problems"].append("BAD_ID_FORMAT")
        if pid in seen_ids:
            row["problems"].append("DUPLICATE_POST_ID_IN_INPUT")
        seen_ids.add(pid)
        if not row["problems"]:
            try:
                got = lookup(pid) or {}
            except Exception as exc:  # one read per post; no retry loop
                got = None
                row["state"] = "LOOKUP_ERROR"
                row["problems"].append(f"{type(exc).__name__}: {exc}"[:120])
            if got is not None:
                if not got:
                    row["state"] = "NOT_FOUND"
                elif got.get("id") != pid:
                    row["state"] = "ID_MISMATCH"
                    row["problems"].append(f"provider returned id {got.get('id')}")
                else:
                    row["state"] = _state(got)
                    row["provider_channel_id"] = got.get("channelId")
                    row["external_link"] = got.get("externalLink")
                    row["due_at"] = got.get("dueAt")
                    if got.get("channelId"):  # an unreported channelId is "not checked", never a false conflict
                        by_channel.setdefault(p["channel_key"], set()).add(got.get("channelId"))
        else:
            row["state"] = "INVALID_INPUT"
        rows.append(row)
    for ch, ids in by_channel.items():  # all posts of one channel must sit on one Buffer channel
        if len(ids) > 1:
            for r in rows:
                if r["channel_key"] == ch and r.get("provider_channel_id"):
                    r["problems"].append("CHANNEL_INCONSISTENT_WITHIN_GROUP")
    if len(by_channel) > 1 and len({next(iter(v)) for v in by_channel.values() if len(v) == 1}) < len([v for v in by_channel.values() if len(v) == 1]):
        for r in rows:
            r["problems"].append("TWO_CHANNELS_SHARE_ONE_BUFFER_CHANNEL")
    for r in rows:
        want = expected.get(r["channel_key"])
        if want and r.get("provider_channel_id") and r["provider_channel_id"] != want:
            r["state"] = "CHANNEL_MISMATCH"
            r["problems"].append(f"expected {want}")
        r["action"] = _action(r)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["state"]] = counts.get(r["state"], 0) + 1
    return {"rows": rows, "counts": counts, "unique_files": len({r["filename"] for r in rows if not r["hold"]}),
            "total_posts": len(rows), "reads_only": True}


def _action(r: dict) -> str:
    if r["problems"] or r["state"] in ("LOOKUP_ERROR", "NOT_FOUND", "ID_MISMATCH", "CHANNEL_MISMATCH", "INVALID_INPUT", "UNKNOWN_STATUS"):
        return "NEEDS_HUMAN"
    if r["hold"]:
        # Never delete automatically: a human removes or keeps the duplicate; a sent duplicate is an incident.
        return "INCIDENT_DUPLICATE_ALREADY_SENT" if r["state"].startswith("SENT") else "HOLD_DUPLICATE_HUMAN_DECIDES"
    return {"SENT": "VERIFY_PUBLIC_ON_YOUTUBE", "SENT_NO_LINK": "NEEDS_HUMAN", "SCHEDULED": "KEEP_DO_NOT_TOUCH", "DRAFT": "KEEP_DRAFT_UNPUBLISHED",
            "FAILED": "NEEDS_HUMAN_REVIEW_FAILURE"}[r["state"]]


def seed_ledger(report: dict, ledger: dict) -> dict:
    """Record known Buffer posts as already SUBMITTED so recovery can never resubmit them.
    Media identity is the filename until real hashes exist (NAME:<file>), which also blocks the duplicate draft."""
    added, blocked, quarantined = [], [], []
    for r in report["rows"]:
        if r["state"] in ("SENT", "SENT_NO_LINK", "SCHEDULED", "DRAFT") and not r["hold"]:
            k = pl.begin(ledger, channel_key=r["channel_key"], content_id=r["filename"], media_sha256="NAME:" + r["filename"])
            pl.mark_submitted(ledger, k, r["post_id"])
            added.append(k)
        elif r["state"] == "FAILED" and not r["hold"]:
            # A provider-side failure is an ambiguous outcome: quarantine so nothing resubmits it automatically.
            k = pl.begin(ledger, channel_key=r["channel_key"], content_id=r["filename"], media_sha256="NAME:" + r["filename"])
            ledger["items"][k].update(state=pl.QUARANTINED, provider_post_id=r["post_id"])
            quarantined.append(k)
        elif r["hold"]:
            try:
                pl.begin(ledger, channel_key=r["channel_key"], content_id=r["post_id"], media_sha256="NAME:" + r["filename"])
            except pl.DuplicatePublish as exc:
                blocked.append({"post_id": r["post_id"], "reason": str(exc)})
    return {"seeded": len(added), "quarantined": len(quarantined), "blocked": blocked}


def live_lookup() -> Callable[[str], dict]:
    """Read-only Buffer lookup (needs BUFFER_API_KEY). Use only on an authorized runner or your machine."""
    from .three_channel_buffer_launch import get_buffer_post
    return get_buffer_post
