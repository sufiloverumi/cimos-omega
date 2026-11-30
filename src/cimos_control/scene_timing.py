"""Align caption scenes to the narration instead of splitting the audio into equal parts.

The fallback renderer used to show each of the 7 captions for total/7 seconds, so a caption could change mid-sentence or lag the words.
Here the script's sentences are grouped contiguously into one group per scene (balanced by word count), the ideal boundary is the cumulative
word fraction of the audio, and each boundary is snapped to the nearest real pause in the narration (within SNAP seconds).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

SNAP = 0.9
MIN_SCENE = 2.0


def sentences(script: str) -> list[int]:
    parts = [p for p in re.split(r"(?<=[.!?])\s+", script.strip()) if p.strip()]
    return [len(p.split()) for p in parts]


def group_words(counts: list[int], n: int) -> list[int]:
    """Contiguous grouping of sentence word-counts into n groups minimizing squared deviation from equal share (DP). Fewer sentences than n: split evenly by words."""
    total = sum(counts)
    if len(counts) < n:
        base = [total // n] * n
        for i in range(total - sum(base)):
            base[i] += 1
        return base
    target = total / n
    INF = float("inf")
    pre = [0]
    for c in counts:
        pre.append(pre[-1] + c)
    best = [[INF] * (len(counts) + 1) for _ in range(n + 1)]
    cut = [[0] * (len(counts) + 1) for _ in range(n + 1)]
    best[0][0] = 0.0
    for g in range(1, n + 1):
        for i in range(g, len(counts) + 1):
            for j in range(g - 1, i):
                v = best[g - 1][j] + (pre[i] - pre[j] - target) ** 2
                if v < best[g][i]:
                    best[g][i], cut[g][i] = v, j
    out, i = [], len(counts)
    for g in range(n, 0, -1):
        j = cut[g][i]
        out.append(pre[i] - pre[j]); i = j
    return out[::-1]


def pauses(voice: Path, min_len: float = 0.12) -> list[float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(voice), "-af", f"silencedetect=noise=-35dB:d={min_len}", "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", r)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", r)]
    return [round((s + e) / 2, 3) for s, e in zip(starts, ends)]


def scene_durations(script: str, n: int, voice: Path, total: float) -> list[float]:
    """n durations summing to total. Falls back to the plain word-proportional split if snapping would create a scene shorter than MIN_SCENE."""
    words = group_words(sentences(script), n)
    cum, ideal = 0, []
    for w in words[:-1]:
        cum += w; ideal.append(total * cum / sum(words))
    cands = pauses(voice)
    snapped, last = [], 0.0
    for t in ideal:
        near = [c for c in cands if abs(c - t) <= SNAP and c > last + MIN_SCENE]
        snapped.append(min(near, key=lambda c: abs(c - t)) if near else t)
        last = snapped[-1]
    edges = [0.0] + snapped + [total]
    durs = [edges[i + 1] - edges[i] for i in range(n)]
    if min(durs) < MIN_SCENE:
        edges = [0.0] + ideal + [total]; durs = [edges[i + 1] - edges[i] for i in range(n)]
    return [round(d, 3) for d in durs]
