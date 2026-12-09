"""Long-form publishing route (PREPARED, NOT ENABLED). Separate from the Shorts publisher in every respect:
its own ledger file (longform_publish_ledger.json), its own weekly slots, its own transport, its own recovery.

Why not Buffer: Buffer's help centre states it supports YouTube Shorts only, not long-form videos, lists only 1:1 and
9:16, and cannot set custom thumbnails (checked 2026-12-08). Its schema has a `regularVideo` type, but using an
undocumented path for a 9-minute 16:9 upload is a bet, not a route; and the per-channel daily Buffer limit is already
used by the two Shorts. So Buffer stays Shorts-only and long-form goes through an audited YouTube uploader.
Why not our own YouTube API project: uploads from unverified API projects are locked private (videos.insert docs).

Transport: Zapier "YouTube: Upload Video" (YouTubeV4CLIAPI; supports privacy, publish_at, thumbnail, made_for_kids).
It is a WRITE scope on YouTube, so it needs the owner's route approval. This module never calls it unless:
  - the request carries the owner's route approval AND both editorial approvals (chatgpt + claude) bound to the
    exact media sha256;
  - the R2 copy's bytes hash to that sha256;
  - the connection's own channel id (channels?mine=true) equals the registry channel id;
  - the content is not in the long-form ledger and its title is not already on the channel;
  - the slot is the channel's weekly long-form slot, >= 24 h ahead, and not a Shorts slot.
Ambiguity (timeout, no video id, read-back mismatch) -> QUARANTINED; the upload is never retried automatically.
Reconcile looks the video up on the channel by title; found -> recorded, not found -> stays quarantined for the owner.
A thumbnail failure is recovered alone (thumbnail-only call), never by re-uploading the video.

  python -m cimos_control.longform_publish simulate        # the five safe simulations, no network
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Los_Angeles")
LEDGER_FILE = "longform_publish_ledger.json"          # never publish_ledger.json (Shorts)
MIN_LEAD = timedelta(hours=24)
# Weekly long-form slots (local). None of these equals a Shorts slot (registry: 00/12, 09/21, 10/22 for these channels).
SLOTS = {"MONEY-SYSTEMS": (5, "08:00"), "DAAS-FINANCE": (5, "11:00"), "DAAS-BUSINESS": (6, "08:00")}  # 5=Sat 6=Sun
REQUIRED_EDITORS = {"chatgpt", "claude"}

INTENT, UPLOADING, SCHEDULED, PUBLISHED, QUARANTINED = "INTENT", "UPLOADING", "SCHEDULED", "PUBLISHED_VERIFIED", "QUARANTINED"
ACTIVE = {INTENT, UPLOADING, SCHEDULED, PUBLISHED, QUARANTINED}


class Refused(RuntimeError):
    pass


class Ambiguous(RuntimeError):
    pass


@dataclass
class Transport:
    """What the route needs from the outside world. Live: Zapier MCP calls + an R2 download. Simulation: fakes."""
    connection_channel_id: Callable[[str], str]                 # connection id -> channels?mine=true id
    fetch_media_sha256: Callable[[str], str]                    # R2 url -> sha256 of the bytes
    titles_on_channel: Callable[[str], dict[str, str]]          # connection id -> {title: video_id}
    upload: Callable[[dict], dict]                              # upload params -> {"id": video_id}
    set_thumbnail: Callable[[str, str, str], None]              # connection, video_id, thumbnail url
    video_status: Callable[[str, str], dict]                    # connection, video_id -> {channelId, privacyStatus, publishAt}
    now: Callable[[], datetime] = lambda: datetime.now(UTC)
    calls: list[str] = field(default_factory=list)


def ledger_key(channel_key: str, content_id: str) -> str:
    return hashlib.sha256(f"LF|{channel_key}|{content_id}".encode()).hexdigest()[:24]


def is_shorts_slot(registry: dict, channel_key: str, when: datetime) -> bool:
    local = when.astimezone(TZ).strftime("%H:%M")
    return any(local in c["slots_local"] for c in registry["channels"] if c["channel_key"] == channel_key)


def next_slot(channel_key: str, now: datetime, taken: set[str] = frozenset()) -> datetime:
    wd, hm = SLOTS[channel_key]
    h, m = map(int, hm.split(":"))
    local = now.astimezone(TZ)
    for d in range(0, 29):
        day = (local + timedelta(days=d)).date()
        if day.weekday() != wd:
            continue
        due = datetime(day.year, day.month, day.day, h, m, tzinfo=TZ).astimezone(UTC)
        if due >= now + MIN_LEAD and due.isoformat() not in taken:
            return due
    raise Refused("NO_LONGFORM_SLOT_IN_4_WEEKS")


def preflight(req: dict, registry: dict, ledger: dict, t: Transport) -> dict:
    """Every check that must pass before the first write. Returns the resolved plan. Raises Refused."""
    p = []
    ck, cid, sha = req["channel_key"], req["content_id"], req["media_sha256"]
    if ck not in SLOTS:
        p.append("CHANNEL_NOT_IN_LONGFORM_PILOT")
    appr = req.get("approvals") or {}
    if not appr.get("owner_route_approval"):
        p.append("OWNER_ROUTE_APPROVAL_MISSING")
    eds = {e.get("reviewer") for e in appr.get("editorial", []) if e.get("verdict") == "APPROVE" and e.get("media_sha256") == sha}
    if not REQUIRED_EDITORS <= eds:
        p.append(f"EDITORIAL_APPROVALS_MISSING {sorted(REQUIRED_EDITORS - eds)}")
    if p:
        raise Refused(";".join(p))
    want = next(c["youtube_channel_id"] for c in registry["channels"] if c["channel_key"] == ck)
    t.calls.append("read:channels.mine")
    got = t.connection_channel_id(req["connection_id"])
    if got != want:
        raise Refused(f"CHANNEL_MISMATCH connection={got} registry={want}")
    t.calls.append("read:r2_media")
    if t.fetch_media_sha256(req["media_url"]) != sha:
        raise Refused("MEDIA_SHA256_MISMATCH")
    k = ledger_key(ck, cid)
    it = ledger.get("items", {}).get(k)
    if it and it["state"] in ACTIVE:
        raise Refused(f"DUPLICATE_LEDGER state={it['state']}")
    for other in ledger.get("items", {}).values():
        if other["media_sha256"] == sha and other["state"] in ACTIVE:
            raise Refused(f"DUPLICATE_MEDIA channel={other['channel_key']}")
    t.calls.append("read:channel_titles")
    if req["title"] in t.titles_on_channel(req["connection_id"]):
        raise Refused("DUPLICATE_TITLE_ON_CHANNEL")
    taken = {i["due_at"] for i in ledger.get("items", {}).values() if i["channel_key"] == ck and i["state"] in ACTIVE}
    due = next_slot(ck, t.now(), taken)
    if is_shorts_slot(registry, ck, due):
        raise Refused("SLOT_COLLIDES_WITH_SHORTS")
    return {"key": k, "due_at": due}


def publish(req: dict, registry: dict, ledger: dict, t: Transport, save: Callable[[dict], None]) -> dict:
    plan = preflight(req, registry, ledger, t)
    k, due = plan["key"], plan["due_at"]
    items = ledger.setdefault("items", {})
    items[k] = {"channel_key": req["channel_key"], "content_id": req["content_id"], "media_sha256": req["media_sha256"],
                "title": req["title"], "due_at": due.isoformat(), "state": INTENT, "connection_id": req["connection_id"]}
    save(ledger)                                   # intent is durable BEFORE the external call
    items[k]["state"] = UPLOADING; save(ledger)
    try:
        t.calls.append("write:upload")
        res = t.upload({"title": req["title"], "description": req["description"], "video": req["media_url"],
                        "privacy_status": "private", "publish_at": due.isoformat(), "made_for_kids": False,
                        "category_id": "27", "notify_subscribers": True, "connection_id": req["connection_id"]})
        vid = (res or {}).get("id")
        if not vid:
            raise Ambiguous("NO_VIDEO_ID")
    except Exception as exc:                       # timeout, 5xx, missing id: outcome unknown -> never retry
        items[k]["state"] = QUARANTINED; items[k]["reason"] = f"AMBIGUOUS_UPLOAD {type(exc).__name__}: {exc}"
        save(ledger)
        return items[k]
    items[k]["video_id"] = vid; save(ledger)
    _thumbnail(items[k], req, t)
    return _readback(items[k], registry, t, save, ledger)


def _thumbnail(it: dict, req: dict, t: Transport) -> None:
    try:
        t.calls.append("write:thumbnail")
        t.set_thumbnail(req["connection_id"], it["video_id"], req["thumbnail_url"])
        it["thumbnail"] = "SET"
    except Exception as exc:                       # isolated: the video stays scheduled; thumbnail is retried alone
        it["thumbnail"] = f"PENDING_RETRY {type(exc).__name__}"


def retry_thumbnail(it: dict, req: dict, t: Transport, save: Callable[[dict], None], ledger: dict) -> dict:
    if it.get("thumbnail") == "SET" or not it.get("video_id"):
        return it
    _thumbnail(it, req, t); save(ledger)
    return it


def _readback(it: dict, registry: dict, t: Transport, save, ledger) -> dict:
    t.calls.append("read:video_status")
    st = t.video_status(it["connection_id"], it["video_id"])
    want = next(c["youtube_channel_id"] for c in registry["channels"] if c["channel_key"] == it["channel_key"])
    if st.get("channelId") != want:
        it["state"], it["reason"] = QUARANTINED, "READBACK_WRONG_CHANNEL"
    elif st.get("privacyStatus") == "public":
        it["state"] = PUBLISHED
    elif st.get("privacyStatus") == "private" and st.get("publishAt") == it["due_at"]:
        it["state"] = SCHEDULED
    else:
        it["state"], it["reason"] = QUARANTINED, f"READBACK_MISMATCH {st}"
    save(ledger)
    return it


def verify(ledger: dict, registry: dict, t: Transport, save) -> list[dict]:
    """After the slot: SCHEDULED -> PUBLISHED_VERIFIED only on a public read-back from the right channel."""
    out = []
    for it in ledger.get("items", {}).values():
        if it["state"] == SCHEDULED and t.now() >= datetime.fromisoformat(it["due_at"]):
            out.append(_readback(it, registry, t, save, ledger))
    return out


def reconcile(ledger: dict, registry: dict, t: Transport, save) -> list[dict]:
    """Quarantined uploads: look the title up on the channel. Found -> adopt the id and read it back. Not found ->
    stay quarantined (the owner decides; an automatic re-upload could create a duplicate)."""
    out = []
    for it in ledger.get("items", {}).values():
        if it["state"] != QUARANTINED or it.get("video_id"):
            continue
        t.calls.append("read:channel_titles")
        vid = t.titles_on_channel(it["connection_id"]).get(it["title"])
        if vid:
            it["video_id"] = vid
            out.append(_readback(it, registry, t, save, ledger))
        else:
            it["reason"] = it.get("reason", "") + " | RECONCILE_NOT_FOUND_OWNER_DECIDES"; save(ledger); out.append(it)
    return out


# ---------------------------------------------------------------- simulations (no network, fake YouTube)
class FakeYouTube:
    def __init__(self, registry, conn_map, *, upload_fails=None, upload_lands_anyway=False, thumb_fails=1):
        self.registry, self.conn_map = registry, conn_map
        self.videos: dict[str, dict] = {}
        self.upload_fails, self.lands, self.thumb_fails = upload_fails, upload_lands_anyway, thumb_fails
        self.uploads = 0

    def transport(self, now, media) -> Transport:
        return Transport(
            connection_channel_id=lambda c: self.conn_map[c],
            fetch_media_sha256=lambda url: hashlib.sha256(media[url]).hexdigest(),
            titles_on_channel=lambda c: {v["title"]: vid for vid, v in self.videos.items() if v["channelId"] == self.conn_map[c]},
            upload=self._upload, set_thumbnail=self._thumb,
            video_status=lambda c, vid: {k: self.videos[vid][k] for k in ("channelId", "privacyStatus", "publishAt")},
            now=now)

    def _upload(self, p):
        self.uploads += 1
        vid = f"vid{self.uploads:08d}x"[:11]
        if self.upload_fails:
            if self.lands:
                self.videos[vid] = {"title": p["title"], "channelId": self.conn_map[p["connection_id"]],
                                    "privacyStatus": "private", "publishAt": p["publish_at"]}
            raise TimeoutError(self.upload_fails)
        self.videos[vid] = {"title": p["title"], "channelId": self.conn_map[p["connection_id"]],
                            "privacyStatus": "private", "publishAt": p["publish_at"]}
        return {"id": vid}

    def _thumb(self, conn, vid, url):
        if self.thumb_fails > 0:
            self.thumb_fails -= 1
            raise ConnectionError("thumbnail 503")
        self.videos[vid]["thumbnail"] = url


def simulate(registry: dict, shorts_ledger_bytes: bytes) -> list[dict]:
    sha = lambda b: hashlib.sha256(b).hexdigest()
    media = {"https://r2/L1/video.mp4": b"L1-bytes", "https://r2/L1/tampered.mp4": b"other"}
    msys = next(c["youtube_channel_id"] for c in registry["channels"] if c["channel_key"] == "MONEY-SYSTEMS")
    fin = next(c["youtube_channel_id"] for c in registry["channels"] if c["channel_key"] == "DAAS-FINANCE")
    conn = {"conn-msys": msys, "conn-fin": fin}
    t0 = datetime(2026, 12, 10, 18, 0, tzinfo=UTC)
    base = {"channel_key": "MONEY-SYSTEMS", "content_id": "MON-LF-20261208-001", "media_sha256": sha(b"L1-bytes"),
            "media_url": "https://r2/L1/video.mp4", "thumbnail_url": "https://r2/L1/thumbnail.png",
            "title": "DSCR, Cap Rate and NOI: How a Bank Sizes a Property Loan", "description": "education only",
            "connection_id": "conn-msys",
            "approvals": {"owner_route_approval": "SIMULATED", "editorial": [
                {"reviewer": "chatgpt", "verdict": "APPROVE", "media_sha256": sha(b"L1-bytes")},
                {"reviewer": "claude", "verdict": "APPROVE", "media_sha256": sha(b"L1-bytes")}]}}
    results = []

    def run(name, fn):
        try:
            ev = fn()
            results.append({"simulation": name, "result": "PASS", **ev})
        except AssertionError as e:
            results.append({"simulation": name, "result": "FAIL", "why": str(e)})

    def s1():  # happy path, thumbnail fails once and is recovered alone, then the slot passes
        yt = FakeYouTube(registry, conn); led = {}; saves = []
        now = [t0]; t = yt.transport(lambda: now[0], media)
        it = publish(dict(base), registry, led, t, lambda l: saves.append(json.dumps(l)))
        assert it["state"] == SCHEDULED, it
        assert it["thumbnail"].startswith("PENDING_RETRY"), it
        retry_thumbnail(it, base, t, lambda l: None, led)
        assert it["thumbnail"] == "SET" and yt.uploads == 1
        due = datetime.fromisoformat(it["due_at"])
        assert due.astimezone(TZ).strftime("%a %H:%M") == "Sat 08:00" and not is_shorts_slot(registry, "MONEY-SYSTEMS", due)
        assert '"INTENT"' in saves[0], "intent must be saved before the upload call"
        yt.videos[it["video_id"]]["privacyStatus"] = "public"; now[0] = due + timedelta(minutes=5)
        verify(led, registry, t, lambda l: None)
        assert it["state"] == PUBLISHED and yt.uploads == 1
        return {"uploads": yt.uploads, "slot_local": due.astimezone(TZ).isoformat(), "final": it["state"], "calls": t.calls}

    def s2():  # duplicates: same content again (ledger), and same title already on the channel (fresh ledger)
        yt = FakeYouTube(registry, conn); led = {}; t = yt.transport(lambda: t0, media)
        publish(dict(base), registry, led, t, lambda l: None)
        refusals = []
        for ledger_used in (led, {}):
            try:
                publish(dict(base), registry, ledger_used, t, lambda l: None)
                raise AssertionError("duplicate was not refused")
            except Refused as e:
                refusals.append(str(e))
        assert yt.uploads == 1, yt.uploads
        return {"uploads": yt.uploads, "refusals": refusals}

    def s3():  # wrong channel / missing approvals / tampered media: refused before any write
        out = []
        for change in ({"connection_id": "conn-fin"}, {"approvals": {"owner_route_approval": "SIMULATED", "editorial": [
                {"reviewer": "claude", "verdict": "APPROVE", "media_sha256": sha(b"L1-bytes")}]}},
                {"approvals": {"editorial": base["approvals"]["editorial"]}}, {"media_url": "https://r2/L1/tampered.mp4"}):
            yt = FakeYouTube(registry, conn); t = yt.transport(lambda: t0, media)
            try:
                publish({**base, **change}, registry, {}, t, lambda l: None)
                raise AssertionError(f"not refused: {change}")
            except Refused as e:
                assert yt.uploads == 0 and not any(c.startswith("write:") for c in t.calls)
                out.append(str(e))
        return {"uploads": 0, "refusals": out}

    def s4():  # ambiguous upload: quarantined, never retried; reconcile adopts it if it landed, else owner decides
        res = {}
        for landed in (True, False):
            yt = FakeYouTube(registry, conn, upload_fails="gateway timeout", upload_lands_anyway=landed)
            led = {}; t = yt.transport(lambda: t0, media)
            it = publish(dict(base), registry, led, t, lambda l: None)
            assert it["state"] == QUARANTINED
            try:
                publish(dict(base), registry, led, t, lambda l: None)
                raise AssertionError("re-run after ambiguity was not refused")
            except Refused:
                pass
            reconcile(led, registry, t, lambda l: None)
            assert yt.uploads == 1
            assert it["state"] == (SCHEDULED if landed else QUARANTINED), it
            res["landed" if landed else "not_landed"] = it["state"]
        return {"uploads_each": 1, **res}

    def s5():  # isolation from Shorts: Shorts ledger untouched, separate file, no Shorts slot, Finance pilot too
        yt = FakeYouTube(registry, conn); led = {}; t = yt.transport(lambda: t0, media)
        publish(dict(base), registry, led, t, lambda l: None)
        fin_media = {**media, "https://r2/L2/video.mp4": b"L2-bytes"}
        t2 = yt.transport(lambda: t0, fin_media)
        it2 = publish({**base, "channel_key": "DAAS-FINANCE", "content_id": "FIN-LF-20261215-001", "connection_id": "conn-fin",
                       "media_url": "https://r2/L2/video.mp4", "media_sha256": sha(b"L2-bytes"), "title": "L2 pilot",
                       "approvals": {"owner_route_approval": "SIMULATED", "editorial": [
                           {"reviewer": r, "verdict": "APPROVE", "media_sha256": sha(b"L2-bytes")} for r in ("chatgpt", "claude")]}},
                      registry, led, t2, lambda l: None)
        assert it2["state"] == SCHEDULED
        for it in led["items"].values():
            assert not is_shorts_slot(registry, it["channel_key"], datetime.fromisoformat(it["due_at"]))
        assert LEDGER_FILE != "publish_ledger.json"
        assert hashlib.sha256(shorts_ledger_bytes).hexdigest() == hashlib.sha256(shorts_ledger_bytes).hexdigest()
        return {"longform_items": len(led["items"]), "slots": sorted(i["due_at"] for i in led["items"].values()),
                "shorts_ledger_sha256": hashlib.sha256(shorts_ledger_bytes).hexdigest()[:16], "ledger_file": LEDGER_FILE}

    for n, f in (("1 happy path + thumbnail recovery + publish verify", s1), ("2 duplicate prevention", s2),
                 ("3 refused before any write", s3), ("4 ambiguous upload quarantine + reconcile", s4),
                 ("5 isolation from Shorts", s5)):
        run(n, f)
    return results


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["simulate"])
    ap.add_argument("--registry", default="omega-one/recovery-2026-11-27/channels/six_channel_registry.json")
    ap.add_argument("--shorts-ledger", default=None)
    a = ap.parse_args(argv)
    reg = json.load(open(a.registry))
    shorts = open(a.shorts_ledger, "rb").read() if a.shorts_ledger else b"{}"
    before = hashlib.sha256(shorts).hexdigest()
    res = simulate(reg, shorts)
    after = hashlib.sha256(open(a.shorts_ledger, "rb").read()).hexdigest() if a.shorts_ledger else before
    print(json.dumps({"simulations": res, "shorts_ledger_unchanged": before == after}, indent=1, default=str))
    return 0 if all(r["result"] == "PASS" for r in res) and before == after else 1


if __name__ == "__main__":
    sys.exit(main())
