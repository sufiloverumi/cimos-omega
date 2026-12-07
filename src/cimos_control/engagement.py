"""Audience engagement: public comment monitoring (API key only) and reply DRAFTS. Nothing here can post.

Least privilege, as approved by the 2026-12-03 review:
  1. Public comment monitoring: a plain YouTube Data API key (`YOUTUBE_API_KEY`), no OAuth. commentThreads.list with
     allThreadsRelatedToChannelId returns public threads on the channel's videos (posts are excluded by YouTube even
     for approved projects). 1 quota unit per page.
  2. Analytics: the separate read-only OAuth tokens (analytics_collect.py).
  3. Comment write access (`youtube.force-ssl`): NOT requested and NOT implemented. Replies stay drafts until the owner
     explicitly authorizes write access; there is no automatic switch-over after any number of days.

  PYTHONPATH=src python -m cimos_control.engagement monitor --registry <six_channel_registry.json> --channels DAAS-FACTS,MONEY-SYSTEMS \
      --inbox comments_inbox.json
  PYTHONPATH=src python -m cimos_control.engagement lint-drafts omega-one/engagement/drafts/<date>.json --inbox <inbox>

Stored per comment: id, video id, channel, published time, text, language guess, like count, reply count, and the
author's channel id ONLY to keep a thread's continuity and to skip our own comments. No profiles, no cross-thread
tracking, no other personal data.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Callable

from . import editorial_policy as ep

API = "https://www.googleapis.com/youtube/v3/commentThreads"
PILOT = ("DAAS-FACTS", "MONEY-SYSTEMS")
CLASSES = {"question", "praise", "criticism", "request", "spam", "sensitive", "other"}
SPAM = re.compile(r"(https?://(?!(www\.)?youtube\.com|youtu\.be)\S+|t\.me/|whats\s?app|telegram|crypto (signal|mentor)|"
                  r"dm me|message me on|investment manager|\+\d{8,})", re.I)
SENSITIVE = re.compile(r"\b(suicide|kill myself|self[- ]harm|overdose|abuse[ds]?|lawsuit|sue you|emergency|scammed me)\b", re.I)
REQUEST = re.compile(r"\b(make a video|do a video|can you (explain|cover|do)|next video|please cover|video (on|about))\b", re.I)
PERSONA = re.compile(r"\b(i'?m|i am|my name is) (a )?(human|real person|[A-Z][a-z]+ from)\b|\bas an ai\b", re.I)
DAILY_DRAFT_CAP = 10


def fetch_threads(channel_id: str, key: str, *, opener: Callable = urllib.request.urlopen, max_pages: int = 3) -> list[dict]:
    out, token = [], ""
    for _ in range(max_pages):
        q = {"part": "snippet,replies", "allThreadsRelatedToChannelId": channel_id, "maxResults": 100, "order": "time",
             "textFormat": "plainText", "key": key}
        if token:
            q["pageToken"] = token
        with opener(f"{API}?{urllib.parse.urlencode(q)}", timeout=30) as r:
            data = json.loads(r.read().decode("utf-8"))
        out += data.get("items", [])
        token = data.get("nextPageToken", "")
        if not token:
            break
    return out


def classify(text: str) -> str:
    if SPAM.search(text):
        return "spam"
    if SENSITIVE.search(text):
        return "sensitive"
    if REQUEST.search(text):
        return "request"
    if "?" in text:
        return "question"
    return "other"


def to_records(items: list[dict], channel_key: str, channel_id: str) -> dict[str, dict]:
    recs = {}
    for it in items:
        top = it["snippet"]["topLevelComment"]
        s = top["snippet"]
        author = (s.get("authorChannelId") or {}).get("value", "")
        recs[top["id"]] = {"channel_key": channel_key, "video_id": s.get("videoId") or it["snippet"].get("videoId"),
                           "published": s.get("publishedAt"), "text": s.get("textOriginal") or s.get("textDisplay", ""),
                           "likes": s.get("likeCount", 0), "replies": it["snippet"].get("totalReplyCount", 0),
                           "own": author == channel_id, "author_channel_id": author,
                           "class": classify(s.get("textOriginal") or s.get("textDisplay", ""))}
    return recs


def monitor(registry: dict, channels: list[str], key: str, inbox: dict, now: str, **kw) -> dict:
    inbox.setdefault("comments", {}); inbox.setdefault("status", {})
    for c in registry["channels"]:
        k = c["channel_key"]
        if k not in channels:
            continue
        if not key:
            inbox["status"][k] = "NOT_CONFIGURED (secret YOUTUBE_API_KEY)"; continue
        try:
            recs = to_records(fetch_threads(c["youtube_channel_id"], key, **kw), k, c["youtube_channel_id"])
        except Exception as exc:  # noqa: BLE001 (one channel's failure never stops the other)
            inbox["status"][k] = f"ERROR {str(exc)[:200].replace(key, '***')}"; continue
        new = 0
        for cid, r in recs.items():
            if cid not in inbox["comments"]:
                inbox["comments"][cid] = {**r, "first_seen": now, "last_refreshed": now, "state": "NEW"}; new += 1
            else:
                inbox["comments"][cid].update({**r, "last_refreshed": now})     # refreshed from the API (III.E.4.c)
        inbox["status"][k] = f"OK {len(recs)} threads, {new} new"
    inbox["updated"] = now
    expire(inbox, now)
    return inbox


NON_AUTHORIZED_MAX_DAYS = 30


def expire(inbox: dict, now: str) -> int:
    """YouTube API Developer Policies III.E.4.c/d: public comments read with an API key are Non-Authorized Data and may be
    kept at most 30 calendar days unless refreshed. Comments not re-retrieved within 30 days are deleted. Returns count."""
    def _t(x):
        try:
            return datetime.fromisoformat(str(x).replace("Z", "+00:00"))
        except ValueError:
            return None
    t_now = _t(now)
    if t_now is None:                       # no usable clock value: keep everything (never delete on bad input)
        return 0
    gone = [cid for cid, c in inbox.get("comments", {}).items()
            if (t := _t(c.get("last_refreshed") or c.get("first_seen"))) is not None and (t_now - t).days > NON_AUTHORIZED_MAX_DAYS]
    for cid in gone:
        del inbox["comments"][cid]
    inbox["expired_under_policy"] = inbox.get("expired_under_policy", 0) + len(gone)
    return len(gone)


def lint_draft(d: dict, inbox: dict, recent: list[str]) -> list[str]:
    """A reply draft must answer a real, public, non-own, non-spam, non-sensitive comment; be short, specific and in
    the channel's voice; carry no foreign links, no persona claims, no finance advice; and not repeat recent wording."""
    b = []
    c = inbox.get("comments", {}).get(d.get("comment_id", ""))
    if not c:
        return ["COMMENT_NOT_IN_INBOX"]
    if c.get("own"):
        b.append("NEVER_REPLY_TO_OWN_COMMENT")
    if c.get("class") in ("spam", "sensitive"):
        b.append(f"NO_AUTOMATED_REPLY_FOR_{c['class'].upper()} (owner digest)")
    if c.get("state") not in ("NEW", "DRAFTED"):
        b.append(f"ALREADY_{c.get('state')}")
    text = str(d.get("text", ""))
    if not 2 <= len(text) <= 500:
        b.append("REPLY_2_TO_500_CHARS")
    links = re.findall(r"https?://\S+", text)
    if any(not re.match(r"https?://(www\.)?(youtube\.com|youtu\.be|[\w.-]*\.gov|[\w.-]*\.edu)\b", u) and u not in d.get("cited", []) for u in links):
        b.append("LINK_NOT_OURS_OR_CITED_SOURCE")
    if PERSONA.search(text):
        b.append("PERSONA_OR_AI_DISCLAIMER_WORDING")
    if re.search(r"\bsubscribe\b", text, re.I) and c.get("class") not in ("praise",):
        b.append("SUBSCRIBE_PROMPT_ONLY_ON_PRAISE")
    if ep.CLICKBAIT.search(text) or ep.HEALTH.search(text):
        b.append("EDITORIAL_LANGUAGE")
    if c.get("channel_key") in ("DAAS-FINANCE", "MONEY-SYSTEMS") and (ep.FIN_PROHIBITED.search(text) or re.search(r"\byou should (buy|sell|invest)\b", text, re.I)):
        b.append("FINANCE_ADVICE")
    if any(SequenceMatcher(None, text.lower(), r.lower()).ratio() > 0.8 for r in recent[-50:]):
        b.append("REPEATS_RECENT_REPLY")
    return b


def lint_drafts(drafts: dict, inbox: dict) -> dict:
    per, seen, recent = {}, set(), list(drafts.get("recent_replies", []))
    count: dict[str, int] = {}
    for d in drafts.get("drafts", []):
        p = lint_draft(d, inbox, recent)
        if d.get("comment_id") in seen:
            p.append("DUPLICATE_DRAFT_FOR_COMMENT")
        seen.add(d.get("comment_id"))
        ch = (inbox.get("comments", {}).get(d.get("comment_id", "")) or {}).get("channel_key", "?")
        count[ch] = count.get(ch, 0) + 1
        if count[ch] > DAILY_DRAFT_CAP:
            p.append(f"OVER_DAILY_CAP_{DAILY_DRAFT_CAP}")
        per[d.get("comment_id", "?")] = p
        recent.append(d.get("text", ""))
    return {"drafts": per, "problems": sum(map(len, per.values())), "mode": "DRAFT_ONLY (write access not authorized)"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("monitor"); m.add_argument("--registry", required=True); m.add_argument("--inbox", required=True)
    m.add_argument("--channels", default=",".join(PILOT))
    lt = sub.add_parser("lint-drafts"); lt.add_argument("drafts"); lt.add_argument("--inbox", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "monitor":
        p = Path(a.inbox)
        inbox = json.loads(p.read_text()) if p.is_file() else {"schema": 1}
        out = monitor(json.loads(Path(a.registry).read_text()), a.channels.split(","), os.environ.get("YOUTUBE_API_KEY", ""), inbox,
                      datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
        p.write_text(json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
        print(json.dumps(out["status"]))
        return 0
    res = lint_drafts(json.loads(Path(a.drafts).read_text()), json.loads(Path(a.inbox).read_text()))
    print(json.dumps(res, indent=1))
    return 1 if res["problems"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
