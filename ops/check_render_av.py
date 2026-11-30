#!/usr/bin/env python3
"""Read-only technical AV admission gate. Never grants editorial or publishing approval.

Usage: python ops/check_render_av.py /path/to/video.mp4
Requires ffprobe and ffmpeg on PATH. Prints JSON; exit 0 only for passing media.
Captions, mobile-safe-zone preview, sourcing, and human editorial/listening approval
are separate mandatory gates and are NEVER inferred from this result.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

def run(command):
    # Bound external probes: corrupted media must never hang an automated QA worker.
    try:
        return subprocess.run(command, capture_output=True, text=True,
                              check=False, timeout=120)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(command, 124, stdout="", stderr="probe_timeout")

def inspect(path):
    errors = []
    if not path.is_file() or path.stat().st_size == 0:
        return {"technical_pass": False, "errors": ["missing_or_empty_file"],
                "editorial_approved": False, "publish_authorized": False}
    # Record byte identity for reconciliation across R2, Buffer and the durable ledger.
    # A hash identifies bytes; it does not imply source, editorial or publishing approval.
    digest = hashlib.sha256()
    with path.open("rb") as media:
        for chunk in iter(lambda: media.read(1024 * 1024), b""):
            digest.update(chunk)
    media_sha256 = digest.hexdigest()
    probe = run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                 "-of", "json", str(path)])
    if probe.returncode:
        return {"technical_pass": False, "errors": ["ffprobe_failed"],
                "editorial_approved": False, "publish_authorized": False, "media_sha256": media_sha256}
    try:
        info = json.loads(probe.stdout)
    except ValueError:
        return {"technical_pass": False, "errors": ["invalid_ffprobe_json"],
                "editorial_approved": False, "publish_authorized": False, "media_sha256": media_sha256}
    videos = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    audios = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if len(videos) != 1: errors.append("expected_one_video_stream")
    if len(audios) != 1: errors.append("expected_one_audio_stream")
    if videos:
        v = videos[0]
        if v.get("codec_name") != "h264": errors.append("video_must_be_h264")
        if (v.get("width"), v.get("height")) != (1080, 1920):
            errors.append("video_must_be_1080x1920")
        if v.get("sample_aspect_ratio") not in ("1:1", "1/1"):
            errors.append("sar_must_be_1_to_1")
        if v.get("avg_frame_rate") not in ("30/1", "30"):
            errors.append("average_fps_must_be_30")
        # Reject streams whose nominal rate contradicts the measured average.
        # Such files may be variable-frame-rate despite reporting 30 fps on average.
        if v.get("r_frame_rate") not in ("30/1", "30"):
            errors.append("nominal_fps_must_be_30")
        if v.get("field_order", "progressive") not in ("progressive", "unknown"):
            errors.append("video_must_be_progressive")
        if v.get("pix_fmt") != "yuv420p": errors.append("pixel_format_must_be_yuv420p")
        # Rotation metadata can make nominally portrait pixels display sideways.
        rotations = [v.get("tags", {}).get("rotate", "0")]
        rotations += [side.get("rotation", 0) for side in v.get("side_data_list", []) if "rotation" in side]
        try:
            if any(not math.isfinite(float(angle)) or float(angle) % 360 != 0 for angle in rotations):
                errors.append("video_rotation_must_be_zero")
        except (TypeError, ValueError, OverflowError):
            errors.append("video_rotation_invalid")
    if audios and audios[0].get("codec_name") != "aac":
        errors.append("audio_must_be_aac")
    if "mp4" not in info.get("format", {}).get("format_name", "").split(","):
        errors.append("container_must_be_mp4")
    try:
        duration = float(info.get("format", {}).get("duration", 0))
    except (ValueError, TypeError):
        duration = 0
    if not math.isfinite(duration) or not 1 <= duration <= 120: errors.append("duration_outside_1_to_120_seconds")
    # EBU R128 measurement is performed on the actual decoded audio, not metadata.
    loud = run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(path),
                "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                "-f", "null", "-"])
    measurement = {}
    if loud.returncode:
        errors.append("audio_loudness_measurement_failed")
    else:
        match = re.search(r'\{\s*"input_i".*?\}', loud.stderr, re.S)
        if not match:
            errors.append("audio_loudness_measurement_missing")
        else:
            try:
                raw = json.loads(match.group(0))
                measurement = {k: float(raw[k]) for k in ("input_i", "input_tp")}
                if not all(math.isfinite(value) for value in measurement.values()):
                    errors.append("audio_loudness_measurement_nonfinite")
                if not -18 <= measurement["input_i"] <= -12:
                    errors.append("integrated_loudness_outside_minus18_to_minus12_lufs")
                if measurement["input_tp"] > -1:
                    errors.append("true_peak_above_minus1_dbtp")
            except (ValueError, KeyError, OverflowError):
                errors.append("audio_loudness_measurement_invalid")
    return {"technical_pass": not errors, "errors": errors,
            "duration_seconds": duration, "loudness": measurement, "media_sha256": media_sha256,
            "captions_verified": False, "safe_zones_verified": False,
            "mobile_preview_verified": False, "editorial_approved": False,
            "publish_authorized": False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mp4", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.mp4)
    except FileNotFoundError:
        result = {"technical_pass": False, "errors": ["ffmpeg_or_ffprobe_missing"],
                  "editorial_approved": False, "publish_authorized": False}
    print(json.dumps(result, indent=2))
    return 0 if result["technical_pass"] else 2

if __name__ == "__main__":
    sys.exit(main())
