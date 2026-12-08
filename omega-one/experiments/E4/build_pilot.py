"""Build the E4 short-format pilot jobs (30-45 s) from source.json and run every pre-render gate.

  PYTHONPATH=src python3 omega-one/experiments/E4/build_pilot.py           write jobs + evidence entries
  PYTHONPATH=src python3 omega-one/experiments/E4/build_pilot.py --check   fail if committed files differ
  PYTHONPATH=src python3 omega-one/experiments/E4/build_pilot.py --lint    print problems and editorial results

Gates: job_spec (word bounds from duration_profile short_30_45: 78-100), content-intel package, duplicate audit against
every prepared job, growth.lint_batch, and editorial screening twice:
  1. against the ACTIVE policy (expected: FORMAT_NOT_AUTHORIZED_BY_POLICY, nothing else), proving fail-closed;
  2. against the same policy WITH allowed_formats=["short_30_45"] simulated in memory (expected: AUTO_PASS, 0 warnings),
     proving the only open item is the owner's policy decision. The policy file is never written.
These jobs are deliberately NOT in any batch manifest, so automatic replenishment can never render them.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "omega-one/batch-24-2026-12-01"))
import intelligence_source as b24intel  # noqa: E402

from cimos_control import channel_registry as cr  # noqa: E402
from cimos_control import content_dedupe as cd  # noqa: E402
from cimos_control import content_intel as ci  # noqa: E402
from cimos_control import duration_profile as dp  # noqa: E402
from cimos_control import editorial_policy as ep  # noqa: E402
from cimos_control import growth  # noqa: E402
from cimos_control import job_spec as js  # noqa: E402

SRC = json.loads((HERE / "source.json").read_text(encoding="utf-8"))
EVIDENCE = ROOT / "omega-one/policy/editorial_evidence.json"
PROF = dp.PROFILES[SRC["format"]]


def intelligence(job: dict, s: dict) -> dict:
    ch = b24intel.CHANNEL[job["channel_key"]]
    sentences = re.split(r"(?<=[.?!])\s+", job["script"].strip())
    factors = dict(zip(b24intel.KEYS, s["factors"]))
    score = ci.opportunity_score(factors)
    return {"audience": ch["audience"], "rationale": s["rationale"], "hook": sentences[0],
            "narration": f"Kokoro voice {ch['voice']}, speed 0.92, {PROF.words[0]}-{PROF.words[1]} words targeting about {PROF.voice_target_s:.0f} s; "
                         f"one bounded speed retry if outside {PROF.voice_min_s:.0f}-{PROF.voice_max_s:.0f} s",
            "captions": "On-screen scene captions are timed to the narration segments, and the safe zone is measured at render; word-level subtitles are not generated yet",
            "cover_frame": f"Scene 1 title card: '{job['scenes'][0]['text']}'",
            "cta": sentences[-1],
            "retention": "Fact, stake or number hook in the first sentence, payoff delivered before the end, seven scene changes in about 38 s (E4 short format)",
            "monetization": ch["monetization"],
            "rights": f"Original script; facts cited to listed sources (each fetched and checked on {s.get('created', SRC['created'])}); diagrams generated in-house; Kokoro TTS (Apache-2.0 model); no third-party footage, music or brands used as visuals; AI disclosure REQUIRED",
            "hypothesis": s["hypothesis"], "factors": factors, "opportunity_score": score,
            "threshold": ci.THRESHOLD, "meets_threshold": score >= ci.THRESHOLD,
            "score_basis": "uncalibrated editorial prior; E4 measures format, not this score",
            "experiment": {"id": SRC["experiment"], "arm": SRC["format"], "control": "standard 50-60 s videos on the same channel and day"}}


def build():
    reg = cr.load_registry(js.REGISTRY)
    here = str(HERE.relative_to(ROOT))
    previous = [j for j in cd.load_jobs() if not str(j["_path"]).startswith(here)]
    known = {"content_ids": [j["content_id"] for j in previous],
             "script_hashes": [js.script_hash(j["script"]) for j in previous if j.get("script")], "titles": {}}
    jobs, problems, evidence = {}, [], {}
    for s in SRC["items"]:
        cid, key = s["content_id"], s["channel_key"]
        script = " ".join(s["script"].split())
        job = {"schema_version": 1, "content_id": cid, "channel_key": key, "format": SRC["format"], "title": s["title"],
               "description": s["description"], "hashtags": s["hashtags"], "tags": s["tags"], "script": script,
               "scenes": s["scenes"], "sources": [dict(x, retrieved_on=s.get("created", SRC["created"])) for x in s["sources"]],
               "seo": {"primary_query": s["primary_query"]}, "ai_disclosure": "REQUIRED", "draft_id": f"claude-e4-{cid.lower()}",
               "generated_by": f"Claude Opus 5.5 original script on {s.get('created', SRC['created'])} (growth experiment E4 pilot)",
               "script_review": None, "fact_check": None, "publish_authorized": False}
        job["intelligence"] = intelligence(job, s)
        problems += [f"{cid}: {x}" for x in js.validate_job(job, reg, known=known) + ci.package_problems(job)]
        if s.get("computed"):
            evidence[cid] = {"computed": s["computed"]}
        known["content_ids"].append(cid); known["script_hashes"].append(js.script_hash(script))
        jobs[cid] = job
    new = [dict(j, _path=f"new:{c}") for c, j in jobs.items()]
    problems += cd.audit(previous + new)
    lint = growth.lint_batch(list(jobs.values()))
    problems += [f"GROWTH {x}" for x in lint["batch"]] + [f"{c}: GROWTH {w}" for c, ws in lint["jobs"].items() for w in ws]
    ev = json.loads(EVIDENCE.read_text(encoding="utf-8")); ev.update(evidence)
    active = ep.load_policy()
    simulated = dict(active, allowed_formats=[SRC["format"]])
    fail_closed = ep.review_all(previous + new, {}, active, ev, only=set(jobs))
    for r in fail_closed:
        if r["blocking"] != [f"FORMAT_NOT_AUTHORIZED_BY_POLICY {SRC['format']}"]:
            problems.append(f"{r['content_id']}: ACTIVE-POLICY blocking={r['blocking']} (expected only the format block)")
    reviews = ep.review_all(previous + new, {}, simulated, ev, only=set(jobs))
    for r in reviews:
        if r["decision"] != "AUTO_PASS" or r["warnings"]:
            problems.append(f"{r['content_id']}: SIMULATED {r['decision']} blocking={r['blocking']} warnings={r['warnings']}")
    return jobs, evidence, problems, reviews


def dumps(x) -> str:
    return json.dumps(x, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    jobs, evidence, problems, reviews = build()
    if "--lint" in argv:
        print("\n".join(problems) or "0 problems")
        for r in reviews:
            print(r["content_id"], r["decision"], "verified figures:", r["figures_verified"])
        return 1 if problems else 0
    if problems:
        print("\n".join(problems)); return 1
    files = {HERE / "jobs" / f"{c}.json": dumps(j) for c, j in jobs.items()}
    ev = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    missing = [c for c, e in evidence.items() if ev.get(c) != e]
    if "--check" in argv:
        stale = [str(p) for p, t in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != t] + [f"evidence:{c}" for c in missing]
        print("\n".join(stale) or f"OK {len(jobs)} E4 pilot jobs and evidence in sync"); return 1 if stale else 0
    (HERE / "jobs").mkdir(exist_ok=True)
    for p, t in files.items():
        p.write_text(t, encoding="utf-8")
    if missing:
        if any(c in ev for c in missing):
            print("EVIDENCE_ENTRY_EXISTS_WITH_OTHER_CONTENT"); return 1
        text = EVIDENCE.read_text(encoding="utf-8").rstrip(); assert text.endswith("}")
        add = ",\n".join(f'  "{c}": {json.dumps(evidence[c], ensure_ascii=False)}' for c in missing)
        EVIDENCE.write_text(text[:-1].rstrip() + ",\n" + add + "\n}\n", encoding="utf-8")
    print(f"wrote {len(jobs)} E4 pilot jobs; {len(evidence)} evidence entries; 0 problems")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
