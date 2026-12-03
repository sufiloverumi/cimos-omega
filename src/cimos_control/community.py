"""Community posts (YouTube "Posts"): weekly packs, gates and graphics. Pilot: DAAS-Facts and The Money Systems.

YouTube offers no public API to create, schedule or poll-post today (posts.insert is a closed pilot; text and image
only; immediate publish). So CIMOS automates everything up to the click: it writes a sourced, linted pack per channel
per week with 1080x1080 in-house graphics and a one-page SCHEDULE.md, and a person (owner or ChatGPT) schedules it
natively in YouTube Studio. No browser automation, no paid tool.

  PYTHONPATH=src python -m cimos_control.community build omega-one/community/<week>/<CHANNEL>/pack.json
  PYTHONPATH=src python -m cimos_control.community lint  omega-one/community/<week>/<CHANNEL>/pack.json

Gates (all blocking): YouTube's own field limits (poll 2-4 options <= 65 chars; quiz 2-4 answers <= 80 chars, exactly
one correct, explanation <= 500; <= 10 images), every digit figure traceable to a cited source or a recorded
computation, editorial language checks (clickbait, health claims, prohibited finance wording), Tier-C disclaimer,
no engagement bait, a hook first line of at most 20 words, 1-3 hashtags, varied formats and hooks across the pack,
and subscriber prompts in at most 3 of 7 posts, phrased as a reason (never "subscribe!!" begging).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import editorial_policy as ep
from . import growth

TYPES = {"image", "quiz", "poll", "promo", "text"}
TIER_C = {"DAAS-FINANCE", "MONEY-SYSTEMS"}
BAIT = re.compile(r"\b(comment (yes|below|\"?yes\"?)|like if|smash (the|that) like|tag (a|3|three) friends?|share if|type \w+ if|"
                  r"only \d+% (can|will)|99% (fail|can't)|last chance|hurry|act now)\b", re.I)
SUB_PROMPT = re.compile(r"\bsubscribe\b|\bfollow\b", re.I)
WEEK_MIX_MIN = {"image": 2, "quiz": 1, "poll": 1}


def _all_text(p: dict) -> str:
    parts = [p.get("text", "")]
    parts += (p.get("poll") or {}).get("options", [])
    q = p.get("quiz") or {}
    opts = q.get("options", [])
    if isinstance(q.get("correct"), int) and 0 <= q["correct"] < len(opts):
        parts.append(opts[q["correct"]])                          # wrong answers are distractors, not claims
    parts.append(q.get("explanation", ""))
    im = p.get("image") or {}
    vis = {k: v for k, v in (im.get("visual") or {}).items() if k not in ("highlight", "kind", "loop", "unit")}   # layout keys are not claims
    parts += [im.get("headline", "")] + [json.dumps(vis, ensure_ascii=False)]
    return "\n".join(str(x) for x in parts)


def _numbers(text: str) -> list[float]:
    text = re.sub(r"#\w+", "", text)
    text = re.sub(r"\b(19|20)\d{2}\b", "", text)                 # calendar years are dates, not claims
    return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", text)]


def lint_post(p: dict, channel_key: str, evidence: dict | None = None) -> list[str]:
    b = []
    t = p.get("type")
    if t not in TYPES:
        return [f"TYPE_UNKNOWN {t}"]
    text = str(p.get("text", ""))
    first = re.split(r"(?<=[.?!])\s+|\n", text.strip(), maxsplit=1)[0] if text.strip() else ""
    if t != "promo" and not first:
        b.append("TEXT_MISSING")
    if len(first.split()) > 20:
        b.append("HOOK_OVER_20_WORDS")
    if len(text) > 1500:
        b.append("TEXT_OVER_1500_CHARS")
    tags = p.get("hashtags", [])
    if not 1 <= len(tags) <= 3 or any(not re.fullmatch(r"#\w{1,29}", x) for x in tags):
        b.append("HASHTAGS_1_TO_3")
    if t == "poll":
        o = (p.get("poll") or {}).get("options", [])
        if not 2 <= len(o) <= 4 or any(not 1 <= len(x) <= 65 for x in o):
            b.append("POLL_2_TO_4_OPTIONS_MAX_65")
    if t == "quiz":
        q = p.get("quiz") or {}
        o = q.get("options", [])
        if not 2 <= len(o) <= 4 or any(not 1 <= len(x) <= 80 for x in o):
            b.append("QUIZ_2_TO_4_ANSWERS_MAX_80")
        if not isinstance(q.get("correct"), int) or not 0 <= q["correct"] < len(o):
            b.append("QUIZ_EXACTLY_ONE_CORRECT")
        if not 1 <= len(q.get("explanation", "")) <= 500:
            b.append("QUIZ_EXPLANATION_1_TO_500")
    if t == "image":
        im = p.get("image") or {}
        if not im.get("visual") or len(im.get("headline", "")) > 40 or not im.get("headline"):
            b.append("IMAGE_NEEDS_VISUAL_AND_HEADLINE_MAX_40")
        else:
            from .scene_diagrams import validate_visual
            b += [f"VISUAL {x}" for x in validate_visual(im["visual"])]
    if t == "promo" and not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(p.get("video_id", ""))):
        b.append("PROMO_NEEDS_PUBLISHED_VIDEO_ID")
    whole = _all_text(p)
    for rx, tag in ((ep.CLICKBAIT, "CLICKBAIT"), (ep.HEALTH, "HEALTH_CLAIM"), (BAIT, "ENGAGEMENT_BAIT")):
        if rx.search(whole):
            b.append(f"{tag} '{rx.search(whole).group(0)}'")
    if channel_key in TIER_C:
        if ep.FIN_PROHIBITED.search(whole):
            b.append(f"FINANCE_PROHIBITED '{ep.FIN_PROHIBITED.search(whole).group(0)}'")
        if t != "promo" and not ep.MON_DISCLAIMER.search(whole) and not ep.FIN_DISCLAIMER.search(whole):
            b.append("TIER_C_DISCLAIMER_MISSING (\"Education only.\")")
    # every digit figure must trace to a cited source or a recorded computation (same pool as editorial)
    srcs = p.get("sources", [])
    nums = _numbers(whole)
    if nums and not srcs and t in ("image", "quiz", "text"):
        b.append("SOURCES_REQUIRED")
    pool = [n for s in srcs for n in ep.text_numbers(str(s.get("supports", ""))) + ep.text_numbers(str(s.get("title", "")))]
    for c in p.get("computed", []) + (evidence or {}).get(p.get("post_id", ""), {}).get("computed", []):
        if "states" in c and abs(ep.safe_eval(c["expr"]) - float(c["states"])) > 0.02 * max(1.0, abs(float(c["states"]))):
            b.append(f"COMPUTATION_DISAGREES {c['expr']}")
        pool += [ep.safe_eval(c["expr"])] + [float(x) for x in re.findall(r"\d+(?:\.\d+)?", c["expr"])]
    allowed_small = {1, 2, 3, 4}                                      # option counts, "2 ways", list numbering
    for n in nums:
        if n in allowed_small or t == "poll":
            continue
        if not any(abs(n - x) <= max(0.02 * max(abs(n), abs(x)), 1e-9) for x in pool):
            b.append(f"FIGURE_UNVERIFIED {n:g}")
    return b


def lint_pack(pack: dict, evidence: dict | None = None) -> dict:
    key = pack["channel_key"]
    per = {p["post_id"]: lint_post(p, key, evidence) for p in pack["posts"]}
    batch = []
    ids = [p["post_id"] for p in pack["posts"]]
    if len(set(ids)) != len(ids):
        batch.append("DUPLICATE_POST_ID")
    texts = [re.sub(r"\W+", " ", p.get("text", "").lower()).strip() for p in pack["posts"]]
    if len(set(texts)) != len(texts):
        batch.append("DUPLICATE_TEXT")
    counts: dict[str, int] = {}
    for p in pack["posts"]:
        counts[p["type"]] = counts.get(p["type"], 0) + 1
    for t, n in WEEK_MIX_MIN.items():
        if len(pack["posts"]) >= 7 and counts.get(t, 0) < n:
            batch.append(f"MIX_NEEDS_{n}_{t.upper()}")
    hooks = [growth.hook_type(p.get("text", "")) for p in pack["posts"] if p.get("text")]
    if hooks and max(hooks.count(h) for h in set(hooks)) / len(hooks) > 0.5:
        batch.append("HOOK_MONOCULTURE")
    subs = sum(bool(SUB_PROMPT.search(p.get("text", ""))) for p in pack["posts"])
    if subs > 3:
        batch.append(f"SUBSCRIBE_PROMPTS_{subs}_OVER_3")
    days = [p.get("day") for p in pack["posts"]]
    if len(set(days)) != len(days):
        batch.append("MORE_THAN_ONE_POST_A_DAY (pilot ceiling)")
    return {"posts": per, "batch": batch, "problems": sum(map(len, per.values())) + len(batch)}


def render_image(channel_key: str, visual: dict, headline: str, out: Path, index: int = 0, footer: str = "") -> Path:
    """1080x1080 branded graphic: the channel's in-house diagram, laid out for a square panel, a headline band and a
    source line. No third-party assets."""
    from PIL import Image, ImageDraw
    from . import scene_diagrams as sd
    tmp = out.with_suffix(".tall.png")
    saved = (sd.TOP, sd.BOTTOM)
    sd.TOP, sd.BOTTOM = 190, 880                      # square-friendly panel; restored below so video renders are untouched
    try:
        sd.render_diagram(channel_key, visual, index, 1, tmp, intent=headline)
    finally:
        sd.TOP, sd.BOTTOM = saved
    img = Image.open(tmp).convert("RGB").crop((0, 0, 1080, 1080))
    tmp.unlink(missing_ok=True)
    d = ImageDraw.Draw(img)
    sd._center(d, 30, sd.CHANNEL_NAMES.get(channel_key, channel_key), sd.font(30, True), (225, 225, 225))
    sd._center(d, 78, headline, sd._fit(d, headline, 1080 - 2 * 70, 50), (250, 250, 250))
    if footer:
        sd._center(d, 965, footer, sd._fit(d, footer, 1080 - 2 * 90, 30, bold=False, min_size=22), (215, 215, 215))
    img.save(out, format="PNG", optimize=True)
    return out


def source_line(p: dict) -> str:
    names = []
    for s in p.get("sources", []):
        n = re.split(r"[:(]", s.get("title", ""))[0].strip()
        if n and n not in names:
            names.append(n)
    if not names:
        return ""
    line = ("Source: " if len(names) == 1 else "Sources: ") + ", ".join(names[:3])
    return line if len(line) <= 64 else f"Sources: {names[0]} and {len(names) - 1} more (see post)"


def schedule_md(pack: dict) -> str:
    L = [f"# Schedule: {pack['channel_key']} posts, week {pack['week']}", "",
         "YouTube Studio → Create → Create post. For each row: pick the type, paste the text, attach the image or enter the",
         "options, then the arrow next to Post → Schedule post → the date and time below (America/Los_Angeles).",
         "When done, add the post link to omega-one/community/community_ledger.json (or tell Claude and it records it).", ""]
    for p in pack["posts"]:
        L.append(f"## {p['day']} {p['time_local']} PT: {p['type']} ({p['post_id']})")
        L.append("")
        L.append("Text:")
        L.append("")
        L += ["> " + ln if ln else ">" for ln in (p.get("text", "") + "\n\n" + " ".join(p.get("hashtags", []))).split("\n")]
        L.append("")
        if p["type"] == "image":
            L.append(f"Image: `{p['post_id']}.png` (1:1)")
        if p["type"] == "poll":
            L += [f"Poll option {i + 1}: {o}" for i, o in enumerate(p["poll"]["options"])]
        if p["type"] == "quiz":
            q = p["quiz"]
            L += [f"Quiz answer {i + 1}: {o}" + ("  ← correct" if i == q["correct"] else "") for i, o in enumerate(q["options"])]
            L.append(f"Explanation: {q['explanation']}")
        if p["type"] == "promo":
            L.append(f"Video to attach: https://www.youtube.com/watch?v={p['video_id']}")
        L.append("")
    return "\n".join(L)


def build(pack_path: Path, evidence: dict | None = None) -> dict:
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    res = lint_pack(pack, evidence)
    if res["problems"]:
        return res
    for i, p in enumerate(pack["posts"]):
        if p["type"] == "image":
            render_image(pack["channel_key"], p["image"]["visual"], p["image"]["headline"], pack_path.parent / f"{p['post_id']}.png", i,
                         footer=source_line(p))
    (pack_path.parent / "SCHEDULE.md").write_text(schedule_md(pack), encoding="utf-8")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["lint", "build"]); ap.add_argument("pack")
    a = ap.parse_args(argv)
    ev_path = Path("omega-one/policy/editorial_evidence.json")
    evidence = json.loads(ev_path.read_text()) if ev_path.is_file() else {}
    res = lint_pack(json.loads(Path(a.pack).read_text()), evidence) if a.cmd == "lint" else build(Path(a.pack), evidence)
    print(json.dumps(res, indent=1))
    return 1 if res["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
