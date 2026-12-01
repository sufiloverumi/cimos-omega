"""Build batch-24 job specs + manifest from specs_source.py / visuals_source.py.

Run from the repo root:  PYTHONPATH=src python3 omega-one/batch-24-2026-12-01/build_batch.py [--check]
--check rebuilds in memory and fails if any committed file differs (used by tests). Writes nothing else.
Every job must pass job_spec.validate_job against all previously prepared jobs and the duplicate audit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import specs_source as specs  # noqa: E402
import visuals_source as visuals  # noqa: E402

from cimos_control import channel_registry as cr  # noqa: E402
from cimos_control import content_dedupe as cd  # noqa: E402
from cimos_control import job_spec as js  # noqa: E402

BATCH = "daas_batch_24"
CREATED = "2026-12-01"


def build() -> tuple[dict[str, dict], dict, list[str]]:
    reg = cr.load_registry(js.REGISTRY)
    previous = [j for j in cd.load_jobs() if not j["_path"].startswith(str(HERE.relative_to(Path.cwd().resolve())))]
    known = {"content_ids": [j["content_id"] for j in previous],
             "script_hashes": [js.script_hash(j["script"]) for j in previous if j.get("script")],
             "titles": {}}
    for j in previous:
        known["titles"].setdefault(j.get("channel_key"), []).append(j.get("title", ""))
    jobs, items, problems = {}, [], []
    for s in specs.J:
        cid = s["content_id"]
        vis = visuals.V.get(cid)
        if not vis or len(vis) != len(s["scenes"]):
            problems.append(f"{cid}: VISUALS_MISSING_OR_COUNT")
            continue
        origin = (f"Claude Opus 5.5 original script on {CREATED}, replacing ChatGPT draft {s['replaced']}" if s.get("replaced") else
                  f"ChatGPT draft {s['draft_id']} (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on {CREATED}")
        job = {"schema_version": 1, "content_id": cid, "channel_key": s["channel_key"], "title": s["title"],
               "description": s["description"], "hashtags": s["hashtags"], "tags": s["tags"], "script": s["script"],
               "scenes": [dict(sc, visual=v) for sc, v in zip(s["scenes"], vis)], "sources": s["sources"], "seo": s["seo"],
               "ai_disclosure": "REQUIRED", "draft_id": s["draft_id"], "generated_by": origin,
               "script_review": None, "fact_check": None, "publish_authorized": False}
        p = js.validate_job(job, reg, known=known)
        problems += [f"{cid}: {x}" for x in p]
        known["content_ids"].append(cid)
        known["script_hashes"].append(js.script_hash(job["script"]))
        known["titles"].setdefault(job["channel_key"], []).append(job["title"])
        jobs[cid] = job
        items.append({"content_id": cid, "draft_id": s["draft_id"], "channel_key": s["channel_key"], "title": s["title"],
                      "words": len(s["script"].split()), "job_spec": "INVALID" if p else "VALID",
                      "script_sha256": js.script_hash(s["script"]), "state": "PREPARED_UNREVIEWED"})
    new = [dict(j, _path=f"new:{c}") for c, j in jobs.items()]
    problems += cd.audit(previous + new) if new else []
    manifest = {"batch": BATCH, "created": CREATED,
                "source_manifest": "ops/daas_42_script_drafts.json (24 drafts not used by batch 18; 2 replaced, see specs_source.py)",
                "metered_dispatch_authorized": False, "publish_authorized": False,
                "fifo_order": "channel-interleaved: one job per channel per round, rounds 1-4", "items": []}
    # channel-fair FIFO: round-robin across the six channels so AUTO replenishment never starves a channel
    order = ["DAAS-LUXURY", "DAAS-TECH", "DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS", "DAAS-FACTS"]
    by_ch = {k: [i for i in items if i["channel_key"] == k] for k in order}
    for r in range(4):
        for k in order:
            if r < len(by_ch[k]):
                manifest["items"].append(by_ch[k][r])
    return jobs, manifest, problems


def dumps(x) -> str:
    return json.dumps(x, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    jobs, manifest, problems = build()
    if problems:
        print("\n".join(problems))
        return 1
    files = {HERE / "jobs" / f"{c}.json": dumps(j) for c, j in jobs.items()}
    files[HERE / "batch_24_jobs_manifest.json"] = dumps(manifest)
    if "--check" in argv:
        stale = [str(p) for p, t in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
        print("\n".join(stale) or f"OK {len(jobs)} jobs, manifest in sync")
        return 1 if stale else 0
    (HERE / "jobs").mkdir(exist_ok=True)
    for p, t in files.items():
        p.write_text(t, encoding="utf-8")
    print(f"wrote {len(jobs)} jobs + manifest; 0 problems")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
