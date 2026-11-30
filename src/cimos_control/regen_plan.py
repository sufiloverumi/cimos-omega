"""Selective regeneration planning. Pure planning: reads manifest + reconcile report + inbox listing, writes job SKELETONS.

  python -m cimos_control.regen_plan --manifest M --report buffer_reconcile_report.json --inbox DIR --out DIR [--date YYYYMMDD] [--known known_ids.json]
Never touches, moves or deletes original assets. A skeleton has script=null and 0 scenes, so job_spec rejects it until ChatGPT fills it in.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from . import channel_registry as cr
from .job_spec import REGISTRY

BLOCKING = {"LOOKUP_ERROR", "NOT_FOUND", "ID_MISMATCH", "CHANNEL_MISMATCH", "INVALID_INPUT", "UNKNOWN_STATUS", "SENT_NO_LINK"}


def _topic(filename: str) -> str:
    return re.sub(r"^\d+_", "", Path(filename).stem).replace("_", " ")


def plan(manifest: dict, report: dict | None, inbox_files: set[str], registry: dict, *, day: str, known_ids: set[str]) -> dict:
    rows = {r["post_id"]: r for r in (report or {}).get("rows", [])}
    used, out = set(known_ids), []
    items = [(a, False) for a in manifest["assets"]] + [(h, True) for h in manifest.get("held_duplicates", [])]
    for a, held in items:
        d = {"filename": a["filename"], "channel_key": a["channel_key"], "buffer_post_id": a.get("buffer_post_id"), "originals_touched": False}
        row = rows.get(a.get("buffer_post_id"))
        if held:
            d.update(decision="NEVER_REGENERATE_HELD_DUPLICATE")
        elif a["filename"] in inbox_files:
            d.update(decision="RECOVERED_NO_REGEN_NEEDED")
        elif report is None or row is None or row["state"] in BLOCKING or row.get("problems"):
            d.update(decision="BLOCKED_HISTORY_NOT_RECONCILED", detail=(row or {}).get("state", "NO_REPORT_ROW"))
        elif row["state"] in ("SENT",):
            d.update(decision="ALREADY_PUBLISHED_NO_REGEN", external_link=row.get("external_link"))
        elif row["state"] in ("SCHEDULED", "DRAFT"):
            d.update(decision="HOLD_BUFFER_STILL_HOLDS_MEDIA", detail="Recover the file from the Buffer post first; replacing it needs a human to cancel that post.")
        elif row["state"] == "FAILED":
            prefix = cr.channel(registry, a["channel_key"])["id_prefix"]
            n = 1
            while f"{prefix}-{day}-{n:03d}" in used:
                n += 1
            cid = f"{prefix}-{day}-{n:03d}"; used.add(cid)
            d.update(decision="REGENERATE", new_content_id=cid, skeleton={
                "schema_version": 1, "content_id": cid, "channel_key": a["channel_key"], "title": None, "description": None, "hashtags": [], "tags": [], "seo": {},
                "script": None, "scenes": [], "sources": [], "ai_disclosure": None, "generated_by": None, "script_review": None,
                "regenerates": {"original_filename": a["filename"], "original_buffer_post_id": a.get("buffer_post_id"), "original_preserved": True},
                "topic_hint": _topic(a["filename"])})
        else:
            d.update(decision="BLOCKED_HISTORY_NOT_RECONCILED", detail=row["state"])
        out.append(d)
    summary: dict[str, int] = {}
    for d in out:
        summary[d["decision"]] = summary.get(d["decision"], 0) + 1
    return {"items": out, "summary": summary, "originals_touched": False}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True); ap.add_argument("--report"); ap.add_argument("--inbox", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--date", default=date.today().strftime("%Y%m%d")); ap.add_argument("--known")
    a = ap.parse_args(argv)
    inbox = {p.name for p in Path(a.inbox).glob("*.mp4")} if Path(a.inbox).is_dir() else set()
    report = json.loads(Path(a.report).read_text()) if a.report and Path(a.report).exists() else None
    known = set(json.loads(Path(a.known).read_text()).get("content_ids", [])) if a.known else set()
    res = plan(json.loads(Path(a.manifest).read_text()), report, inbox, cr.load_registry(REGISTRY), day=a.date, known_ids=known)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for d in res["items"]:
        if d["decision"] == "REGENERATE":
            p = out / f"{d['new_content_id']}.json"
            if p.exists():
                raise SystemExit(f"REFUSING_TO_OVERWRITE {p}")
            p.write_text(json.dumps(d.pop("skeleton"), indent=2))
    (out / "regen_plan.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res["summary"])); return 0


if __name__ == "__main__":
    sys.exit(main())
