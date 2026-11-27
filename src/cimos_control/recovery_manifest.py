"""Six-channel recovery planner (offline, pure).

Takes candidate records (from artifacts, manifests or R2 listings) and returns a
recovery manifest. It never publishes, never remaps a video to another channel,
and never fabricates URLs: every decision is derived from supplied evidence.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Callable, Iterable

CHANNELS = {
    "DAAS-LUXURY": "DAAS-Luxury",
    "DAAS-TECH": "DAAS-Tech",
    "DAAS-FINANCE": "DAAS-Finance",
    "DAAS-BUSINESS": "DAAS-Business",
    "MONEY-SYSTEMS": "The Money Systems",
    "DAAS-FACTS": "DAAS-Facts",
}
R2_PUBLIC_BASE = "https://pub-69c8cabe692f4b6cabaefa75a817f184.r2.dev"

# Status values, in decision order.
READY = "READY"
MISSING_IDENTITY = "MISSING_IDENTITY"
UNKNOWN_CHANNEL = "UNKNOWN_CHANNEL"
ALREADY_PUBLISHED = "ALREADY_PUBLISHED"
DUPLICATE_CONTENT_ID = "DUPLICATE_CONTENT_ID"
DUPLICATE_MEDIA_HASH = "DUPLICATE_MEDIA_HASH"
ARTIFACT_EXPIRED = "ARTIFACT_EXPIRED"
MEDIA_INACCESSIBLE = "MEDIA_INACCESSIBLE"
MEDIA_NOT_VERIFIED = "MEDIA_NOT_VERIFIED"

Probe = Callable[[str], tuple[int, str, int]]  # url -> (http_status, content_type, bytes)


def _parse(ts: str | None) -> datetime | None:
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def _check_media(url: str, probe: Probe | None) -> str | None:
    if not url.startswith(R2_PUBLIC_BASE + "/"):
        return MEDIA_INACCESSIBLE
    if probe is None:
        return MEDIA_NOT_VERIFIED  # no evidence => HOLD, never READY
    try:
        status, ctype, size = probe(url)
    except Exception:  # network failure is evidence of inaccessibility, not of readiness
        return MEDIA_INACCESSIBLE
    if status not in (200, 206) or "video/mp4" not in (ctype or "").lower() or size <= 0:
        return MEDIA_INACCESSIBLE
    return None


def classify(candidates: Iterable[dict], *, now: str, probe: Probe | None = None,
             published_ids: Iterable[str] = ()) -> list[dict]:
    now_dt = _parse(now) or datetime.now(timezone.utc)
    published = set(published_ids)
    seen_ids: set[str] = set()
    seen_hashes: set[str] = set()
    out = []
    for raw in candidates:
        cid = str(raw.get("content_id") or "").strip()
        key = str(raw.get("channel_key") or "").strip()
        url = str(raw.get("media_url") or "").strip()
        sha = str(raw.get("sha256") or "").strip().lower()
        rec = {"content_id": cid, "channel_key": key, "media_url": url, "sha256": sha,
               "filename": raw.get("filename", ""), "source": raw.get("source", "")}
        exp = _parse(raw.get("artifact_expires_at"))
        if not cid:
            status = MISSING_IDENTITY
        elif key not in CHANNELS:
            status = UNKNOWN_CHANNEL  # never guessed or redirected to another channel
        elif cid in published:
            status = ALREADY_PUBLISHED
        elif cid in seen_ids:
            status = DUPLICATE_CONTENT_ID
        elif sha and sha in seen_hashes:
            status = DUPLICATE_MEDIA_HASH
        elif raw.get("artifact_expired") or (exp is not None and exp <= now_dt and not url):
            status = ARTIFACT_EXPIRED
        elif not url:
            status = MEDIA_INACCESSIBLE
        else:
            status = _check_media(url, probe) or READY
        if status == READY:  # only a READY record may claim an identity
            seen_ids.add(cid)
            if sha:
                seen_hashes.add(sha)
        rec["status"] = status
        out.append(rec)
    return out


def build_manifest(candidates: Iterable[dict], *, now: str, probe: Probe | None = None,
                   published_ids: Iterable[str] = (), per_channel_cap: int = 24) -> dict:
    items = classify(candidates, now=now, probe=probe, published_ids=published_ids)
    channels = {k: {"display_name": v, "ready": 0, "held": 0} for k, v in CHANNELS.items()}
    for it in items:
        c = channels.get(it["channel_key"])
        if c is None:
            continue
        if it["status"] == READY and c["ready"] < per_channel_cap:
            c["ready"] += 1
        elif it["status"] == READY:
            it["status"] = "OVER_CHANNEL_CAP"
            c["held"] += 1
        else:
            c["held"] += 1
    return {"schema": 1, "generated_at": now, "channels": channels, "items": items,
            "publishes": False}


def dumps(manifest: dict) -> str:
    return json.dumps(manifest, indent=2, sort_keys=True) + "\n"
