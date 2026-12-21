from __future__ import annotations

import hashlib
import json
import math
import os
import re
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .spoken import spoken_form
from .word_captions import timings_path


_CHANNEL_BASE = {
    "DAAS-BUSINESS": (18, 42, 77),
    "DAAS-LIVE-MEDIA-GROUP": (55, 25, 110),
    "DAAS-ANIMATIONS": (76, 35, 140),
    "DAAS-LUXURY": (66, 45, 25),
    "DAAS-CLIPS": (8, 78, 118),
    "DAAS-STORIES": (42, 38, 115),
    "DAAS-VLOGS": (19, 83, 91),
    "DAAS-TECH": (14, 24, 42),
    "DAAS-PODCAST": (55, 55, 66),
    "DAAS-FINANCE": (18, 83, 48),
    "DAAS-SIDEHUSTLES": (120, 47, 18),
    "DAAS-REVIEWS": (30, 64, 125),
    "DAAS-FACTS": (15, 112, 103),
    "DAAS-LIVE": (116, 30, 30),
    "DAAS-REACTS": (106, 30, 112),
}


def is_local_generated_uri(value: object) -> bool:
    return isinstance(value, str) and value.startswith("localgen://")


def _clamp(value: int) -> int:
    return max(0, min(255, value))


def scene_palette(channel_key: str, visual_intent: str, index: int) -> tuple[tuple[int, int, int], ...]:
    base = _CHANNEL_BASE.get(channel_key, (28, 38, 58))
    digest = hashlib.sha256(f"{channel_key}|{visual_intent}|{index}".encode()).digest()
    shift = tuple((digest[i] % 55) - 27 for i in range(3))
    primary = tuple(_clamp(base[i] + shift[i]) for i in range(3))
    accent = tuple(_clamp(220 - base[i] // 3 + digest[i + 3] % 25) for i in range(3))
    secondary = tuple(_clamp((base[i] + accent[i]) // 2 + digest[i + 6] % 18) for i in range(3))
    return primary, accent, secondary


def synthesize_bgm_command(output_path: Path, duration_seconds: float, channel_key: str) -> list[str]:
    digest = hashlib.sha256(channel_key.encode()).digest()
    root = 82 + digest[0] % 70
    fifth = int(root * 1.5)
    return [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency={root}:duration={duration_seconds:.3f}:sample_rate=44100",
        "-f", "lavfi", "-i", f"sine=frequency={fifth}:duration={duration_seconds:.3f}:sample_rate=44100",
        "-filter_complex",
        f"[0:a]volume=0.055,tremolo=f=0.18:d=0.25[a0];[1:a]volume=0.025,tremolo=f=0.11:d=0.18[a1];"
        f"[a0][a1]amix=inputs=2:duration=longest,lowpass=f=1800,afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.0,duration_seconds-1.5):.3f}:d=1.5[a]",
        "-map", "[a]", "-c:a", "pcm_s16le", str(output_path),
    ]


def synthesize_sfx_command(output_path: Path, cue: str) -> list[str]:
    digest = hashlib.sha256(cue.encode()).digest()
    freq = 280 + digest[0] * 3
    duration = 0.22 + (digest[1] % 28) / 100.0
    return [
        "ffmpeg", "-y", "-f", "lavfi", "-i",
        f"sine=frequency={freq}:duration={duration:.3f}:sample_rate=44100",
        "-af", "volume=0.22,afade=t=out:st=0.08:d=0.30",
        "-c:a", "pcm_s16le", str(output_path),
    ]


def build_voice_segments(script: str, channel_key: str) -> list[tuple[str, int, int]]:
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", script.strip()) if part.strip()]
    if not sentences:
        sentences = [script.strip()]
    digest = hashlib.sha256(channel_key.encode()).digest()
    base_pitch = 49 + digest[0] % 5
    base_speed = 147 + digest[1] % 6
    pitch_pattern = (0, 18, -18, 13, -12, 22, -20)
    speed_pattern = (0, 13, -10, 9, -7, 15, -12)
    segments: list[tuple[str, int, int]] = []
    for index, sentence in enumerate(sentences):
        punctuation_pitch = 5 if sentence.endswith("?") else (3 if sentence.endswith("!") else 0)
        punctuation_speed = -5 if sentence.endswith(("?", "!")) else 0
        pitch = max(30, min(75, base_pitch + pitch_pattern[index % len(pitch_pattern)] + punctuation_pitch))
        speed = max(125, min(180, base_speed + speed_pattern[index % len(speed_pattern)] + punctuation_speed))
        segments.append((sentence, pitch, speed))
    return segments


_KOKORO_CACHE: dict = {}


def _kokoro(model_path: Path, voices_path: Path):
    """Load the ~300 MB model once per process (a 12-video batch used to reload it for every video)."""
    from kokoro_onnx import Kokoro
    key = (str(model_path), str(voices_path))
    if key not in _KOKORO_CACHE:
        _KOKORO_CACHE.clear()
        _KOKORO_CACHE[key] = Kokoro(*key)
    return _KOKORO_CACHE[key]


# Explicit per-channel voices. Five keep the voice the old hash rule gave them (unchanged sound). MONEY-SYSTEMS moves off
# af_nicole: a slow, whispered voice that read a 134-word script in 94 s (82.5 s even at the 1.10 speed cap) in run
# 46727097411, so The Money Systems could never pass the 50-60 s gate. af_heart is Kokoro's reference American voice.
VOICE_BY_CHANNEL = {"DAAS-LUXURY": "am_adam", "DAAS-TECH": "am_adam", "DAAS-FINANCE": "af_sky",
                    "DAAS-BUSINESS": "af_sarah", "MONEY-SYSTEMS": "af_heart", "DAAS-FACTS": "am_adam"}
SLOW_VOICES = {"af_nicole"}


def voice_for(channel_key: str) -> str:
    if channel_key in VOICE_BY_CHANNEL:
        return VOICE_BY_CHANNEL[channel_key]
    voices = ("af_sarah", "af_sky", "am_adam", "af_heart")            # unknown channel: deterministic, never a slow voice
    return voices[hashlib.sha256(channel_key.encode()).digest()[0] % len(voices)]


def _save_timings(script: str, kokoro: Any, spoken: list, wav: Path) -> None:
    """When each phoneme is spoken, next to the narration (word_captions reads it). Evidence only: it never fails a narration."""
    path = timings_path(wav)
    path.unlink(missing_ok=True)               # a re-narration must not keep the timings of the first take
    try:
        if spoken:
            words = [[w, kokoro.tokenizer.phonemize(spoken_form(w), "en-us")] for w in script.split()]
            path.write_text(json.dumps({"words": words, "phonemes": [[t.phoneme, round(t.start, 4), round(t.end, 4)] for t in spoken]}))
    except Exception:  # noqa: BLE001
        path.unlink(missing_ok=True)


def synthesize_voice(script: str, output_path: Path, channel_key: str) -> None:
    """Synthesize local production narration with Kokoro only.

    This path intentionally has no eSpeak fallback: an unavailable neural runtime
    must fail the producer before an uncertifiable asset is rendered.
    """
    model_path = Path(os.environ.get("CIMOS_KOKORO_MODEL_PATH", "kokoro-v1.0.onnx"))
    voices_path = Path(os.environ.get("CIMOS_KOKORO_VOICES_PATH", "voices-v1.0.bin"))
    if not model_path.is_file() or not voices_path.is_file():
        raise RuntimeError("approved Kokoro model assets are required for local production voice")

    try:
        import soundfile as sf
        from kokoro_onnx import Kokoro
    except ImportError as exc:
        raise RuntimeError("approved Kokoro runtime is required for local production voice") from exc

    voice = voice_for(channel_key)
    speed = float(os.environ.get("CIMOS_KOKORO_SPEED", "0.92"))   # default unchanged; raise toward 1.0 if narration overruns the 60 s gate
    if not 0.8 <= speed <= 1.1:
        raise RuntimeError("CIMOS_KOKORO_SPEED must be between 0.8 and 1.1")
    text, kokoro = spoken_form(script), _kokoro(model_path, voices_path)
    if hasattr(kokoro, "create_timed"):        # create() is create_timed() without the timings: the audio is the same
        samples, rate, spoken = kokoro.create_timed(text, voice=voice, speed=speed, lang="en-us")
        _save_timings(script, kokoro, spoken, output_path)
    else:
        samples, rate = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    raw = output_path.parent / f"{output_path.stem}-kokoro-raw.wav"
    sf.write(raw, samples, rate)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw),
        "-af", "highpass=f=70,lowpass=f=9000,dynaudnorm=f=180:g=7:p=0.82,alimiter=limit=0.92",
        "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(output_path),
    ], check=True)

def _gradient_image(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    width, height = size
    image = Image.new("RGB", size)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line((0, y, width, y), fill=color)
    return image


def _draw_semantic_scene(draw: ImageDraw.ImageDraw, intent: str, palette: tuple[tuple[int, int, int], ...], digest: bytes) -> None:
    p, a, s = palette
    text = intent.lower()
    if any(word in text for word in ("robot", "machine", "device")):
        cx, cy = 540, 920
        draw.rounded_rectangle((cx-190, cy-250, cx+190, cy+210), radius=55, fill=s, outline=a, width=16)
        draw.ellipse((cx-105, cy-105, cx-45, cy-45), fill=a)
        draw.ellipse((cx+45, cy-105, cx+105, cy-45), fill=a)
        draw.line((cx-250, cy-40, cx-390, cy+120), fill=a, width=28)
        draw.line((cx+250, cy-40, cx+390, cy+120), fill=a, width=28)
    elif any(word in text for word in ("city", "skyline", "street", "building")):
        for i in range(8):
            x = 45 + i * 132
            h = 260 + (digest[i] % 7) * 80
            draw.rectangle((x, 1500-h, x+92, 1500), fill=s if i % 2 else a)
            for wy in range(1500-h+35, 1470, 75):
                draw.rectangle((x+22, wy, x+38, wy+24), fill=p)
    elif any(word in text for word in ("chart", "profit", "finance", "ratio", "growth", "dashboard")):
        draw.line((140, 1480, 140, 560), fill=a, width=18)
        draw.line((140, 1480, 940, 1480), fill=a, width=18)
        points = []
        for i in range(6):
            x = 180 + i * 140
            y = 1320 - i * 115 - digest[i] % 100
            points.append((x, y))
            draw.ellipse((x-18, y-18, x+18, y+18), fill=s)
        draw.line(points, fill=s, width=26, joint="curve")
    elif any(word in text for word in ("inbox", "ticket", "support", "request", "queue", "workflow", "task")):
        for i in range(5):
            x = 150 + (i % 2) * 410
            y = 500 + i * 190
            draw.rounded_rectangle((x, y, x+360, y+130), radius=30, fill=s if i % 2 else a)
            draw.line((x+55, y+48, x+300, y+48), fill=p, width=16)
            draw.line((x+55, y+82, x+240, y+82), fill=p, width=12)
        draw.line((520, 540, 520, 1390), fill=a, width=14)
    elif any(word in text for word in ("luxury", "premium", "jewelry", "watch", "car", "design")):
        draw.ellipse((220, 540, 860, 1180), fill=s, outline=a, width=18)
        draw.polygon([(540, 430), (760, 820), (540, 1270), (320, 820)], fill=p, outline=a)
        draw.ellipse((340, 1320, 740, 1470), fill=a)
    elif any(word in text for word in ("network", "circuit", "ai", "data", "tech", "software")):
        nodes = [(180,700),(520,520),(860,760),(330,1050),(720,1160),(520,1450)]
        for left, right in zip(nodes, nodes[1:]):
            draw.line((*left, *right), fill=s, width=18)
        for x,y in nodes:
            r = 48 + digest[(x+y) % len(digest)] % 28
            draw.ellipse((x-r,y-r,x+r,y+r), fill=a, outline=s, width=10)
    else:
        for i in range(7):
            x = 120 + (digest[i] % 760)
            y = 380 + (digest[i+7] % 1100)
            r = 55 + digest[i+14] % 150
            if i % 2:
                draw.ellipse((x-r,y-r,x+r,y+r), fill=s)
            else:
                draw.rounded_rectangle((x-r,y-r,x+r,y+r), radius=max(18,r//3), fill=a)
        draw.line((100, 1550, 980, 420), fill=s, width=20)


def generate_scene_image(channel_key: str, visual_intent: str, index: int, output_path: Path) -> None:
    palette = scene_palette(channel_key, visual_intent, index)
    p, a, s = palette
    bottom = tuple(max(0, c // 3) for c in p)
    image = _gradient_image((1080, 1920), p, bottom)
    draw = ImageDraw.Draw(image)
    digest = hashlib.sha256(f"{channel_key}|{visual_intent}|{index}".encode()).digest()
    _draw_semantic_scene(draw, visual_intent, palette, digest)
    draw.rectangle((55, 100, 1025, 1820), outline=tuple(min(255, c + 25) for c in s), width=5)
    for i in range(4):
        x = 85 + i * 265 + digest[i] % 55
        draw.line((x, 120, x-100, 1800), fill=tuple(max(0, c-35) for c in a), width=3)
    image.save(output_path, format="PNG", optimize=True)


def run_synthesis_command(command: list[str]) -> None:
    subprocess.run(command, check=True)
