"""One machine-readable view of where every video is, derived ONLY from the durable records (never stored separately, so it
cannot drift): the queue manifest(s) on main, production_ledger.json and publish_ledger.json on omega-ledger.

ledger_sync.sh regenerates state.json next to the ledgers on every ledger push, so ChatGPT, Claude and the owner read the
same file at https://github.com/sufiloverumi/cimos-omega/blob/omega-ledger/state.json. Pure function, no network.

Stages (furthest evidence wins): PLANNED -> PRODUCED -> SCHEDULING -> SCHEDULED -> PUBLISHED; BLOCKED when the publish ledger
quarantined the item. Editorial approval and R2 delivery are not yet written to a ledger, so PRODUCED means "rendered and
technically QA-passed; editorial review/delivery status lives in the omega-pilot deliver run".
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import render_request as rr

NEXT = {
    "PLANNED": "render: include in the next batch request (ops/render-requests on main)",
    "PRODUCED": "editorial review of the MP4, then omega-pilot deliver with produce_run_id + content_id + named approver",
    "SCHEDULING": "reconcile: intent recorded without a confirmed Buffer post; run omega-pilot reconcile before anything else",
    "SCHEDULED": "wait for the slot; omega-pilot reconcile after due_at confirms the YouTube link",
    "PUBLISHED": "none (collect analytics)",
    "BLOCKED": "human: read the ledger reason; release only after checking Buffer/YouTube for a duplicate",
    "BUFFER_DRAFT": "recovered draft in Buffer without a slot: editorial QA, then schedule via the recovery route",
}


def _publish_stage(it: dict) -> str:
    st = it.get("state")
    if st == "CONFIRMED":
        return "PUBLISHED"
    if st == "QUARANTINED":
        return "BLOCKED"
    if st == "INTENT":
        return "SCHEDULING"
    if st == "SUBMITTED":
        return "SCHEDULED" if it.get("due_at") else "BUFFER_DRAFT"
    return ""                                                     # RELEASED: as if never scheduled


def free_slots(registry: dict, publish: dict, now: datetime, hours: int = 48) -> dict[str, list[str]]:
    """Registry slots in the next `hours` that no live publish-ledger item occupies (ledger view; Buffer is the authority)."""
    tz = ZoneInfo(registry["timezone"])
    taken = {(i.get("channel_key"), i.get("due_at")) for i in publish.get("items", {}).values() if i.get("state") != "RELEASED"}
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


def build(manifests: list[dict], production: dict, publish: dict, registry: dict, now: datetime) -> dict:
    items: dict[str, dict] = {}
    for m in manifests:
        for it in m.get("items", []):
            cid = it.get("content_id")
            if cid and cid not in items:
                items[cid] = {"content_id": cid, "channel_key": it.get("channel_key"), "stage": "PLANNED"}
    for cid, rec in production.get("produced", {}).items():
        x = items.setdefault(cid, {"content_id": cid, "channel_key": rec.get("channel_key")})
        x.update(stage="PRODUCED", run_id=rec.get("run_id"), media_sha256=rec.get("media_sha256"), produced_at=rec.get("at"))
    for it in publish.get("items", {}).values():
        stage = _publish_stage(it)
        if not stage:
            continue
        x = items.setdefault(it["content_id"], {"content_id": it["content_id"], "channel_key": it.get("channel_key")})
        x.update(stage=stage, buffer_post_id=it.get("provider_post_id"), due_at=it.get("due_at"),
                 youtube=it.get("external_link"), reason=it.get("reason"))
    for x in items.values():
        x["next_action"] = NEXT[x["stage"]]
        for k in [k for k, v in x.items() if v is None]:
            del x[k]
    stages: dict[str, int] = {}
    for x in items.values():
        stages[x["stage"]] = stages.get(x["stage"], 0) + 1
    slots = free_slots(registry, publish, now)
    return {
        "schema": 1,
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": dict(sorted(stages.items())),
        "unpublished_reserve_by_channel": rr.reserve_by_channel(production, publish),
        "free_slots_next_48h_by_channel": {k: len(v) for k, v in slots.items()},
        "free_slots_next_48h": slots,
        "requests_closed": sorted(production.get("requests", {})),
        "items": sorted(items.values(), key=lambda x: (x.get("channel_key") or "", x["content_id"])),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", action="append", default=[])
    ap.add_argument("--production", required=True)
    ap.add_argument("--publish", required=True)
    ap.add_argument("--registry", default="omega-one/recovery-2026-11-27/channels/six_channel_registry.json")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    load = lambda p, d: json.loads(Path(p).read_text()) if p and Path(p).is_file() else d
    state = build([load(m, {}) for m in a.manifest], load(a.production, rr.empty_ledger()), load(a.publish, {"items": {}}),
                  load(a.registry, {"timezone": "UTC", "channels": []}), datetime.now(UTC))
    text = json.dumps(state, indent=2) + "\n"
    if a.out:
        Path(a.out).write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
