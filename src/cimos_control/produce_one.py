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
import re
import os
import resource
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .av_checks import run_checks
from .fallback_render import _font, audio_duration, render
from .scene_timing import scene_durations
from .media_verify import sha256_file
from .narrate import narrate
from .recovery_controller import Step, atomic_write_json, run
from .recovery_manifest import CHANNELS, R2_PUBLIC_BASE
from . import duration_profile, job_spec, music_bed, word_captions
from .voice_qa import analyze_voice_naturalness


USER_AGENT = "cimos-omega-delivery/1.0 (+https://github.com/sufiloverumi/cimos-omega)"


def _http_get(url: str) -> bytes:
    # Cloudflare (r2.dev) answers the default "Python-urllib/x.y" agent with 403 error 1010 (run 46787895652, probe 46925530868)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=120) as r:
        return r.read()


@dataclass
class Deps:
    narrator: Callable = narrate
    voice_qa: Callable = analyze_voice_naturalness
    aws: Callable = lambda cmd: subprocess.run(cmd, check=True)
    opener: Callable = _http_get
    now: Callable = lambda: datetime.now(timezone.utc).isoformat()
    env: dict = field(default_factory=lambda: dict(os.environ))
    music_policy: Callable = music_bed.load_policy   # E6: original music bed vs narration only (omega-one/policy/music_policy.json)
    caption_policy: Callable = word_captions.load_policy   # word-level caption strip, off by default (omega-one/policy/caption_policy.json)


def validate_job(job: dict) -> None:
    for k in ("content_id", "channel_key", "title", "description", "script", "scenes"):
        if not job.get(k):
            raise ValueError(f"JOB_FIELD_MISSING {k}")
    if job["channel_key"] not in CHANNELS:
        raise ValueError(f"JOB_UNKNOWN_CHANNEL {job['channel_key']}")
    if any(not s.get("text") or not s.get("visual_intent") for s in job["scenes"]):
        raise ValueError("JOB_SCENE_INCOMPLETE")


def produce(job_path: Path, out: Path, deps: Deps, *, voice_wav: Path | None = None, allow_fixture: bool = False, known: dict | None = None) -> dict:
    job = json.loads(job_path.read_text())
    if "schema_version" in job:  # structured spec: strict validation, then map to the produce job
        job = job_spec.to_produce_job(job_spec.load_valid(job_path, known=known, allow_fixture=allow_fixture))
    validate_job(job)
    prof = duration_profile.profile_for(job)          # standard unless the spec declares an experiment format

    def narrate_job(script: str, wav_path: Path) -> dict:
        if prof.words:                                # only non-standard formats pass explicit word bounds
            return deps.narrator(script, wav_path, job["channel_key"], words=prof.words)
        return deps.narrator(script, wav_path, job["channel_key"])
    out.mkdir(parents=True, exist_ok=True)
    rec_path = out / "record.json"
    if rec_path.exists() and json.loads(rec_path.read_text())["status"] != "FAILED_QA":
        return {"status": "ALREADY_PRODUCED", "record": str(rec_path)}  # idempotent: never overwrite a produced/approved record
    wav = out / "voice.wav"

    def s_narrate(ctx):
        if voice_wav is not None:
            wav.write_bytes(voice_wav.read_bytes()); info = {"source": "supplied"}
        else:
            info = narrate_job(job["script"], wav)
        vq = deps.voice_qa(wav)
        if not vq.passed:
            raise RuntimeError(f"VOICE_QA_FAILED {vq}")
        if voice_wav is None and not prof.voice_min_s <= vq.duration_seconds <= prof.voice_max_s:
            # ONE bounded re-narration: Kokoro length scales ~1/speed, so aim for 54.5 s, clamped to the allowed 0.80-1.10 range.
            prior = os.environ.get("CIMOS_KOKORO_SPEED")
            old = float(prior or "0.92")
            new = round(min(1.10, max(0.80, old * vq.duration_seconds / prof.voice_target_s)), 3)
            if new != old:
                os.environ["CIMOS_KOKORO_SPEED"] = str(new)
                try:
                    info = narrate_job(job["script"], wav)
                finally:   # restore exactly what was there (unset stays unset)
                    if prior is None:
                        os.environ.pop("CIMOS_KOKORO_SPEED", None)
                    else:
                        os.environ["CIMOS_KOKORO_SPEED"] = prior
                first = round(vq.duration_seconds, 2)
                vq = deps.voice_qa(wav)
                if not vq.passed:
                    raise RuntimeError(f"VOICE_QA_FAILED_AFTER_SPEED_ADJUST {vq}")
                info = {**info, "speed_adjusted": {"from": old, "to": new, "first_duration_s": first}}
        if not prof.voice_min_s <= vq.duration_seconds <= prof.voice_max_s:   # fail before spending render time on a video that cannot pass the gate
            raise RuntimeError(f"VOICE_DURATION_{vq.duration_seconds:.1f}s_OUTSIDE_{prof.voice_min_s:.0f}_{prof.voice_max_s:.0f}: shorten/lengthen the script or set CIMOS_KOKORO_SPEED (default 0.92)")
        return {**info, "voice_duration_s": round(vq.duration_seconds, 2)}

    def s_render(ctx):
        total = audio_duration(wav)
        durs = scene_durations(job["script"], len(job["scenes"]), wav, total)   # captions follow the narration, not equal slices
        policy = deps.music_policy()
        arm = music_bed.arm_for(job, policy)
        track, music = wav, {"arm": "none", "experiment": policy.get("experiment", "E6")}
        if arm == "music":   # isolated: any music failure falls back to the narration-only track, never fails the video
            mixed = out / "voice_music.wav"
            try:
                music = {**music_bed.mix(wav, job["channel_key"], mixed, seed=job["content_id"], work=out / "work" / "music",
                                         gain_db=float(policy.get("gain_db", -14.0))), "experiment": policy.get("experiment", "E6")}
            except Exception as exc:  # noqa: BLE001
                music = {"arm": "music", "status": "MUSIC_DROPPED_ERROR", "error": str(exc)[:300], "experiment": policy.get("experiment", "E6")}
            if music.get("status") == "MUSIC_MIXED":
                track = mixed
                total2 = audio_duration(mixed)   # keep scene timing aligned to the exact mixed length (same narration, +- a few samples)
                durs = [d * total2 / total for d in durs]
        animated = _animated(job, wav, out, total, scene_durations(job["script"], len(job["scenes"]), wav, total))
        if animated.get("status") == "ANIMATED":
            return animated["result"]
        strip, captions = None, {"arm": word_captions.arm_for(job, deps.caption_policy())}
        if captions["arm"] == "word":   # isolated like music: any problem keeps the scene captions and never fails the video
            try:
                strip = word_captions.build(word_captions.timings_path(wav), total, out / "work", font_for=_font)
                captions.update({k: v for k, v in strip.items() if k != "pattern"})
            except Exception as exc:  # noqa: BLE001
                captions.update(status="WORD_CAPTIONS_DROPPED", error=str(exc)[:300])
        res = render(job["scenes"], track, out / "video.mp4", channel_key=job["channel_key"], work=out / "work", durations=durs, strip=strip)
        return {**res, "music": music, "captions": captions, "style": animated}

    def s_qa(ctx):
        # the renderer measures caption glyph boxes against the safe zone; pass that measurement on instead of assuming PASS
        safe = (ctx.get("data", {}).get("render") or {}).get("caption_safe_zone", "FAIL")
        animated = ((ctx.get("data", {}).get("render") or {}).get("style") or {}).get("status") == "ANIMATED"
        extra = {"narration": wav} if animated else {}     # its music is meant to be heard: measure the voice, not the beat
        qa = run_checks(out / "video.mp4", caption_safe_zone=safe, duration_window=(prof.min_s, prof.max_s), **extra)
        return {"verdict": qa["verdict"], "final_av": qa["final_av"], "technical": qa["technical"], "duration_s": qa.get("duration_s"),
                "audio_qa": qa.get("audio_qa")}   # keep the narration measurements for the reviewer and the evidence record

    timings: dict[str, float] = {}
    t_start, cpu0 = time.monotonic(), _cpu()

    def timed(name, fn):
        def inner(ctx):
            t = time.monotonic()
            try:
                return fn(ctx)
            finally:
                timings[name] = round(time.monotonic() - t, 2)
        return inner

    res = run([Step("narrate", timed("narrate", s_narrate)), Step("render", timed("render", s_render)), Step("qa", timed("qa", s_qa))], out / "checkpoint.json", owner="produce_one")
    if res["status"] != "COMPLETE":
        return res
    ck = json.loads((out / "checkpoint.json").read_text())["steps"]
    qa = ck["qa"]["data"]
    record = {"schema": 1, "content_id": job["content_id"], "channel_key": job["channel_key"], "title": job["title"],
              "description": job["description"], "file": "video.mp4", "sha256": sha256_file(out / "video.mp4"),
              "bytes": (out / "video.mp4").stat().st_size, "duration_s": qa["duration_s"], "qa": qa, "narration": ck["narrate"]["data"],
              "status": "HOLD_EDITORIAL_REVIEW" if qa["verdict"] == "ELIGIBLE_FOR_EDITORIAL_REVIEW" else "FAILED_QA",
              "editorial": {"approved": False}, "delivery": None, "created_at": deps.now(), "spec": job.get("spec"),
              "metrics": _metrics(timings, t_start, cpu0, out, qa["duration_s"]),
              "music": (ck["render"]["data"] or {}).get("music"),
              "captions": (ck["render"]["data"] or {}).get("captions"), "style": (ck["render"]["data"] or {}).get("style")}
    atomic_write_json(rec_path, record)
    return {"status": record["status"], "record": str(rec_path)}


MOTION_POLICY = Path("omega-one/policy/motion_policy.json")
MIN_WORD_ALIGNMENT = 0.90


def _animated(job: dict, wav: Path, out: Path, total: float, durs: list[float]) -> dict:
    """Owner-approved animated style. Isolated: any problem is recorded and the still-diagram renderer makes the video instead."""
    try:
        policy = json.loads(MOTION_POLICY.read_text())
    except FileNotFoundError:
        return {"status": "OFF"}
    if not policy.get("enabled") or job["channel_key"] not in policy.get("channels", []):
        return {"status": "OFF"}
    try:
        from . import motion_audio, motion_render
        t = json.loads(word_captions.timings_path(wav).read_text())
        words, matched = word_captions.align([tuple(w) for w in t["words"]], [tuple(p) for p in t["phonemes"]])
        if matched < MIN_WORD_ALIGNMENT:
            raise ValueError(f"WORD_ALIGNMENT_{matched:.2f}")
        track = out / "voice_music.wav"
        music = motion_audio.mix(wav, job["channel_key"], track, seed=job["content_id"], work=out / "work" / "motion", scenes=job["scenes"], durations=durs)
        if music["status"] != "MUSIC_MIXED":
            raise ValueError(music["status"])
        res = motion_render.render(job["scenes"], track, out / "video.mp4", channel_key=job["channel_key"], title=job["title"],
                                   durations=durs, words=words, total=total)
        return {"status": "ANIMATED", "result": {**res, "music": music, "captions": {"arm": "word", "status": "ANIMATED", "aligned": round(matched, 3)},
                                                 "style": {"status": "ANIMATED", "policy": policy.get("version")}}}
    except Exception as exc:  # noqa: BLE001
        return {"status": "FELL_BACK_TO_STILL_STYLE", "error": f"{type(exc).__name__}: {exc}"[:300]}


def _cpu() -> float:
    a, b = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime


def _metrics(timings: dict, t_start: float, cpu0: float, out: Path, duration_s) -> dict:
    """Measured in THIS process only. Steps restored from a checkpoint were not re-run and are absent from step_seconds."""
    wall = round(time.monotonic() - t_start, 2)
    rss = lambda who: resource.getrusage(who).ru_maxrss / 1024  # KiB -> MiB on Linux
    return {"step_seconds": timings, "wall_seconds": wall, "cpu_seconds": round(_cpu() - cpu0, 2),
            "peak_rss_mb_self": round(rss(resource.RUSAGE_SELF), 1), "peak_rss_mb_largest_child": round(rss(resource.RUSAGE_CHILDREN), 1),
            "video_bytes": (out / "video.mp4").stat().st_size, "voice_bytes": (out / "voice.wav").stat().st_size,
            "wall_per_video_second": round(wall / duration_s, 3) if duration_s else None, "cpu_count": os.cpu_count()}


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


def approve_policy(record: Path, *, policy: str, token: str, evaluation_sha256: str, deps: Deps) -> dict:
    """Automated approval under an owner-authorized editorial policy. Recorded as the policy, never as a human."""
    rec = _load(record)
    if not policy.startswith("editorial-") or not re.fullmatch(r"v\d+:[0-9a-f]{12}", token) or len(evaluation_sha256) != 64:
        raise ValueError("POLICY_APPROVAL_REQUIRES_POLICY_TOKEN_AND_EVALUATION")
    policy = "editorial-" + token.split(":")[0]          # the label follows the authorized token, never the caller
    if rec["status"] != "HOLD_EDITORIAL_REVIEW":
        raise RuntimeError(f"NOT_APPROVABLE status={rec['status']}")
    _check_unchanged(record, rec)
    rec.update(status="APPROVED_FOR_DELIVERY", editorial={"approved": True, "by": f"policy:{policy}", "mode": "AUTO_PASS",
               "authorization": {"variable": "OMEGA_AUTO_EDITORIAL", "token": token}, "evaluation_sha256": evaluation_sha256,
               "at": deps.now(), "sha256": rec["sha256"]})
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
    p = sub.add_parser("produce"); p.add_argument("--job", required=True); p.add_argument("--out", required=True); p.add_argument("--voice-wav"); p.add_argument("--allow-fixture", action="store_true")
    a = sub.add_parser("approve"); a.add_argument("--record", required=True); a.add_argument("--human", required=True); a.add_argument("--notes", required=True)
    ap2 = sub.add_parser("approve-policy"); ap2.add_argument("--record", required=True); ap2.add_argument("--policy", required=True)
    ap2.add_argument("--token", required=True); ap2.add_argument("--evaluation-sha256", required=True)
    d = sub.add_parser("deliver"); d.add_argument("--record", required=True); d.add_argument("--execute", action="store_true")
    n = ap.parse_args(argv)
    try:   # owner-approved pace for the animated style; the duration gate below still adjusts it when a script needs it
        motion = json.loads(MOTION_POLICY.read_text())
        if motion.get("enabled") and motion.get("voice_speed"):
            os.environ.setdefault("CIMOS_KOKORO_SPEED", str(motion["voice_speed"]))
    except FileNotFoundError:
        pass
    deps = Deps()
    if n.cmd == "produce":
        out = produce(Path(n.job), Path(n.out), deps, voice_wav=Path(n.voice_wav) if n.voice_wav else None, allow_fixture=n.allow_fixture)
    elif n.cmd == "approve":
        out = {"status": approve(Path(n.record), human=n.human, notes=n.notes, deps=deps)["status"]}
    elif n.cmd == "approve-policy":
        out = {"status": approve_policy(Path(n.record), policy=n.policy, token=n.token, evaluation_sha256=n.evaluation_sha256, deps=deps)["status"]}
    else:
        out = deliver(Path(n.record), deps, execute=n.execute)
    print(json.dumps(out))
    return 0 if out["status"] in ("HOLD_EDITORIAL_REVIEW", "APPROVED_FOR_DELIVERY", "DRY_RUN", "DELIVERED", "ALREADY_DELIVERED", "ALREADY_PRODUCED") else 2


if __name__ == "__main__":
    sys.exit(main())
