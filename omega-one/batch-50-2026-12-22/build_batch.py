"""Build batch-50 job specs + manifest from source/<CHANNEL>.json (PER_CHANNEL original scripts per channel, from the render_request plan).

Run from the repo root:
  PYTHONPATH=src python3 omega-one/batch-50-2026-12-22/build_batch.py            write jobs + manifest + evidence entries
  PYTHONPATH=src python3 omega-one/batch-50-2026-12-22/build_batch.py --check    fail if any committed file differs
  PYTHONPATH=src python3 omega-one/batch-50-2026-12-22/build_batch.py --lint     print every problem + editorial-v1 result

Every job must pass job_spec.validate_job, the content-intelligence package check, the duplicate audit against all
previously prepared jobs, the batch word window (130-138; MONEY-SYSTEMS 130-134), the growth-mode
lint (hook, title and CTA variety; measured-winner quota; a viewer question in every description) and an in-memory
editorial review
(decision AUTO_PASS before render). Worked-example arithmetic is recorded in omega-one/policy/editorial_evidence.json
("computed"), which editorial-v1 re-runs; the policy file itself is never touched.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "batch-24-2026-12-01"))
import intelligence_source as b24intel  # noqa: E402  (channel audience, voice, monetization notes are shared)

from cimos_control import channel_registry as cr  # noqa: E402
from cimos_control import content_dedupe as cd  # noqa: E402
from cimos_control import content_intel as ci  # noqa: E402
from cimos_control import editorial_policy as ep  # noqa: E402
from cimos_control import growth as gr  # noqa: E402
from cimos_control import job_spec as js  # noqa: E402

BATCH = "daas_batch_50X"
CREATED = "2026-12-22"
# next_script_batch from `render_request plan` on 2026-12-22, in script_priority order (lowest inventory first)
PER_CHANNEL = {"MONEY-SYSTEMS": 2, "DAAS-FACTS": 2, "DAAS-LUXURY": 2, "DAAS-TECH": 2, "DAAS-FINANCE": 1, "DAAS-BUSINESS": 1}
ORDER = list(PER_CHANNEL)
PREFIX = {"DAAS-LUXURY": "LUX", "DAAS-TECH": "TEC", "DAAS-FINANCE": "FIN", "DAAS-BUSINESS": "BIZ", "MONEY-SYSTEMS": "MON",
          "DAAS-FACTS": "FAC"}
WORDS = {k: (130, 134 if k == "MONEY-SYSTEMS" else 138) for k in ORDER}
EVIDENCE = ROOT / "omega-one/policy/editorial_evidence.json"


def intelligence(job: dict, s: dict) -> dict:
    ch = b24intel.CHANNEL[job["channel_key"]]
    sentences = re.split(r"(?<=[.?!])\s+", job["script"].strip())
    factors = dict(zip(b24intel.KEYS, s["factors"]))
    score = ci.opportunity_score(factors)
    return {"audience": ch["audience"], "rationale": s["rationale"], "hook": sentences[0],
            "narration": f"Kokoro voice {ch['voice']}, speed 0.92, 130-138 words targeting about 55 s; one bounded speed retry if outside 50-60 s",
            "captions": "On-screen scene captions are timed to the narration segments, and the safe zone is measured at render; word-level subtitles are not generated yet",
            "cover_frame": f"Scene 1 title card: '{job['scenes'][0]['text']}'",
            "cta": sentences[-1],
            "retention": "Question or contrast hook in the first sentence, one concrete number or worked example mid-video, a twist or practical takeaway before the CTA, and seven scene changes in about 55 s",
            "monetization": ch["monetization"],
            "rights": "Original script; facts cited to listed sources (each fetched and checked on 2026-12-21 or 2026-12-22 (UTC)); diagrams generated in-house; Kokoro TTS (Apache-2.0 model); no third-party footage, music or brands used as visuals; AI disclosure REQUIRED",
            "hypothesis": s["hypothesis"], "factors": factors, "opportunity_score": score,
            "threshold": ci.THRESHOLD, "meets_threshold": score >= ci.THRESHOLD,
            "score_basis": "uncalibrated editorial prior (2026-12-22): growth findings had too few milestone samples for a calibrated score; recalibrate from analytics"}


def sources() -> dict[str, list[dict]]:
    out = {}
    for k in ORDER:
        p = HERE / "source" / f"{k}.json"
        out[k] = json.loads(p.read_text(encoding="utf-8"))["items"] if p.is_file() else []
    return out


def build() -> tuple[dict[str, dict], dict, dict, list[str], list[dict]]:
    reg = cr.load_registry(js.REGISTRY)
    here = str(HERE.relative_to(ROOT))
    previous = [j for j in cd.load_jobs() if not str(j["_path"]).startswith(here)]
    known = {"content_ids": [j["content_id"] for j in previous],
             "script_hashes": [js.script_hash(j["script"]) for j in previous if j.get("script")], "titles": {}}
    for j in previous:
        known["titles"].setdefault(j.get("channel_key"), []).append(j.get("title", ""))
    jobs, items, problems, evidence = {}, [], [], {}
    for key, specs in sources().items():
        for s in specs:
            cid = f"{PREFIX[key]}-20261222-{s['n']:03d}"
            script = " ".join(s["script"].split())
            job = {"schema_version": 1, "content_id": cid, "channel_key": key, "title": s["title"],
                   "title_candidates": s.get("title_candidates", []),
                   "description": s["description"], "hashtags": s["hashtags"], "tags": s["tags"], "script": script,
                   "scenes": [{"text": sc["text"], "visual_intent": sc["visual_intent"], "visual": sc["visual"]} for sc in s["scenes"]],
                   "sources": [dict(x, retrieved_on=x.get("retrieved_on", CREATED)) for x in s["sources"]],
                   "seo": {"primary_query": s["primary_query"]}, "ai_disclosure": "REQUIRED",
                   "draft_id": f"claude-batch50-{cid.lower()}",
                   "generated_by": f"Claude Opus 5.5 original script on {CREATED} (batch 50, scheduled script-writer run, growth mode)",
                   "script_review": None, "fact_check": None, "publish_authorized": False}
            job["intelligence"] = intelligence(job, s)
            n = len(script.split())
            lo, hi = WORDS[key]
            p = js.validate_job(job, reg, known=known) + ci.package_problems(job)
            if not lo <= n <= hi:
                p.append(f"BATCH_WORDS {n} outside {lo}-{hi}")
            problems += [f"{cid}: {x}" for x in p]
            if s.get("computed"):
                evidence[cid] = {"computed": s["computed"]}
            known["content_ids"].append(cid)
            known["script_hashes"].append(js.script_hash(script))
            known["titles"].setdefault(key, []).append(job["title"])
            jobs[cid] = job
            items.append({"content_id": cid, "draft_id": job["draft_id"], "channel_key": key, "title": s["title"], "words": n,
                          "job_spec": "INVALID" if p else "VALID", "opportunity_score": job["intelligence"]["opportunity_score"],
                          "script_sha256": js.script_hash(script), "state": "PREPARED_UNREVIEWED"})
    new = [dict(j, _path=f"new:{c}") for c, j in jobs.items()]
    problems += cd.audit(previous + new) if new else []
    # editorial-v1, in memory, against the evidence that will be committed
    ev = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    ev.update(evidence)
    reviews = ep.review_all(previous + new, {}, ep.load_policy(), ev, only=set(jobs))
    for r in reviews:
        if r["decision"] != "AUTO_PASS" or r["warnings"]:
            problems.append(f"{r['content_id']}: EDITORIAL {r['decision']} blocking={r['blocking']} warnings={r['warnings']} corrections={r['corrections']}")
    # growth mode: per-job hook/title/CTA lint, batch sameness checks, and the measured-winner quota
    g = gr.lint_batch(list(jobs.values()))
    # A batch smaller than a channel's 4-script reserve always reads as a monoculture on its own (1/1 > half), so the
    # sameness check runs on what will upload together: each channel's new scripts plus its most recent earlier scripts,
    # up to 4 per channel. Per-job warnings still come from the new jobs only.
    window = list(jobs.values())
    for k in ORDER:
        recent = sorted([j for j in previous if j.get("channel_key") == k], key=lambda j: j["content_id"])
        window += recent[max(0, len(recent) - max(0, 4 - PER_CHANNEL[k])):] if PER_CHANNEL[k] < 4 else []
    # Batch 39 rule (kept): a monoculture already formed by earlier scripts alone (e.g. three statement hooks) cannot be cured by
    # one new script; it only blocks when a new script shares the dominant label, i.e. when this batch adds to it.
    labels = {"HOOK_TYPE": lambda j: gr.hook_type(j.get("script", "")), "TITLE_STYLE": lambda j: gr.title_style(j.get("title", ""))}
    g["batch"] = []
    for w in gr.lint_batch(window)["batch"]:
        dim = next((d for d in labels if w.startswith(d + "_MONOCULTURE ")), None)
        if dim and not any(labels[dim](j) == w.split()[1] for j in jobs.values()):
            continue
        g["batch"].append(w)
    problems += [f"{c}: GROWTH {w}" for c, ws in g["jobs"].items() for w in ws] + [f"BATCH: GROWTH {w}" for w in g["batch"]]
    findings = json.loads((ROOT / "omega-one/growth_findings.json").read_text(encoding="utf-8"))["findings"]
    problems += [f"BATCH: {x}" for x in gr.check_plan(list(jobs.values()), gr.plan_batch(findings, per_channel=max(PER_CHANNEL.values())))]
    for k in ORDER:
        if len([j for j in jobs.values() if j["channel_key"] == k]) != PER_CHANNEL[k]:
            problems.append(f"{k}: BATCH_NEEDS_{PER_CHANNEL[k]}_PER_CHANNEL")
    for c, j in jobs.items():
        if "?" not in j["description"]:
            problems.append(f"{c}: DESCRIPTION_NO_VIEWER_QUESTION")
    manifest = {"batch": BATCH, "created": CREATED,
                "source_manifest": "original Claude scripts in omega-one/batch-50-2026-12-22/source/*.json",
                "metered_dispatch_authorized": False, "publish_authorized": False,
                "fifo_order": "channel-interleaved: one job per channel per round; within a channel, highest opportunity score first",
                "opportunity_threshold_note": "Scores are uncalibrated priors; growth findings (generated 2026-12-08) name provisional winners only (descriptive titles, question hooks) on small samples. The threshold is a prioritisation heuristic until recalibrated.",
                "items": []}
    by_ch = {k: sorted([i for i in items if i["channel_key"] == k], key=lambda i: -i["opportunity_score"]) for k in ORDER}
    for r in range(max(PER_CHANNEL.values())):
        for k in ORDER:
            if r < len(by_ch[k]):
                manifest["items"].append(by_ch[k][r])
    return jobs, manifest, evidence, problems, reviews


def dumps(x) -> str:
    return json.dumps(x, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    jobs, manifest, evidence, problems, reviews = build()
    if "--lint" in argv:
        print("\n".join(problems) or "0 problems")
        for r in reviews:
            print(r["content_id"], r["decision"], "verified figures:", r["figures_verified"])
        return 1 if problems else 0
    if problems:
        print("\n".join(problems))
        return 1
    files = {HERE / "jobs" / f"{c}.json": dumps(j) for c, j in jobs.items()}
    files[HERE / "batch_50_jobs_manifest.json"] = dumps(manifest)
    ev = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    missing = [c for c, e in evidence.items() if ev.get(c) != e]
    if "--check" in argv:
        stale = [str(p) for p, t in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
        stale += [f"{EVIDENCE.name}:{c}" for c in missing]
        print("\n".join(stale) or f"OK {len(jobs)} jobs, manifest and evidence in sync")
        return 1 if stale else 0
    (HERE / "jobs").mkdir(exist_ok=True)
    for p, t in files.items():
        p.write_text(t, encoding="utf-8")
    if missing:
        # append compact entries; the hand-formatted existing entries are left byte-for-byte unchanged
        clash = [c for c in missing if c in ev]
        if clash:
            print("EVIDENCE_ENTRY_EXISTS_WITH_OTHER_CONTENT " + ", ".join(clash))
            return 1
        text = EVIDENCE.read_text(encoding="utf-8").rstrip()
        assert text.endswith("}")
        add = ",\n".join(f'  "{c}": {json.dumps(evidence[c], ensure_ascii=False)}' for c in missing)
        EVIDENCE.write_text(text[:-1].rstrip() + ",\n" + add + "\n}\n", encoding="utf-8")
    print(f"wrote {len(jobs)} jobs + manifest; {len(evidence)} evidence entries; 0 problems")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
