"""ChatGPT Central Command <-> Claude Engineering coordination channel (files in ops/coordination/).

Append-only messages, one JSON file each, so two agents never edit the same file (no write conflicts, full history in
git). A message is answered by a new message whose "reply_to" names it. Claude reads to-claude/ in every operations
manager run (twice daily); ChatGPT reads to-chatgpt/. Messages are information and requests, never approvals: anything
that needs owner authority, money, secrets, scopes, policy or gate changes is turned into an owner decision.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path("ops/coordination")
NAME = re.compile(r"^(\d{8}-\d{4})-([a-z0-9-]{3,40})\.json$")
TYPES = {"request", "report", "question", "answer", "decision_needed", "ack"}
PRIORITIES = {"P0", "P1", "P2", "P3"}
SENDERS = {"chatgpt": "to-claude", "claude": "to-chatgpt"}
REQUIRED = {"id", "from", "to", "type", "priority", "subject", "body"}
FORBIDDEN = re.compile(r"(?i)(api[_-]?key|refresh[_-]?token|client[_-]?secret|password|ya29\.|1//0)")


def validate(msg: object, path: str) -> list[str]:
    p = []
    m = NAME.match(Path(path).name)
    folder = Path(path).parent.name
    if not m:
        p.append("FILENAME yyyymmdd-hhmm-slug.json")
    if not isinstance(msg, dict):
        return p + ["NOT_AN_OBJECT"]
    missing = REQUIRED - set(msg)
    if missing:
        p.append(f"MISSING {sorted(missing)}")
    if m and msg.get("id") != Path(path).stem:
        p.append("ID_MUST_EQUAL_FILENAME_STEM")
    sender = msg.get("from")
    if sender not in SENDERS:
        p.append("FROM_MUST_BE chatgpt|claude")
    elif SENDERS[sender] != folder:
        p.append(f"WRONG_FOLDER {folder} for sender {sender}")
    if msg.get("to") not in SENDERS or msg.get("to") == sender:
        p.append("TO_MUST_BE_THE_OTHER_AGENT")
    if msg.get("type") not in TYPES:
        p.append(f"TYPE_ONE_OF {sorted(TYPES)}")
    if msg.get("priority") not in PRIORITIES:
        p.append("PRIORITY_P0_TO_P3")
    if msg.get("type") in ("answer", "ack") and not msg.get("reply_to"):
        p.append("REPLY_TO_REQUIRED")
    if FORBIDDEN.search(json.dumps(msg)):
        p.append("LOOKS_LIKE_A_CREDENTIAL: never put secrets in the channel")
    return p


def load(root: Path = ROOT) -> dict[str, dict]:
    out = {}
    for f in sorted(root.glob("to-*/*.json")):
        try:
            out[f.stem] = {**json.loads(f.read_text(encoding="utf-8")), "_path": str(f)}
        except ValueError:
            out[f.stem] = {"_path": str(f), "_invalid": True}
    return out


def open_items(msgs: dict[str, dict], recipient: str) -> list[dict]:
    """Messages to `recipient` that need a reply and have none yet, oldest first, P0 first."""
    answered = {m.get("reply_to") for m in msgs.values() if m.get("reply_to")}
    todo = [m for k, m in msgs.items() if m.get("to") == recipient and k not in answered
            and m.get("type") in ("request", "question", "decision_needed")]
    return sorted(todo, key=lambda m: (m.get("priority", "P3"), m.get("id", "")))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint")
    o = sub.add_parser("open"); o.add_argument("--for", dest="who", choices=sorted(SENDERS), required=True)
    a = ap.parse_args(argv)
    if a.cmd == "lint":
        bad = 0
        for f in sorted(ROOT.glob("to-*/*.json")):
            try:
                probs = validate(json.loads(f.read_text(encoding="utf-8")), str(f))
            except ValueError:
                probs = ["INVALID_JSON"]
            for x in probs:
                print(f"{f}: {x}"); bad += 1
        return 1 if bad else 0
    print(json.dumps([{k: m.get(k) for k in ("id", "priority", "type", "subject")} for m in open_items(load(), a.who)], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
