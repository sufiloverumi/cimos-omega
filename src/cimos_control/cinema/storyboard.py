"""Long-form storyboard: the single source for script, scenes, chapters, SEO, sources and thumbnail.

The narration is the concatenation of scene texts, so script and storyboard can never drift apart. Narration is
synthesized per scene, which gives exact scene durations and exact caption timing without forced alignment.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .character import EXPRESSIONS, POSES, STYLES
from .props import REQUIRED

WORDS_PER_SEC = 2.55          # Kokoro at speed ~0.95 measured on the Shorts pipeline (~150 wpm); estimate only
SCENE_PAD_S = 0.35
TIER_C = {"MONEY-SYSTEMS", "DAAS-FINANCE"}
LIMITS = {"words": (1100, 1550), "scenes": (60, 130), "scene_words": (3, 42), "minutes": (7.5, 9.6)}


def load(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def script(sb: dict) -> str:
    return " ".join(s["text"].strip() for s in sb["scenes"])


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9$%.,'’-]+", text))


def estimate_durations(sb: dict, wps: float = WORDS_PER_SEC) -> list[float]:
    return [round(words(s["text"]) / wps + SCENE_PAD_S, 3) for s in sb["scenes"]]


def chapters(sb: dict, durations: list[float]) -> list[tuple[float, str]]:
    """(start_s, chapter title) at each chapter change, for YouTube chapter markers (first must be 0:00)."""
    out, t, cur = [], 0.0, None
    for s, d in zip(sb["scenes"], durations):
        if s["chapter"] != cur:
            out.append((t, s["chapter"]))
            cur = s["chapter"]
        t += d
    return out


def chapter_lines(chs: list[tuple[float, str]]) -> list[str]:
    return [f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in chs]


def validate(sb: dict) -> list[str]:
    p = []
    for k in ("content_id", "channel_key", "title", "description", "scenes", "sources", "thumbnail"):
        if k not in sb:
            p.append(f"MISSING {k}")
    if p:
        return p
    ch = sb["channel_key"]
    if ch not in STYLES:
        p.append(f"NO_CHARACTER_FOR_CHANNEL {ch}")
    n = len(sb["scenes"])
    if not LIMITS["scenes"][0] <= n <= LIMITS["scenes"][1]:
        p.append(f"SCENE_COUNT {n}")
    w = words(script(sb))
    if not LIMITS["words"][0] <= w <= LIMITS["words"][1]:
        p.append(f"WORD_COUNT {w}")
    mins = sum(estimate_durations(sb)) / 60
    if not LIMITS["minutes"][0] <= mins <= LIMITS["minutes"][1]:
        p.append(f"EST_MINUTES {mins:.1f}")
    ids = set()
    for s in sb["scenes"]:
        sid = s.get("id", "?")
        if sid in ids:
            p.append(f"{sid}: DUPLICATE_ID")
        ids.add(sid)
        sw = words(s.get("text", ""))
        if not LIMITS["scene_words"][0] <= sw <= LIMITS["scene_words"][1]:
            p.append(f"{sid}: SCENE_WORDS {sw}")
        for pose in s.get("pose", ["neutral"]):
            if pose not in POSES and pose != "walk":
                p.append(f"{sid}: UNKNOWN_POSE {pose}")
        if s.get("expression", "smile") not in EXPRESSIONS:
            p.append(f"{sid}: UNKNOWN_EXPRESSION")
        pr = s.get("prop")
        if pr:
            if pr.get("kind") not in REQUIRED:
                p.append(f"{sid}: UNKNOWN_PROP {pr.get('kind')}")
            else:
                for req in REQUIRED[pr["kind"]]:
                    if req not in pr:
                        p.append(f"{sid}: PROP_{pr['kind'].upper()}_NEEDS_{req}")
        if not s.get("chapter"):
            p.append(f"{sid}: NO_CHAPTER")
    if len({s["chapter"] for s in sb["scenes"]}) < 4:
        p.append("FEWER_THAN_4_CHAPTERS")
    if len({x.get("url") for x in sb["sources"]}) < 2:
        p.append("SOURCES_LT_2")
    if ch in TIER_C:
        if "education only" not in sb["description"].lower():
            p.append("TIER_C_DESCRIPTION_NEEDS_EDUCATION_ONLY")
        if not re.search(r"not (financial|investment|lending) advice|education(al)? only", script(sb), re.I):
            p.append("TIER_C_SPOKEN_DISCLAIMER_MISSING")
    if re.search(r"guarantee|risk[- ]free|get rich", script(sb) + sb["title"], re.I):
        p.append("PROHIBITED_PROMISE_LANGUAGE")
    if len(sb["title"]) > 70:
        p.append("TITLE_GT_70")
    th = sb["thumbnail"]
    if len(th.get("claim", "").split()) > 4:
        p.append("THUMBNAIL_CLAIM_GT_4_WORDS")
    return p
