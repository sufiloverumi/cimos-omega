"""Commit-to-operate requests after rendering: the route ChatGPT can use without workflow_dispatch (same pattern as render
requests). A request is a JSON file under ops/ops-requests/ on main, named <request_id>-<anything>.json:

  release   {"request_id": "O-20261201-001", "action": "release", "requested_by": "ChatGPT for <owner>",
             "content_id": "FAC-20261120-001",
             "approval": {"approved_by": "<human name>", "approved_at": "2026-12-01T17:05:00Z",
                          "media_sha256": "<sha256 of the exact MP4 the human watched>", "notes": "<what was checked>"}}
            -> approve + deliver to R2 (byte read-back) + durable record in production_ledger.released; the ops cycle then
               schedules it into the next slot that is free in BOTH our ledger and Buffer's live queue.
  reconcile {"request_id": "...", "action": "reconcile", "requested_by": "..."}        (also runs on every ops cycle)
  recover   {"request_id": "...", "action": "recover", "requested_by": "...", "channel_key": "...", "content_id": "...",
             "released_by": "<human name>", "reason": "<checked Buffer and YouTube: no post exists>"}
            -> a quarantined publish item becomes RELEASED_ABSENT so it can be scheduled again (human decision only).

Approval evidence has two independent parts, both required:
  1. the request: a named human, time, notes, and approval.media_sha256 equal to the rendered video's SHA-256 (re-checked on the
     bytes before delivery; approvers naming an AI are refused);
  2. the owner-authenticated record: the release job runs in GitHub environment `omega-release`, which must have a required
     reviewer; it waits until that reviewer approves the run in GitHub, and the reviewer login is stored with the release.
     The job refuses to run if the environment has no required reviewer.
If the reviewed artifact has expired, "archive": {"path": "media/<content_id>/"} lets the run use the archived original on
branch omega-archive instead, but only if its bytes hash to the same approved SHA-256 (no re-render, no new approval). Request ids are used once (recorded in production_ledger.ops_requests).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

from . import buffer_publish as bp
from . import channel_registry as cr
from . import publish_ledger as pl

REQ_DIR = "ops/ops-requests/"
OID = re.compile(r"^O-\d{8}-\d{3}$")
CID = re.compile(r"^[A-Z]{3}-\d{8}-\d{3}$")
SHA = re.compile(r"^[0-9a-f]{64}$")
AI_NAMES = re.compile(r"chat\s*gpt|\bgpt\b|claude|openai|anthropic|\bbot\b|\bai\b|assistant|agent|cimos|omega", re.IGNORECASE)
KEYS = {"release": {"request_id", "action", "requested_by", "content_id", "approval", "archive", "notes", "description_append"},
        "reconcile": {"request_id", "action", "requested_by", "notes"},
        "recover": {"request_id", "action", "requested_by", "channel_key", "content_id", "released_by", "reason", "notes"},
        "release_batch": {"request_id", "action", "requested_by", "approval", "items", "notes"}}
BATCH_MAX = 24
BATCH_APPROVAL_KEYS = {"approved_by", "approved_at", "notes"}
APPROVAL_KEYS = {"approved_by", "approved_at", "media_sha256", "notes"}
# The only metadata a human release may correct without a re-render: an educational disclosure appended to the description
# (description text is not in the video bytes). Exactly the strings editorial-v1 proposes; nothing else is accepted.
DISCLOSURES = (" Education only.", " Education only, not investment advice.")


def _ts(v: str) -> datetime | None:
    try:
        return datetime.fromisoformat(str(v)).astimezone(UTC)
    except ValueError:
        return None


def _human(name: object) -> list[str]:
    if not isinstance(name, str) or len(name.strip()) < 3:
        return ["HUMAN_NAME_REQUIRED"]
    return ["AI_CANNOT_APPROVE (name a human)"] if AI_NAMES.search(name) else []


def artifact_name(cid: str, prod: dict) -> str:
    run = str(prod["run_id"])
    return f"produced-{run}" if "omega-pilot" in str(prod.get("route", "")) else f"produced-{cid}-{run}"


def expand_batch(req: dict) -> list[dict]:
    """One human approval covering several videos, each bound to its own media hash -> individual release requests."""
    a = req.get("approval") if isinstance(req.get("approval"), dict) else {}
    return [{"request_id": req.get("request_id"), "action": "release", "requested_by": req.get("requested_by"),
             "content_id": it.get("content_id"),
             "approval": {"approved_by": a.get("approved_by"), "approved_at": a.get("approved_at"),
                          "notes": a.get("notes"), "media_sha256": it.get("media_sha256")}}
            for it in req.get("items", []) if isinstance(it, dict)]


def validate_batch(req: dict, path: str, production: dict, publish: dict, now: datetime) -> list[str]:
    p: list[str] = []
    if set(req) - KEYS["release_batch"]:
        p.append(f"UNKNOWN_KEYS {sorted(set(req) - KEYS['release_batch'])}")
    a = req.get("approval")
    if not isinstance(a, dict) or set(a) != BATCH_APPROVAL_KEYS:
        p.append(f"BATCH_APPROVAL_KEYS_MUST_BE {sorted(BATCH_APPROVAL_KEYS)}")
    items = req.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= BATCH_MAX:
        return p + [f"ITEMS_MUST_BE_A_LIST_OF_1_TO_{BATCH_MAX}"]
    if any(not isinstance(i, dict) or set(i) != {"content_id", "media_sha256"} for i in items):
        p.append("EACH_ITEM_NEEDS_EXACTLY content_id AND media_sha256")
    cids = [i.get("content_id") for i in items if isinstance(i, dict)]
    if len(set(cids)) != len(cids):
        p.append("DUPLICATE_CONTENT_IN_BATCH")
    if p:
        return p
    for one in expand_batch(req):
        p += [f"{one['content_id']}: {x}" for x in validate(one, path, production, publish, now)]
    return p


def validate(req: object, path: str, production: dict, publish: dict, now: datetime) -> list[str]:
    if not isinstance(req, dict):
        return ["REQUEST_MUST_BE_A_JSON_OBJECT"]
    p: list[str] = []
    act = req.get("action")
    if act not in KEYS:
        return [f"UNKNOWN_ACTION {act!r}"]
    if act == "release_batch":
        rid = req.get("request_id")
        head = [] if isinstance(rid, str) and OID.match(rid) else ["REQUEST_ID_FORMAT O-YYYYMMDD-NNN"]
        if not head and not Path(path).name.startswith(rid):
            head.append("FILENAME_MUST_START_WITH_REQUEST_ID")
        if not isinstance(req.get("requested_by"), str) or not req["requested_by"].strip():
            head.append("REQUESTED_BY_REQUIRED")
        return head + validate_batch(req, path, production, publish, now)
    if set(req) - KEYS[act]:
        p.append(f"UNKNOWN_KEYS {sorted(set(req) - KEYS[act])}")
    rid = req.get("request_id")
    if not isinstance(rid, str) or not OID.match(rid):
        p.append("REQUEST_ID_FORMAT O-YYYYMMDD-NNN")
    elif not Path(path).name.startswith(rid):
        p.append("FILENAME_MUST_START_WITH_REQUEST_ID")
    if not isinstance(req.get("requested_by"), str) or not req["requested_by"].strip():
        p.append("REQUESTED_BY_REQUIRED")
    if act == "release":
        cid = req.get("content_id")
        prod = production.get("produced", {}).get(cid) if isinstance(cid, str) else None
        if not isinstance(cid, str) or not CID.match(cid):
            p.append("CONTENT_ID_FORMAT")
        elif not prod:
            p.append("NOT_IN_PRODUCTION_LEDGER (render it first)")
        elif cid in (production.get("released") or {}):
            p.append("ALREADY_RELEASED")
        elif any(i.get("content_id") == cid and i.get("state") != pl.RELEASED for i in publish.get("items", {}).values()):
            p.append("ALREADY_IN_PUBLISH_LEDGER")
        a = req.get("approval")
        if not isinstance(a, dict):
            return p + ["APPROVAL_OBJECT_REQUIRED"]
        if set(a) - APPROVAL_KEYS:
            p.append(f"UNKNOWN_APPROVAL_KEYS {sorted(set(a) - APPROVAL_KEYS)}")
        p += [f"APPROVER_{x}" for x in _human(a.get("approved_by"))]
        at = _ts(a.get("approved_at", ""))
        if not at:
            p.append("APPROVED_AT_ISO_UTC_REQUIRED")
        elif at > now + timedelta(minutes=5):
            p.append("APPROVED_AT_IN_THE_FUTURE")
        elif prod and _ts(prod.get("at", "")) and at < _ts(prod["at"]):
            p.append("APPROVED_BEFORE_THE_VIDEO_EXISTED")
        if not isinstance(a.get("notes"), str) or len(a["notes"].strip()) < 10:
            p.append("APPROVAL_NOTES_REQUIRED (what was watched and checked)")
        dap = req.get("description_append")
        if dap is not None and dap not in DISCLOSURES:
            p.append(f"DESCRIPTION_APPEND_MUST_BE_ONE_OF {list(DISCLOSURES)}")
        arc = req.get("archive")
        if arc is not None and (not isinstance(arc, dict) or set(arc) != {"path"} or arc.get("path") != f"media/{cid}/"):
            p.append(f"ARCHIVE_MUST_BE {{'path': 'media/{cid}/'}} (branch omega-archive)")
        sha = a.get("media_sha256")
        if not isinstance(sha, str) or not SHA.match(sha):
            p.append("APPROVAL_MEDIA_SHA256_REQUIRED")
        elif prod and sha != prod.get("media_sha256"):
            p.append("APPROVAL_IS_FOR_DIFFERENT_MEDIA (hash does not match the rendered video)")
    if act == "recover":
        k = pl.key_for(str(req.get("channel_key")), str(req.get("content_id")))
        it = publish.get("items", {}).get(k)
        if not it:
            p.append("NO_SUCH_PUBLISH_ITEM")
        elif it.get("state") != pl.QUARANTINED:
            p.append(f"ONLY_QUARANTINED_ITEMS_CAN_BE_RELEASED state={it.get('state')}")
        p += [f"RELEASER_{x}" for x in _human(req.get("released_by"))]
        if not isinstance(req.get("reason"), str) or len(req["reason"].strip()) < 10:
            p.append("REASON_REQUIRED")
    return p


def resolve(files: list[str], production: dict, publish: dict, now: datetime) -> dict:
    done = set(production.get("ops_requests", {}))
    out = {"release": [], "reconcile": [], "recover": [], "refused": []}
    seen_rid, seen_cid = set(), set()
    for f in sorted(files):
        if not f.startswith(REQ_DIR) or not f.endswith(".json") or not Path(f).is_file():
            continue
        try:
            req = json.loads(Path(f).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            req, err = None, f"UNREADABLE {type(e).__name__}"
        else:
            err = None
        rid = req.get("request_id") if isinstance(req, dict) else None
        key = rid if isinstance(rid, str) and OID.match(rid) else Path(f).name[:14]
        if key in done:
            continue
        probs = [err] if err else validate(req, f, production, publish, now)
        if not probs and key in seen_rid:
            probs = ["DUPLICATE_REQUEST_ID"]
        if not probs and req["action"] == "release" and req["content_id"] in seen_cid:
            probs = ["CONTENT_ALREADY_RELEASED_IN_THIS_RUN"]
        if not probs and req["action"] == "release_batch" and seen_cid & {i["content_id"] for i in req["items"]}:
            probs = ["CONTENT_ALREADY_RELEASED_IN_THIS_RUN"]
        if probs:
            out["refused"].append({"request": f, "request_id": key, "problems": probs}); continue
        seen_rid.add(key)
        if req["action"] in ("release", "release_batch"):
            for one in (expand_batch(req) if req["action"] == "release_batch" else [req]):
                seen_cid.add(one["content_id"])
                prod = production["produced"][one["content_id"]]
                out["release"].append({"request_id": key, "content_id": one["content_id"], "run_id": str(prod["run_id"]),
                                       "artifact": artifact_name(one["content_id"], prod), "media_sha256": prod["media_sha256"],
                                       "approval": one["approval"], "archive_path": (one.get("archive") or {}).get("path", ""),
                                       "description_append": one.get("description_append") or ""})
        else:
            out[req["action"]].append({**req, "request_id": key})
    return out


# ---------------------------------------------------------------- durable records
def github_approval(approvals: list[dict], environment: str = "omega-release") -> dict:
    """The owner-authenticated record: a GitHub environment review (required reviewer) approving THIS run. GitHub stores it
    against the reviewer's account; an AI relaying a name cannot create it without that account's own authenticated action."""
    for ap in approvals:
        envs = {e.get("name") for e in ap.get("environments", [])}
        if ap.get("state") == "approved" and environment in envs and (ap.get("user") or {}).get("login"):
            return {"reviewer": ap["user"]["login"], "comment": (ap.get("comment") or "")[:500], "environment": environment}
    raise RuntimeError("NO_GITHUB_ENVIRONMENT_APPROVAL_FOR_THIS_RUN")


def record_release(production: dict, item: dict, delivered: dict, run_id: str, now: str, gh_approval: dict | None = None,
                   source: str = "artifact") -> None:
    """Persist approval + verified delivery. Refuses anything not delivered with the approved bytes, or without the
    GitHub environment approval of the run that delivered it."""
    d = delivered.get("delivery") or {}
    a = item["approval"]
    if delivered.get("status") != "DELIVERED" or d.get("verified_sha256") != a["media_sha256"] or delivered.get("sha256") != a["media_sha256"]:
        raise RuntimeError("DELIVERY_NOT_VERIFIED_FOR_APPROVED_MEDIA")
    if not gh_approval or not gh_approval.get("reviewer"):
        raise RuntimeError("NO_GITHUB_ENVIRONMENT_APPROVAL_FOR_THIS_RUN")
    desc, dap, corrected = delivered["description"], item.get("description_append") or "", None
    if dap:
        if dap not in DISCLOSURES:
            raise RuntimeError("DESCRIPTION_APPEND_NOT_ALLOWED")
        if dap.strip().lower() not in desc.lower():
            corrected = {"append": dap, "original_description_sha256": hashlib.sha256(desc.encode()).hexdigest(),
                         "by_request": item["request_id"]}
            desc = desc.rstrip() + dap
    production.setdefault("released", {})[item["content_id"]] = {
        "stage": "DELIVERED", "channel_key": delivered["channel_key"], "approved_by": a["approved_by"], "approved_at": a["approved_at"],
        "approval_notes": a["notes"], "approved_media_sha256": a["media_sha256"], "request_id": item["request_id"],
        "media_url": d["media_url"], "metadata_url": d.get("metadata_url"), "verified_sha256": d["verified_sha256"],
        "delivered_at": now, "deliver_run_id": run_id, "title": delivered["title"], "description": desc,
        "bytes": delivered.get("bytes"), "duration_s": delivered.get("duration_s"), "github_approval": gh_approval,
        "media_source": source}
    if corrected:
        production["released"][item["content_id"]]["description_corrected"] = corrected


def auto_candidates(production: dict, open_request_cids: set[str], active_policy: str | None = None) -> list[dict]:
    """Rendered, not released, not already decided by the editorial policy, and not inside an open human request.

    Exception: a SAMPLE_PRE_RELEASE hold recorded under a different policy version than the active one is evaluated
    again (a random sample hold is a policy artefact, not a finding).
    An ESCALATE decision is final for the render it was made about. A newer render of the same content id is different
    bytes ("fix and re-render"), so it gets its own review, under the same policy and gates."""
    from .render_request import rendered_after
    if active_policy is None:
        from . import editorial_policy as ep
        active_policy = ep.load_policy().get("version")
    ed = production.get("editorial") or {}
    decided = {c for c, e in ed.items() if not (e.get("decision") == "SAMPLE_PRE_RELEASE" and e.get("policy") != active_policy)
               and not (e.get("decision") == "ESCALATE" and rendered_after(production, c, e.get("at")))}
    done = set(production.get("released") or {}) | decided | open_request_cids
    return [{"content_id": c, "run_id": str(r["run_id"]), "artifact": artifact_name(c, r), "media_sha256": r["media_sha256"]}
            for c, r in sorted(production.get("produced", {}).items()) if c not in done and r.get("media_sha256") and r.get("run_id")]


def open_request_cids(files: list[str], production: dict) -> set[str]:
    closed = set(production.get("ops_requests", {}))
    out: set[str] = set()
    for f in files:
        try:
            req = json.loads(Path(f).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(req, dict) or req.get("request_id") in closed:
            continue
        out |= {i.get("content_id") for i in req.get("items", []) if isinstance(i, dict)} | ({req["content_id"]} if req.get("content_id") else set())
    return out


def record_release_policy(production: dict, cid: str, media_sha256: str, delivered: dict, run_id: str, now: str, *, policy: str,
                          token: str, evaluation_sha256: str) -> None:
    d = delivered.get("delivery") or {}
    ed = delivered.get("editorial") or {}
    if delivered.get("status") != "DELIVERED" or d.get("verified_sha256") != media_sha256 or delivered.get("sha256") != media_sha256:
        raise RuntimeError("DELIVERY_NOT_VERIFIED_FOR_APPROVED_MEDIA")
    policy = "editorial-" + token.split(":")[0] if ":" in token else policy   # label follows the token (v1 or v2)
    if ed.get("by") != f"policy:{policy}" or (ed.get("authorization") or {}).get("token") != token:
        raise RuntimeError("RECORD_NOT_APPROVED_BY_THIS_POLICY_AUTHORIZATION")
    production.setdefault("released", {})[cid] = {
        "stage": "DELIVERED", "channel_key": delivered["channel_key"], "approved_by": f"policy:{policy}", "approved_at": ed.get("at", now),
        "approval_notes": f"AUTO_PASS under owner-authorized {policy} (token {token}); evaluation {evaluation_sha256}",
        "approved_media_sha256": media_sha256, "request_id": f"AUTO-{run_id}", "media_url": d["media_url"], "metadata_url": d.get("metadata_url"),
        "verified_sha256": d["verified_sha256"], "delivered_at": now, "deliver_run_id": run_id, "title": delivered["title"],
        "description": delivered["description"], "bytes": delivered.get("bytes"), "duration_s": delivered.get("duration_s"),
        "github_approval": None, "policy_authorization": {"variable": "OMEGA_AUTO_EDITORIAL", "token": token}, "media_source": "artifact"}
    production.setdefault("editorial", {})[cid] = {"decision": "AUTO_PASS", "released": True, "at": now, "run_id": run_id, "policy": policy}


def record_editorial(production: dict, results: list[dict], run_id: str, now: str, policy: str) -> list[str]:
    """Persist ESCALATE and pre-release samples once, so they are quarantined for a human and never re-evaluated in a loop."""
    out = []
    for r in results:
        if r["decision"] == "ESCALATE" or r.get("sample") == "pre_release":
            production.setdefault("editorial", {})[r["content_id"]] = {
                "decision": "ESCALATE" if r["decision"] == "ESCALATE" else "SAMPLE_PRE_RELEASE", "blocking": r["blocking"][:20],
                "warnings": r["warnings"][:20], "at": now, "run_id": run_id, "policy": policy,
                "next": "human release request (release / release_batch) or fix and re-render"}
            out.append(r["content_id"])
    return out


def close(production: dict, rid: str, state: str, run_id: str, now: str, **extra) -> None:
    production.setdefault("ops_requests", {}).setdefault(rid, {"state": state, "at": now, "run_id": run_id, **extra})


def delivered_record(production: dict, cid: str) -> dict:
    """Rebuild the record buffer_publish.schedule needs from the ledger alone (artifacts may have expired)."""
    r = production["released"][cid]
    return {"content_id": cid, "channel_key": r["channel_key"], "status": "DELIVERED", "sha256": r["verified_sha256"],
            "title": r["title"], "description": r["description"], "spec": {},
            "editorial": {"approved": True, "by": r["approved_by"], "at": r["approved_at"], "sha256": r["approved_media_sha256"]},
            "delivery": {"media_url": r["media_url"], "verified_sha256": r["verified_sha256"]}}


def day_slots(registry: dict, channel_key: str, due) -> set[str]:
    """Every registry slot (ISO UTC) on the same local calendar day as `due`."""
    from datetime import datetime as _dt
    from zoneinfo import ZoneInfo
    c = next(c for c in registry["channels"] if c["channel_key"] == channel_key)
    tz = ZoneInfo(registry["timezone"])
    d = due.astimezone(tz).date()
    out = set()
    for s in c["slots_local"]:
        h, m = map(int, s.split(":"))
        out.add(bp.iso(_dt(d.year, d.month, d.day, h, m, tzinfo=tz).astimezone(bp.UTC)))
    return out


def schedule_pending(production: dict, publish: dict, registry: dict, deps: bp.Deps, save: Callable[[dict], None],
                     channels: list[dict], *, execute: bool) -> list[dict]:
    """FIFO (delivered_at) over approved+delivered videos with no live publish item. One channel's problem never blocks
    another: per-item outcomes are returned; unknown capacity is never treated as free."""
    from .omega_direct import certified                              # here, not at the top: omega_direct uses this route's helpers
    out, blocked = [], set()
    deps.channels = channels                                         # destination verification uses the same discovery
    live = {i["content_id"] for i in publish.get("items", {}).values() if i.get("state") != pl.RELEASED}
    todo = sorted(((cid, r) for cid, r in (production.get("released") or {}).items() if cid not in live),
                  key=lambda x: (x[1].get("delivered_at", ""), x[0]))
    occ: dict[str, set[str]] = {}
    for cid, r in todo:
        key = r["channel_key"]
        if key in bp.PUBLISHING_HOLDS:
            out.append({"content_id": cid, "status": "SKIPPED_CHANNEL_ON_HOLD"})
            continue
        if certified(publish, key):                                  # one route per channel: direct uploads are proven there
            out.append({"content_id": cid, "status": "SKIPPED_DIRECT_ROUTE"}); continue
        if key in blocked:
            out.append({"content_id": cid, "status": "SKIPPED_CHANNEL_BLOCKED_THIS_CYCLE"}); continue
        try:
            ch_id = bp.resolve_channel_id(registry, key, channels)
            org = next(c.get("organizationId") for c in channels if c.get("id") == ch_id)
            if key not in occ:
                occ[key] = bp.live_occupancy(deps.call, org, ch_id)
            # Check the limit for the day of the slot being booked, not for today. A full day is skipped (its slots
            # are excluded) and the next slot tried, at most 3 days ahead, so one full day never empties the queue.
            # A slot that would put a second post in Buffer's rolling 24 h is moved by minutes or skipped (T38).
            excluded, due, full_days = set(), None, 0
            while full_days < 3:
                slot = bp.pick_slot(registry, key, publish, occ[key] | excluded, deps.now())
                cand = bp.fit_rolling_limit(slot, bp.channel_dues(publish, key, occ[key]))
                if cand is None:
                    excluded.add(bp.iso(slot)); continue
                if not bp.at_posting_limit(deps.call, ch_id, cand):
                    due = cand; break
                excluded |= day_slots(registry, key, cand); full_days += 1
            if due is None:
                out.append({"content_id": cid, "status": "SKIPPED_AT_POSTING_LIMIT"}); blocked.add(key); continue
        except bp.CapacityUnknown as e:
            out.append({"content_id": cid, "status": "CAPACITY_UNKNOWN", "reason": str(e)}); blocked.add(key); continue
        except Exception as e:                                       # noqa: BLE001 (isolate the channel, keep going)
            out.append({"content_id": cid, "status": "CHANNEL_ERROR", "reason": f"{type(e).__name__}: {e}"[:300]}); blocked.add(key); continue
        rec = delivered_record(production, cid)
        res = bp.schedule(rec, registry, publish, ch_id, due, deps, execute=execute, confirm=f"SCHEDULE {cid} {bp.iso(due)}", save=save)
        if res.get("status") == "SCHEDULED_VERIFIED":
            occ[key].add(bp.iso(due))
        else:
            blocked.add(key)                                         # ambiguity/refusal: stop this channel for this cycle
        out.append({"content_id": cid, "channel_key": key, **{k: v for k, v in res.items() if k != "query"}})
    return out


# ---------------------------------------------------------------- CLI
def _load(p: str, default: dict) -> dict:
    return json.loads(Path(p).read_text()) if p and Path(p).is_file() else default


def _save(p: str, obj: dict) -> None:
    Path(p).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve"); r.add_argument("--production", required=True); r.add_argument("--publish", required=True)
    c = sub.add_parser("record-release"); c.add_argument("--production", required=True); c.add_argument("--item", required=True)
    c.add_argument("--record", required=True); c.add_argument("--run-id", required=True)
    c.add_argument("--approvals", required=True, help="JSON from GET /actions/runs/<id>/approvals"); c.add_argument("--source", default="artifact")
    f = sub.add_parser("close"); f.add_argument("--production", required=True); f.add_argument("--request-id", required=True)
    f.add_argument("--state", required=True); f.add_argument("--run-id", required=True); f.add_argument("--detail", default="")
    s = sub.add_parser("cycle"); s.add_argument("--production", required=True); s.add_argument("--publish", required=True)
    s.add_argument("--execute", action="store_true")
    v = sub.add_parser("recover"); v.add_argument("--publish", required=True); v.add_argument("--request", required=True)
    pv = sub.add_parser("preserve-plan"); pv.add_argument("--production", required=True); pv.add_argument("--archived", default="")
    ac = sub.add_parser("auto-candidates"); ac.add_argument("--production", required=True)
    rp = sub.add_parser("record-release-policy"); rp.add_argument("--production", required=True); rp.add_argument("--content-id", required=True)
    rp.add_argument("--media-sha256", required=True); rp.add_argument("--record", required=True); rp.add_argument("--run-id", required=True)
    rp.add_argument("--policy", required=True); rp.add_argument("--token", required=True); rp.add_argument("--evaluation-sha256", required=True)
    re_ = sub.add_parser("record-editorial"); re_.add_argument("--production", required=True); re_.add_argument("--evaluation", required=True)
    re_.add_argument("--run-id", required=True)
    a = ap.parse_args(argv)
    now = datetime.now(UTC)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.cmd == "resolve":
        files = sorted(str(x) for x in Path(REQ_DIR).glob("*.json"))
        print(json.dumps(resolve(files, _load(a.production, {}), _load(a.publish, {"items": {}}), now)))
        return 0
    if a.cmd == "preserve-plan":
        prod, have = _load(a.production, {}), {x for x in a.archived.split(",") if x}
        todo = [{"content_id": c, "run_id": str(r["run_id"]), "artifact": artifact_name(c, r), "media_sha256": r["media_sha256"]}
                for c, r in sorted(prod.get("produced", {}).items())
                if c not in have and r.get("media_sha256") and r.get("run_id") and c not in (prod.get("released") or {})]
        print(json.dumps({"include": todo}))
        return 0
    if a.cmd == "auto-candidates":
        prod = _load(a.production, {})
        files = sorted(str(x) for x in Path(REQ_DIR).glob("*.json"))
        print(json.dumps({"include": auto_candidates(prod, open_request_cids(files, prod))}))
        return 0
    if a.cmd == "record-release-policy":
        prod = _load(a.production, {})
        record_release_policy(prod, a.content_id, a.media_sha256, json.loads(Path(a.record).read_text()), a.run_id, stamp,
                              policy=a.policy, token=a.token, evaluation_sha256=a.evaluation_sha256)
        _save(a.production, prod)
        return 0
    if a.cmd == "record-editorial":
        prod, ev = _load(a.production, {}), json.loads(Path(a.evaluation).read_text())
        print(json.dumps({"quarantined": record_editorial(prod, ev["results"], a.run_id, stamp, ev["policy"])}))
        _save(a.production, prod)
        return 0
    if a.cmd == "record-release":
        prod = _load(a.production, {})
        item = json.loads(a.item)
        record_release(prod, item, json.loads(Path(a.record).read_text()), a.run_id, stamp,
                       github_approval(json.loads(Path(a.approvals).read_text())), a.source)
        close(prod, item["request_id"], "RELEASED_TO_R2", a.run_id, stamp, content_id=item["content_id"])
        _save(a.production, prod)
        return 0
    if a.cmd == "close":
        prod = _load(a.production, {})
        close(prod, a.request_id, a.state, a.run_id, stamp, detail=a.detail[:500])
        _save(a.production, prod)
        return 0
    if a.cmd == "recover":
        pub, req = _load(a.publish, {"items": {}}), json.loads(a.request)
        pl.release(pub, pl.key_for(req["channel_key"], req["content_id"]), human=req["released_by"])
        pub["items"][pl.key_for(req["channel_key"], req["content_id"])]["release_reason"] = req["reason"]
        _save(a.publish, pub)
        return 0
    # cycle: reconcile Buffer -> schedule approved+delivered videos into verified free slots (live calls only with --execute)
    import os
    import subprocess
    prod, pub = _load(a.production, {}), _load(a.publish, {"items": {}})
    reg = cr.load_registry(bp.REGISTRY)

    def save(ledger: dict) -> None:
        _save(a.publish, ledger)
        if os.environ.get("CIMOS_LEDGER_PUSH_CMD"):
            subprocess.run(os.environ["CIMOS_LEDGER_PUSH_CMD"], shell=True, check=True)
    retired = pl.auto_resolve_duplicates(pub, datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if retired:
        save(pub)
    deps = bp._live_deps()
    report = {"retired_duplicates": retired, "reconcile": bp.reconcile_scheduled(pub, deps, save)}
    try:                                                             # read-only YouTube-side verification fallback
        feed = _load(str(Path(a.publish).parent / "analytics.json"), {})
        titles = {c: r.get("title", "") for c, r in (prod.get("released") or {}).items() if isinstance(r, dict)}
        report["feed_verification"] = bp.confirm_from_public_feed(pub, feed, titles)
        if report["feed_verification"]["confirmed"]:
            save(pub)
    except Exception as e:                                           # noqa: BLE001 - never blocks the cycle
        report["feed_verification"] = {"error": bp.redact_error(e)}
    approved = set(prod.get("released") or {}) | {c for c, e in (prod.get("editorial") or {}).items() if e.get("decision") == "AUTO_PASS"}
    report["retired_legacy"] = pl.retire_legacy_drafts(pub, datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                       set(report["reconcile"].get("still_pending", [])), approved)
    if report["retired_legacy"]:
        save(pub)
    try:
        channels = bp.discover_channels_with_org(deps.call)
    except Exception as e:                                           # noqa: BLE001
        report["schedule"] = [{"status": "CAPACITY_UNKNOWN", "reason": f"CHANNEL_DISCOVERY_FAILED {bp.redact_error(e)}"}]
        report["buffer_requests"] = buffer_request_count(deps)
        print(json.dumps(report, indent=2)); return 0
    key_errors = getattr(getattr(deps.call, "__self__", None), "key_errors", None)
    if key_errors:
        report["buffer_key_errors"] = key_errors                     # partial discovery: surfaced, never hidden
    report["schedule"] = schedule_pending(prod, pub, reg, deps, save, channels, execute=a.execute)
    report["buffer_requests"] = buffer_request_count(deps)           # T36: measured requests per key slot this cycle
    print(json.dumps(report, indent=2))
    return 0


def buffer_request_count(deps) -> dict:
    """Requests sent per Buffer key slot this cycle (counts only, never key material)."""
    m = getattr(deps.call, "__self__", None)
    req = getattr(m, "requests", None)
    if not isinstance(req, dict):
        return {}
    return {"total": sum(req.values()), "by_key_slot": {str(k): v for k, v in sorted(req.items())},
            "rate_limited_key_slots": sorted(m.keys.index(k) + 1 for k in getattr(m, "rate_limited", set()) if k in m.keys)}


if __name__ == "__main__":
    sys.exit(main())
