#!/usr/bin/env python3
"""Offline, fail-closed Buffer/DAAS queue reconciliation. No API calls or mutations.

Input snapshot is operator-exported JSON:
{"organizations":[{"channels":[{"id":"...","name":"DAAS-Tech"}],
"posts":[{"id":"...","channelId":"...","status":"scheduled",
"dueAt":"ISO","assets":[{"source":"https://..."}],"content_id":"...","media_sha256":"..."}]}]}
Provider-confirmed means present in a provider snapshot, not inferred from backlog.
"""
import argparse
import datetime as dt
import json
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

CHANNELS = ("DAAS-Luxury", "DAAS-Tech", "DAAS-Finance",
            "DAAS-Business", "The Money Systems", "DAAS-Facts")
PACIFIC = ZoneInfo("America/Los_Angeles")
ACTIVE = {"scheduled", "sending", "needs_approval"}
def reconcile(backlog, snapshot, now):
    if len(backlog.get("items", [])) != 42:
        raise ValueError("42 authoritative backlog identities required")
    ids = [x["content_id"] for x in backlog["items"]]
    if len(set(ids)) != 42:
        raise ValueError("duplicate backlog identities")
    if len(snapshot.get("organizations", [])) != 2:
        raise ValueError("both Buffer organization snapshots required")
    channel_map, posts = {}, []
    for org in snapshot["organizations"]:
        for c in org.get("channels", []):
            if c["id"] in channel_map:
                raise ValueError("duplicate provider channel ID")
            channel_map[c["id"]] = c["name"]
        posts += org.get("posts", [])
    if Counter(channel_map.values()) != Counter(CHANNELS):
        raise ValueError("six exact authorized channels required")
    post_ids = [p["id"] for p in posts]
    if len(post_ids) != len(set(post_ids)):
        raise ValueError("duplicate Buffer post ID")
    by_id = {x["content_id"]: x for x in backlog["items"]}
    active_content_ids = defaultdict(list)
    missing_identity = []
    issues, occupied, hashes, sources, sent_ids = [], defaultdict(list), defaultdict(list), defaultdict(list), []
    for p in posts:
        channel = channel_map.get(p.get("channelId"))
        if channel is None:
            raise ValueError("unknown provider channel")
        status = p.get("status")
        cid = p.get("content_id")
        if cid and (cid not in by_id or by_id[cid]["channel"] != channel):
            issues.append({"post_id":p["id"],"reason":"unknown or wrong-channel content ID"})
        if status in ACTIVE:
            if not cid:
                missing_identity.append(p["id"])
            else:
                active_content_ids[cid].append(p["id"])
        h = p.get("media_sha256")
        if h: hashes[h].append(p["id"])
        for a in p.get("assets", []):
            if a.get("source"): sources[a["source"]].append(p["id"])
        if status == "sent": sent_ids.append(p["id"])
        if status in ACTIVE:
            if not p.get("dueAt"):
                issues.append({"post_id":p["id"],"reason":"active post without dueAt"})
                continue
            due = dt.datetime.fromisoformat(p["dueAt"].replace("Z","+00:00"))
            if due.tzinfo is None: raise ValueError("naive dueAt")
            if status == "scheduled":
                occupied[(channel,due.astimezone(PACIFIC).isoformat())].append(p["id"])
    for post_id in missing_identity:
        issues.append({"post_id":post_id,"reason":"active post missing authoritative content ID"})
    for cid, post_ids_for_cid in active_content_ids.items():
        if len(post_ids_for_cid)>1:
            issues.append({"reason":"duplicate active content ID","content_id":cid,"post_ids":post_ids_for_cid})
    for kind, grouping in (("hash",hashes),("source",sources)):
        for key, value in grouping.items():
            if len(value)>1:
                issues.append({"reason":"duplicate "+kind,"post_ids":value,"value":key})
    for (channel, due), value in occupied.items():
        if len(value)>1: issues.append({"reason":"same-channel same-time collision","post_ids":value,"at":due})
    local = now.astimezone(PACIFIC)
    coverage = {}
    for channel in CHANNELS:
        slots = []
        day = 0
        while len(slots)<7:
            d = local.date()+dt.timedelta(days=day); day+=1
            at = dt.datetime.combine(d,dt.time(9),PACIFIC)
            if at<=local: continue
            key=(channel,at.isoformat())
            slots.append({"at":at.isoformat(),"post_ids":occupied.get(key,[]),
                          "confirmed":bool(occupied.get(key))})
        coverage[channel]=slots
    return {"provider_sent_ids":sent_ids,"coverage":coverage,"issues":issues,
            "confirmed_slots":sum(s["confirmed"] for slots in coverage.values() for s in slots),
            "total_reference_slots":42,
            "safe_to_dispatch":False,
            "note":"Coverage counts scheduled provider posts only, not sending or needs_approval. No render or publish approval; hashes/identity absent from provider data remain unverified."}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--queue",default="ops/daas-production-queue-v1.json")
    ap.add_argument("--snapshot",required=True)
    args=ap.parse_args()
    print(json.dumps(reconcile(json.loads(Path(args.queue).read_text()),
                               json.loads(Path(args.snapshot).read_text()),
                               dt.datetime.now(dt.timezone.utc)),indent=2))
if __name__=="__main__": main()
