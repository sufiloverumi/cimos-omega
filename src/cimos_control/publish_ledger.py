"""Publish intent ledger: exactly-once is not guaranteed by any API, so ambiguity is quarantined, never retried."""
from __future__ import annotations

import hashlib
from typing import Callable

INTENT, SUBMITTED, CONFIRMED, QUARANTINED, RELEASED = "INTENT", "SUBMITTED", "CONFIRMED", "QUARANTINED", "RELEASED_ABSENT"
RETIRED = "RETIRED_DUPLICATE"   # terminal: a held cross-channel duplicate whose identical media is live/queued elsewhere
RETIRED_LEGACY = "RETIRED_LEGACY"   # terminal: pre-OMEGA recovered Buffer draft retired by owner directive
# Owner directive 2026-12-02 20:54 PT: retire the legacy recovered drafts after verifying they hold no unique approved
# content and no active scheduled publication; preserve records and recoverable assets. Buffer post ids (2026-11-27 reconcile).
LEGACY_RETIRE_POST_IDS = frozenset({"6af52c4b3d8c751bfd0e9baf", "6af52c77cb4c7286fd0d6ffa", "6af52c80bc9f3773a1b851ef",
                                    "6af52c792f7f0a6952e8870f", "6af52c822f7f0a6952e888bc", "6af52c7b2f7f0a6952e88805",
                                    "6af52c84bfa789f62104833e"})


class DuplicatePublish(RuntimeError):
    pass


def key_for(channel_key: str, content_id: str) -> str:
    return hashlib.sha256(f"{channel_key}|{content_id}".encode()).hexdigest()[:24]


def begin(ledger: dict, *, channel_key: str, content_id: str, media_sha256: str) -> str:
    """Record intent BEFORE any provider call. Refuses same key, or same media on any channel."""
    items = ledger.setdefault("items", {})
    k = key_for(channel_key, content_id)
    if k in items and items[k]["state"] != RELEASED:
        raise DuplicatePublish(f"KEY_EXISTS state={items[k]['state']}")
    for other in items.values():
        if other["media_sha256"] == media_sha256 and other["state"] != RELEASED:
            raise DuplicatePublish(f"MEDIA_ALREADY_USED channel={other['channel_key']} state={other['state']}")
    items[k] = {"channel_key": channel_key, "content_id": content_id, "media_sha256": media_sha256, "state": INTENT}
    return k


def mark_submitted(ledger: dict, key: str, provider_post_id: str | None = None) -> None:
    it = ledger["items"][key]
    if it["state"] != INTENT:
        raise DuplicatePublish(f"BAD_TRANSITION {it['state']}->SUBMITTED")
    it.update(state=SUBMITTED, provider_post_id=provider_post_id)


def confirm(ledger: dict, key: str, provider_post_id: str) -> None:
    it = ledger["items"][key]
    if it["state"] not in (INTENT, SUBMITTED, QUARANTINED):
        raise DuplicatePublish(f"BAD_TRANSITION {it['state']}->CONFIRMED")
    it.update(state=CONFIRMED, provider_post_id=provider_post_id)


def recover(ledger: dict, lookup: Callable[[dict], str | None]) -> dict:
    """For every INTENT/SUBMITTED item ask the provider read-only. Found -> CONFIRMED, else QUARANTINED. Never resubmits."""
    summary = {"confirmed": [], "quarantined": []}
    for k, it in ledger.get("items", {}).items():
        if it["state"] not in (INTENT, SUBMITTED):
            continue
        post_id = lookup(it)
        if post_id:
            confirm(ledger, k, post_id)
            summary["confirmed"].append(k)
        else:
            it["state"] = QUARANTINED
            summary["quarantined"].append(k)
    return summary


def release(ledger: dict, key: str, *, human: str) -> None:
    """Only a named human may free a quarantined item for a fresh attempt."""
    it = ledger["items"][key]
    if it["state"] != QUARANTINED or not human.strip():
        raise DuplicatePublish("RELEASE_REQUIRES_QUARANTINED_ITEM_AND_HUMAN")
    it.update(state=RELEASED, released_by=human)


def auto_resolve_duplicates(ledger: dict, now: str) -> list[str]:
    """Deterministic, safe resolution of held cross-channel duplicates (owner directive 2026-12-02).

    A QUARANTINED item held as DUPLICATE_DRAFT_HELD is RETIRED when another item with the same media is SUBMITTED or
    CONFIRMED on a different channel: that copy is kept, this one is never scheduled. Nothing is sent to any provider
    and no Buffer draft is deleted. A RETIRED item still counts in begin()'s media check, so the same file can never be
    queued again on any channel. Returns the retired keys."""
    out = []
    items = ledger.get("items", {})
    for k, it in items.items():
        if it.get("state") != QUARANTINED or not str(it.get("reason", "")).startswith("DUPLICATE_DRAFT_HELD"):
            continue
        keep = [o for kk, o in items.items() if kk != k and o.get("media_sha256") == it.get("media_sha256")
                and o.get("channel_key") != it.get("channel_key") and o.get("state") in (SUBMITTED, CONFIRMED)]
        if len(keep) == 1:
            it.update(state=RETIRED, retired_at=now, resolution=f"KEPT {keep[0]['channel_key']} copy "
                      f"(state {keep[0]['state']}); this duplicate is never scheduled; provider untouched")
            out.append(k)
    return out


def retire_legacy_drafts(ledger: dict, now: str, live_pending: set[str], approved_ids: set[str]) -> list[str]:
    """Retire the owner-listed legacy drafts, each only when this cycle's read-only Buffer lookup still shows it as a
    DRAFT (key in live_pending and buffer_status DRAFT), it has no due time, no YouTube ID, and its content id was
    never approved or released. Nothing is sent to Buffer: the draft itself stays there untouched, the ledger record
    is kept (state RETIRED_LEGACY), and the original media stays in Google Drive (see
    omega-one/recovery-2026-11-27/drive_media_candidates_2026-11-27.json). Retired items are no longer polled."""
    out = []
    for k, it in ledger.get("items", {}).items():
        if (it.get("provider_post_id") in LEGACY_RETIRE_POST_IDS and it.get("state") == SUBMITTED and k in live_pending
                and str(it.get("buffer_status", "")).upper() == "DRAFT" and not it.get("due_at")
                and not it.get("youtube_video_id") and it.get("content_id") not in approved_ids):
            it.update(state=RETIRED_LEGACY, retired_at=now,
                      resolution="owner directive 2026-12-02: legacy recovered draft retired; verified live DRAFT, never "
                                 "scheduled, published or approved; Buffer draft and Drive original preserved")
            out.append(k)
    return out
