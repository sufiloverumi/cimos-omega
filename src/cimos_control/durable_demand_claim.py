from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any


def _parse_time(value: str) -> datetime:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _iso(now: datetime) -> str:
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return now.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def claim_next_demand(
    ledger: dict[str, Any],
    *,
    now: datetime | None = None,
    lease_seconds: int = 3600,
    max_attempts: int = 3,
) -> dict[str, Any] | None:
    """Claim exactly one durable demand in-place.

    Only NEXT_REQUIRED items are claimable. CLAIMED items whose lease expired are
    first recovered to NEXT_REQUIRED. Completed/staged inventory is never reused.
    """
    current = now or datetime.now(timezone.utc)
    demands = ledger.setdefault("demands", [])

    for item in demands:
        if item.get("generation_state") != "CLAIMED":
            continue
        claimed_at = item.get("claimed_at")
        if not claimed_at:
            continue
        age = (current.astimezone(timezone.utc) - _parse_time(claimed_at)).total_seconds()
        if age >= lease_seconds:
            attempts = int(item.get("producer_attempt") or 0)
            if attempts >= max_attempts:
                item["generation_state"] = "QUARANTINED"
                item["producer_stage"] = "QUARANTINED"
                item["blocked_reason"] = "PRODUCER_ATTEMPTS_EXHAUSTED"
                item["producer_updated_at"] = _iso(current)
                continue
            item["generation_state"] = "NEXT_REQUIRED"
            item["producer_stage"] = "RECOVERED"
            item["blocked_reason"] = "STALE_CLAIM_RECOVERED"

    candidates = [d for d in demands if d.get("generation_state") == "NEXT_REQUIRED"]
    if not candidates:
        return None

    priority_order = {"CRITICAL": 0, "HIGH": 1, "NORMAL": 2, "LOW": 3}
    candidates.sort(
        key=lambda d: (
            priority_order.get(str(d.get("priority", "NORMAL")).upper(), 2),
            str(d.get("detected_at", "")),
            str(d.get("demand_id", "")),
        )
    )
    claim = candidates[0]
    stamp = _iso(current)
    claim["generation_state"] = "CLAIMED"
    claim["producer_stage"] = "CLAIMED"
    claim["producer_attempt"] = int(claim.get("producer_attempt") or 0) + 1
    claim["claimed_at"] = stamp
    claim["producer_updated_at"] = stamp
    claim["claim_token"] = f"{claim['demand_id']}:{stamp}"
    claim.setdefault("blocked_reason", "")
    return claim


def ensure_successor(
    ledger: dict[str, Any],
    *,
    channel_key: str,
    trigger_video_id: str,
    detected_at: str,
) -> dict[str, Any]:
    """Idempotently add one successor demand for a provider-verified trigger."""
    digest = hashlib.sha256(f"{channel_key}:{trigger_video_id}".encode("utf-8")).hexdigest()[:10].upper()
    demand_id = f"AUTO-{channel_key.replace('DAAS-', '')}-{digest}"
    demands = ledger.setdefault("demands", [])
    for item in demands:
        if item.get("demand_id") == demand_id:
            return item

    item = {
        "demand_id": demand_id,
        "channel_key": channel_key,
        "trigger_video_id": trigger_video_id,
        "trigger_source": "YOUTUBE_PROVIDER_VERIFIED",
        "detected_at": detected_at,
        "generation_state": "NEXT_REQUIRED",
        "priority": "HIGH",
        "notes": "Rolling one-video-ahead buffer",
        "producer_attempt": 0,
        "producer_stage": "PENDING",
        "blocked_reason": "",
    }
    demands.append(item)
    return item


def ensure_inventory(
    ledger: dict[str, Any],
    *,
    channel_keys: list[str],
    detected_at: str,
    minimum: int = 1,
) -> list[dict[str, Any]]:
    """Idempotently maintain minimum actionable inventory for active channels."""
    actionable={"NEXT_REQUIRED","CLAIMED","RENDERED_READY","READY","PUBLISHING"}
    aliases={"DAAS-SIDEHUSTLES":"DAAS-SIDE-HUSTLES","DAAS-STORIES":"SIGNAL-FILES","DAAS-FINANCE":"DAAS-FINANCE"}
    def canonical(value: str) -> str: return aliases.get(value, value)
    demands=ledger.setdefault("demands", [])
    created=[]
    for channel_key in channel_keys:
        count=sum(1 for x in demands if canonical(str(x.get("channel_key","")))==canonical(channel_key) and x.get("generation_state") in actionable)
        for slot in range(count, minimum):
            digest=hashlib.sha256(f"{channel_key}:AUTO_FILLER:{slot}".encode("utf-8")).hexdigest()[:10].upper()
            demand_id=f"AUTOFILL-{channel_key.replace('DAAS-','')}-{digest}"
            existing=next((x for x in demands if x.get("demand_id")==demand_id),None)
            if existing:
                if existing.get("generation_state") not in actionable:
                    existing["generation_state"]="NEXT_REQUIRED"
                    existing["producer_stage"]="PENDING"
                    existing["blocked_reason"]=""
                    existing["detected_at"]=detected_at
                    existing["producer_attempt"]=0
                    created.append(existing)
                continue
            item={"demand_id":demand_id,"channel_key":channel_key,"trigger_source":"AUTO_FILLER_INVENTORY","detected_at":detected_at,"generation_state":"NEXT_REQUIRED","priority":"HIGH","notes":"Autonomous minimum-inventory bootstrap/recovery","producer_attempt":0,"producer_stage":"PENDING","blocked_reason":""}
            demands.append(item); created.append(item)
    return created
