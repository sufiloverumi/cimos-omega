"""Deterministic pre-narration content lint for a job JSON. Runs before any metered or compute-heavy step.

It measures what can be measured (length, hook, caption readability, sourcing, hedging, scene/visual relevance,
CTA, disclosure). It does NOT judge truth, originality or entertainment value: those stay with the named human
reviewer. Output feeds the editorial review sheet; FAIL blocks narration, WARN is shown to the reviewer.

  python -m cimos_control.content_qa --job JOB.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ABSOLUTES = re.compile(r"\b(always|never|guarantee[sd]?|forever|100 ?%|cures?|proven|only food|risk[- ]free)\b", re.I)
HEDGED = re.compile(r"\b(almost|nearly|rarely|usually|often|can|may|might)\s+(?:\w+\s+)?(never|always)\b", re.I)
POPULAR = re.compile(r"gizmodo|buzzfeed|mentalfloss|ranker|listverse|wikipedia", re.I)
STOP = set("a an the of to and or in on for with by is are be it its this that your you our we can very one two three "
           "first second third secret catch keep built last".split())


def _words(s: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9']+", s.lower())


def _shown_text(v) -> str:
    """Only the strings a viewer sees in a diagram (never field names or the diagram kind)."""
    if isinstance(v, dict):
        return " ".join(_shown_text(x) for k, x in v.items() if k not in ("kind", "highlight", "loop"))
    if isinstance(v, list):
        return " ".join(_shown_text(x) for x in v)
    return str(v)


def _numbers(text: str) -> set[str]:
    """Numbers normalised so '$3.00', '3' and '3,000' compare as values ('3', '3', '3000')."""
    out = set()
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text):
        try:
            out.add(f"{float(m.replace(',', '')):g}")
        except ValueError:
            pass
    return out


def sentences(script: str) -> list[str]:
    return [p for p in re.split(r"(?<=[.!?])\s+", script.strip()) if p.strip()]


def lint(job: dict) -> dict:
    fails, warns, m = [], [], {}
    script = job.get("script", "")
    sents = sentences(script)
    wc = len(script.split())
    m["word_count"] = wc
    if not 120 <= wc <= 160:
        fails.append(f"WORD_COUNT={wc} (target 130-150)")
    elif not 130 <= wc <= 150:
        warns.append(f"WORD_COUNT={wc} (target 130-150)")
    hook = sents[0] if sents else ""
    m["hook_words"] = len(hook.split())
    if m["hook_words"] > 16:
        warns.append(f"HOOK_LONG={m['hook_words']} words (<=12 lands within ~3 s)")
    m["open_loop_in_first_3"] = any("?" in s for s in sents[:3])
    if not m["open_loop_in_first_3"]:
        warns.append("NO_QUESTION_OR_OPEN_LOOP_IN_FIRST_3_SENTENCES")
    longest = max((len(s.split()) for s in sents), default=0)
    m["longest_sentence_words"] = longest
    if longest > 24:
        warns.append(f"LONG_SENTENCE={longest} words (caption readability)")
    for i, sc in enumerate(job.get("scenes", [])):
        t = sc.get("text", "")
        if len(t) > 34 or len(t.split()) > 7:
            warns.append(f"SCENE_{i}_CAPTION_LONG chars={len(t)}")
    rel = []
    script_words = {w for w in _words(script) if w not in STOP}
    for sc in job.get("scenes", []):
        a = {w for w in _words(sc.get("text", "")) if w not in STOP}
        if sc.get("visual"):   # a drawn diagram: compare the text it actually SHOWS with the caption and the narration
            shown = _shown_text(sc["visual"])
            b = {w for w in _words(shown) if w not in STOP and len(w) > 2} | _numbers(shown)
            rel.append(len(b & (a | script_words | _numbers(sc.get("text", "")) | _numbers(script))) >= 2)
        else:
            b = {w for w in _words(sc.get("visual_intent", "")) if w not in STOP}
            rel.append(bool(a & b))
    m["scenes_with_related_visual"] = f"{sum(rel)}/{len(rel)}"
    if rel and sum(rel) / len(rel) < 0.5:
        warns.append(f"VISUALS_UNRELATED_TO_SCENES {m['scenes_with_related_visual']} (visual_intent words share nothing with scene text)")
    text = " ".join([job.get("title", ""), script])
    hard = [x.group(0) for x in ABSOLUTES.finditer(HEDGED.sub("", text))]
    m["unhedged_absolutes"] = hard
    if hard:
        warns.append(f"UNHEDGED_ABSOLUTES {sorted(set(w.lower() for w in hard))}")
    srcs = job.get("sources") or []
    m["sources"] = len(srcs)
    if len(srcs) < 2:
        fails.append(f"SOURCES={len(srcs)} (need >=2)")
    if srcs and all(POPULAR.search(s.get("url", "") + s.get("title", "")) or "magazine" in s.get("title", "").lower() for s in srcs):
        warns.append("NO_PRIMARY_OR_PEER_REVIEWED_SOURCE")
    if any(not s.get("retrieved_on") for s in srcs):
        fails.append("SOURCE_WITHOUT_RETRIEVED_ON")
    if not re.search(r"\b(follow|subscribe)\b", sents[-1] if sents else "", re.I):
        warns.append("NO_CTA_IN_FINAL_SENTENCE")
    if job.get("ai_disclosure") != "REQUIRED":
        fails.append("AI_DISCLOSURE_NOT_SET")
    m["tags"] = len(job.get("tags") or [])
    if m["tags"] < 5:
        warns.append(f"FEW_TAGS={m['tags']}")
    if len(job.get("title", "")) > 70:
        warns.append("TITLE_OVER_70_CHARS")
    if job.get("script_review") in (None, "", {}):
        warns.append("NO_HUMAN_SCRIPT_REVIEW_RECORDED")
    return {"status": "FAIL" if fails else "WARN" if warns else "PASS", "fails": fails, "warnings": warns, "metrics": m,
            "note": "deterministic lint only; factual accuracy and originality require the named human reviewer"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--job", required=True)
    r = lint(json.loads(Path(ap.parse_args(argv).job).read_text()))
    print(json.dumps(r, indent=2)); return 1 if r["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
