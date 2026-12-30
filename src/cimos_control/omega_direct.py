"""Direct YouTube route: approved, delivered Shorts straight to their own channel through the YouTube Data API ($0).

Why: Buffer switched off automatic Shorts on its Free plan (status.buffer.com, 2026-12-30) and Zapier throttles uploads.
Owner approval 2026-12-30: direct publishing for all six channels, identity checked before every upload, private first.

One run, per channel, in the configured order:
  1. login: the refresh token must work, carry the upload scope, and belong to EXACTLY the registry channel;
  2. reconcile: direct items past their time are confirmed from YouTube itself; an unclear upload is looked up by title;
  3. pick: oldest approved video that is free (never booked, or conclusively not published by Buffer) and not on the channel;
  4. claim the slot in the publish ledger and push it BEFORE uploading (compare-and-swap: another writer wins, we re-read);
  5. upload as private with publishAt, so YouTube publishes it; read it back; record the video id.
Nothing ambiguous is ever uploaded: items still queued in Buffer, claimed by another route, or unclear are left alone.
Test stage: until one direct upload of a channel is confirmed public, that channel has at most one upload in flight,
and it stays private for at least TEST_LEAD.
Quota (developers.google.com, read 2026-12-30): videos.insert has its own bucket, 100 uploads per project and day.

  python -m cimos_control.omega_direct run [--execute] [--channel KEY]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import buffer_publish as bp
from . import publish_ledger as pl
from . import title_style as ts

CONFIG = Path("config/omega_direct_v1.json")
REGISTRY = bp.REGISTRY
ROUTE = "youtube-direct"
API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=multipart&part=snippet,status"
UPLOAD_SCOPES = ("/auth/youtube", "/auth/youtube.upload", "/auth/youtube.force-ssl")
READ_SCOPES = ("/auth/youtube", "/auth/youtube.readonly", "/auth/youtube.force-ssl")
MIN_LEAD = timedelta(minutes=45)              # upload and YouTube processing must finish before the publish time
TEST_LEAD = timedelta(hours=4)                # a channel's first upload stays private at least this long, so it can be checked
BUFFER_SETTLED = timedelta(hours=2)           # a failed Buffer post is used only this long after its slot
UNCLEAR = "DIRECT_UPLOAD_OUTCOME_UNCLEAR"
UNCLEAR_WAIT = timedelta(hours=2)
SYNC = ["bash", "omega-one/recovery-2026-11-27/cloud/ledger_sync.sh"]


class Refused(RuntimeError):
    """YouTube answered that it did not create the video (HTTP 4xx): the slot can be used again."""


class RouteError(RuntimeError):
    """A login, identity or read problem on one channel; the message is a code and never contains a credential."""


# ---------------------------------------------------------------- YouTube (one small client per channel)
def _reason(e: urllib.error.HTTPError) -> str:
    try:
        err = json.loads(e.read()[:4000]).get("error")
        if isinstance(err, str):
            return err
        return str((err.get("errors") or [{}])[0].get("reason") or err.get("status") or "")
    except (ValueError, AttributeError, IndexError, TypeError):
        return ""


class YouTube:
    def __init__(self, token: str, opener: Callable = urllib.request.urlopen):
        self._token, self._open = token, opener

    @classmethod
    def login(cls, client_id: str, client_secret: str, refresh_token: str, opener: Callable = urllib.request.urlopen) -> YouTube:
        body = urllib.parse.urlencode({"client_id": client_id.strip(), "client_secret": client_secret.strip(),
                                       "refresh_token": refresh_token.strip(), "grant_type": "refresh_token"}).encode()
        try:
            with opener(urllib.request.Request("https://oauth2.googleapis.com/token", data=body, method="POST"), timeout=30) as r:
                got = json.loads(r.read())
        except urllib.error.HTTPError as e:
            raise RouteError(f"LOGIN_REJECTED {_reason(e) or e.code}") from None
        except (OSError, ValueError) as e:
            raise RouteError(f"LOGIN_UNREACHABLE {type(e).__name__}") from None
        scopes = str(got.get("scope", "")).split()
        for need, code in ((UPLOAD_SCOPES, "UPLOAD_PERMISSION_MISSING"), (READ_SCOPES, "READ_PERMISSION_MISSING")):
            if not any(s.endswith(need) for s in scopes):
                raise RouteError(code)
        return cls(str(got["access_token"]), opener)

    def _get(self, path: str, **q) -> dict:
        req = urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(q)}", headers={"Authorization": f"Bearer {self._token}"})
        try:
            with self._open(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            raise RouteError(f"READ_FAILED {e.code} {_reason(e)}".strip()) from None
        except (OSError, ValueError) as e:
            raise RouteError(f"READ_FAILED {type(e).__name__}") from None

    def channel(self) -> tuple[str, str]:
        items = self._get("channels", part="id,contentDetails", mine="true").get("items") or []
        if len(items) != 1:
            raise RouteError(f"CHANNEL_NOT_RESOLVED {len(items)}")
        return items[0]["id"], items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    def uploads(self, playlist: str, pages: int = 10) -> list[dict]:
        """The owner's view: public, scheduled and private uploads. More than `pages` pages is an error, never a guess."""
        out, token = [], ""
        for _ in range(pages):
            got = self._get("playlistItems", part="snippet,status", playlistId=playlist, maxResults=50, **({"pageToken": token} if token else {}))
            out += [{"id": i["snippet"]["resourceId"]["videoId"], "title": ts.plain(i["snippet"].get("title")), "at": i["snippet"].get("publishedAt"),
                     "privacy": (i.get("status") or {}).get("privacyStatus")} for i in got.get("items", [])]
            token = got.get("nextPageToken", "")
            if not token:
                return out
        raise RouteError("UPLOADS_LIST_TOO_LONG")

    def video(self, vid: str) -> dict:
        items = self._get("videos", part="snippet,status", id=vid).get("items") or []
        if len(items) != 1:
            return {}
        s = items[0].get("status") or {}
        return {"channel": items[0]["snippet"].get("channelId"), "privacy": s.get("privacyStatus"), "publish_at": s.get("publishAt"),
                "upload": s.get("uploadStatus")}

    def insert(self, title: str, description: str, publish_at: str, media: bytes) -> str:
        """One attempt, never retried here. Refused = YouTube said no. Any other failure is unclear and raises something else."""
        meta = {"snippet": {"title": title[:100], "description": description, "categoryId": "27", "defaultLanguage": "en",
                            "defaultAudioLanguage": "en", "tags": re.findall(r"#(\w+)", description)[:15]},
                "status": {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": False,
                           "containsSyntheticMedia": True, "embeddable": True}}
        b = f"omega-{uuid.uuid4().hex}"
        body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n--{b}\r\nContent-Type: video/mp4\r\n\r\n".encode()
                + media + f"\r\n--{b}--\r\n".encode())
        req = urllib.request.Request(UPLOAD, data=body, method="POST", headers={
            "Authorization": f"Bearer {self._token}", "Content-Type": f"multipart/related; boundary={b}"})
        try:
            with self._open(req, timeout=600) as r:
                return str(json.loads(r.read())["id"])
        except urllib.error.HTTPError as e:
            if 400 <= e.code < 500 and e.code not in (408, 409, 429):
                raise Refused(f"{e.code} {_reason(e)}".strip()) from None
            raise


def fetch_media(url: str, sha256: str, opener: Callable = urllib.request.urlopen) -> bytes:
    try:
        with opener(urllib.request.Request(url, headers={"User-Agent": "CIMOS/1.0"}), timeout=300) as r:
            data = r.read()
    except OSError as e:
        raise RouteError(f"MEDIA_UNREACHABLE {type(e).__name__}") from None
    if hashlib.sha256(data).hexdigest() != sha256:
        raise RouteError("MEDIA_HASH_MISMATCH")
    return data


# ---------------------------------------------------------------- decisions (pure)
def due_of(it: dict) -> datetime | None:
    try:
        return bp.parse_utc(str(it.get("due_at")))
    except (TypeError, ValueError):
        return None


def ineligible(cid: str, rel: dict, ledger: dict, cfg: dict, now: datetime) -> str | None:
    """Why this approved video may not be uploaded now; None when it may. Only conclusive cases are free."""
    if cid in cfg.get("hold", {}):
        return "HELD"
    if not rel.get("verified_sha256") or rel["verified_sha256"] != rel.get("approved_media_sha256") or not rel.get("media_url"):
        return "NOT_DELIVERED"
    k = pl.key_for(rel["channel_key"], cid)
    for other, it in ledger.get("items", {}).items():
        if other != k and it.get("media_sha256") == rel["verified_sha256"] and it.get("state") != pl.RELEASED:
            return "MEDIA_ALREADY_USED"
    it = ledger.get("items", {}).get(k)
    if it is None or it.get("state") == pl.RELEASED:
        return None
    if it.get("state") == pl.QUARANTINED and not it.get("scheduled_youtube_id"):
        due = due_of(it)
        if it.get("reason") == "BUFFER_STATUS_ERROR" and not it.get("route") and due and due < now - BUFFER_SETTLED:
            return None                                       # Buffer itself reported that it did not publish this post
        if it.get("reason") == "INTENT_WITHOUT_POST_ID" and cid in cfg.get("take_over", []):
            return None
    return f"IN_LEDGER_{it.get('state')}"


def certified(ledger: dict, channel: str) -> bool:
    return any(i.get("channel_key") == channel and i.get("route") == ROUTE and i.get("state") == pl.CONFIRMED for i in ledger.get("items", {}).values())


def in_flight(ledger: dict, channel: str) -> int:
    return sum(1 for i in ledger.get("items", {}).values() if i.get("channel_key") == channel and i.get("route") == ROUTE
               and i.get("state") in (pl.INTENT, pl.SUBMITTED, pl.QUARANTINED))


def next_free(channel: str, cid: str, ledger: dict, registry: dict, cfg: dict, now: datetime, buffer_down: bool) -> datetime | None:
    """Earliest slot with enough lead on a day that still has room. A failed Buffer post does not use its day, and
    neither does one still queued there while the Buffer route is failing."""
    c, tz = cfg["channels"][channel], ZoneInfo(registry["timezone"])
    own = next(x for x in registry["channels"] if x["channel_key"] == channel)["slots_local"]
    slots = sorted(own) if c["daily_max"] >= len(own) else [c["daily_slot"]]
    limit, lead = cfg.get("expires", {}).get(cid), MIN_LEAD if certified(ledger, channel) else TEST_LEAD
    busy = []
    for i in ledger.get("items", {}).values():
        due = due_of(i)
        if i.get("channel_key") != channel or not due or i.get("state") == pl.RELEASED or i.get("content_id") == cid:
            continue
        if not i.get("route") and (i.get("reason") == "BUFFER_STATUS_ERROR" or (buffer_down and i.get("state") == pl.SUBMITTED and due > now)):
            continue
        busy.append(due.astimezone(tz))
    for d in range(cfg["horizon_days"] + 1):
        day = (now.astimezone(tz) + timedelta(days=d)).date()
        today = [b for b in busy if b.date() == day]
        if len(today) >= c["daily_max"]:
            continue
        for s in slots:
            h, m = map(int, s.split(":"))
            local = datetime(day.year, day.month, day.day, h, m, tzinfo=tz)
            t = local.astimezone(UTC)
            if t < now + lead or any(abs(b - local) <= timedelta(hours=1) for b in today):
                continue
            return None if limit and t >= bp.parse_utc(limit) else t
    return None


def claim(ledger: dict, cid: str, rel: dict, due: datetime, run_id: str) -> str:
    """Mark INTENT on this route. A failed attempt on another route stays in `buffer_history`: nothing is erased."""
    k = pl.key_for(rel["channel_key"], cid)
    old = ledger.setdefault("items", {}).get(k) or {}
    hist = list(old.get("buffer_history", []))
    if old.get("state") == pl.QUARANTINED:
        hist.append({f: old.get(f) for f in ("due_at", "provider_post_id", "buffer_status", "buffer_error", "reason", "route") if old.get(f) is not None})
    ledger["items"][k] = {"channel_key": rel["channel_key"], "content_id": cid, "media_sha256": rel["verified_sha256"], "media_url": rel["media_url"],
                          "approved_by": rel.get("approved_by"), "approved_at": rel.get("approved_at"), "state": pl.INTENT, "route": ROUTE,
                          "due_at": bp.iso(due), "provider_post_id": None, "claim_run": run_id, **({"buffer_history": hist} if hist else {})}
    return k


# ---------------------------------------------------------------- ledger access
class Ledger:
    """publish_ledger.json on omega-ledger. commit() re-reads, applies the change to the fresh copy and pushes; git rejects
    a push when another writer moved the branch, and the change is then applied again to the newer copy."""

    def __init__(self, root: Path = Path("ledger"), sync: Callable[[str], bool] | None = None):
        self.root, self._sync = root, sync or (lambda a: subprocess.run([*SYNC, a], capture_output=True).returncode == 0)

    def _read(self, name: str) -> dict:
        return json.loads((self.root / name).read_text())

    def load(self) -> tuple[dict, dict]:
        if not self._sync("checkout"):
            raise RouteError("LEDGER_UNREADABLE")
        return self._read("publish_ledger.json"), self._read("production_ledger.json")

    def commit(self, change: Callable[[dict], bool], attempts: int = 6) -> bool:
        for _ in range(attempts):
            pub, _prod = self.load()
            if not change(pub):
                return False                                  # the fresh ledger no longer allows it
            (self.root / "publish_ledger.json").write_text(json.dumps(pub, indent=2, sort_keys=True) + "\n")
            if self._sync("push"):
                return True
        raise RouteError("LEDGER_PUSH_FAILED")


# ---------------------------------------------------------------- one run
def reconcile(channel: str, yt: YouTube, uploads: list[dict], store, titles: dict[str, str], now: datetime) -> list[str]:
    """Settle this channel's direct items from YouTube. Published -> CONFIRMED; an unclear upload is found by its exact
    title (once only) or, when absent after UNCLEAR_WAIT, released for a new attempt."""
    pub, _ = store.load()
    held = {v for i in pub["items"].values() for v in (i.get("youtube_video_id"), i.get("scheduled_youtube_id")) if v}
    notes, changes = [], {}
    for k, it in pub["items"].items():
        if it.get("channel_key") != channel or it.get("route") != ROUTE or it.get("state") not in (pl.INTENT, pl.SUBMITTED, pl.QUARANTINED):
            continue
        cid, vid, due = it["content_id"], it.get("scheduled_youtube_id"), due_of(it)
        if vid:
            if it["state"] == pl.SUBMITTED and due and due + timedelta(minutes=10) < now:
                got = yt.video(vid)
                if got.get("privacy") == "public" and got.get("channel"):
                    changes[k] = {"state": pl.CONFIRMED, "youtube_video_id": vid, "external_link": f"https://www.youtube.com/shorts/{vid}",
                                  "verified_by": "youtube_data_api", "verified_at": bp.iso(now)}
                    notes.append(f"{cid} public as {vid}")
                else:
                    notes.append(f"{cid} PROBLEM due {it['due_at']} but YouTube shows {got.get('privacy', 'no video')}")
            continue
        hits = [u["id"] for u in uploads if u["title"] == ts.plain(titles.get(cid)) and u["id"] not in held]
        if len(hits) == 1:
            changes[k] = {"state": pl.SUBMITTED, "scheduled_youtube_id": hits[0], "reason": None}
            notes.append(f"{cid} found on YouTube as {hits[0]}")
        elif not hits and (bp.parse_utc(it["unclear_at"]) if it.get("unclear_at") else due or now) + UNCLEAR_WAIT < now:
            changes[k] = {"state": pl.RELEASED, "release_reason": "absent from the channel's own upload list", "reason": None}
            notes.append(f"{cid} not on YouTube: free again")
        else:
            notes.append(f"{cid} unclear, left alone")

    def change(p: dict) -> bool:
        for k, new in changes.items():
            p["items"][k].update(new)
            if p["items"][k].get("reason") is None:
                p["items"][k].pop("reason", None)
        return True
    if changes:
        store.commit(change)
    return notes


def run(cfg: dict, registry: dict, store, env: dict, *, execute: bool, now: Callable[[], datetime], login=YouTube.login,
        media=fetch_media, only: str | None = None, run_id: str = "local") -> dict:
    from .ops_report import buffer_route_failing
    rep = {"mode": "EXECUTE" if execute else "CHECK", "channels": {}, "uploaded": [], "problems": []}
    if not cfg.get("enabled"):
        return {**rep, "mode": "OFF"}
    ids = {c["channel_key"]: c["youtube_channel_id"] for c in registry["channels"]}
    done = 0
    for ch in cfg["order"]:
        if (only and ch != only) or not cfg["channels"][ch].get("enabled"):
            continue
        out = rep["channels"].setdefault(ch, {})
        token = env.get("YT_UPLOAD_REFRESH_" + ch.replace("-", "_"), "")
        cid_, sec_ = env.get("YT_UPLOAD_CLIENT_ID", ""), env.get("YT_UPLOAD_CLIENT_SECRET", "")
        if not (token.strip() and cid_.strip() and sec_.strip()):
            out["status"] = "NOT_AUTHORIZED"
            continue
        try:
            yt = login(cid_, sec_, token)
            actual, playlist = yt.channel()
            if actual != ids[ch]:
                raise RouteError("WRONG_CHANNEL")
            uploads = yt.uploads(playlist)
            pub, prod = store.load()
            released = {c: r for c, r in (prod.get("released") or {}).items() if r.get("channel_key") == ch}
            titles = {c: ts.styled_title(r["title"], ch) for c, r in released.items()}
            if execute:
                out["reconciled"] = reconcile(ch, yt, uploads, store, titles, now())
                rep["problems"] += [n for n in out["reconciled"] if "PROBLEM" in n]
                pub, prod = store.load()
            out["status"] = "LIVE" if certified(pub, ch) else "TESTING"
            on_channel = {u["title"] for u in uploads}
            queue = sorted(released.items(), key=lambda x: (cfg.get("expires", {}).get(x[0], "9"), x[1].get("delivered_at", ""), x[0]))
            room = cfg["max_per_channel_per_run"]
            for cid, rel in queue:
                day_used = sum(1 for i in pub["items"].values() if i.get("route") == ROUTE and str(i.get("uploaded_at", ""))[:10] == bp.iso(now())[:10])
                if room <= 0 or done >= cfg["max_per_run"] or day_used >= cfg["max_per_day"] or (out["status"] == "TESTING" and in_flight(pub, ch)):
                    break
                if ineligible(cid, rel, pub, cfg, now()):
                    continue
                if ts.plain(titles[cid]) in on_channel:
                    out.setdefault("already_on_channel", []).append(cid)
                    continue
                down = lambda p: bool(buffer_route_failing(list(p["items"].values()), now()))  # noqa: E731
                due = next_free(ch, cid, pub, registry, cfg, now(), down(pub))
                if due is None:
                    out.setdefault("no_slot", []).append(cid)
                    continue
                if not execute:
                    out.setdefault("would_upload", []).append(f"{cid} for {bp.iso(due)}")
                    claim(pub, cid, rel, due, run_id); room -= 1; done += 1
                    continue
                data = media(rel["media_url"], rel["verified_sha256"])
                booked = {}

                def book(p: dict, cid=cid, rel=rel, booked=booked) -> bool:
                    slot = None if ineligible(cid, rel, p, cfg, now()) else next_free(ch, cid, p, registry, cfg, now(), down(p))
                    if slot is None:
                        return False
                    booked.update(due=slot, key=claim(p, cid, rel, slot, run_id))
                    return True
                if not store.commit(book):
                    pub, prod = store.load()
                    continue
                k, stamp = booked["key"], bp.iso(now())

                def settle(k=k, **new):
                    def change(p: dict) -> bool:
                        it = p["items"][k]
                        if it.get("claim_run") != run_id:
                            raise RouteError(f"CLAIM_LOST {it.get('content_id')}")
                        it.pop("reason", None); it.update(new)
                        return True
                    store.commit(change)
                desc = ts.styled_description(rel["description"], rel["title"], ch)
                try:
                    vid = yt.insert(titles[cid], desc, bp.iso(booked["due"]), data)
                except Refused as e:
                    settle(state=pl.RELEASED, release_reason=f"YouTube refused the upload: {e}")
                    raise RouteError(f"UPLOAD_REFUSED {cid} {e}") from None
                except Exception as e:  # noqa: BLE001 - the outcome is unknown, so it is never retried blindly
                    settle(state=pl.QUARANTINED, reason=UNCLEAR, unclear_at=stamp)
                    raise RouteError(f"{UNCLEAR} {cid} {type(e).__name__}") from None
                settle(state=pl.SUBMITTED, scheduled_youtube_id=vid, uploaded_at=stamp)
                room -= 1; done += 1; on_channel.add(ts.plain(titles[cid]))
                rep["uploaded"].append({"channel": ch, "content_id": cid, "video_id": vid, "publish_at": bp.iso(booked["due"])})
                got = yt.video(vid)
                if got.get("channel") != ids[ch] or got.get("privacy") != "private" or bp.parse_utc(str(got.get("publish_at"))) != booked["due"]:
                    raise RouteError(f"READBACK_MISMATCH {cid} {vid} {got}")
                pub, prod = store.load()
        except RouteError as e:
            out["problem"] = str(e)[:300]
            rep["problems"].append(f"{ch}: {str(e)[:300]}")
        except Exception as e:  # noqa: BLE001 - one channel never stops the others
            out["problem"] = type(e).__name__
            rep["problems"].append(f"{ch}: {type(e).__name__}")
    return rep


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--channel")
    a = ap.parse_args(argv)
    r = run(json.loads(CONFIG.read_text()), json.loads(Path(REGISTRY).read_text()), Ledger(), dict(os.environ), execute=a.execute,
            now=lambda: datetime.now(UTC), only=a.channel or None, run_id=os.environ.get("GITHUB_RUN_ID", "local"))
    print(json.dumps(r, indent=1, ensure_ascii=False))
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
