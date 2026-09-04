from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .render_contract import RenderEvidence, RenderJob

_CHANNEL_DEFAULTS = {
    "DAAS-BUSINESS": {"background": "102060", "foreground": "ffffff", "accent": "22d3ee", "accent2": "a78bfa"},
    "DAAS-LIVE-MEDIA-GROUP": {"background": "3b1b78", "foreground": "ffffff", "accent": "f472b6", "accent2": "22d3ee"},
    "DAAS-ANIMATIONS": {"background": "5b21b6", "foreground": "fffdf5", "accent": "22d3ee", "accent2": "facc15"},
    "DAAS-LUXURY": {"background": "5b3215", "foreground": "fff7d6", "accent": "f59e0b", "accent2": "f5d76e"},
    "DAAS-CLIPS": {"background": "075985", "foreground": "f8fafc", "accent": "22d3ee", "accent2": "fb7185"},
    "DAAS-STORIES": {"background": "312e81", "foreground": "f8fafc", "accent": "c084fc", "accent2": "38bdf8"},
    "DAAS-VLOGS": {"background": "164e63", "foreground": "f8fafc", "accent": "22d3ee", "accent2": "fb7185"},
    "DAAS-TECH": {"background": "0f172a", "foreground": "f8fafc", "accent": "38bdf8", "accent2": "22c55e"},
    "DAAS-PODCAST": {"background": "3f3f46", "foreground": "fafafa", "accent": "a78bfa", "accent2": "f472b6"},
    "DAAS-FINANCE": {"background": "14532d", "foreground": "f0fdf4", "accent": "22c55e", "accent2": "facc15"},
    "DAAS-SIDEHUSTLES": {"background": "7c2d12", "foreground": "fff7ed", "accent": "fb923c", "accent2": "facc15"},
    "DAAS-REVIEWS": {"background": "1e3a8a", "foreground": "eff6ff", "accent": "60a5fa", "accent2": "fbbf24"},
    "DAAS-FACTS": {"background": "0f766e", "foreground": "f0fdfa", "accent": "2dd4bf", "accent2": "facc15"},
    "DAAS-LIVE": {"background": "7f1d1d", "foreground": "fef2f2", "accent": "fb7185", "accent2": "facc15"},
    "DAAS-REACTS": {"background": "701a75", "foreground": "fdf4ff", "accent": "e879f9", "accent2": "22d3ee"},
    "SIGNAL-FILES": {"background": "3b176b", "foreground": "f8fafc", "accent": "8b5cf6", "accent2": "22d3ee"},
}


def _hex(value: object, fallback: str) -> str:
    if not isinstance(value, str):
        return fallback
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in cleaned):
        return fallback
    return cleaned.lower()


def _escape_drawtext(text: str) -> str:
    normalized = text.replace("'", "’")
    return normalized.replace("\\", "\\\\").replace(":", "\\:").replace("%", "\\%").replace("\n", " ")


def _visuals(job: RenderJob) -> dict[str, str]:
    defaults = _CHANNEL_DEFAULTS[job.channel_key]
    return {
        "background": _hex(job.visual_profile.get("background"), defaults["background"]),
        "foreground": _hex(job.visual_profile.get("foreground"), defaults["foreground"]),
        "accent": _hex(job.visual_profile.get("accent"), defaults["accent"]),
        "accent2": _hex(job.visual_profile.get("accent2"), defaults["accent2"]),
    }


def _scene_texts(job: RenderJob) -> list[str]:
    texts = []
    for item in job.scene_manifest[:14]:
        value = item.get("text")
        if isinstance(value, str) and value.strip():
            texts.append(value.strip()[:120])
    if not texts:
        sentences = [part.strip() for part in job.script.replace("!", ".").replace("?", ".").split(".") if part.strip()]
        texts = sentences[:10] or [job.script[:120]]
    return texts


def build_ffmpeg_command(job: RenderJob, voice_path: Path, output_path: Path) -> list[str]:
    """Build the approved V5 full-canvas, multi-scene, zero-credit 60-second Shorts render."""
    visuals = _visuals(job)
    texts = _scene_texts(job)
    count = len(texts)
    target_seconds = 60.0
    transition = 0.30
    scene_seconds = (target_seconds + transition * (count - 1)) / count

    command: list[str] = ["ffmpeg", "-y"]
    for index in range(count):
        color = visuals["background"] if index % 2 == 0 else visuals["accent"]
        command += ["-f", "lavfi", "-t", f"{scene_seconds:.3f}", "-i", f"color=c=#{color}:s=1080x1920:r=30"]
    command += ["-i", str(voice_path)]

    filters: list[str] = []
    for index, text in enumerate(texts):
        primary = visuals["accent"] if index % 2 == 0 else visuals["accent2"]
        escaped = _escape_drawtext(text)
        filters.append(
            f"[{index}:v]"
            f"drawbox=x='80+40*sin(t*1.4)':y='300+35*cos(t)':w=300:h=300:color=#{primary}@0.28:t=fill,"
            f"drawbox=x='700+35*cos(t*1.1)':y='620+50*sin(t)':w=220:h=220:color=#{visuals['accent2']}@0.24:t=fill,"
            "drawbox=x=110:y=120:w=860:h=14:color=white@0.22:t=fill,"
            f"drawbox=x=110:y=120:w={max(86, int(860 * (index + 1) / count))}:h=14:color=#{primary}:t=fill,"
            "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            f"text='{escaped}':fontcolor=#{visuals['foreground']}:fontsize=62:"
            "x=(w-text_w)/2:y=1180:line_spacing=14,"
            "zoompan=z='min(zoom+0.0012,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30"
            f"[s{index}]"
        )

    previous = "[s0]"
    offset = scene_seconds - transition
    for index in range(1, count):
        out = f"[x{index}]"
        filters.append(f"{previous}[s{index}]xfade=transition=fade:duration={transition}:offset={offset:.3f}{out}")
        previous = out
        offset += scene_seconds - transition
    filters.append(f"{previous}format=yuv420p[vout]")
    filters.append(f"[{count}:a:0]apad=pad_dur=60,atrim=duration=60[aout]")

    command += [
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-t", "60", "-movflags", "+faststart", str(output_path),
    ]
    return command


def parse_ffprobe_json(raw: str, output_path: Path) -> RenderEvidence:
    payload = json.loads(raw)
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(payload.get("format", {}).get("duration") or 0.0)
    return RenderEvidence(width=int(video.get("width") or 0), height=int(video.get("height") or 0), video_codec=str(video.get("codec_name") or ""), audio_codec=str(audio.get("codec_name")) if audio else None, has_audio=audio is not None, duration_seconds=duration, file_size=output_path.stat().st_size if output_path.exists() else 0, output_path=str(output_path))


def probe_output(path: Path) -> RenderEvidence:
    completed = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], check=True, capture_output=True, text=True)
    return parse_ffprobe_json(completed.stdout, path)


def render_job(job: RenderJob, voice_path: Path, output_path: Path) -> RenderEvidence:
    subprocess.run(build_ffmpeg_command(job, voice_path, output_path), check=True)
    evidence = probe_output(output_path)
    if not evidence.passed:
        raise RuntimeError("render output failed ffprobe QA")
    return evidence
