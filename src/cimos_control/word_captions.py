"""Word-level captions (T13 / roadmap R2): the spoken words in short phrases, with the word being said highlighted.

Timing comes from the narrator itself: Kokoro reports when each phoneme starts, and each written word is matched to its phonemes. Nothing is
estimated from word counts. The strip is one line, drawn under the existing scene caption and inside the same measured safe zone.

Off by default (omega-one/policy/caption_policy.json). As an experiment it applies to a stable share of new renders and never re-renders an
approved video. Any problem drops the strip and keeps the normal video, so captions can never fail a render.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from PIL import Image, ImageDraw

POLICY = Path("omega-one/policy/caption_policy.json")
FPS = 30
TOP, HEIGHT, SIDE = 1404, 88, 90          # strip band: below a 3-line scene caption (ends 1390), above the 1500 px safe-zone bottom
SIZE, MIN_SIZE = 52, 40
MAX_WORDS, MAX_CHARS = 4, 26
LEAD = 0.035                              # measured on 7 renders: the model's word starts trail the audible onset by a median 33 ms
HOLD = 0.35                               # a phrase stays this long after its last word when a pause follows
MIN_MATCH = 0.95                          # share of words that must be matched to their own phonemes
PLAIN, ACTIVE = (255, 255, 255, 255), (255, 214, 10, 255)
_DROP = re.compile("[\\s\u02c8\u02cc\u02d0.,;:!?\"'()\u201c\u201d\u2018\u2019\u2014\u2026-]")


class CaptionsUnavailable(RuntimeError):
    pass


def load_policy(path: Path = POLICY) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {"experiment": "T13", "enabled": False}      # fail closed: no strip


def arm_for(job: dict, policy: dict) -> str:
    """'word' or 'scene' (the current captions). A job may pin its arm; otherwise a stable split by content id."""
    explicit = (job.get("captions") or {}).get("word_level") if isinstance(job.get("captions"), dict) else None
    if explicit is not None:
        return "word" if explicit else "scene"
    if not policy.get("enabled"):
        return "scene"
    bucket = int(hashlib.sha256(f"T13|{job.get('content_id', '')}".encode()).hexdigest()[:8], 16) % 1000 / 1000
    return "word" if bucket < float(policy.get("word_share", 0.5)) else "scene"


def timings_path(wav: Path) -> Path:
    return wav.parent / f"{wav.stem}-timings.json"


def align(words: list[tuple[str, str]], phonemes: list[tuple[str, float, float]]) -> tuple[list[dict], float]:
    """words: (written word, its phonemes). phonemes: (symbol, start, end) as spoken. Returns timed words and the matched share.

    Global alignment over phoneme symbols, because the narrator joins words ("of the") and changes vowels in context."""
    ref = [(c, i) for i, (_, ph) in enumerate(words) for c in _DROP.sub("", ph)]
    hyp = [(c, s, e) for sym, s, e in phonemes for c in _DROP.sub("", sym)]
    if not ref or not hyp:
        raise CaptionsUnavailable("NO_PHONEMES")
    n, m = len(ref), len(hyp)
    prev = list(range(m + 1))
    back = [bytes([2] * (m + 1))]                            # 0 match/substitute, 1 skip a written symbol, 2 skip a spoken symbol
    for i in range(1, n + 1):
        cur, row, c = [i] + [0] * m, bytearray(m + 1), ref[i - 1][0]
        row[0] = 1
        for j in range(1, m + 1):
            diag, up, left = prev[j - 1] + (c != hyp[j - 1][0]) * 1.5, prev[j] + 1, cur[j - 1] + 1
            best = min(diag, up, left)
            cur[j], row[j] = best, 0 if best == diag else 1 if best == up else 2
        prev = cur; back.append(bytes(row))
    spans: dict[int, list[int]] = {}
    exact: dict[int, int] = {}
    i, j = n, m
    while i and j:
        step = back[i][j]
        if step == 0:
            w = ref[i - 1][1]
            spans.setdefault(w, []).append(j - 1)
            exact[w] = exact.get(w, 0) + (ref[i - 1][0] == hyp[j - 1][0])
            i -= 1; j -= 1
        elif step == 1:
            i -= 1
        else:
            j -= 1
    out: list[dict | None] = []
    matched = 0
    for k, (text, ph) in enumerate(words):
        js = spans.get(k)
        if js and exact.get(k, 0) * 2 >= min(len(_DROP.sub("", ph)), len(js)):
            matched += 1
        out.append({"w": text, "start": hyp[min(js)][1], "end": hyp[max(js)][2]} if js else None)
    for k, w in enumerate(out):                              # an unmatched word shares the gap between its neighbours
        if w is None:
            a = out[k - 1]["end"] if k else 0.0
            nxt = next((x for x in out[k + 1:] if x), None)
            out[k] = {"w": words[k][0], "start": a, "end": max(a, nxt["start"] if nxt else a)}
    return out, matched / len(words)


def phrases(timed: list[dict]) -> list[list[dict]]:
    """Short phrases that never run across a sentence or clause end."""
    out: list[list[dict]] = []
    cur: list[dict] = []
    for w in timed:
        if cur and (len(cur) >= MAX_WORDS or len(" ".join(x["w"] for x in cur + [w])) > MAX_CHARS or cur[-1]["w"][-1:] in ".!?,;:"):
            out.append(cur); cur = []
        cur.append(w)
    return out + ([cur] if cur else [])


def schedule(timed: list[dict], total: float) -> list[tuple[int, int, int, int]]:
    """(first frame, end frame, phrase, active word) with no overlaps. A word turns on at the frame nearest its audible onset."""
    ph = phrases(timed)
    starts = [(p, i, max(0, round((w["start"] - LEAD) * FPS))) for p, group in enumerate(ph) for i, w in enumerate(group)]
    last = int(total * FPS)
    out = []
    for k, (p, i, f) in enumerate(starts):
        end = starts[k + 1][2] if k + 1 < len(starts) else last
        if i == len(ph[p]) - 1:
            end = min(end, round((ph[p][i]["end"] + HOLD) * FPS))
        if min(end, last) > f:
            out.append((f, min(end, last), p, i))
    return out


def _draw(group: list[dict], active: int, font_for) -> tuple[Image.Image, bool]:
    """One strip image, and whether every glyph box is inside the side margins and the band."""
    img = Image.new("RGBA", (1080, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    words = [w["w"] for w in group]
    size = SIZE
    while True:
        font = font_for(size)
        gap = d.textlength(" ", font=font)
        widths = [d.textlength(w, font=font) for w in words]
        width = sum(widths) + gap * (len(words) - 1)
        if width <= 1080 - 2 * SIDE - 8 or size <= MIN_SIZE:
            break
        size -= 2
    x, y = (1080 - width) / 2, (HEIGHT - size * 1.2) / 2
    d.rounded_rectangle((x - 18, 2, x + width + 18, HEIGHT - 3), radius=16, fill=(0, 0, 0, 225))
    ok = True
    for i, (w, wd) in enumerate(zip(words, widths)):
        l, t, r, b = d.textbbox((x, y), w, font=font)
        ok = ok and l >= SIDE and r <= 1080 - SIDE and t >= 0 and b <= HEIGHT
        d.text((x, y), w, font=font, fill=ACTIVE if i == active else PLAIN)
        x += wd + gap
    return img, ok


def build(timings: Path, total: float, work: Path, *, font_for) -> dict:
    """Write one strip image per video frame (links to a few hundred drawings). Raises CaptionsUnavailable instead of guessing."""
    if not timings.is_file():
        raise CaptionsUnavailable("NO_NARRATION_TIMINGS")
    data = json.loads(timings.read_text())
    timed, share = align([tuple(w) for w in data["words"]], [tuple(p) for p in data["phonemes"]])
    if share < MIN_MATCH:
        raise CaptionsUnavailable(f"WORD_MATCH_{share:.3f}_BELOW_{MIN_MATCH}")
    if timed[-1]["start"] >= total:
        raise CaptionsUnavailable("TIMINGS_LONGER_THAN_AUDIO")
    groups, plan = phrases(timed), schedule(timed, total)
    seq = work / "strip"
    seq.mkdir(parents=True, exist_ok=True)
    for old in seq.glob("*.png"):
        old.unlink()
    blank = seq / "blank.png"
    Image.new("RGBA", (1080, HEIGHT), (0, 0, 0, 0)).save(blank)
    frames = [blank] * (int(total * FPS) + 2)
    for f0, f1, p, i in plan:
        img, ok = _draw(groups[p], i, font_for)
        if not ok:
            raise CaptionsUnavailable("STRIP_OUTSIDE_SAFE_ZONE")
        png = seq / f"s{p:03d}_{i}.png"
        img.save(png)
        frames[f0:f1] = [png] * (f1 - f0)
    for n, png in enumerate(frames):
        os.link(png, seq / f"f{n:05d}.png")
    shown = {(p, i) for _, _, p, i in plan}
    return {"pattern": str(seq / "f%05d.png"), "top": TOP, "status": "WORD_CAPTIONS", "words": len(timed), "phrases": len(groups),
            "matched_share": round(share, 4), "words_shown": len(shown)}
