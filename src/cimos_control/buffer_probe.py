"""READ-ONLY Buffer contract probe for both organizations. Answers, with live evidence, whether the exact queries the
scheduler depends on are valid: organizations/channels discovery, `posts` (filtered by channel + status scheduled, paginated),
`dailyPostingLimits`, and the schema of the input/enum types they use. No mutation is ever sent (enforced below).

Output (stdout, JSON) contains no API key and no post text: only ids, counts, field names, booleans and error messages.
Exit 0 only if every check passes for every registry channel found in Buffer; otherwise 1 (scheduling must stay off).
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable

from . import buffer_publish as bp
from . import channel_registry as cr

INTROSPECT = ('query Schema { posts: __type(name: "PostsFiltersInput") { inputFields { name type { name kind ofType { name kind } } } } '
              'status: __type(name: "PostStatus") { enumValues { name } } '
              'limits: __type(name: "DailyPostingLimitStatus") { fields { name } } }')


def guarded(call: Callable[[str], dict]) -> Callable[[str], dict]:
    def g(q: str) -> dict:
        if q.lstrip().lower().startswith("mutation") or "mutation" in q.lower().split("{", 1)[0]:
            raise RuntimeError("PROBE_IS_READ_ONLY")
        return call(q)
    return g


def probe(call: Callable[[str], dict], registry: dict) -> dict:
    call = guarded(call)
    out: dict = {"read_only": True, "checks": {}, "channels": {}}
    ok = True
    try:
        sch = call(INTROSPECT)
        names = {f["name"] for f in (sch.get("posts") or {}).get("inputFields") or []}
        statuses = {e["name"] for e in (sch.get("status") or {}).get("enumValues") or []}
        out["checks"]["schema"] = {"PostsFiltersInput": sorted(names), "PostStatus": sorted(statuses),
                                   "has_channelIds": "channelIds" in names, "has_status": "status" in names,
                                   "scheduled_is_a_status": "scheduled" in statuses}
        ok &= "channelIds" in names and "status" in names and "scheduled" in statuses
    except Exception as e:                                       # noqa: BLE001 (introspection may be disabled; reported)
        out["checks"]["schema"] = {"error": f"{type(e).__name__}: {str(e)[:200]}", "note": "introspection unavailable; live queries below decide"}
    try:
        chans = bp.discover_channels_with_org(call)
        out["checks"]["organizations"] = sorted({c["organizationId"] for c in chans})
    except Exception as e:                                       # noqa: BLE001
        out["checks"]["discovery_error"] = f"{type(e).__name__}: {str(e)[:200]}"
        out["ok"] = False
        return out
    for c in registry["channels"]:
        key, row = c["channel_key"], {}
        try:
            cid = bp.resolve_channel_id(registry, key, chans)
            ch = next(x for x in chans if x["id"] == cid)
            row.update(channel_id=cid, organization_id=ch["organizationId"], service=ch.get("service"),
                       queue_paused=ch.get("isQueuePaused"))
            row["scheduled_due_at"] = sorted(bp.live_occupancy(call, ch["organizationId"], cid))
            row["at_posting_limit"] = bp.at_posting_limit(call, cid)
            row["ok"] = ch.get("service") == "youtube" and not ch.get("isQueuePaused")
        except Exception as e:                                   # noqa: BLE001 (per-channel isolation)
            row.update(ok=False, error=f"{type(e).__name__}: {str(e)[:200]}")
        ok &= row["ok"]
        out["channels"][key] = row
    out["ok"] = bool(ok)
    return out


def main() -> int:
    res = probe(bp._live_deps().call, cr.load_registry(bp.REGISTRY))
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
