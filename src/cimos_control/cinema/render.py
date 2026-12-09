"""OMEGA Cinematic renderer: storyboard + per-scene durations -> 1920x1080 30 fps H.264 (video stream).

Frames are drawn in Python and piped raw to one FFmpeg process. Per scene, the static layer (background, chapter
label, settled prop) is cached once, so each frame only redraws the animated figure, the caption and any prop still
in its entrance. Transitions: "cut", "fade" (8-frame crossfade) and "wipe" (accent bar at chapter starts).
"""
from __future__ import annotations

import math
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw

from ..scene_diagrams import font
from .character import STYLES, Figure, blend_pose
from .props import draw_prop

W, H, FPS = 1920, 1080, 30
BG = (247, 244, 238)
PROP_BOX = (760, 110, 1860, 900)
CAPTION_Y = 930
FADE_FRAMES = 8
ENTRANCE_S = 0.9


def caption_chunks(text: str, max_words: int = 7) -> list[str]:
    w = text.split()
    return [" ".join(w[i:i + max_words]) for i in range(0, len(w), max_words)] or [""]


def _caption(d: ImageDraw.ImageDraw, text: str, ink, accent):
    f = font(60, True)          # mobile: >= 12 px tall in a 390-px-wide portrait player
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2
    d.rounded_rectangle([x - 28, CAPTION_Y - 10, x + tw + 28, CAPTION_Y + 82], radius=18, fill=(255, 255, 255), outline=accent, width=4)
    d.text((x, CAPTION_Y), text, font=f, fill=ink)


def _background(style, chapter: str, accent) -> Image.Image:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for gx in range(0, W, 80):                      # subtle paper grid, gives motion a reference
        d.line([gx, 0, gx, H], fill=(238, 234, 226), width=1)
    for gy in range(0, H, 80):
        d.line([0, gy, W, gy], fill=(238, 234, 226), width=1)
    d.rectangle([0, 0, W, 8], fill=accent)
    d.text((40, 26), chapter.upper(), font=font(42, True), fill=accent)
    d.text((W - 40 - d.textlength(style.name, font=font(28, False)), 32), style.name, font=font(28, False), fill=(150, 158, 166))
    return im


def _pose_at(scene: dict, t: float) -> dict:
    poses = scene.get("pose", ["neutral"])
    if poses == ["walk"] or "walk" in poses:
        k = (math.sin(t * 6) + 1) / 2
        return blend_pose("walk_a", "walk_b", k)
    a, b = poses[0], poses[-1]
    return blend_pose(a, b, t / 0.8)


def render(sb: dict, durations: list[float], out_mp4: Path, *, preset: str = "veryfast", crf: int = 21,
           limit_scenes: int | None = None, progress=None) -> dict:
    style = STYLES[sb["channel_key"]]
    fig = Figure(style, scale=1.35)
    ink, accent = style.ink, style.accent
    scenes = sb["scenes"][:limit_scenes] if limit_scenes else sb["scenes"]
    durs = durations[: len(scenes)]
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0, frames, prev_last, cur_chapter = time.time(), 0, None, None
    total_dur = sum(durs)
    elapsed_before = 0.0
    try:
        for si, (sc, dur) in enumerate(zip(scenes, durs)):
            n = max(1, round(dur * FPS))
            new_chapter = sc["chapter"] != cur_chapter
            cur_chapter = sc["chapter"]
            base = _background(style, sc["chapter"], accent)
            settled = None
            chunks = caption_chunks(sc["text"])
            cum = [0]
            for c in chunks:
                cum.append(cum[-1] + len(c.split()))
            trans = sc.get("transition", "wipe" if new_chapter else "fade")
            for fi in range(n):
                t = fi / FPS
                pp = max(0.0, (t - 0.15) / ENTRANCE_S)
                prop = sc.get("prop")
                if prop and pp >= 1 and settled is None:
                    settled = base.copy()
                    draw_prop(ImageDraw.Draw(settled), prop["kind"], PROP_BOX, 1.0, prop, ink, accent)
                if settled is not None:
                    im = settled.copy()
                else:
                    im = base.copy()
                    if prop:
                        draw_prop(ImageDraw.Draw(im), prop["kind"], PROP_BOX, pp, prop, ink, accent)
                d = ImageDraw.Draw(im)
                fig.draw(d, 400, 880, _pose_at(sc, t), expression=sc.get("expression", "smile"),
                         time_s=elapsed_before + t, facing=1, talking=True)
                wi = (fi / n) * cum[-1]
                ci = max(0, min(len(chunks) - 1, next((k for k in range(len(chunks)) if cum[k + 1] > wi), len(chunks) - 1)))
                _caption(d, chunks[ci], ink, accent)
                gp = (elapsed_before + t) / total_dur
                d.rectangle([0, H - 6, W * gp, H], fill=accent)      # progress bar: retention cue + motion
                if trans == "wipe" and fi < 12:
                    x = W * (1 - fi / 12)
                    d.rectangle([x, 0, W, H], fill=accent)
                elif trans == "fade" and prev_last is not None and fi < FADE_FRAMES:
                    im = Image.blend(prev_last, im, (fi + 1) / (FADE_FRAMES + 1))
                proc.stdin.write(im.tobytes())
                frames += 1
                if fi == n - 1:
                    prev_last = im
            elapsed_before += n / FPS
            if progress:
                progress(si + 1, len(scenes))
    finally:
        proc.stdin.close()
        rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFMPEG_EXIT_{rc}")
    wall = time.time() - t0
    return {"frames": frames, "seconds": round(frames / FPS, 2), "render_wall_s": round(wall, 1),
            "fps_achieved": round(frames / wall, 1) if wall else None, "bytes": out_mp4.stat().st_size}


def mux(video: Path, audio: Path, out: Path) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
