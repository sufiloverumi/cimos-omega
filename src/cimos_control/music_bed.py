"""Original background music for OMEGA Shorts (experiment E6: music bed vs narration only).

Every bed is synthesized here from first principles (numpy sines, envelopes and a one-pole low-pass). No samples, loops,
presets or third-party recordings are used, so the music is an original work of this repository: there is nothing to
license and nothing for Content ID to match. Each render records the generator version, the parameters and the SHA-256
of the bed as licensing evidence.

Mood per channel follows the directive: Luxury elegant/cinematic, Tech futuristic/ambient, Finance calm/confident,
Business motivational/focused, Money Systems reassuring, Facts mysterious/curious. The content id seeds small variations
(progression rotation, inversion, arpeggio pattern), so two videos never share an identical bed.

Mixing (ffmpeg): the bed sits far below the voice and is side-chain ducked by it, with fades at both ends. The mix is
fail-closed: if the ducked bed is not at least MIN_VOICE_OVER_BED_LU quieter than the narration, the music is dropped
and the narration-only track is used, so music can never overpower the message.

  PYTHONPATH=src python -m cimos_control.music_bed render --channel DAAS-FACTS --seconds 58 --seed FAC-20261204-001 --out bed.wav
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import wave
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

GENERATOR = "omega-music-bed/1"
SR = 48000
MIN_VOICE_OVER_BED_LU = 15.0          # ducked bed at least this far below the narration (integrated loudness)
DEFAULT_POLICY = Path("omega-one/policy/music_policy.json")


@dataclass(frozen=True)
class Mood:
    name: str
    bpm: float
    progression: tuple[tuple[int, ...], ...]   # MIDI notes per chord; one chord per bar
    arp: str                                    # "none" | "bell" | "pluck"
    pulse: str                                  # "none" | "quarter" | "eighth"
    brightness: float                           # low-pass cutoff in Hz for the pad
    pad_level: float = 1.0


MOODS: dict[str, Mood] = {
    "DAAS-LUXURY": Mood("elegant-cinematic", 66, ((62, 66, 69, 73, 76), (59, 62, 66, 69, 73), (55, 59, 62, 66, 71), (57, 62, 64, 69, 71)), "bell", "none", 1800),
    "DAAS-TECH": Mood("futuristic-ambient", 96, ((57, 60, 64, 71), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 67)), "pluck", "none", 2600),
    "DAAS-FINANCE": Mood("calm-confident", 78, ((48, 55, 59, 64), (45, 52, 55, 60), (53, 57, 60, 64), (55, 59, 62, 64)), "none", "quarter", 1500),
    "DAAS-BUSINESS": Mood("motivational-focused", 104, ((52, 59, 64, 67), (48, 55, 60, 64), (55, 59, 62, 67), (50, 57, 62, 66)), "pluck", "eighth", 2200),
    "MONEY-SYSTEMS": Mood("reassuring-informative", 82, ((53, 57, 60, 64), (50, 57, 60, 65), (46, 53, 57, 62), (48, 55, 60, 64)), "none", "quarter", 1600),
    "DAAS-FACTS": Mood("mysterious-curious", 74, ((50, 57, 62, 65, 69), (46, 53, 58, 62, 69), (43, 50, 55, 58, 64), (45, 52, 57, 61, 64)), "bell", "none", 2000),
}


def _hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


def _lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    """One-pole low-pass as a convolution with its (truncated) exponential impulse response: same filter, numpy speed."""
    a = float(np.exp(-2 * np.pi * cutoff / SR))
    k = int(np.ceil(np.log(1e-5) / np.log(a)))
    h = (1 - a) * a ** np.arange(k)
    return np.convolve(x, h)[: len(x)]


def synthesize(channel_key: str, seconds: float, seed: str = "") -> tuple[np.ndarray, dict]:
    """Return (stereo float32 [n, 2] in -1..1, parameters). Deterministic for (channel_key, seconds, seed)."""
    if channel_key not in MOODS:
        raise ValueError(f"NO_MOOD_FOR_CHANNEL {channel_key}")
    if not 1 <= seconds <= 600:
        raise ValueError("SECONDS_OUT_OF_RANGE")
    mood = MOODS[channel_key]
    rng = np.random.default_rng(_seed(f"{channel_key}|{seed}"))
    rot = int(rng.integers(0, len(mood.progression)))
    prog = mood.progression[rot:] + mood.progression[:rot]
    shift = int(rng.choice([-2, 0, 0, 3]))          # small key shift per video (whole semitones, stays in a comfortable register)
    pattern = [int(i) for i in rng.permutation(4)]  # arpeggio order
    n = int(seconds * SR)
    t = np.arange(n) / SR
    beat = 60.0 / mood.bpm
    bar = 4 * beat
    pad = np.zeros(n); arp = np.zeros(n); pulse = np.zeros(n)
    nbars = int(np.ceil(seconds / bar)) + 1
    for b in range(nbars):
        chord = [m + shift for m in prog[b % len(prog)]]
        s, e = int(b * bar * SR), min(n, int((b + 1) * bar * SR + 0.6 * SR))   # 0.6 s overlap = legato crossfade
        if s >= n:
            break
        tt = t[s:e] - b * bar
        env = np.minimum(1.0, tt / 0.9) * np.clip((bar + 0.6 - tt) / 0.9, 0, 1)
        for m in chord:
            f = _hz(m)
            pad[s:e] += env * (np.sin(2 * np.pi * f * 0.9983 * tt) + np.sin(2 * np.pi * f * 1.0017 * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) / len(chord)
        if mood.arp != "none":
            steps = 8 if mood.arp == "pluck" else 4
            step = bar / steps
            for k in range(steps):
                m = chord[pattern[k % 4] % len(chord)] + 12
                s2 = s + int(k * step * SR); e2 = min(n, s2 + int((1.6 if mood.arp == "bell" else 0.45) * SR))
                if s2 >= n:
                    break
                t2 = t[s2:e2] - t[s2]
                decay = np.exp(-t2 / (0.55 if mood.arp == "bell" else 0.12))
                f = _hz(m)
                tone = np.sin(2 * np.pi * f * t2) + (0.35 * np.sin(2 * np.pi * 3.01 * f * t2) if mood.arp == "bell" else 0.25 * np.sin(2 * np.pi * 2 * f * t2))
                arp[s2:e2] += decay * tone * np.minimum(1.0, t2 / 0.004)
        if mood.pulse != "none":
            per = beat if mood.pulse == "quarter" else beat / 2
            k = 0
            while True:
                s3 = s + int(k * per * SR)
                if s3 >= min(n, int((b + 1) * bar * SR)):
                    break
                e3 = min(n, s3 + int(0.35 * SR)); t3 = t[s3:e3] - t[s3]
                pulse[s3:e3] += np.exp(-t3 / 0.09) * np.sin(2 * np.pi * _hz(chord[0] - 12) * t3) * np.minimum(1.0, t3 / 0.005)
                k += 1
    pad = _lowpass(pad, mood.brightness) * mood.pad_level
    mono_l = pad + 0.22 * arp + 0.35 * pulse
    mono_r = pad + 0.22 * np.roll(arp, int(0.011 * SR)) + 0.35 * pulse        # tiny arp offset for width
    st = np.stack([mono_l, mono_r], axis=1)
    fade = np.minimum(1.0, np.minimum(t / 1.5, (seconds - t) / 2.0)).clip(0, 1)[:, None]
    st = st * fade
    peak = float(np.max(np.abs(st))) or 1.0
    st = (st / peak * 10 ** (-6 / 20)).astype(np.float32)
    params = {"generator": GENERATOR, "channel_key": channel_key, "mood": mood.name, "bpm": mood.bpm, "rotation": rot,
              "key_shift": shift, "arp_pattern": pattern, "seconds": round(seconds, 3), "seed": seed,
              "rights": "original: synthesized in-repo from sine oscillators; no samples, loops or third-party recordings"}
    return st, params


def write_wav(path: Path, st: np.ndarray) -> str:
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------ policy and experiment arm
def load_policy(path: Path = DEFAULT_POLICY) -> dict:
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        return {"enabled": False}


def arm_for(job: dict, policy: dict) -> str:
    """'music' or 'none'. An explicit job field wins; otherwise a stable hash split by content id (E6 A/B)."""
    explicit = (job.get("audio") or {}).get("music")
    if explicit is not None:
        return "music" if explicit else "none"
    if not policy.get("enabled"):
        return "none"
    if job.get("channel_key") not in MOODS:
        return "none"
    share = float(policy.get("music_share", 0.5))
    bucket = _seed("E6|" + str(job.get("content_id", ""))) % 1000 / 1000
    return "music" if bucket < share else "none"


# ------------------------------------------------------------------ mixing
def _loudness(path: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?|-inf) LUFS", r.stderr)
    if not m or m[-1] == "-inf":
        return None
    return float(m[-1])


def mix(voice: Path, channel_key: str, out: Path, *, seed: str, work: Path, gain_db: float = -14.0) -> dict:
    """Write voice + ducked original bed to `out` (WAV, voice length). Returns evidence. If the bed is not quiet enough
    under the voice, `out` is NOT written and status is MUSIC_DROPPED: the caller keeps the narration-only track."""
    work.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice)],
                               check=True, capture_output=True, text=True).stdout.strip())
    st, params = synthesize(channel_key, dur + 0.25, seed)
    bed = work / "music_bed.wav"
    sha = write_wav(bed, st)
    ducked = work / "music_ducked.wav"
    duck = "sidechaincompress=threshold=0.015:ratio=10:attack=15:release=450:makeup=1"
    base = f"[0:a]aresample={SR},pan=stereo|c0=c0|c1=c0,asplit=2[vo][sc];[1:a]volume={gain_db}dB[mb];[mb][sc]{duck}[d]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(voice), "-i", str(bed), "-filter_complex", base + ";[vo]anullsink",
                    "-map", "[d]", "-t", f"{dur:.4f}", str(ducked)], check=True)
    v_lufs, b_lufs = _loudness(voice), _loudness(ducked)
    ratio = None if v_lufs is None or b_lufs is None else round(v_lufs - b_lufs, 2)
    ev = {"arm": "music", "bed": params, "bed_sha256": sha, "gain_db": gain_db, "voice_lufs": v_lufs, "ducked_bed_lufs": b_lufs,
          "voice_over_bed_lu": ratio, "min_voice_over_bed_lu": MIN_VOICE_OVER_BED_LU, "ducking": duck}
    if ratio is None or ratio < MIN_VOICE_OVER_BED_LU:
        return {**ev, "status": "MUSIC_DROPPED_BED_TOO_LOUD"}
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(voice), "-i", str(bed), "-filter_complex",
                    base + ";[vo][d]amix=inputs=2:duration=first:normalize=0[a]", "-map", "[a]", "-t", f"{dur:.4f}",
                    "-c:a", "pcm_s16le", str(out)], check=True)
    return {**ev, "status": "MUSIC_MIXED", "mixed_sha256": hashlib.sha256(out.read_bytes()).hexdigest()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render"); r.add_argument("--channel", required=True); r.add_argument("--seconds", type=float, required=True)
    r.add_argument("--seed", default=""); r.add_argument("--out", required=True)
    m = sub.add_parser("mix"); m.add_argument("--voice", required=True); m.add_argument("--channel", required=True)
    m.add_argument("--seed", default=""); m.add_argument("--out", required=True); m.add_argument("--work", default="music_work")
    a = ap.parse_args(argv)
    if a.cmd == "render":
        st, params = synthesize(a.channel, a.seconds, a.seed)
        print(json.dumps({**params, "sha256": write_wav(Path(a.out), st)}))
    else:
        print(json.dumps(mix(Path(a.voice), a.channel, Path(a.out), seed=a.seed, work=Path(a.work))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
