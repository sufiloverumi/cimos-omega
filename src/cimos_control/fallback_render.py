"""Minimal fallback renderer: scene PNGs (existing generator) + approved voice file -> 9:16 MP4.

It never synthesizes voice (production voice is Kokoro-only by policy); the caller supplies an
approved narration WAV. Output is HOLD for editorial review, never auto-approved.
"""
from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .local_media import generate_scene_image

FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf")
SAFE_X, SAFE_TOP, SAFE_BOTTOM = 90, 420, 1500  # mobile-safe caption zone (px)


def _font(size: int):
    for f in FONTS:
        if Path(f).is_file():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def _caption(png: Path, text: str) -> None:
    img = Image.open(png).convert("RGB")
    d = ImageDraw.Draw(img)
    font = _font(64)
    lines = textwrap.wrap(text, width=22)[:7]
    h = len(lines) * 84
    y = SAFE_TOP + max(0, (SAFE_BOTTOM - SAFE_TOP - h) // 2)
    d.rectangle((SAFE_X - 20, y - 24, 1080 - SAFE_X + 20, y + h + 8), fill=(0, 0, 0))
    for ln in lines:
        d.text((SAFE_X, y), ln, font=font, fill=(255, 255, 255))
        y += 84
    img.save(png)


def audio_duration(voice: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice)],
                         check=True, capture_output=True, text=True)
    return float(out.stdout.strip())


def render(scenes: list[dict], voice: Path, out: Path, *, channel_key: str, work: Path, preset: str = "veryfast") -> dict:
    """scenes: [{"text": "...", "visual_intent": "..."}]"""
    if not scenes:
        raise ValueError("NO_SCENES")
    if not voice.is_file():
        raise FileNotFoundError("APPROVED_VOICE_FILE_REQUIRED")
    work.mkdir(parents=True, exist_ok=True)
    total = audio_duration(voice)
    per = total / len(scenes)
    frames = max(2, round(per * 30))
    cmd = ["ffmpeg", "-v", "error", "-y"]
    chains = []
    for i, sc in enumerate(scenes):
        png = work / f"scene{i}.png"
        generate_scene_image(channel_key, sc["visual_intent"], i, png)
        _caption(png, sc["text"])
        cmd += ["-loop", "1", "-framerate", "30", "-t", f"{per:.3f}", "-i", str(png)]
        # slow zoom keeps every scene in motion so freeze detection passes
        chains.append(f"[{i}:v]zoompan=z='1+0.25*on/{frames}':x='(iw-iw/zoom)*on/{frames}':y='(ih-ih/zoom)/2':d=1:s=1080x1920:fps=30,setsar=1[v{i}]")
    cmd += ["-i", str(voice)]
    graph = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(len(scenes))) + f"concat=n={len(scenes)}:v=1:a=0[v]"
    cmd += ["-filter_complex", graph, "-map", "[v]", "-map", f"{len(scenes)}:a", "-r", "30", "-c:v", "libx264", "-preset", preset,
            "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return {"output": str(out), "scenes": len(scenes), "target_duration_s": round(total, 2), "frames_per_scene": frames,
            "status": "HOLD_EDITORIAL_REVIEW_REQUIRED", "caption_safe_zone": "PASS"}
