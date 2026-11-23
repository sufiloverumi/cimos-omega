#!/usr/bin/env python3
"""Offline technical AV gate for DAAS Shorts. No cloud, network or publishing.

Consume ffprobe -v error -show_streams -show_format -of json output.
Human listening, caption readability, visual rights and editorial approval remain
separate mandatory gates. Never infer those approvals from this report.
"""
import argparse
import json
import math
from pathlib import Path

EXPECTED_CHANNELS = frozenset((
    "DAAS-Luxury", "DAAS-Tech", "DAAS-Finance",
    "DAAS-Business", "The Money Systems", "DAAS-Facts",
))

def _rate(value):
    try:
        numerator, denominator = str(value).replace(":", "/").split("/")
        a, b = int(numerator), int(denominator)
        return a / b if b else None
    except (TypeError, ValueError):
        return None

def check(probe, channel, *, expected_content_id=None):
    """Return explicit pass/fail findings; never mark editorial approval."""
    issues = []
    if channel not in EXPECTED_CHANNELS:
        issues.append("channel_not_authorized")
    if not isinstance(probe, dict) or not isinstance(probe.get("streams"), list):
        return {"technical_pass": False, "issues": issues + ["invalid_ffprobe_json"],
                "editorial_approved": False, "listening_approved": False,
                "publication_authorized": False}
    streams = probe["streams"]
    videos = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"]
    audios = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"]
    if len(videos) != 1:
        issues.append("expected_exactly_one_video_stream")
    if len(audios) != 1:
        issues.append("expected_exactly_one_audio_stream")
    if len(videos) == 1:
        v = videos[0]
        if v.get("codec_name") != "h264":
            issues.append("video_codec_not_h264")
        if (v.get("width"), v.get("height")) != (1080, 1920):
            issues.append("resolution_not_1080x1920")
        if _rate(v.get("sample_aspect_ratio")) != 1:
            issues.append("sar_not_1_to_1")
        if _rate(v.get("avg_frame_rate")) != 30 or _rate(v.get("r_frame_rate")) != 30:
            issues.append("frame_rate_not_constant_30")
        if v.get("pix_fmt") != "yuv420p":
            issues.append("pixel_format_not_yuv420p")
    if len(audios) == 1:
        a = audios[0]
        if a.get("codec_name") != "aac":
            issues.append("audio_codec_not_aac")
        if a.get("sample_rate") not in ("44100", "48000"):
            issues.append("unexpected_audio_sample_rate")
    fmt = probe.get("format", {})
    try:
        duration = float(fmt.get("duration"))
        if not math.isfinite(duration) or not 0 < duration <= 180:
            issues.append("invalid_shorts_duration")
    except (TypeError, ValueError, AttributeError):
        issues.append("missing_duration")
    # ffprobe alone cannot verify loudness, subtitles, mobile preview,
    # licensed visuals, audio intelligibility, content identity, or source quality.
    return {"technical_pass": not issues, "issues": issues,
            "content_id": expected_content_id, "channel": channel,
            "editorial_approved": False, "listening_approved": False,
            "captions_verified": False, "loudness_verified": False,
            "mobile_preview_verified": False, "visual_rights_verified": False,
            "publication_authorized": False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", required=True)
    parser.add_argument("--channel", required=True)
    parser.add_argument("--content-id", required=True)
    args = parser.parse_args()
    print(json.dumps(check(json.loads(Path(args.probe).read_text()),
                           args.channel, expected_content_id=args.content_id), indent=2))

if __name__ == "__main__":
    main()
