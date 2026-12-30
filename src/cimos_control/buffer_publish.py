"""Buffer scheduling adapter. Dry-run by default. Never publishes live without --execute AND a typed confirmation.

  validate : python -m cimos_control.buffer_publish validate --record R --ledger L [--buffer-channels C.json]
  schedule : python -m cimos_control.buffer_publish schedule --record R --ledger L --due ISO --execute --confirm "SCHEDULE <content_id> <due>"
  reconcile: python -m cimos_control.buffer_publish reconcile --ledger L          (read-only lookups)
Ambiguity (timeout, missing id, read-back mismatch) -> QUARANTINED. Nothing is ever auto-resubmitted.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import channel_registry as cr
from . import publish_ledger as pl
from . import title_style as ts
from .recovery_controller import atomic_write_json

# Channels whose NEW bookings are refused; existing submissions are kept. Independent of channel identity.
# DAAS-FINANCE was held on 2026-12-23 (#220) and released the same day: the owner answered "Post Finance daily".
PUBLISHING_HOLDS: frozenset[str] = frozenset()
MIN_LEAD = timedelta(minutes=15)
# Buffer's YouTube Shorts limit (Free plan) is 1 post per channel per rolling 24-hour period, enforced when the post is
# sent (support.buffer.com "Daily posting limits", read 2026-12-21; it was 2 until about 2026-12-14). Each post goes out a
# few minutes after its due time (up to 12 min measured 2026-12-06..15), so even one fixed daily slot fails without a shift.
ROLLING_LIMIT = 1
ROLLING_WINDOW = timedelta(hours=24, minutes=15)
MAX_SLOT_SHIFT = timedelta(minutes=60)               # a post may go out this much after its registry slot, never before
SENT_OK = {"SENT", "PUBLISHED"}
PENDING = {"QUEUED", "SCHEDULED", "SENDING", "PROCESSING", "PENDING", "DRAFT"}
FAILED = {"FAILED", "ERROR", "REJECTED", "CANCELLED"}
REGISTRY = Path("omega-one/recovery-2026-11-27/channels/six_channel_registry.json")


def _esc(v: str) -> str:
    return json.dumps(v)[1:-1]


_HTTP_ERR = re.compile(r"BUFFER_HTTP_ERROR status=(\d{3})\b")


def _http_status(exc: BaseException) -> int | None:
    """Status code only from the transport's own message prefix (never from text inside a response body)."""
    m = _HTTP_ERR.match(str(exc))
    return int(m.group(1)) if m else None


def conclusively_unauthenticated(exc: BaseException) -> bool:
    """Only an HTTP 401 proves the provider refused the request before processing it, so no post can exist.
    403 (authorization / WAF / plan limits), GraphQL-level auth errors, timeouts and 5xx do NOT prove that, so they quarantine."""
    return _http_status(exc) == 401


# GraphQL spec validation failures are reported before execution, so the mutation never ran and no post exists
# (T24: if Buffer ever rejects the explicit `type: short` enum, the item is released and reported, not quarantined).
_GQL_VALIDATION = re.compile(r"GRAPHQL_VALIDATION_FAILED|Unknown argument|is not defined by type|"
                             r"Value \\?\"?\w+\\?\"? does not exist in|Expected value of type|"
                             r"Field \\?\"?\w+\\?\"? of required type", re.IGNORECASE)


def graphql_validation_failed(exc: BaseException) -> bool:
    s = str(exc)
    return s.startswith("BUFFER_GRAPHQL_ERROR") and _GQL_VALIDATION.search(s) is not None


def credential_suspect(exc: BaseException) -> bool:
    s = _http_status(exc)
    return s in (401, 403) or (str(exc).startswith("BUFFER_GRAPHQL_ERROR") and re.search(
        r"UNAUTH|FORBIDDEN|NOT_AUTHORIZED|not allowed to perform", str(exc), re.IGNORECASE) is not None)


def redact_error(exc: BaseException, limit: int = 200) -> str:
    """Short, report-safe error text: drops anything shaped like a bearer token or long secret."""
    return redact_text(f"{type(exc).__name__}: {exc}", limit)


def redact_text(text: str, limit: int = 200) -> str:
    s = " ".join(str(text).split())
    s = re.sub(r"(?i)bearer\s+\S+", "Bearer [redacted]", s)
    s = re.sub(r"[A-Za-z0-9_\-]{32,}", "[redacted]", s)
    return s[:limit]


def parse_utc(s: str) -> datetime:
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if d.tzinfo is None:
        raise ValueError("DUE_AT_NEEDS_TIMEZONE")
    return d.astimezone(UTC)


def iso(d: datetime) -> str:
    return d.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def registry_slot(registry: dict, channel_key: str, due: datetime) -> datetime | None:
    """The registry slot `due` belongs to: 0..MAX_SLOT_SHIFT after it. None when it belongs to no slot."""
    tz = ZoneInfo(registry["timezone"])
    local = due.astimezone(tz)
    for day in (local.date(), local.date() - timedelta(days=1)):
        for s in cr.channel(registry, channel_key)["slots_local"]:
            h, m = map(int, s.split(":"))
            slot = datetime(day.year, day.month, day.day, h, m, tzinfo=tz).astimezone(UTC)
            if timedelta(0) <= due - slot <= MAX_SLOT_SHIFT:
                return slot
    return None


def channel_dues(ledger: dict, channel_key: str, live: set[str] = frozenset()) -> set[datetime]:
    """Times that count toward the rolling limit: our posts plus Buffer's live queue. A post Buffer itself reports as
    failed was never sent, so it does not count; any other quarantine might have been, so it does."""
    mine = {i["due_at"] for i in ledger.get("items", {}).values()
            if i.get("channel_key") == channel_key and i.get("due_at") and i.get("state") != pl.RELEASED
            and not (i.get("state") == pl.QUARANTINED and i.get("reason") == "BUFFER_STATUS_ERROR")}
    return {parse_utc(x) for x in mine | set(live)}


def fit_rolling_limit(slot: datetime, dues: set[datetime]) -> datetime | None:
    """Earliest time from `slot` (at most MAX_SLOT_SHIFT later) at which this post, and every post already booked after
    it, keeps at most ROLLING_LIMIT posts in any ROLLING_WINDOW. None: the slot cannot be used."""
    before = sorted(d for d in dues if d <= slot + MAX_SLOT_SHIFT)
    t = max(slot, before[-ROLLING_LIMIT] + ROLLING_WINDOW) if len(before) >= ROLLING_LIMIT else slot
    if t - slot > MAX_SLOT_SHIFT:
        return None
    seq = sorted([*dues, t])
    at = seq.index(t)
    for i in range(max(0, at - ROLLING_LIMIT), at + 1):
        if i + ROLLING_LIMIT < len(seq) and seq[i + ROLLING_LIMIT] - seq[i] < ROLLING_WINDOW:
            return None
    return t


def build_query(*, channel_id: str, title: str, description: str, media_url: str, due_at: datetime) -> str:
    if not media_url.startswith("https://"):
        raise ValueError("MEDIA_URL_NOT_HTTPS")
    text = f"{title}\n\n{description}" if description else title
    return ("mutation CreatePost { createPost(input: { "
            f'text: "{_esc(text)}" channelId: "{_esc(channel_id)}" '
            f'schedulingType: automatic mode: customScheduled dueAt: "{iso(due_at)}" aiAssisted: true '
            f'metadata: {{ youtube: {{ type: short title: "{_esc(title[:100])}" categoryId: "27" privacy: public isAiGenerated: true madeForKids: false embeddable: true }} }} '
            f'assets: [{{ video: {{ url: "{_esc(media_url)}" }} }}] '
            "}) { ... on PostActionSuccess { post { id text dueAt status externalLink channelId } } ... on MutationError { message } } }")


def next_slot(registry: dict, channel_key: str, now: datetime, taken: set[str] = frozenset()) -> datetime:
    """Earliest registry slot at least MIN_LEAD ahead and not already taken (taken = ISO UTC strings)."""
    c = cr.channel(registry, channel_key)
    tz = ZoneInfo(registry["timezone"])
    local_now = now.astimezone(tz)
    busy = [parse_utc(t) for t in taken if t]
    for day in range(8):
        for s in sorted(c["slots_local"]):
            h, m = map(int, s.split(":"))
            due = datetime.combine((local_now + timedelta(days=day)).date(), datetime.min.time(), tz).replace(hour=h, minute=m).astimezone(UTC)
            if due >= now + MIN_LEAD and not any(due <= b <= due + MAX_SLOT_SHIFT for b in busy):
                return due
    raise RuntimeError("NO_FREE_SLOT_IN_7_DAYS")


@dataclass
class Deps:
    call: Callable[[str], dict] | None = None          # query -> GraphQL data dict
    get_post: Callable[[str], dict] | None = None
    now: Callable[[], datetime] = lambda: datetime.now(UTC)
    channels: list[dict] = field(default_factory=list)  # [{id,name,displayName,service}]
    get_post_error: Callable[..., str | None] | None = None  # read-only: why Buffer says a post failed


def verify_destination(registry: dict, channel_key: str, buffer_channel_id: str, channels: list[dict]) -> list[str]:
    """The Buffer channel id must exist, be YouTube, and its name must match this channel's aliases (never another's)."""
    p = []
    ch = next((c for c in channels if c.get("id") == buffer_channel_id), None)
    if not ch:
        return ["BUFFER_CHANNEL_NOT_FOUND"]
    if str(ch.get("service", "")).lower() != "youtube":
        p.append("BUFFER_CHANNEL_NOT_YOUTUBE")
    norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
    names = {norm(ch.get("name")), norm(ch.get("displayName"))}
    mine = {norm(a) for a in cr.channel(registry, channel_key)["buffer_name_aliases"]} | {norm(cr.channel(registry, channel_key)["display_name"])}
    if not names & mine:
        p.append(f"BUFFER_CHANNEL_NAME_MISMATCH got={sorted(names)}")
    for other in registry["channels"]:
        if other["channel_key"] != channel_key and names & ({norm(a) for a in other["buffer_name_aliases"]} | {norm(other["display_name"])}):
            p.append(f"BUFFER_CHANNEL_BELONGS_TO {other['channel_key']}")
    return p


def validate(record: dict, registry: dict, ledger: dict, buffer_channel_id: str, due_at: datetime, deps: Deps) -> list[str]:
    p: list[str] = []
    if record.get("status") != "DELIVERED" or not record.get("editorial", {}).get("approved"):
        p.append(f"RECORD_NOT_APPROVED_AND_DELIVERED status={record.get('status')}")
    d = record.get("delivery") or {}
    if d.get("verified_sha256") != record.get("sha256") or not d.get("media_url"):
        p.append("DELIVERY_NOT_BYTE_VERIFIED")
    if (record.get("spec") or {}).get("is_fixture"):
        p.append("FIXTURE_RECORD_CANNOT_BE_SCHEDULED")
    key = record.get("channel_key")
    if key not in {c["channel_key"] for c in registry["channels"]}:
        return p + ["UNKNOWN_CHANNEL"]
    if key in PUBLISHING_HOLDS:
        p.append("CHANNEL_PUBLISHING_ON_HOLD")
    if not cr.channel(registry, key)["publish_ready"]:
        p.append("CHANNEL_NOT_PUBLISH_READY_NO_YOUTUBE_ID")
    if due_at < deps.now() + MIN_LEAD:
        p.append("DUE_AT_LESS_THAN_15_MIN_AHEAD")
    slot = registry_slot(registry, key, due_at)
    if slot is None:
        p.append("DUE_AT_NOT_A_REGISTRY_SLOT")
    p += verify_destination(registry, key, buffer_channel_id, deps.channels)
    it = ledger.get("items", {}).get(pl.key_for(key, record.get("content_id", "")))
    if it and it["state"] != pl.RELEASED:
        p.append(f"LEDGER_ALREADY_HAS_ITEM state={it['state']}")
    for other in ledger.get("items", {}).values():
        if other["media_sha256"] == record.get("sha256") and other["state"] != pl.RELEASED:
            p.append(f"MEDIA_ALREADY_USED channel={other['channel_key']}")
        # a recovered file whose Buffer DRAFT already exists (seeded by file name) must not become a second post
        if record.get("source_filename") and other.get("content_id") == record["source_filename"] and other["state"] != pl.RELEASED:
            p.append(f"BUFFER_DRAFT_ALREADY_EXISTS_FOR_FILE state={other['state']} (delete/replace it in Buffer, let reconcile quarantine it, then a named human releases it)")
    taken = {i.get("due_at") for i in ledger.get("items", {}).values() if i.get("channel_key") == key and i["state"] != pl.RELEASED}
    if iso(due_at) in taken or (slot and any(slot == registry_slot(registry, key, parse_utc(t)) for t in taken if t)):
        p.append("SLOT_ALREADY_TAKEN_ON_CHANNEL")
    return p


def schedule(record: dict, registry: dict, ledger: dict, buffer_channel_id: str, due_at: datetime, deps: Deps, *,
             execute: bool, confirm: str, save: Callable[[dict], None]) -> dict:
    problems = validate(record, registry, ledger, buffer_channel_id, due_at, deps)
    if problems:
        return {"status": "REFUSED", "problems": problems}
    key = record["channel_key"]
    query = build_query(channel_id=buffer_channel_id, title=ts.styled_title(record["title"], key),
                        description=ts.styled_description(record["description"], record["title"], key),
                        media_url=record["delivery"]["media_url"], due_at=due_at)
    if not execute:
        return {"status": "DRY_RUN_OK", "due_at": iso(due_at), "query": query, "would_call_buffer": False}
    want = f"SCHEDULE {record['content_id']} {iso(due_at)}"
    if confirm != want:
        return {"status": "REFUSED", "problems": [f"CONFIRMATION_MISMATCH expected: {want}"]}
    k = pl.begin(ledger, channel_key=record["channel_key"], content_id=record["content_id"], media_sha256=record["sha256"])
    ed = record.get("editorial") or {}
    ledger["items"][k].update(due_at=iso(due_at), media_url=record["delivery"]["media_url"],   # durable trace: the
                              approved_by=ed.get("by"), approved_at=ed.get("at"))              # artifacts expire
    save(ledger)                                       # INTENT is durable BEFORE the provider call
    try:
        res = (deps.call(query) or {}).get("createPost") or {}
    except Exception as exc:                           # timeout / network / HTTP: outcome unknown
        if conclusively_unauthenticated(exc):         # 401 from the transport itself: authentication failed, request never processed
            ledger["items"][k]["state"] = pl.RELEASED; ledger["items"][k]["reason"] = "CREDENTIAL_REJECTED_401"
            save(ledger)
            return {"status": "CREDENTIAL_REJECTED", "key": k, "action": "Replace BUFFER_API_KEY, then re-run plan; no post was created"}
        if graphql_validation_failed(exc):            # rejected at validation: the mutation never executed
            ledger["items"][k]["state"] = pl.RELEASED
            ledger["items"][k]["reason"] = f"REJECTED_GRAPHQL_VALIDATION {redact_error(exc)}"
            save(ledger)
            return {"status": "REJECTED_GRAPHQL_VALIDATION", "message": redact_error(exc), "key": k}
        cred = credential_suspect(exc)
        ledger["items"][k]["state"] = pl.QUARANTINED
        ledger["items"][k]["reason"] = "CREDENTIAL_FORBIDDEN_OUTCOME_UNCONFIRMED" if cred else f"AMBIGUOUS_CALL {type(exc).__name__}"
        save(ledger)
        out = {"status": "QUARANTINED", "reason": ledger["items"][k]["reason"], "key": k}
        if cred:
            out["credential_problem"] = True
            out["action"] = "Check BUFFER_API_KEY scope; run reconcile to confirm no post exists; a named human then releases the item"
        return out
    post = res.get("post") or {}
    if res.get("message") and not post:                # definite rejection: nothing was created
        ledger["items"][k]["state"] = pl.RELEASED; ledger["items"][k]["reason"] = f"REJECTED {res['message'][:200]}"
        save(ledger)
        return {"status": "REJECTED_BY_BUFFER", "message": res["message"], "key": k}
    if not post.get("id"):
        ledger["items"][k]["state"] = pl.QUARANTINED; ledger["items"][k]["reason"] = "NO_POST_ID_IN_RESPONSE"
        save(ledger)
        return {"status": "QUARANTINED", "reason": "NO_POST_ID_IN_RESPONSE", "key": k}
    pl.mark_submitted(ledger, k, post["id"]); save(ledger)
    return _verify_readback(ledger, k, post["id"], buffer_channel_id, due_at, record, deps, save)


def _verify_readback(ledger, k, post_id, channel_id, due_at, record, deps, save) -> dict:
    try:
        got = deps.get_post(post_id) or {}
    except Exception as exc:
        ledger["items"][k]["reason"] = f"READBACK_FAILED {type(exc).__name__}"; ledger["items"][k]["state"] = pl.QUARANTINED
        save(ledger); return {"status": "QUARANTINED", "reason": ledger["items"][k]["reason"], "key": k, "post_id": post_id}
    bad = []
    if got.get("id") != post_id: bad.append("ID")
    if got.get("channelId") != channel_id: bad.append("CHANNEL")
    if not got.get("dueAt") or parse_utc(got["dueAt"]) != due_at: bad.append("DUE_AT")
    if record["title"] not in str(got.get("text", "")): bad.append("TEXT")
    if str(got.get("status", "")).upper() in FAILED: bad.append("STATUS_" + str(got.get("status")))
    if bad:
        ledger["items"][k]["state"] = pl.QUARANTINED; ledger["items"][k]["reason"] = "READBACK_MISMATCH " + ",".join(bad)
        save(ledger); return {"status": "QUARANTINED", "reason": ledger["items"][k]["reason"], "key": k, "post_id": post_id}
    ledger["items"][k]["buffer_status"] = str(got.get("status", "")).upper()   # scheduled, not yet published: stays SUBMITTED
    save(ledger)
    return {"status": "SCHEDULED_VERIFIED", "post_id": post_id, "due_at": iso(due_at), "buffer_status": ledger["items"][k]["buffer_status"], "key": k}


def youtube_video_id(link: str) -> str | None:
    """11-character YouTube id from watch, shorts, youtu.be or embed links; None if the link is not a YouTube video."""
    m = re.search(r"(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])", str(link))
    return m.group(1) if m else None


def _requalify_missing(k: str, it: dict, deps: Deps, out: dict) -> None:
    """Read-only re-check of an item quarantined only because a lookup returned nothing. Its own Buffer post id is the
    identity: if Buffer returns that exact post as sent (with a link) or still pending, the quarantine was a lookup
    artefact and the item resumes; nothing is ever re-posted. Anything else leaves it quarantined."""
    try:
        got = deps.get_post(it["provider_post_id"]) or {}
    except Exception:
        out["unknown"].append(k); return
    if got.get("id") not in (None, it["provider_post_id"]):
        return
    st = str(got.get("status", "")).upper()
    if st in SENT_OK and got.get("externalLink"):
        pl.confirm({"items": {k: it}}, k, it["provider_post_id"])
        it["external_link"] = got["externalLink"]
        vid = youtube_video_id(got["externalLink"])
        if vid:
            it["youtube_video_id"] = vid
    elif st in PENDING:
        it.update(state=pl.SUBMITTED, buffer_status=st)
    else:
        return
    it["requalified_from"] = it.pop("reason"); out["requalified"].append(k)


RECONCILE_AHEAD = timedelta(hours=1)        # posts due later than this are not read yet (nothing can have happened)
RECONCILE_WINDOW = timedelta(hours=72)      # posts due within this window are read every cycle
STALE_RECHECK = timedelta(hours=24)         # older unresolved posts are read at most once a day


def _lookup(deps: Deps, post_id: str, hint: str | None) -> dict:
    owner = getattr(deps.get_post, "__self__", None)
    if isinstance(owner, MultiKeyBuffer):
        return deps.get_post(post_id, hint=hint)
    return deps.get_post(post_id)


ERROR_READS_PER_CYCLE = 10                  # each is at most one request per key; never repeated once recorded


def _record_post_error(it: dict, deps: Deps) -> None:
    """Read-only: store Buffer's own failure message (Post.error.message) next to the quarantine. Evidence only: the
    state never changes here and nothing is re-posted. A failed read leaves the item as it was for a later cycle."""
    if deps.get_post_error is None or it.get("buffer_error"):
        return
    try:
        msg = deps.get_post_error(it["provider_post_id"], hint=it.get("channel_key"))
    except Exception:                                # noqa: BLE001  diagnosis must never break reconciliation
        return
    if msg:
        it["buffer_error"] = redact_text(msg)


def _read_due(it: dict, now: datetime, out: dict, k: str) -> bool:
    """T36 Buffer request budget (2026-12-13: key slot 1 exhausted its quota, retry_after ~16 days). CONFIRMED items are
    never read; a post due more than RECONCILE_AHEAD from now is not read (it cannot have been sent); a post due more
    than RECONCILE_WINDOW ago that is still unresolved is read at most once per STALE_RECHECK. Items without a due time
    (drafts) are always read. Skipping a read never changes state: the item stays as it is until a later cycle reads it."""
    if not it.get("due_at"):
        return True
    try:
        due = parse_utc(it["due_at"])
    except (TypeError, ValueError):
        return True
    if due > now + RECONCILE_AHEAD:
        out["not_due_yet"].append(k); return False
    if due < now - RECONCILE_WINDOW:
        last = it.get("checked_at")
        try:
            if last and parse_utc(last) > now - STALE_RECHECK:
                out["stale_checked_recently"].append(k); return False
        except (TypeError, ValueError):
            pass
        it["checked_at"] = iso(now)
    return True


def reconcile_scheduled(ledger: dict, deps: Deps, save: Callable[[dict], None], now: datetime | None = None) -> dict:
    """Read-only lookups for SUBMITTED/QUARANTINED-with-id items inside the read window (_read_due). SENT -> CONFIRMED;
    failed -> QUARANTINED; pending untouched."""
    now = now or datetime.now(UTC)
    out = {"confirmed": [], "still_pending": [], "quarantined": [], "unknown": [], "requalified": [],
           "not_due_yet": [], "stale_checked_recently": []}
    for k, it in ledger.get("items", {}).items():
        if it["state"] == pl.QUARANTINED and it.get("reason") == "BUFFER_STATUS_MISSING" and it.get("provider_post_id"):
            _requalify_missing(k, it, deps, out); continue
        if it["state"] not in (pl.SUBMITTED, pl.INTENT) or not it.get("provider_post_id"):
            if it["state"] == pl.INTENT:
                it["state"] = pl.QUARANTINED; it["reason"] = "INTENT_WITHOUT_POST_ID"; out["quarantined"].append(k)
            continue
        if not _read_due(it, now, out, k):
            continue
        try:
            got = _lookup(deps, it["provider_post_id"], it.get("channel_key")) or {}
        except Exception as exc:
            if credential_suspect(exc):
                out["credential_problem"] = True
            out["unknown"].append(k); continue
        st = str(got.get("status", "")).upper()
        if st in SENT_OK and got.get("externalLink"):
            pl.confirm(ledger, k, it["provider_post_id"]); it["external_link"] = got["externalLink"]
            vid = youtube_video_id(got["externalLink"])
            if vid:
                it["youtube_video_id"] = vid
            out["confirmed"].append(k)
        elif st in FAILED or not got:
            it["state"] = pl.QUARANTINED; it["reason"] = f"BUFFER_STATUS_{st or 'MISSING'}"; out["quarantined"].append(k)
        elif st in PENDING:
            it["buffer_status"] = st; out["still_pending"].append(k)
        else:
            out["unknown"].append(k)
    missing = [i for i in ledger.get("items", {}).values()
               if i["state"] == pl.QUARANTINED and i.get("reason") == "BUFFER_STATUS_ERROR"
               and i.get("provider_post_id") and not i.get("buffer_error")]
    for it in missing[:ERROR_READS_PER_CYCLE]:
        _record_post_error(it, deps)
    save(ledger)
    return out


FEED_MATCH_EARLY = timedelta(minutes=10)    # YouTube publish time may precede the slot by clock skew only
FEED_MATCH_LATE = timedelta(hours=6)        # Buffer sends within minutes; 6 h bounds a delayed send


def confirm_from_public_feed(ledger: dict, analytics: dict, titles: dict[str, str], now: datetime | None = None) -> dict:
    """Read-only fallback verification from YouTube itself when Buffer cannot be read (2026-12-12: key slot 1 HTTP 429
    for ~16 days, so LUX/TEC/FIN posts went live but stayed SUBMITTED/OVERDUE). Uses the public channel feed snapshots
    that public_metrics already stores in analytics.json. A SUBMITTED item without a YouTube id is CONFIRMED only when
    exactly one feed video on the SAME channel has EXACTLY the released title, was published within
    [due - 10 min, due + 6 h], and that video id is not already held by any other ledger item (and no other item claims
    it in this pass). Anything weaker changes nothing. Quarantined items are never touched. Nothing is ever posted."""
    now = now or datetime.now(UTC)
    out = {"confirmed": [], "ambiguous": []}
    videos = (analytics or {}).get("videos") or {}
    items = ledger.get("items", {})
    held = {it.get("youtube_video_id") for it in items.values() if it.get("youtube_video_id")}
    candidates: dict[str, list[str]] = {}
    for k, it in items.items():
        if it.get("state") != pl.SUBMITTED or it.get("youtube_video_id") or not it.get("due_at"):
            continue
        title = ts.plain(titles.get(it.get("content_id", "")))
        try:
            due = parse_utc(it["due_at"])
        except (TypeError, ValueError):
            continue
        sid = it.get("scheduled_youtube_id")
        if due > now or not (title or sid):
            continue
        hits = []
        # 2026-12-27: backup-route uploads record the exact uploaded id but may carry a reworded public title
        # (FIN-20261212-006 "10-Year" vs "Ten Year"), so the title match missed a live video. The recorded id on the
        # same channel inside the same window is stronger evidence than a title; title matching is unchanged.
        rec = videos.get(sid) if sid else None
        if rec and sid not in held and rec.get("channel_key") == it.get("channel_key"):
            try:
                pub = parse_utc(rec.get("published") or "")
            except (TypeError, ValueError):
                pub = None
            if pub and due - FEED_MATCH_EARLY <= pub <= due + FEED_MATCH_LATE:
                candidates.setdefault(sid, []).append(k)
                continue
        if not title:
            continue
        for vid, rec in videos.items():
            if vid in held or rec.get("channel_key") != it.get("channel_key") or ts.plain(rec.get("title")) != title:
                continue
            try:
                pub = parse_utc(rec.get("published") or "")
            except (TypeError, ValueError):
                continue
            if due - FEED_MATCH_EARLY <= pub <= due + FEED_MATCH_LATE:
                hits.append(vid)
        if len(hits) > 1:
            out["ambiguous"].append(k)
        elif hits:
            candidates.setdefault(hits[0], []).append(k)
    for vid, keys in candidates.items():
        if len(keys) != 1:
            out["ambiguous"].extend(keys); continue
        k = keys[0]; it = items[k]
        pl.confirm(ledger, k, it["provider_post_id"])
        it.update(youtube_video_id=vid, external_link=f"https://www.youtube.com/shorts/{vid}",
                  verified_by="youtube_public_feed", verified_at=iso(now))
        out["confirmed"].append(k)
    return out


def discover_channels(call: Callable[[str], dict]) -> list[dict]:
    """Read-only: every channel in every organization visible to the API key."""
    out = []
    for org in call("query GetOrganizations { account { organizations { id name } } }")["account"]["organizations"]:
        q = 'query GetChannels { channels(input: { organizationId: "' + _esc(org["id"]) + '" }) { id name displayName service isQueuePaused } }'
        out.extend(call(q)["channels"])
    return out


def discover_channels_with_org(call: Callable[[str], dict]) -> list[dict]:
    """Like discover_channels, but each channel carries its organizationId (needed to read that org's queue)."""
    out = []
    for org in call("query GetOrganizations { account { organizations { id name } } }")["account"]["organizations"]:
        q = 'query GetChannels { channels(input: { organizationId: "' + _esc(org["id"]) + '" }) { id name displayName service isQueuePaused } }'
        out.extend({**c, "organizationId": org["id"]} for c in call(q)["channels"])
    return out


class CapacityUnknown(RuntimeError):
    """Live queue or posting limits could not be read: never assume a slot is free."""


def live_occupancy(call: Callable[[str], dict], org_id: str, channel_id: str, max_pages: int = 5) -> set[str]:
    """ISO-UTC dueAt of every post Buffer holds as scheduled for this channel, including posts made by hand in
    the Buffer UI (status scheduled, as documented by Buffer). Any error or unexpected shape raises CapacityUnknown."""
    taken, after = set(), ""
    try:
        for _ in range(max_pages):
            cursor = f', after: "{_esc(after)}"' if after else ""
            q = ('query Queue { posts(first: 100' + cursor + ', input: { organizationId: "' + _esc(org_id) + '", filter: { status: '
                 '[scheduled], channelIds: ["' + _esc(channel_id) + '"] } }) { edges { node { id dueAt channelId status } } '
                 'pageInfo { hasNextPage endCursor } } }')
            data = call(q)["posts"]
            for e in data["edges"]:
                n = e["node"]
                if n.get("channelId") not in (None, channel_id):
                    raise CapacityUnknown("FOREIGN_CHANNEL_IN_FILTERED_RESULT")
                if n.get("dueAt"):
                    taken.add(iso(parse_utc(n["dueAt"])))
            if not data["pageInfo"]["hasNextPage"]:
                return taken
            after = data["pageInfo"]["endCursor"]
    except CapacityUnknown:
        raise
    except Exception as exc:
        raise CapacityUnknown(f"QUEUE_READ_FAILED {type(exc).__name__}") from exc
    raise CapacityUnknown("QUEUE_TOO_LARGE_TO_READ")


def at_posting_limit(call: Callable[[str], dict], channel_id: str, at: datetime | None = None) -> bool:
    """Buffer dailyPostingLimits. `date` is the intended posting time (Buffer docs, DailyPostingLimitsInput); omitted it
    defaults to NOW, which made every future slot look blocked whenever today was full (2026-12-13/14: 0 items scheduled)."""
    date_arg = f', date: "{iso(at)}"' if at is not None else ""
    try:
        rows = call('query Limits { dailyPostingLimits(input: { channelIds: ["' + _esc(channel_id) + '"]' + date_arg + ' }) { channelId isAtLimit scheduled } }')["dailyPostingLimits"]
        row = next(r for r in rows if r.get("channelId") == channel_id)
        return bool(row["isAtLimit"])
    except Exception as exc:
        raise CapacityUnknown(f"POSTING_LIMIT_READ_FAILED {type(exc).__name__}") from exc


def pick_slot(registry: dict, channel_key: str, ledger: dict, live_taken: set[str], now: datetime) -> datetime:
    """Earliest registry slot free in BOTH our ledger and Buffer's live queue for this channel."""
    mine = {i.get("due_at") for i in ledger.get("items", {}).values()
            if i.get("channel_key") == channel_key and i.get("state") != pl.RELEASED and i.get("due_at")}
    return next_slot(registry, channel_key, now, mine | set(live_taken))


def resolve_channel_id(registry: dict, channel_key: str, channels: list[dict]) -> str:
    """Registry buffer_channel_id if present in Buffer; else the single YouTube channel whose name matches. Ambiguity raises."""
    c = cr.channel(registry, channel_key)
    if c.get("buffer_channel_id"):
        if not any(x.get("id") == c["buffer_channel_id"] for x in channels):
            raise RuntimeError("REGISTRY_BUFFER_CHANNEL_NOT_VISIBLE_TO_API_KEY")
        return c["buffer_channel_id"]
    hits = [x["id"] for x in channels if not verify_destination(registry, channel_key, x["id"], channels)]
    if len(hits) != 1:
        raise RuntimeError(f"BUFFER_CHANNEL_RESOLUTION_{'NONE' if not hits else 'AMBIGUOUS'} {hits}")
    return hits[0]


def fifo_plan(records: list[dict], registry: dict, ledger: dict, now: datetime) -> dict:
    """Oldest approved+delivered record first, per channel, each into the earliest free registry slot. One channel's problem never blocks another."""
    taken: dict[str, set[str]] = {}
    for it in ledger.get("items", {}).values():
        if it["state"] != pl.RELEASED and it.get("due_at"):
            taken.setdefault(it["channel_key"], set()).add(it["due_at"])
    plan, skipped = [], []
    for r in sorted(records, key=lambda r: (r.get("created_at", ""), r.get("content_id", ""))):
        if r.get("status") != "DELIVERED" or not r.get("editorial", {}).get("approved"):
            skipped.append({"content_id": r.get("content_id"), "reason": "NOT_APPROVED_AND_DELIVERED"}); continue
        key = r["channel_key"]
        if key not in {c["channel_key"] for c in registry["channels"]}:
            skipped.append({"content_id": r.get("content_id"), "reason": "UNKNOWN_CHANNEL"}); continue
        if pl.key_for(key, r["content_id"]) in ledger.get("items", {}):
            skipped.append({"content_id": r["content_id"], "reason": "ALREADY_IN_LEDGER"}); continue
        try:
            due = next_slot(registry, key, now, taken.setdefault(key, set()))
        except RuntimeError:
            skipped.append({"content_id": r["content_id"], "reason": "NO_FREE_SLOT_IN_7_DAYS"}); continue
        taken[key].add(iso(due)); plan.append({"content_id": r["content_id"], "channel_key": key, "due_at": iso(due)})
    return {"plan": plan, "skipped": skipped}


class MultiKeyBuffer:
    """Routes each Buffer query to the API key that can see the organization/channel it names. Needed because one Buffer
    API key only sees its own account's organizations (live probe 2026-12-01: the key saw 1 of 2 organizations).
    Keys: BUFFER_API_KEY (required) and BUFFER_API_KEY_2 (optional, the second Buffer account). A query that names an
    org/channel no key can see raises, so the caller marks that channel UNKNOWN; nothing is ever sent with a guessed key."""

    def __init__(self, keys: list[str], raw: Callable[[str, str], dict]):
        self.keys = [k for k in keys if k]
        self.route: dict[str, str] = {}                  # org id / channel id -> key
        self.key_errors: list[dict] = []                 # discovery failures per key slot (no key material, ever)
        self.requests: dict[int, int] = {}               # HTTP requests sent per key slot this process (T36)
        self.rate_limited: set[str] = set()              # keys that answered HTTP 429: not called again this process
        self.post_route: dict[str, str] = {}             # channel_key hint -> key that last owned a post of that channel
        self._raw = raw
        self.raw = self._counted

    def _counted(self, q: str, k: str) -> dict:
        slot = self.keys.index(k) + 1 if k in self.keys else 0
        if k in self.rate_limited:
            raise RuntimeError(f"BUFFER_KEY_RATE_LIMITED key_slot={slot} (HTTP 429 earlier this cycle; no request sent)")
        self.requests[slot] = self.requests.get(slot, 0) + 1
        try:
            return self._raw(q, k)
        except RuntimeError as exc:
            if "status=429" in str(exc):
                self.rate_limited.add(k)
            raise

    def call(self, q: str) -> dict:
        if "GetOrganizations" in q:
            # One account's failure must not hide the other account's channels (2026-12-12: one key answered
            # "Account is not allowed to perform this action", discovery raised, and scheduling stopped for all six
            # channels). The failed account's channels are simply not discovered, so they resolve to CHANNEL_ERROR
            # per channel; nothing is ever treated as free capacity. If every key fails, it still raises.
            orgs, seen, self.key_errors = [], set(), []
            for slot, k in enumerate(self.keys, 1):
                try:
                    found = self.raw(q, k)["account"]["organizations"]
                except Exception as exc:                 # noqa: BLE001
                    self.key_errors.append({"key_slot": slot, "credential_suspect": credential_suspect(exc),
                                            "error": redact_error(exc)})
                    continue
                for o in found:
                    if o["id"] not in seen:
                        seen.add(o["id"]); self.route[o["id"]] = k; orgs.append(o)
            if self.key_errors and len(self.key_errors) == len(self.keys):
                raise RuntimeError("BUFFER_DISCOVERY_ALL_KEYS_FAILED " + " | ".join(e["error"] for e in self.key_errors))
            return {"account": {"organizations": orgs}}
        if len(self.keys) == 1:
            return self.raw(q, self.keys[0])
        ids = re.findall(r'(?:organizationId|channelId|channelIds|id): \[?"([^"]+)"', q)
        key = next((self.route[i] for i in ids if i in self.route), None)
        if key is None:
            raise RuntimeError("BUFFER_KEY_ROUTING_UNKNOWN (run organization/channel discovery first)")
        data = self.raw(q, key)
        if "GetChannels" in q:
            for c in data.get("channels") or []:
                self.route[c["id"]] = key
        return data

    def get_post(self, post_id: str, hint: str | None = None) -> dict:
        q = f'query GetPost {{ post(input: {{ id: "{_esc(post_id)}" }}) {{ id text status externalLink channelId dueAt }} }}'
        errors = []
        first = self.post_route.get(hint) if hint else None
        order = ([first] if first in self.keys else []) + [k for k in self.keys if k != first]
        for k in order:                                  # read-only lookup: owning account first, then each other account
            try:
                got = self.raw(q, k).get("post") or {}
            except RuntimeError as exc:
                if not re.match(r"BUFFER_GRAPHQL_ERROR\b.*\bnot[ _-]?found", str(exc), re.IGNORECASE | re.DOTALL):
                    errors.append(str(exc)[:200])        # a clean GraphQL "not found" answers the question; anything else does not
                continue
            if got:
                if hint:
                    self.post_route[hint] = k
                return got
        if errors:                                       # an account could not answer: "not found" is unproven (2026-12-03:
            raise RuntimeError("BUFFER_POST_LOOKUP_INCOMPLETE " + " | ".join(errors))   # 14 live posts were marked MISSING)
        return {}


    def get_post_error(self, post_id: str, hint: str | None = None) -> str | None:
        """Read-only. A separate query on purpose: if Buffer ever changes the error type, only this diagnosis fails and
        the status lookups keep working. Asks only the key that already owned a post of this channel, when known."""
        q = f'query GetPostError {{ post(input: {{ id: "{_esc(post_id)}" }}) {{ id error {{ message }} }} }}'
        owner = self.post_route.get(hint) if hint else None
        for k in ([owner] if owner in self.keys else self.keys):
            if k in self.rate_limited:
                continue
            try:
                got = self.raw(q, k).get("post") or {}
            except RuntimeError:
                continue
            if got.get("id") == post_id:
                return (got.get("error") or {}).get("message")
        return None


def _live_deps() -> Deps:
    from .three_channel_buffer_launch import buffer_call
    m = MultiKeyBuffer([os.environ.get("BUFFER_API_KEY", ""), os.environ.get("BUFFER_API_KEY_2", "")],
                       lambda q, k: buffer_call(q, max_wait=900, api_key=k))
    return Deps(call=m.call, get_post=m.get_post, get_post_error=m.get_post_error)


def _load(p: str, default: dict) -> dict:
    return json.loads(Path(p).read_text()) if Path(p).exists() else default


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["validate", "schedule", "reconcile"])
    ap.add_argument("--record"); ap.add_argument("--ledger", required=True); ap.add_argument("--buffer-channels")
    ap.add_argument("--buffer-channel-id"); ap.add_argument("--discover", action="store_true", help="read channels from Buffer and resolve the id"); ap.add_argument("--due"); ap.add_argument("--execute", action="store_true"); ap.add_argument("--confirm", default="")
    a = ap.parse_args(argv)
    reg, ledger = cr.load_registry(REGISTRY), _load(a.ledger, {"items": {}})
    def save(l):
        atomic_write_json(Path(a.ledger), l)
        push = os.environ.get("CIMOS_LEDGER_PUSH_CMD")  # cloud: makes each ledger state durable (CAS push) before the next step
        if push:
            subprocess.run(push, shell=True, check=True)
    if a.cmd == "reconcile":
        deps = _live_deps()
        print(json.dumps(reconcile_scheduled(ledger, deps, save), indent=2)); return 0
    rec = json.loads(Path(a.record).read_text())
    deps = _live_deps() if (a.execute or a.discover) else Deps()
    deps.channels = discover_channels(deps.call) if a.discover else (json.loads(Path(a.buffer_channels).read_text()) if a.buffer_channels else [])
    if a.discover and not a.buffer_channel_id:
        a.buffer_channel_id = resolve_channel_id(reg, rec["channel_key"], deps.channels)
    due = parse_utc(a.due) if a.due else next_slot(reg, rec["channel_key"], deps.now(), {i.get("due_at") for i in ledger.get("items", {}).values()})
    r = schedule(rec, reg, ledger, a.buffer_channel_id or "", due, deps, execute=a.execute and a.cmd == "schedule", confirm=a.confirm, save=save)
    print(json.dumps(r, indent=2)); return 0 if r["status"] in ("DRY_RUN_OK", "SCHEDULED_VERIFIED") else 2


if __name__ == "__main__":
    sys.exit(main())
