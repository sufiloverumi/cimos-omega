"""Soundtrack for the animated Shorts: an original beat, bass, chords and melody per channel plus soft sound effects, ducked
under the narration. Everything is synthesized here (no samples, loops or third-party recordings).

Owner directive 2026-12-21: music on every video, at a level people can hear, at a relaxed tempo. Target gap 11 LU under the
narration (integrated loudness); refused below MIN_GAP_LU so music can never cover the message."""
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import numpy as np

from .music_bed import MOODS, _loudness, _seed, write_wav

GENERATOR = "omega-motion-audio/1"
SR = 48000
BPM = {"DAAS-LUXURY": 70, "DAAS-TECH": 76, "DAAS-FINANCE": 70, "DAAS-BUSINESS": 78, "MONEY-SYSTEMS": 72, "DAAS-FACTS": 68}
TARGET_GAP_LU, MIN_GAP_LU = 11.5, 9.0
DUCK = "sidechaincompress=threshold=0.03:ratio=2.5:attack=20:release=300"


def _env(q, a, z):
    return np.minimum(1, q / a) * np.exp(-q * z)


def _pluck(f, d=1.8):
    q = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * q) + .45 * np.sin(4 * np.pi * f * q) * np.exp(-q * 5) + .18 * np.sin(6 * np.pi * f * q) * np.exp(-q * 9)) * _env(q, .004, 3.6)


def _add(b, t, w, v, pan=0.0):
    i = int(t * SR); n = min(len(w), len(b) - i)
    if n > 0 and i >= 0:
        b[i:i + n, 0] += w[:n] * v * (1 - max(0, pan)); b[i:i + n, 1] += w[:n] * v * (1 + min(0, pan))


def compose(channel_key: str, seconds: float, seed: str) -> np.ndarray:
    mood, beat, rng = MOODS[channel_key], 60 / BPM[channel_key], np.random.default_rng(_seed(seed))
    out, bar, rot = np.zeros((int(seconds * SR), 2)), 4 * beat, _seed(seed) % len(mood.progression)
    q = np.arange(int(.32 * SR)) / SR; kick = np.sin(2 * np.pi * (52 * q + 14 * (1 - np.exp(-q * 28)) / 3)) * np.exp(-q * 11)
    q = np.arange(int(.05 * SR)) / SR; hat = np.diff(rng.normal(0, 1, len(q) + 1)) * np.exp(-q * 95); hat /= abs(hat).max()
    q = np.arange(int(.16 * SR)) / SR; snap = np.diff(rng.normal(0, 1, len(q) + 1)) * np.exp(-q * 32); snap /= abs(snap).max()
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    pat = [[0, 2, 4, 3], [0, 3, 2, 4], [2, 0, 3, 1]][_seed(seed + "p") % 3]
    for b in range(int(seconds / bar) + 1):
        c, t = mood.progression[(b + rot) % len(mood.progression)], b * bar
        q = np.arange(int((bar + .5) * SR)) / SR; env = np.minimum(1, q / .25) * np.clip((bar + .5 - q) / .5, 0, 1)
        for k, m in enumerate(c):
            f = hz(m); _add(out, t, (np.sin(2 * np.pi * f * q) + .35 * np.sin(4 * np.pi * f * 1.002 * q) + .15 * np.sin(6 * np.pi * f * q)) * env, .045, (-1) ** k * .3)
        q2 = np.arange(int(1.2 * SR)) / SR; low = min(c); low = low - 12 if low > 50 else low
        _add(out, t, np.tanh(1.8 * np.sin(2 * np.pi * hz(low) * q2)) * np.exp(-q2 * 2.2), .13)
        for s in range(4):
            _add(out, t + s * beat, _pluck(hz(c[pat[s] % len(c)] + 12)), .13, (-1) ** s * .3)
        if b > 0:
            _add(out, t, kick, .32); _add(out, t + 2 * beat, snap, .06)
            for s in range(4):
                _add(out, t + (s + .5) * beat, hat, .035, .3)
    fi, fo = int(.15 * SR), int(1.2 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return out / abs(out).max() * .8


def effects(scenes: list[dict], durations: list[float], seconds: float) -> np.ndarray:
    out, rng = np.zeros((int(seconds * SR), 2)), np.random.default_rng(3)
    n = int(.42 * SR); w = np.convolve(rng.normal(0, 1, n), np.ones(24) / 24, "same") * np.sin(np.linspace(0, np.pi, n)) ** 2; w /= abs(w).max()
    q = np.arange(int(.09 * SR)) / SR; pop = np.sin(2 * np.pi * (520 + 1800 * q) * q) * np.exp(-q * 45)
    t = 0.0
    for i, (d, s) in enumerate(zip(durations, scenes)):
        if i:
            _add(out, t - .12, w, .10)
        v = s["visual"]; k = v["kind"]; m = len(v.get("items") or v.get("steps") or v.get("segments") or v.get("lines") or [1] * (2 if k == "compare" else 1))
        step = .55 if k == "bars" else max(.7, d * .5 / m) if k in ("flow", "checklist", "timeline") else .8 if k == "formula" else .25
        for j in range(m):
            _add(out, t + (.35 if k == "bars" else .2) + j * step, pop, .10)
        t += d
    return out


def mix(voice: Path, channel_key: str, out: Path, *, seed: str, work: Path, scenes: list[dict], durations: list[float]) -> dict:
    """voice + ducked beat + effects -> `out` (WAV, voice length, -14 LUFS). Returns evidence; writes nothing if refused."""
    run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
    work.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice)],
                               check=True, capture_output=True, text=True).stdout.strip())
    bed, duck, fx = work / "beat.wav", work / "beat_ducked.wav", work / "fx.wav"
    sha = write_wav(bed, compose(channel_key, dur + .1, seed)); write_wav(fx, effects(scenes, durations, dur + .1))
    v = _loudness(voice); gain, gap = 6.0, None
    for _ in range(14):
        run("-i", voice, "-i", bed, "-filter_complex", f"[0:a]aresample={SR},pan=stereo|c0=c0|c1=c0[s];[1:a]volume={gain}dB[m];[m][s]{DUCK}[d]", "-map", "[d]", "-t", f"{dur:.4f}", duck)
        gap = round(v - _loudness(duck), 2)
        if abs(gap - TARGET_GAP_LU) <= .6:
            break
        gain = round(gain + max(-6, min(6, gap - TARGET_GAP_LU)), 2)
    ev = {"arm": "music", "generator": GENERATOR, "mood": MOODS[channel_key].name, "bpm": BPM[channel_key], "bed_sha256": sha, "gain_db": gain,
          "voice_over_bed_lu": gap, "min_voice_over_bed_lu": MIN_GAP_LU, "ducking": DUCK}
    if gap is None or gap < MIN_GAP_LU:
        return {**ev, "status": "MUSIC_DROPPED_BED_TOO_LOUD"}
    run("-i", voice, "-i", duck, "-i", fx, "-filter_complex", f"[0:a]aresample={SR},pan=stereo|c0=c0|c1=c0[v];[v][1:a][2:a]amix=inputs=3:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample={SR}[a]", "-map", "[a]", "-t", f"{dur:.4f}", "-c:a", "pcm_s16le", work / "mix.wav")
    trim = round(-14 - _loudness(work / "mix.wav"), 2)      # one-pass loudnorm can land half a LU off; the gate allows little more
    run("-i", work / "mix.wav", "-af", f"volume={trim}dB,alimiter=limit=0.84:level=false", "-c:a", "pcm_s16le", out)
    return {**ev, "status": "MUSIC_MIXED", "mixed_sha256": hashlib.sha256(Path(out).read_bytes()).hexdigest()}
