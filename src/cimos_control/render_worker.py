from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .render_contract import RenderEvidence, RenderJob


_CHANNEL_DEFAULTS = {
    "DAAS-BUSINESS": {"background": "08111f", "foreground": "ffffff", "accent": "38bdf8"},
    "DAAS-LIVE-MEDIA-GROUP": {"background": "101028", "foreground": "f8fafc", "accent": "a78bfa"},
    "DAAS-ANIMATIONS": {"background": "172554", "foreground": "fefce8", "accent": "facc15"},
    "DAAS-LUXURY": {"background": "120f0a", "foreground": "fff7d6", "accent": "d4af37"},
}


def _hex(value: object, fallback: str) -> str:
    if not isinstance(value, str):
        return fallback
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in cleaned):
        return fallback
    return cleaned.lower()


def _escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
        .replace("\n", " ")
    )


def _visuals(job: RenderJob) -> dict[str, str]:
    defaults = _CHANNEL_DEFAULTS[job.channel_key]
    return {
        "background": _hex(job.visual_profile.get("background"), defaults["background"]),
        "foreground": _hex(job.visual_profile.get("foreground"), defaults["foreground"]),
        "accent": _hex(job.visual_profile.get("accent"), defaults["accent"]),
    }


def build_ffmpeg_command(job: RenderJob, voice_path: Path, output_path: Path) -> list[str]:
    visuals = _visuals(job)
    scene_text = job.script
    if job.scene_manifest:
        candidate = job.scene_manifest[0].get("text")
        if isinstance(candidate, str) and candidate.strip():
            scene_text = candidate.strip()
    text = _escape_drawtext(scene_text[:180])
    vf = (
        "scale=1080:1920,"
        f"drawbox=x=80:y=240:w=920:h=12:color=#{visuals['accent']}:t=fill,"
        "drawtext="
        "fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"text='{text}':fontcolor=#{visuals['foreground']}:fontsize=64:"
        "x=(w-text_w)/2:y=(h-text_h)/2:line_spacing=16"
    )
    return [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"color=c=#{visuals['background']}:s=1080x1920:r=30",
        "-i",
        str(voice_path),
        "-vf",
        vf,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-r",
        "30",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(output_path),
    ]


def parse_ffprobe_json(raw: str, output_path: Path) -> RenderEvidence:
    payload = json.loads(raw)
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(payload.get("format", {}).get("duration") or 0.0)
    return RenderEvidence(
        width=int(video.get("width") or 0),
        height=int(video.get("height") or 0),
        video_codec=str(video.get("codec_name") or ""),
        audio_codec=str(audio.get("codec_name")) if audio else None,
        has_audio=audio is not None,
        duration_seconds=duration,
        file_size=output_path.stat().st_size if output_path.exists() else 0,
        output_path=str(output_path),
    )


def probe_output(path: Path) -> RenderEvidence:
    completed = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return parse_ffprobe_json(completed.stdout, path)


def render_job(job: RenderJob, voice_path: Path, output_path: Path) -> RenderEvidence:
    subprocess.run(build_ffmpeg_command(job, voice_path, output_path), check=True)
    evidence = probe_output(output_path)
    if not evidence.passed:
        raise RuntimeError("render output failed ffprobe QA")
    return evidence
