"""Structured job file (schema_version 1): what ChatGPT hands to the factory.

  python -m cimos_control.job_spec validate --job job.json [--known known_ids.json] [--allow-fixture]
Pure validation. Returns problem codes; an empty list means the job is acceptable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from . import channel_registry as cr
from . import duration_profile
from .narrate import word_bounds
from .scene_diagrams import validate_visual

REGISTRY = Path("omega-one/recovery-2026-11-27/channels/six_channel_registry.json")
ID_RE = re.compile(r"^[A-Z]{3}-\d{8}-\d{3}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SCENES = 7


def script_hash(script: str) -> str:
    return hashlib.sha256(" ".join(script.lower().split()).encode()).hexdigest()


def validate_job(job: dict, registry: dict, *, known: dict | None = None, allow_fixture: bool = False) -> list[str]:
    """known: {"content_ids": [...], "script_hashes": [...], "titles": {channel_key: [...]}}"""
    known = known or {}
    p: list[str] = []
    if job.get("schema_version") != 1:
        return ["SCHEMA_VERSION_NOT_1"]
    keys = {c["channel_key"]: c for c in registry["channels"]}
    key = job.get("channel_key")
    if key not in keys:
        return [f"UNKNOWN_CHANNEL {key}"]
    cid = str(job.get("content_id", ""))
    if not ID_RE.match(cid) or not cid.startswith(keys[key]["id_prefix"] + "-"):
        p.append(f"CONTENT_ID_FORMAT_OR_PREFIX want={keys[key]['id_prefix']}-YYYYMMDD-NNN")
    if cid in set(known.get("content_ids", [])):
        p.append("CONTENT_ID_ALREADY_USED")
    title = str(job.get("title", "")).strip()
    if not 1 <= len(title) <= 100:
        p.append("TITLE_LENGTH_1_TO_100")
    if title.lower() in {t.lower() for t in known.get("titles", {}).get(key, [])}:
        p.append("TITLE_ALREADY_USED_ON_CHANNEL")
    desc = str(job.get("description", "")).strip()
    if not 1 <= len(desc) <= 4000:
        p.append("DESCRIPTION_LENGTH_1_TO_4000")
    tags = job.get("hashtags", [])
    if not isinstance(tags, list) or len(tags) > 5 or any(not re.fullmatch(r"#\w{1,29}", str(t)) for t in tags):
        p.append("HASHTAGS_MAX_5_FORMAT")
    script = str(job.get("script", ""))
    try:
        prof = duration_profile.profile_for(job)
    except duration_profile.FormatUnknown as e:
        p.append(str(e)); prof = duration_profile.PROFILES["standard"]
    lo, hi = prof.words or word_bounds(key)
    n = len(script.split())
    if not lo <= n <= hi:
        p.append(f"SCRIPT_WORDS {n} outside {lo}-{hi}")
    if script and script_hash(script) in set(known.get("script_hashes", [])):
        p.append("SCRIPT_ALREADY_USED")
    scenes = job.get("scenes", [])
    if len(scenes) != SCENES:
        p.append(f"SCENES_MUST_BE_{SCENES} got {len(scenes)}")
    for i, s in enumerate(scenes):
        if not str(s.get("text", "")).strip() or len(str(s.get("text", ""))) > 150:
            p.append(f"SCENE_{i}_TEXT_1_TO_150")
        if not str(s.get("visual_intent", "")).strip():
            p.append(f"SCENE_{i}_VISUAL_INTENT_MISSING")
        p += [f"SCENE_{i}_{x}" for x in validate_visual(s.get("visual"))]
    srcs = job.get("sources", [])
    urls = {str(s.get("url", "")) for s in srcs}
    if len(srcs) < 2 or len(urls) < 2:
        p.append("SOURCES_NEED_2_DISTINCT")
    for i, s in enumerate(srcs):
        if not str(s.get("url", "")).startswith("https://") or not s.get("title") or not s.get("supports") or not DATE_RE.match(str(s.get("retrieved_on", ""))):
            p.append(f"SOURCE_{i}_INCOMPLETE")
    if job.get("is_fixture") and not allow_fixture:
        p.append("FIXTURE_JOB_NOT_ALLOWED_IN_PRODUCTION")
    if not str(job.get("seo", {}).get("primary_query", "")).strip():
        p.append("SEO_PRIMARY_QUERY_MISSING")
    if job.get("ai_disclosure") not in ("REQUIRED", "NOT_REQUIRED"):
        p.append("AI_DISCLOSURE_DECISION_MISSING")
    if not str(job.get("generated_by", "")).strip():
        p.append("GENERATED_BY_MISSING")
    return p


def load_valid(path: Path, *, known: dict | None = None, allow_fixture: bool = False, registry_path: Path = REGISTRY) -> dict:
    job = json.loads(Path(path).read_text(encoding="utf-8"))
    problems = validate_job(job, cr.load_registry(registry_path), known=known, allow_fixture=allow_fixture)
    if problems:
        raise ValueError("JOB_SPEC_INVALID: " + "; ".join(problems))
    return job


def to_produce_job(job: dict) -> dict:
    """Map a validated spec to the produce_one job (hashtags appended to the description)."""
    desc = job["description"] + ("\n\n" + " ".join(job["hashtags"]) if job.get("hashtags") else "")
    return {"content_id": job["content_id"], "channel_key": job["channel_key"], "title": job["title"], "description": desc,
            "script": job["script"], "scenes": job["scenes"],
            "spec": {"sources": job["sources"], "tags": job.get("tags", []), "seo": job["seo"], "ai_disclosure": job["ai_disclosure"],
                     "generated_by": job["generated_by"], "script_sha256": script_hash(job["script"]), "is_fixture": bool(job.get("is_fixture"))},
            **({"format": job["format"]} if job.get("format") else {}), **({"audio": job["audio"]} if job.get("audio") else {})}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["validate"]); ap.add_argument("--job", required=True)
    ap.add_argument("--known"); ap.add_argument("--allow-fixture", action="store_true")
    a = ap.parse_args(argv)
    known = json.loads(Path(a.known).read_text()) if a.known else None
    job = json.loads(Path(a.job).read_text())
    problems = validate_job(job, cr.load_registry(REGISTRY), known=known, allow_fixture=a.allow_fixture)
    print(json.dumps({"content_id": job.get("content_id"), "valid": not problems, "problems": problems}))
    return 0 if not problems else 2


if __name__ == "__main__":
    sys.exit(main())
