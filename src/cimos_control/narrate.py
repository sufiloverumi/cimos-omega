"""Kokoro narration preflight + call into the existing approved voice path (local_media.synthesize_voice).

There is deliberately no fallback voice. If the approved runtime or model files are missing the run stops
with a precise list of what is missing.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from typing import Callable

from .local_media import synthesize_voice

DEFAULT_WORDS = (130, 150)  # same bounds as config/channels/*.json quality


class NarrationUnavailable(RuntimeError):
    pass


def preflight(env: dict | None = None) -> list[str]:
    env = os.environ if env is None else env
    missing = []
    for var, default in (("CIMOS_KOKORO_MODEL_PATH", "kokoro-v1.0.onnx"), ("CIMOS_KOKORO_VOICES_PATH", "voices-v1.0.bin")):
        if not Path(env.get(var, default)).is_file():
            missing.append(f"{var} file not found: {env.get(var, default)}")
    for mod in ("kokoro_onnx", "soundfile"):
        if importlib.util.find_spec(mod) is None:
            missing.append(f"python module not installed: {mod}")
    return missing


def word_bounds(channel_key: str, config_dir: Path = Path("config/channels")) -> tuple[int, int]:
    f = config_dir / (channel_key.lower() + ".json")
    if f.is_file():
        q = json.loads(f.read_text()).get("quality", {})
        return int(q.get("script_words_min", DEFAULT_WORDS[0])), int(q.get("script_words_max", DEFAULT_WORDS[1]))
    return DEFAULT_WORDS


def narrate(script: str, out_wav: Path, channel_key: str, *, synth: Callable[[str, Path, str], None] = synthesize_voice,
            check: Callable[[], list[str]] = preflight, config_dir: Path = Path("config/channels"),
            words: tuple[int, int] | None = None) -> dict:
    lo, hi = words or word_bounds(channel_key, config_dir)   # words: a non-standard duration profile (duration_profile)
    words = len(script.split())
    if not lo <= words <= hi:
        raise ValueError(f"SCRIPT_WORD_COUNT {words} outside {lo}-{hi} for {channel_key}")
    missing = check()
    if missing:
        raise NarrationUnavailable("KOKORO_NOT_READY: " + "; ".join(missing))
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    synth(script, out_wav, channel_key)
    if not out_wav.is_file() or out_wav.stat().st_size == 0:
        raise RuntimeError("NARRATION_OUTPUT_MISSING")
    return {"words": words, "wav": str(out_wav)}
