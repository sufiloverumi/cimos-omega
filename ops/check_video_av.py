#!/usr/bin/env python3
"""Local, read-only technical admission gate; NEVER grants editorial approval.

Usage: python ops/check_video_av.py video.mp4 --json-out /tmp/av-report.json
Requires ffprobe and ffmpeg. Nonzero exit on failure or missing evidence.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

def run(argv):
    p = subprocess.run(argv, capture_output=True, text=True, timeout=180)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout)[-1200:])
    return p.stdout, p.stderr

def check(path):
    errors = []
    raw, _ = run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                  "-of", "json", str(path)])
    probe = json.loads(raw)
    streams = probe.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video) != 1 or len(audio) != 1:
        errors.append("expected exactly one video and one audio stream")
    if video:
        v = video[0]
        for field, expected in (("codec_name", "h264"), ("width", 1080),
                                ("height", 1920), ("sample_aspect_ratio", "1:1")):
            if v.get(field) != expected:
                errors.append(f"{field}: expected {expected}, got {v.get(field)}")
        rate = v.get("avg_frame_rate", "0/0")
        try:
            n, d = map(int, rate.split("/"))
            fps = n / d
            if not math.isfinite(fps) or abs(fps - 30) > 0.01:
                errors.append(f"expected 30fps, got {rate}")
        except (ValueError, ZeroDivisionError):
            errors.append(f"invalid frame rate: {rate}")
    if audio and audio[0].get("codec_name") != "aac":
        errors.append("audio codec must be AAC")
    duration = float(probe.get("format", {}).get("duration") or 0)
    if not 1 <= duration <= 180:
        errors.append(f"duration outside 1-180 seconds: {duration}")
    loudness = None
    if audio:
        _, stderr = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path),
                         "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                         "-f", "null", "-"])
        matches = re.findall(r'\{\s*"input_i".*?\}', stderr, re.S)
        if matches:
            loudness = json.loads(matches[-1])
            try:
                i = float(loudness["input_i"])
                tp = float(loudness["input_tp"])
                if not (-20 <= i <= -12):
                    errors.append(f"integrated loudness {i} LUFS outside -20..-12")
                if tp > -1.0:
                    errors.append(f"true peak {tp} dBTP above -1.0")
            except (ValueError, KeyError):
                errors.append("invalid loudness measurement")
        else:
            errors.append("loudness measurement unavailable")
    return {"technical_pass": not errors, "errors": errors, "duration_s": duration,
            "loudness": loudness, "editorial_approved": False,
            "manual_review_required": ["source accuracy", "science diagram",
                                      "caption legibility", "safe zones",
                                      "mobile preview", "listening review"]}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("--json-out", type=Path)
    args = p.parse_args()
    try:
        if not args.video.is_file():
            raise FileNotFoundError(args.video)
        report = check(args.video)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
        report = {"technical_pass": False, "errors": [str(e)],
                  "editorial_approved": False}
    rendered = json.dumps(report, indent=2)
    print(rendered)
    if args.json_out:
        args.json_out.write_text(rendered + "\n")
    raise SystemExit(0 if report["technical_pass"] else 1)

if __name__ == "__main__":
    main()
