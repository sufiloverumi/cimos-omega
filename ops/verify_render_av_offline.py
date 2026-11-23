#!/usr/bin/env python3
"""Fail-closed offline media QA for DAAS. No cloud calls, publishing or approval mutation.

Usage: python ops/verify_render_av_offline.py --media video.mp4 --probe probe.json --loudness loudness.json
Probe JSON must be produced by: ffprobe -v error -show_streams -show_format -of json video.mp4
Loudness JSON must be a separately measured ebur128/loudnorm report with numeric input_i/input_tp.
This script does not substitute for editorial, mobile-preview or human listening review.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from fractions import Fraction

def verify(media, probe, loudness):
    failures = []
    streams = probe.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video) != 1 or len(audio) != 1:
        failures.append("requires_exactly_one_video_and_audio_stream")
    if video:
        v = video[0]
        if (v.get("width"), v.get("height")) != (1080, 1920):
            failures.append("invalid_dimensions")
        if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p":
            failures.append("invalid_video_codec_or_pixel_format")
        try:
            if Fraction(str(v.get("sample_aspect_ratio") or "0:1").replace(":", "/")) != 1:
                failures.append("invalid_sample_aspect_ratio")
            if Fraction(v.get("avg_frame_rate", "0/1")) != 30:
                failures.append("invalid_frame_rate")
        except (ValueError, ZeroDivisionError):
            failures.append("invalid_video_rational")
    if audio and audio[0].get("codec_name") != "aac":
        failures.append("invalid_audio_codec")
    # A codec-valid file may still be silent, truncated, or lack a usable timeline.
    try:
        duration = float(probe.get("format", {}).get("duration"))
        if not math.isfinite(duration) or duration <= 0:
            failures.append("invalid_media_duration")
    except (TypeError, ValueError):
        failures.append("missing_media_duration")
    if audio:
        try:
            sample_rate = int(audio[0].get("sample_rate"))
            channels = int(audio[0].get("channels"))
            if sample_rate < 16000 or channels < 1:
                failures.append("invalid_audio_stream_parameters")
        except (TypeError, ValueError):
            failures.append("missing_audio_stream_parameters")
    if not media.is_file() or media.stat().st_size == 0:
        failures.append("missing_or_empty_media")
        digest = None
    else:
        h = hashlib.sha256()
        with media.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        digest = h.hexdigest()
    try:
        integrated = float(loudness["input_i"])
        true_peak = float(loudness["input_tp"])
        if not math.isfinite(integrated) or not (-18 <= integrated <= -12):
            failures.append("integrated_loudness_out_of_policy")
        if not math.isfinite(true_peak) or true_peak > -1:
            failures.append("true_peak_out_of_policy")
    except (KeyError, TypeError, ValueError):
        failures.append("missing_measured_loudness")
    return {
        "media_sha256": digest,
        "technical_gate_pass": not failures,
        "errors": failures,
        "editorial_approved": False,
        "human_listening_approved": False,
        "mobile_preview_approved": False,
        "captions_verified": False,
        "r2_public_bytes_verified": False,
        "publishing_authorized": False,
        "note": "Measured technical gate only; independent editorial, captions, mobile preview, human listening and R2 checks remain mandatory."
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--media", required=True, type=Path)
    p.add_argument("--probe", required=True, type=Path)
    p.add_argument("--loudness", required=True, type=Path)
    a = p.parse_args()
    report = verify(a.media, json.loads(a.probe.read_text()), json.loads(a.loudness.read_text()))
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["technical_gate_pass"] else 2)

if __name__ == "__main__":
    main()
