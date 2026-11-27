"""One executable path: narrate -> render -> technical QA -> editorial HOLD -> (human approve) -> verified delivery.

  python -m cimos_control.produce_one produce --job job.json --out run1
  python -m cimos_control.produce_one approve --record run1/record.json --human "Name" --notes "reviewed"
  python -m cimos_control.produce_one deliver --record run1/record.json            # dry run
  python -m cimos_control.produce_one deliver --record run1/record.json --execute  # uploads to R2, verifies bytes
Publishing to YouTube/Buffer is NOT part of this command.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .av_checks import run_checks
from .fallback_render import render
from .media_verify import sha256_file
from .narrate import narrate
from .recovery_controller import Step, atomic_write_json, run
from .recovery_manifest import CHANNELS, R2_PUBLIC_BASE
from .voice_qa import analyze_voice_naturalness


def _http_get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


@dataclass
class Deps:
    narrator: Callable = narrate
    voice_qa: Callable = analyze_voice_naturalness
    aws: Callable = lambda cmd: subprocess.run(cmd, check=True)
    opener: Callable = _http_get
    now: Callable = lambda: datetime.now(timezone.utc).isoformat()
    env: dict = field(default_factory=lambda: dict(os.environ))


def validate_job(job: dict) -> None:
    for k in ("content_id", "channel_key", "title", "description", "script", "scenes"):
        if not job.get(k):
            raise ValueError(f"JOB_FIELD_MISSING {k}")
    if job["channel_key"] not in CHANNELS:
        raise ValueError(f"JOB_UNKNOWN_CHANNEL {job['channel_key']}")
    if any(not s.get("text") or not s.get("visual_intent") for s in job["scenes"]):
        raise ValueError("JOB_SCENE_INCOMPLETE")


def produce(job_path: Path, out: Path, deps: Deps, *, voice_wav: Path | None = None) -> dict:
    job = json.loads(job_path.read_text())
    validate_job(job)
    out.mkdir(parents=True, exist_ok=True)
    rec_path = out / "record.json"
    if rec_path.exists() and json.loads(rec_path.read_text())["status"] != "FAILED_QA":
        return {"status": "ALREADY_PRODUCED", "record": str(rec_path)}  # idempotent: never overwrite a produced/approved record
    wav = out / "voice.wav"

    def s_narrate(ctx):
        if voice_wav is not None:
            wav.write_bytes(voice_wav.read_bytes()); info = {"source": "supplied"}
        else:
            info = deps.narrator(job["script"], wav, job["channel_key"])
        vq = deps.voice_qa(wav)
        if not vq.passed:
            raise RuntimeError(f"VOICE_QA_FAILED {vq}")
        return {**info, "voice_duration_s": round(vq.duration_seconds, 2)}

    def s_render(ctx):
        return render(job["scenes"], wav, out / "video.mp4", channel_key=job["channel_key"], work=out / "work")

    def s_qa(ctx):
        qa = run_checks(out / "video.mp4")
        return {"verdict": qa["verdict"], "final_av": qa["final_av"], "technical": qa["technical"], "duration_s": qa.get("duration_s")}

    res = run([Step("narrate", s_narrate), Step("render", s_render), Step("qa", s_qa)], out / "checkpoint.json", owner="produce_one")
    if res["status"] != "COMPLETE":
        return res
    ck = json.loads((out / "checkpoint.json").read_text())["steps"]
    qa = ck["qa"]["data"]
    record = {"schema": 1, "content_id": job["content_id"], "channel_key": job["channel_key"], "title": job["title"],
              "description": job["description"], "file": "video.mp4", "sha256": sha256_file(out / "video.mp4"),
              "bytes": (out / "video.mp4").stat().st_size, "duration_s": qa["duration_s"], "qa": qa, "narration": ck["narrate"]["data"],
              "status": "HOLD_EDITORIAL_REVIEW" if qa["verdict"] == "ELIGIBLE_FOR_EDITORIAL_REVIEW" else "FAILED_QA",
              "editorial": {"approved": False}, "delivery": None, "created_at": deps.now()}
    atomic_write_json(rec_path, record)
    return {"status": record["status"], "record": str(rec_path)}


def _load(record: Path) -> dict:
    return json.loads(record.read_text())


def _check_unchanged(record: Path, rec: dict) -> None:
    if sha256_file(record.parent / rec["file"]) != rec["sha256"]:
        raise RuntimeError("VIDEO_CHANGED_SINCE_QA")


def approve(record: Path, *, human: str, notes: str, deps: Deps) -> dict:
    rec = _load(record)
    if not human.strip() or not notes.strip():
        raise ValueError("APPROVAL_REQUIRES_NAMED_HUMAN_AND_NOTES")
    if rec["status"] != "HOLD_EDITORIAL_REVIEW":
        raise RuntimeError(f"NOT_APPROVABLE status={rec['status']}")
    _check_unchanged(record, rec)
    rec.update(status="APPROVED_FOR_DELIVERY", editorial={"approved": True, "by": human, "notes": notes, "at": deps.now(), "sha256": rec["sha256"]})
    atomic_write_json(record, rec)
    return rec


def deliver(record: Path, deps: Deps, *, execute: bool = False) -> dict:
    rec = _load(record)
    if rec["status"] == "DELIVERED":
        return {"status": "ALREADY_DELIVERED", "media_url": rec["delivery"]["media_url"]}
    if rec["status"] != "APPROVED_FOR_DELIVERY" or not rec["editorial"].get("approved"):
        raise RuntimeError(f"DELIVERY_REQUIRES_APPROVAL status={rec['status']}")
    _check_unchanged(record, rec)
    prefix = f"cimos/recovery/{rec['channel_key']}/{rec['content_id']}/{rec['sha256'][:12]}"
    media_url, meta_url = f"{R2_PUBLIC_BASE}/{prefix}/video.mp4", f"{R2_PUBLIC_BASE}/{prefix}/metadata.json"
    bucket = deps.env.get("R2_BUCKET", "daas-tiktok-media")
    plan = {"bucket": bucket, "prefix": prefix, "media_url": media_url, "metadata_url": meta_url}
    if not execute:
        return {"status": "DRY_RUN", **plan}
    for var in ("R2_ACCOUNT_ID", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        if not deps.env.get(var):
            raise RuntimeError(f"DELIVERY_ENV_MISSING {var}")
    endpoint = f"https://{deps.env['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    meta = record.parent / "metadata.json"
    meta.write_text(json.dumps({k: rec[k] for k in ("content_id", "channel_key", "title", "description", "sha256", "bytes", "duration_s")}, indent=2))
    deps.aws(["aws", "s3", "cp", str(record.parent / rec["file"]), f"s3://{bucket}/{prefix}/video.mp4", "--endpoint-url", endpoint, "--content-type", "video/mp4", "--only-show-errors"])
    deps.aws(["aws", "s3", "cp", str(meta), f"s3://{bucket}/{prefix}/metadata.json", "--endpoint-url", endpoint, "--content-type", "application/json", "--only-show-errors"])
    got = deps.opener(media_url)  # byte-for-byte read-back through the public URL
    import hashlib
    if hashlib.sha256(got).hexdigest() != rec["sha256"]:
        raise RuntimeError("R2_READBACK_MISMATCH")
    rec.update(status="DELIVERED", delivery={**plan, "verified_sha256": rec["sha256"], "at": deps.now()})
    atomic_write_json(record, rec)
    return {"status": "DELIVERED", **plan}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="produce_one")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("produce"); p.add_argument("--job", required=True); p.add_argument("--out", required=True); p.add_argument("--voice-wav")
    a = sub.add_parser("approve"); a.add_argument("--record", required=True); a.add_argument("--human", required=True); a.add_argument("--notes", required=True)
    d = sub.add_parser("deliver"); d.add_argument("--record", required=True); d.add_argument("--execute", action="store_true")
    n = ap.parse_args(argv)
    deps = Deps()
    if n.cmd == "produce":
        out = produce(Path(n.job), Path(n.out), deps, voice_wav=Path(n.voice_wav) if n.voice_wav else None)
    elif n.cmd == "approve":
        out = {"status": approve(Path(n.record), human=n.human, notes=n.notes, deps=deps)["status"]}
    else:
        out = deliver(Path(n.record), deps, execute=n.execute)
    print(json.dumps(out))
    return 0 if out["status"] in ("HOLD_EDITORIAL_REVIEW", "APPROVED_FOR_DELIVERY", "DRY_RUN", "DELIVERED", "ALREADY_DELIVERED", "ALREADY_PRODUCED") else 2


if __name__ == "__main__":
    sys.exit(main())
