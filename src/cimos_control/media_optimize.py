"""Non-destructive fit of an over-length Short into the 50-60 s gate. Never edits the input; writes a NEW file.

  python -m cimos_control.media_optimize --in 001_llc_vs_s_corp_v2.mp4 --out-dir optimized [--gate]

Method (in order, first that applies):
  DEAD_AIR_TAIL : cut only when the tail is BOTH silent and frozen (no narration, no motion, so no caption or end-card content);
                  the cut keeps 0.6 s after the last narration/motion, with a short audio fade.
  UNIFORM_RETIME: otherwise scale video and audio by one factor k (<= 1.05) with pitch-preserving atempo. Every word, caption and cut keeps
                  its relative position, so caption sync is preserved by construction. Nothing is removed.
  REFUSED       : anything else (k > 1.05, or already inside the gate): no output, a human decides.
Every output is checked: duration in gate, A/V stream lengths agree, narration (non-silent audio) total preserved within 3 %.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

LO, HI, TARGET = 50.0, 60.0, 59.4
MAX_K = 1.05
KEEP_AFTER = 0.6
SILENCE_DB, SILENCE_MIN = "-40dB", 0.3


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path: Path) -> dict:
    r = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,duration,width,height,r_frame_rate", "-of", "json", str(path)])
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video"); a = next(s for s in d["streams"] if s["codec_type"] == "audio")
    num, den = v["r_frame_rate"].split("/")
    return {"duration": float(d["format"]["duration"]), "video_duration": float(v.get("duration", d["format"]["duration"])),
            "audio_duration": float(a.get("duration", d["format"]["duration"])), "width": v["width"], "height": v["height"], "fps": float(num) / float(den)}


def _intervals(stderr: str, start_key: str, end_key: str) -> list[tuple[float, float | None]]:
    starts = [float(x) for x in re.findall(start_key + r"[:=]\s*([0-9.]+)", stderr)]
    ends = [float(x) for x in re.findall(end_key + r"[:=]\s*([0-9.]+)", stderr)]
    return [(s, ends[i] if i < len(ends) else None) for i, s in enumerate(starts)]


def _trailing_start(intervals: list[tuple[float, float]], dur: float) -> float:
    """Start of the interval that runs to the end of the file (adjacent intervals merged); dur if the file does not end inside one."""
    merged: list[list[float]] = []
    for s, e in sorted(intervals):
        if merged and s - merged[-1][1] <= 0.15:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return merged[-1][0] if merged and merged[-1][1] >= dur - 0.1 else dur


def analyze(path: Path) -> dict:
    p = probe(path); dur = p["duration"]
    sil = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", f"silencedetect=noise={SILENCE_DB}:d={SILENCE_MIN}", "-f", "null", "-"]).stderr
    silent = [(s, e if e is not None else dur) for s, e in _intervals(sil, "silence_start", "silence_end")]
    frz = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-an", "-vf", "freezedetect=n=-60dB:d=0.5", "-f", "null", "-"]).stderr
    frozen = [(s, e if e is not None else dur) for s, e in _intervals(frz, "freeze_start", "freeze_end")]
    speech_total = dur - sum(e - s for s, e in silent)
    last_voice, last_motion = _trailing_start(silent, dur), _trailing_start(frozen, dur)
    return {**p, "speech_seconds": round(speech_total, 3), "last_voice_s": round(last_voice, 3), "last_motion_s": round(last_motion, 3)}


def decide(a: dict) -> dict:
    dur = a["duration"]
    if LO <= dur <= HI:
        return {"method": "REFUSED", "reason": "ALREADY_INSIDE_GATE"}
    if dur < LO:
        return {"method": "REFUSED", "reason": "TOO_SHORT_NEEDS_HUMAN"}
    cut = max(a["last_voice_s"], a["last_motion_s"]) + KEEP_AFTER
    if cut < dur - 0.2 and cut <= TARGET:
        return {"method": "DEAD_AIR_TAIL", "cut_at": round(cut, 3)}
    k = dur / TARGET
    if k <= MAX_K:
        return {"method": "UNIFORM_RETIME", "factor": round(k, 5)}
    return {"method": "REFUSED", "reason": f"RETIME_FACTOR_{k:.3f}_EXCEEDS_{MAX_K}_NEEDS_HUMAN"}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"]


def render(src: Path, dst: Path, d: dict, fps: float) -> None:
    if d["method"] == "DEAD_AIR_TAIL":
        t = d["cut_at"]
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-t", f"{t:.3f}", "-af", f"afade=t=out:st={t-0.4:.3f}:d=0.4", *ENC, str(dst)]
    else:
        k = d["factor"]
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-filter_complex", f"[0:v]setpts=PTS/{k:.6f},fps={fps:g}[v];[0:a]atempo={k:.6f}[a]", "-map", "[v]", "-map", "[a]", *ENC, str(dst)]
    r = _run(cmd)
    if r.returncode:
        raise RuntimeError("FFMPEG_FAILED " + r.stderr[-300:])


def verify(before: dict, after: dict, d: dict) -> list[str]:
    bad = []
    if not LO <= after["duration"] <= HI:
        bad.append(f"DURATION_OUTSIDE_GATE {after['duration']:.2f}")
    if abs(after["video_duration"] - after["audio_duration"]) > 0.15:
        bad.append("AV_STREAM_LENGTH_MISMATCH")
    if (after["width"], after["height"]) != (before["width"], before["height"]):
        bad.append("RESOLUTION_CHANGED")
    scale = d.get("factor", 1.0)
    want = before["speech_seconds"] / scale
    if d["method"] == "DEAD_AIR_TAIL":
        want = before["speech_seconds"]  # tail was silent, so narration total must be unchanged
    if abs(after["speech_seconds"] - want) > 0.03 * max(want, 1):
        bad.append(f"NARRATION_TOTAL_CHANGED expected {want:.2f} got {after['speech_seconds']:.2f}")
    return bad


def optimize(src: Path, out_dir: Path, *, gate: bool = False) -> dict:
    src, out_dir = Path(src), Path(out_dir)
    before_sha = sha256_file(src)
    a = analyze(src); d = decide(a)
    rep = {"input": str(src), "input_sha256": before_sha, "analysis": a, "decision": d, "input_modified": False}
    if d["method"] == "REFUSED":
        rep["status"] = "REFUSED"; return rep
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / (src.stem + "_opt.mp4")
    if dst.resolve() == src.resolve() or dst.exists():
        raise FileExistsError(f"REFUSING_TO_OVERWRITE {dst}")
    render(src, dst, d, a["fps"])
    after = analyze(dst); problems = verify(a, after, d)
    if gate and not problems:
        from .av_checks import run_checks
        qa = run_checks(dst); rep["gate_verdict"] = qa["verdict"]
        if qa["verdict"] != "ELIGIBLE_FOR_EDITORIAL_REVIEW":
            problems.append("FINAL_AV_GATE_" + str(qa["verdict"]))
    if problems:
        dst.rename(dst.with_suffix(".REJECTED.mp4"))
    rep.update(status="OPTIMIZED_NEEDS_EDITORIAL_REVIEW" if not problems else "REJECTED", problems=problems, output=str(dst if not problems else dst.with_suffix(".REJECTED.mp4")),
               output_sha256=sha256_file(dst if not problems else dst.with_suffix(".REJECTED.mp4")), after=after)
    assert sha256_file(src) == before_sha, "INPUT_CHANGED"   # belt and braces: the original must be byte-identical
    return rep


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--in", dest="inp", required=True); ap.add_argument("--out-dir", required=True); ap.add_argument("--gate", action="store_true")
    a = ap.parse_args(argv); r = optimize(Path(a.inp), Path(a.out_dir), gate=a.gate)
    print(json.dumps(r, indent=2)); return 0 if r["status"].startswith("OPTIMIZED") else 2


if __name__ == "__main__":
    sys.exit(main())
