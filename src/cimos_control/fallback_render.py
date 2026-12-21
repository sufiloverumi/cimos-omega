"""Minimal fallback renderer: scene PNGs (existing generator) + approved voice file -> 9:16 MP4.

It never synthesizes voice (production voice is Kokoro-only by policy); the caller supplies an
approved narration WAV. Output is HOLD for editorial review, never auto-approved.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .local_media import generate_scene_image
from .scene_diagrams import CAPTION_TOP, render_diagram

FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf")
SAFE_X, SAFE_TOP, SAFE_BOTTOM = 90, 420, 1500  # mobile-safe caption zone (px)


def _font(size: int):
    for f in FONTS:
        if Path(f).is_file():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def _ink_w(d: ImageDraw.ImageDraw, text: str, font) -> float:
    """Inked width: the glyph box, which can overhang the advance width (e.g. a leading 'J' has a negative left bearing)."""
    l, _, r, _ = d.textbbox((0, 0), text, font=font)
    return max(r, d.textlength(text, font=font)) - min(l, 0)


def _wrap_px(d: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        cand = (cur + " " + word).strip()
        if cur and _ink_w(d, cand, font) > max_w:
            lines.append(cur); cur = word
        else:
            cur = cand
    return lines + ([cur] if cur else [])


def _caption(out_png: Path, text: str, top: int | None = None) -> bool:
    """Draw the caption on its OWN transparent 1080x1920 layer. It is composited after the zoom/pan, so motion can never push
    it off-frame (it previously did: a 1.25x zoom panning right cropped up to ~216 px from the left edge).
    Lines are wrapped by measured pixel width and centred. Returns True only if every glyph box is inside the safe zone."""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = _font(64)
    max_w = 1080 - 2 * SAFE_X
    lines = _wrap_px(d, text, font, max_w)[:7]
    h = len(lines) * 84
    y = top if top is not None else SAFE_TOP + max(0, (SAFE_BOTTOM - SAFE_TOP - h) // 2)   # diagram scenes: fixed band below the diagram
    d.rectangle((SAFE_X - 20, y - 24, 1080 - SAFE_X + 20, y + h + 8), fill=(0, 0, 0, 255))
    ok = True
    for ln in lines:
        bl, _, br, _ = d.textbbox((0, 0), ln, font=font)
        x = (1080 - (br - bl)) / 2 - bl      # centre the inked box, not the advance width, so overhanging glyphs stay inside
        l, t, r, b = d.textbbox((x, y), ln, font=font)
        ok = ok and l >= SAFE_X and r <= 1080 - SAFE_X and t >= SAFE_TOP and b <= SAFE_BOTTOM
        d.text((x, y), ln, font=font, fill=(255, 255, 255, 255))
        y += 84
    img.save(out_png)
    return ok


def audio_duration(voice: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice)],
                         check=True, capture_output=True, text=True)
    return float(out.stdout.strip())


def render(scenes: list[dict], voice: Path, out: Path, *, channel_key: str, work: Path, preset: str = "veryfast",
           durations: list[float] | None = None, motion: str = "zoom", reveal: bool = True,
           strip: dict | None = None) -> dict:
    """scenes: [{"text": "...", "visual_intent": "..."}]. durations: per-scene seconds aligned to the narration (default: equal split).
    motion: "zoom" (default, unchanged) or "pan" (about 25 % faster to encode, files about 4x smaller; slightly plainer movement).
    reveal: diagram scenes build up one element at a time over the first 60 % of the scene, then hold the full diagram.
    strip: word-level caption frames from word_captions.build, overlaid on the finished picture so they follow the audio clock."""
    if not scenes:
        raise ValueError("NO_SCENES")
    if not voice.is_file():
        raise FileNotFoundError("APPROVED_VOICE_FILE_REQUIRED")
    work.mkdir(parents=True, exist_ok=True)
    total = audio_duration(voice)
    if durations is not None and (len(durations) != len(scenes) or abs(sum(durations) - total) > 0.05 or min(durations) <= 0):
        raise ValueError("DURATIONS_MUST_MATCH_SCENES_AND_AUDIO_LENGTH")
    durs = durations or [total / len(scenes)] * len(scenes)
    if motion not in ("zoom", "pan"):
        raise ValueError("MOTION_MUST_BE_ZOOM_OR_PAN")
    cmd = ["ffmpeg", "-v", "error", "-y"]
    chains = []
    n_in = 0
    safe = True
    for i, sc in enumerate(scenes):
        png, cap = work / f"scene{i}.png", work / f"scene{i}.caption.png"
        diagram = bool(sc.get("visual"))
        if diagram:   # topic-specific explanatory diagram drawn from the job's own data
            pngs = render_diagram(channel_key, sc["visual"], i, len(scenes), png, sc.get("visual_intent", ""), stages=reveal)
        else:
            generate_scene_image(channel_key, sc["visual_intent"], i, png); pngs = [png]
        safe = _caption(cap, sc["text"], CAPTION_TOP if diagram else None) and safe
        per = durs[i]; frames = max(2, round(per * 30))
        # build-up: stage k shows for an equal share of the first 60 % of the scene, the full diagram holds the rest
        step = round(per * 30 * 0.6 / len(pngs)) if len(pngs) > 1 else 0
        lens = [step] * (len(pngs) - 1) + [frames - step * (len(pngs) - 1)]
        first = n_in
        for img, nf in zip(pngs, lens):
            cmd += ["-loop", "1", "-framerate", "30", "-t", f"{nf / 30:.4f}", "-i", str(img)]
        cmd += ["-i", str(cap)]   # caption: ONE decoded frame, held by overlay (eof_action=repeat); no per-frame PNG decode
        ov = first + len(pngs); n_in = ov + 1
        if len(pngs) > 1:
            src = "".join(f"[{first + k}:v]" for k in range(len(pngs))) + f"concat=n={len(pngs)}:v=1:a=0[b{i}];[b{i}]"
        else:
            src = f"[{first}:v]"
        if diagram:            # gentle CENTRED push-in (1.00 -> 1.08): stays inside the 90 px margins, so nothing is cropped
            move = f"{src}zoompan=z='1+0.08*on/{frames}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s=1080x1920:fps=30,setsar=1[m{i}]"
        elif motion == "zoom":   # slow zoom keeps every scene in motion so freeze detection passes
            move = f"{src}zoompan=z='1+0.25*on/{frames}':x='(iw-iw/zoom)*on/{frames}':y='(ih-ih/zoom)/2':d=1:s=1080x1920:fps=30,setsar=1[m{i}]"
        else:                  # pre-scale once, then a cheap crop pan (no per-frame resampling)
            move = f"{src}scale=1296:2304:flags=bilinear,crop=1080:1920:x='(iw-1080)*t/{per:.3f}':y='(ih-1920)/2',setsar=1,fps=30[m{i}]"
        chains.append(move + f";[m{i}][{ov}:v]overlay=0:0:eof_action=repeat,setsar=1[v{i}]")   # caption above the motion, never moved
    cmd += ["-i", str(voice)]
    voice_in = n_in
    graph = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(len(scenes))) + f"concat=n={len(scenes)}:v=1:a=0" + ("[pic]" if strip else "[v]")
    if strip:
        cmd += ["-framerate", "30", "-i", strip["pattern"]]
        graph += f";[pic][{voice_in + 1}:v]overlay=0:{strip['top']}:eof_action=pass,format=yuv420p[v]"
    cmd += ["-filter_complex", graph, "-map", "[v]", "-map", f"{voice_in}:a", "-r", "30", "-c:v", "libx264", "-preset", preset,
            "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return {"output": str(out), "scenes": len(scenes), "target_duration_s": round(total, 2), "scene_seconds": [round(d, 2) for d in durs], "motion": motion,
            "status": "HOLD_EDITORIAL_REVIEW_REQUIRED", "caption_safe_zone": "PASS" if safe else "FAIL"}
