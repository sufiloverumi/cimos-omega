"""One machine-readable view of where every video is, derived ONLY from the durable records (never stored separately, so it
cannot drift): the queue manifest(s) on main, production_ledger.json and publish_ledger.json on omega-ledger.

ledger_sync.sh regenerates state.json next to the ledgers on every ledger push, so ChatGPT, Claude and the owner read the
same file at https://github.com/sufiloverumi/cimos-omega/blob/omega-ledger/state.json. Pure function, no network.

Stages (furthest evidence wins): PLANNED -> PRODUCED -> DELIVERED (approved + in R2, from production_ledger.released)
-> SCHEDULING -> SCHEDULED -> PUBLISHED; BLOCKED when the publish ledger quarantined the item.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import buffer_publish as bp
from . import publish_ledger as pl
from . import render_request as rr

SCHEMA = 2
NEXT = {
    "PLANNED": "render: include in the next batch request (ops/render-requests on main)",
    "PRODUCED": "human editorial review of the MP4; then commit an ops release request carrying the approver and the media SHA-256",
    "DELIVERED": "automatic: scheduled into the next verified free slot by the ops cycle",
    "SCHEDULING": "reconcile: intent recorded without a confirmed Buffer post; run omega-pilot reconcile before anything else",
    "SCHEDULED": "wait for the slot; omega-pilot reconcile after due_at confirms the YouTube link",
    "PUBLISHED": "none (collect analytics)",
    "BLOCKED": "human: read the ledger reason; release only after checking Buffer/YouTube for a duplicate",
    "BUFFER_DRAFT": "recovered draft in Buffer without a slot: editorial QA, then schedule via the recovery route",
    "RETIRED": "none (terminal: retired duplicate or legacy draft; media and Buffer draft preserved)",
}


def _publish_stage(it: dict) -> str:
    st = it.get("state")
    if st == "CONFIRMED":
        return "PUBLISHED"
    if st == "QUARANTINED":
        return "BLOCKED"
    if str(st).startswith("RETIRED"):
        return "RETIRED"
    if st == "INTENT":
        return "SCHEDULING"
    if st == "SUBMITTED":
        return "SCHEDULED" if it.get("due_at") else "BUFFER_DRAFT"
    return ""                                                     # RELEASED: as if never scheduled


def free_slots(registry: dict, publish: dict, now: datetime, hours: int = 48) -> dict[str, list[str]]:
    """Registry slots in the next `hours` that no live publish-ledger item occupies (ledger view; Buffer is the authority)."""
    tz = ZoneInfo(registry["timezone"])
    def _slot(key, ts):   # compare instants, not strings; a post may go out minutes after its slot (rolling limit)
        try:
            slot = bp.registry_slot(registry, key, bp.parse_utc(str(ts)))
            return slot and slot.strftime("%Y-%m-%dT%H:%M:%SZ")
        except (ValueError, KeyError, StopIteration):
            return None
    taken = {(i.get("channel_key"), _slot(i.get("channel_key"), i["due_at"])) for i in publish.get("items", {}).values()
             if i.get("state") != pl.RELEASED and i.get("due_at")}
    out: dict[str, list[str]] = {}
    end = now + timedelta(hours=hours)
    for c in registry["channels"]:
        slots = []
        for day in range(hours // 24 + 2):
            d = (now.astimezone(tz) + timedelta(days=day)).date()
            for s in sorted(c["slots_local"]):
                h, m = map(int, s.split(":"))
                due = datetime(d.year, d.month, d.day, h, m, tzinfo=tz).astimezone(UTC)
                iso = due.strftime("%Y-%m-%dT%H:%M:%SZ")
                if now < due <= end and (c["channel_key"], iso) not in taken:
                    slots.append(iso)
        out[c["channel_key"]] = sorted(slots)
    return out


def digest(obj: dict) -> str:
    """Content hash of a ledger as parsed JSON (key order and whitespace do not matter)."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stale_reasons(state: dict | None, production: dict, publish: dict) -> list[str]:
    """Why a state.json does not describe the current ledgers (empty list = fresh)."""
    if not isinstance(state, dict):
        return ["STATE_MISSING_OR_UNREADABLE"]
    p = []
    if state.get("schema") != SCHEMA:
        p.append(f"SCHEMA {state.get('schema')}!={SCHEMA}")
    src = state.get("source") or {}
    if src.get("production_ledger_sha256") != digest(production):
        p.append("PRODUCTION_LEDGER_CHANGED")
    if src.get("publish_ledger_sha256") != digest(publish):
        p.append("PUBLISH_LEDGER_CHANGED")
    return p


def build(manifests: list[dict], production: dict, publish: dict, registry: dict, now: datetime,
          ledger_commit: str = "") -> dict:
    items: dict[tuple, dict] = {}          # keyed by (channel, content id): the same file can sit on two channels
    for m in manifests:
        for it in m.get("items", []):
            cid = it.get("content_id")
            if cid:
                items.setdefault((it.get("channel_key"), cid), {"content_id": cid, "channel_key": it.get("channel_key"), "stage": "PLANNED"})
    for cid, rec in production.get("produced", {}).items():
        x = items.setdefault((rec.get("channel_key"), cid), {"content_id": cid, "channel_key": rec.get("channel_key")})
        x.update(stage="PRODUCED", run_id=rec.get("run_id"), media_sha256=rec.get("media_sha256"), produced_at=rec.get("at"))
        rel = (production.get("released") or {}).get(cid)
        if rel:
            x.update(stage=rel.get("stage", "DELIVERED"), approved_by=rel.get("approved_by"), approved_at=rel.get("approved_at"),
                     r2_url=rel.get("media_url"))
    for it in publish.get("items", {}).values():
        stage = _publish_stage(it)
        if not stage:
            continue
        x = items.setdefault((it.get("channel_key"), it["content_id"]), {"content_id": it["content_id"], "channel_key": it.get("channel_key")})
        x.update(stage=stage, buffer_post_id=it.get("provider_post_id"), due_at=it.get("due_at"),
                 youtube=it.get("external_link"), youtube_video_id=it.get("youtube_video_id"), reason=it.get("reason"))
    for x in items.values():
        x["next_action"] = NEXT[x["stage"]]
        for k in [k for k, v in x.items() if v is None]:
            del x[k]
    stages: dict[str, int] = {}
    for x in items.values():
        stages[x["stage"]] = stages.get(x["stage"], 0) + 1
    slots = free_slots(registry, publish, now)
    return {
        "schema": SCHEMA,
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "authority": "derived view; production_ledger.json and publish_ledger.json are authoritative",
        "source": {"ledger_parent_commit": ledger_commit, "production_ledger_sha256": digest(production),
                   "publish_ledger_sha256": digest(publish)},
        "counts": dict(sorted(stages.items())),
        "available_reserve_by_channel": rr.available_reserve_by_channel(production, publish),
        "unpublished_reserve_by_channel": rr.reserve_by_channel(production, publish),
        "free_slots_next_48h_by_channel": {k: len(v) for k, v in slots.items()},
        "free_slots_next_48h": slots,
        "requests_closed": sorted(production.get("requests", {})),
        "items": sorted(items.values(), key=lambda x: (x.get("channel_key") or "", x["content_id"])),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "check"])
    ap.add_argument("--manifest", action="append", default=[])
    ap.add_argument("--production", required=True)
    ap.add_argument("--publish", required=True)
    ap.add_argument("--registry", default="omega-one/recovery-2026-11-27/channels/six_channel_registry.json")
    ap.add_argument("--ledger-commit", default="")
    ap.add_argument("--state", help="check: the state.json to verify")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    load = lambda p, d: json.loads(Path(p).read_text()) if p and Path(p).is_file() else d
    prod, pub = load(a.production, rr.empty_ledger()), load(a.publish, {"items": {}})
    if a.cmd == "check":
        try:
            st = load(a.state, None)
        except ValueError:
            st = None
        why = stale_reasons(st, prod, pub)
        print(json.dumps({"fresh": not why, "reasons": why}))
        return 0 if not why else 1
    state = build([load(m, {}) for m in a.manifest], prod, pub, load(a.registry, {"timezone": "UTC", "channels": []}),
                  datetime.now(UTC), a.ledger_commit)
    text = json.dumps(state, indent=2) + "\n"
    if a.out:
        Path(a.out).write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
