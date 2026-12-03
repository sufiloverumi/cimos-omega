"""Duplicate detection across every prepared job: content IDs, script hashes, titles, topics and media.

Pure and offline. Used by batch builders before a job spec is written, and by tests/test_content_dedupe.py so a
duplicate can never reach main. Exact checks: content_id, normalized script hash (job_spec.script_hash), title per
channel. Near-duplicate checks: word-trigram Jaccard on scripts, token Jaccard on titles + primary query, a title taught
inside another script, and a shared spelled-out worked figure, across ALL channels, because the same video on two channels is also a duplicate publication risk.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .job_spec import script_hash

JOB_GLOBS = ("omega-one/batch-*/jobs/*.json", "omega-one/recovery-2026-11-27/jobs/*.json", "omega-one/experiments/*/jobs/*.json")
SCRIPT_SIM_MAX = 0.20      # trigram Jaccard; unrelated scripts in this repo score < 0.05
TOPIC_SIM_MAX = 0.60       # token Jaccard of title + primary query, stopwords removed
NUM_WORDS = set(("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
                 "eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million point percent").split())
STOP = set("a an and are as at be by can do does for from how in is it its of on or the to vs versus what when why with your you".split())


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def shingles(script: str, n: int = 3) -> set[tuple[str, ...]]:
    t = _tokens(script)
    return {tuple(t[i:i + n]) for i in range(max(0, len(t) - n + 1))}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def title_tokens(job: dict) -> set[str]:
    return {w for w in _tokens(str(job.get("title", ""))) if w not in STOP and len(w) > 2}


def number_phrases(script: str, min_len: int = 4) -> set[str]:
    """Spelled-out figures such as 'twelve point six eight percent': a shared worked example is a duplicate signal."""
    out, cur = set(), []
    for w in _tokens(script) + ["#"]:
        if w in NUM_WORDS:
            cur.append(w)
            continue
        if len(cur) >= min_len:
            out.add(" ".join(cur))
        cur = []
    return out


def topic_tokens(job: dict) -> set[str]:
    text = f"{job.get('title', '')} {job.get('seo', {}).get('primary_query', '')}"
    return {w for w in _tokens(text) if w not in STOP and len(w) > 2}


def load_jobs(root: Path = Path("."), globs=JOB_GLOBS) -> list[dict]:
    out = []
    for g in globs:
        for p in sorted(root.glob(g)):
            if ".PROPOSED." in p.name:
                continue
            try:
                j = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(j, dict) and j.get("content_id"):
                j["_path"] = str(p)
                out.append(j)
    return out


def find_duplicates(candidate: dict, existing: list[dict]) -> list[str]:
    """Problems if `candidate` duplicates any job in `existing` (the candidate itself is skipped by content_id+path)."""
    p: list[str] = []
    cid, key = candidate.get("content_id"), candidate.get("channel_key")
    sh = script_hash(candidate.get("script", "")) if candidate.get("script") else None
    cs, ct = shingles(candidate.get("script", "")), topic_tokens(candidate)
    for e in existing:
        if e is candidate or (e.get("_path") and e.get("_path") == candidate.get("_path")):   # same file, not a duplicate
            continue
        eid = e.get("content_id")
        if eid == cid:
            p.append(f"DUPLICATE_CONTENT_ID {cid} ({e.get('_path')})")
        if sh and e.get("script") and script_hash(e["script"]) == sh:
            p.append(f"DUPLICATE_SCRIPT {cid}={eid}")
        if key == e.get("channel_key") and str(candidate.get("title", "")).strip().lower() == str(e.get("title", "")).strip().lower():
            p.append(f"DUPLICATE_TITLE_ON_CHANNEL {cid}={eid}")
        s = jaccard(cs, shingles(e.get("script", "")))
        if s > SCRIPT_SIM_MAX:
            p.append(f"NEAR_DUPLICATE_SCRIPT {cid}~{eid} trigram_jaccard={s:.2f}")
        t = jaccard(ct, topic_tokens(e))
        if t > TOPIC_SIM_MAX:
            p.append(f"NEAR_DUPLICATE_TOPIC {cid}~{eid} topic_jaccard={t:.2f}")
        # concept-level: one video's whole title is taught inside the other's script (e.g. "Break-even units" inside
        # "Contribution margin"), or both reuse the same spelled-out worked figure
        for a, b in ((candidate, e), (e, candidate)):
            ta = title_tokens(a)
            if len(ta) >= 2 and ta <= set(_tokens(b.get("script", ""))):
                p.append(f"TOPIC_COVERED_BY {a.get('content_id')} title inside {b.get('content_id')} script")
        shared = number_phrases(candidate.get("script", "")) & number_phrases(e.get("script", ""))
        if shared:
            p.append(f"SHARED_WORKED_FIGURE {cid}~{eid} {sorted(shared)[0]!r}")
    return p


def audit(jobs: list[dict]) -> list[str]:
    """All pairwise problems in a job set, each pair reported once."""
    p: list[str] = []
    for i, j in enumerate(jobs):
        p += find_duplicates(j, jobs[i + 1:])
    return p
