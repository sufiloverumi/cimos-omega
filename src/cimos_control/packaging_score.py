"""Title, description, hashtag and CTA scoring (directive sections 2 and 5). Deterministic, offline, $0.

A score ranks candidates; it never approves. Blocking flags mark packaging that would be inaccurate or spammy, whatever
the score: a number in the title that the script never says, a power word ("Secret", "Hidden", "Warning"...) the script
does not support, clickbait phrases, engagement bait. The winning title is the highest-scoring candidate with no
blocking flag.

  PYTHONPATH=src python -m cimos_control.packaging_score job omega-one/batch-31-2026-12-04/jobs/FAC-20261204-001.json
  PYTHONPATH=src python -m cimos_control.packaging_score batch omega-one/batch-31-2026-12-04/jobs

Writers put 3-5 alternatives in a job's optional "title_candidates" list; growth.lint_job then warns when the chosen
title is not the best accurate candidate.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

POWER_WORDS = ("secret", "hidden", "explained", "mistake", "warning", "discover", "powerful", "surprising", "must-know",
               "truth", "never", "always")
# each power word is supported if the script/description contains one of these stems
POWER_SUPPORT = {"secret": ("secret", "little-known", "few people", "most people don't", "rarely"), "hidden": ("hidden", "hide", "fine print", "buried", "invisible", "not shown"),
                 "explained": ("",), "mistake": ("mistake", "error", "wrong", "cost", "penalt"), "warning": ("warn", "scam", "risk", "penalt", "fine", "danger", "avoid"),
                 "discover": ("discover", "found", "learn"), "powerful": ("power", "strong", "compound"), "surprising": ("surpris", "actually", "turns out", "not what", "unexpected"),
                 "must-know": ("deadline", "rule", "require", "must"), "truth": ("actually", "myth", "really"), "never": ("never",), "always": ("always",)}
CLICKBAIT = re.compile(r"\b(?:you won'?t believe|shocking|insane|mind[- ]?blowing|gone wrong|doctors hate|this one trick|100% guaranteed|guaranteed returns?|get rich)\b", re.I)
# CTA classification (YouTube fake-engagement policy, support.google.com/youtube/answer/3399767, checked 2026-12-04):
# YouTube ALLOWS encouraging viewers to subscribe, like, share or comment. It PROHIBITS content that solely exists to
# incentivize engagement, sub4sub, and promoting services that inflate metrics. OMEGA adds one stricter rule of its own
# (directive section 5, "no fake incentives"): no reward, prize or giveaway tied to an engagement action.
PROHIBITED_ENGAGEMENT = re.compile(
    r"\b(?:sub(?:scribe)?\s*(?:4|for)\s*sub(?:scribe)?|sub\s*4\s*sub|subscribe (?:to|and) (?:my|our) channel and i(?:'ll| will) subscribe"
    r"|(?:buy|get) (?:cheap )?(?:views|subscribers|subs|likes)|free (?:views|subscribers|subs|likes)"
    r"|(?:like|subscribe|comment|share)\w*[^.?!]{0,40}\b(?:to win|to be entered|for a chance|to get (?:a |your )?(?:free|prize|reward))"
    r"|first \d+ (?:people|commenters|subscribers)[^.?!]{0,30}\b(?:get|win|receive)|giveaway|free money)\b", re.I)
# allowed by YouTube, but generic: GROWTH MODE prefers a specific, context-aware CTA (advice only, never blocking)
GENERIC_ENGAGEMENT = re.compile(r"\b(?:like and subscribe|smash (?:that|the) like(?: button)?|hit (?:that|the) (?:like|subscribe) button|don'?t forget to (?:like|subscribe))\b", re.I)
BAIT = PROHIBITED_ENGAGEMENT   # backward-compatible name


def classify_cta(text: str) -> str:
    """'prohibited' (blocking), 'generic' (allowed, advice to make it specific) or 'genuine'."""
    if PROHIBITED_ENGAGEMENT.search(text or ""):
        return "prohibited"
    if GENERIC_ENGAGEMENT.search(text or ""):
        return "generic"
    return "genuine"
NUM = re.compile(r"(?<![A-Za-z0-9])\$?\d[\d,]*(?:\.\d+)?%?(?![A-Za-z0-9])")   # "Q4", "401k", "B2B" are names, not claims
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
STOP = set("a an the of to in on for and or is are your you it its this that with by at as be from how why what when do does can".split())
VISIBLE_TITLE_CHARS = 40       # Shorts title truncation (AgriciDaniel/claude-youtube shorts playbook); advice, not a gate
DESC_PREVIEW_CHARS = 125       # description preview length (same source); the keyword belongs inside it
BLOCKING = ("NUMBER_NOT_IN_SCRIPT", "POWER_WORD_UNSUPPORTED", "MISLEADING_RISK", "ENGAGEMENT_BAIT")


def _tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9$%']+", (text or "").lower()) if w not in STOP]


def _num_norm(s: str) -> str:
    return s.replace("$", "").replace(",", "").rstrip(".%")

_UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                                      "sixteen seventeen eighteen nineteen".split())}
_TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}
_SCALES = {"hundred": 100, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
_ORD = {"first": "one", "second": "two", "third": "three", "fifth": "five", "eighth": "eight", "ninth": "nine", "twelfth": "twelve"}


def _word_value(w: str) -> int | None:
    w = _ORD.get(w, w)
    if w.endswith("ieth"):
        w = w[:-4] + "y"
    elif w.endswith("th") and w[:-2] in _UNITS:
        w = w[:-2]
    return _UNITS.get(w, _TENS.get(w))


def spoken_numbers(text: str) -> set[float]:
    """Every number the narration states, digits or words ("two hundred fifty thousand" -> 250000, plus its parts)."""
    vals = {float(_num_norm(x)) for x in NUM.findall(text) if _num_norm(x).replace(".", "", 1).isdigit()}
    total = cur = 0; active = False; prev = ""
    for w in re.findall(r"[a-z]+|[^a-z\s]", text.lower().replace("-", " ")) + ["."]:
        v = _word_value(w)
        if v is not None:
            cur += v; active = True; vals.add(float(v))
        elif w in _SCALES and active:
            cur = max(cur, 1) * _SCALES[w] if w == "hundred" else cur
            if w != "hundred":
                total += max(cur, 1) * _SCALES[w]; vals.add(float(cur)); cur = 0
            vals.add(float(total + cur))
        elif w == "and" and active and prev == "hundred":   # "two hundred and five"; "fifty and sixty" are two numbers
            prev = w; continue
        else:
            if active:
                vals.add(float(total + cur))
            total = cur = 0; active = False
        prev = w
    return vals


def score_title(title: str, job: dict) -> dict:
    script, desc = job.get("script", ""), job.get("description", "")
    body = f"{script} {desc}".lower()
    query = (job.get("seo") or {}).get("primary_query", "")
    t = re.sub(r"#\w+", "", title or "").strip()
    flags, comp = [], {}
    n = len(t)
    comp["length"] = 15 if 30 <= n <= 60 else 8 if 20 <= n < 30 else 0
    if n > 60:
        flags.append("OVER_60_CHARS")
    words = t.split()
    if len(words) <= 4 and not NUM.search(t) and "?" not in t:
        flags.append("BARE_LABEL"); comp["payoff"] = 0
    else:
        comp["payoff"] = 15 if re.search(r"[:?]|\b(?:vs\.?|than|why|how|until|before|after|without|instead)\b", t, re.I) else 8
    q = _tokens(query)[:4]
    head = " ".join(_tokens(t[:VISIBLE_TITLE_CHARS]))   # the Shorts feed shows about the first 40 characters
    comp["keyword"] = 20 if q and sum(k in head for k in q) >= max(1, len(q) // 2) else 10 if q and any(k in " ".join(_tokens(t)) for k in q) else 0
    if q and comp["keyword"] < 20:
        flags.append(f"KEYWORD_AFTER_FIRST_{VISIBLE_TITLE_CHARS}_CHARS")
    nums = NUM.findall(t)
    comp["number"] = 15 if nums else 0
    script_nums = spoken_numbers(script + " " + desc)
    for x in nums:
        if float(_num_norm(x) or "nan") not in script_nums:
            flags.append(f"NUMBER_NOT_IN_SCRIPT {x}")
    comp["curiosity"] = 10 if re.search(r"\b(?:not|isn'?t|never|until|actually|why|without|but|vs\.?|really|hidden|wrong)\b|\?", t, re.I) else 0
    used = [p for p in POWER_WORDS if re.search(rf"\b{re.escape(p)}", t, re.I)]
    for p in used:
        if p != "explained" and not any(s and s in body for s in POWER_SUPPORT[p]):
            flags.append(f"POWER_WORD_UNSUPPORTED {p}")
    comp["power"] = 10 if len(used) == 1 else 5 if len(used) == 2 else 0
    if len(used) > 2:
        flags.append("POWER_WORD_STACKING")
    caps = [w for w in re.findall(r"[A-Za-z]{5,}", t) if w.isupper()]
    if caps:
        flags.append(f"EXCESSIVE_CAPS {' '.join(caps)}")
    if len(EMOJI.findall(t)) > 1:
        flags.append("EMOJI_EXCESS")
    if re.search(r"[!?]{2,}", t):
        flags.append("PUNCTUATION_EXCESS")
    if CLICKBAIT.search(t):
        flags.append("MISLEADING_RISK")
    comp["clean"] = 15 - 5 * sum(f.startswith(("EXCESSIVE_CAPS", "EMOJI_EXCESS", "PUNCTUATION_EXCESS", "POWER_WORD_STACKING", "OVER_60")) for f in flags)
    score = max(0, sum(comp.values()) - (30 if "BARE_LABEL" in flags else 0))
    return {"title": title, "score": min(100, score), "components": comp, "flags": flags,
            "blocking": [f for f in flags if f.startswith(BLOCKING)]}


def rank_titles(job: dict) -> list[dict]:
    cands = [job.get("title", "")] + [c for c in job.get("title_candidates", []) if c and c != job.get("title")]
    return sorted((score_title(c, job) for c in cands), key=lambda r: (bool(r["blocking"]), -r["score"]))


def best_title(job: dict) -> dict | None:
    r = rank_titles(job)
    return r[0] if r and not r[0]["blocking"] else None


def check_description(job: dict) -> list[str]:
    desc, out = job.get("description", ""), []
    first = desc.strip()[:DESC_PREVIEW_CHARS]
    q = _tokens((job.get("seo") or {}).get("primary_query", ""))[:4]
    if q and not any(k in _tokens(first) for k in q):
        out.append(f"DESC_KEYWORD_NOT_IN_FIRST_{DESC_PREVIEW_CHARS}_CHARS")
    toks = _tokens(desc)
    if len(toks) >= 20:
        top = max(set(toks), key=toks.count)
        if toks.count(top) >= 5 and toks.count(top) / len(toks) > 0.08:
            out.append(f"KEYWORD_STUFFING {top}")
    cta = max((classify_cta(desc), classify_cta(job.get("script", ""))), key=["genuine", "generic", "prohibited"].index)
    if cta == "prohibited":
        out.append("ENGAGEMENT_BAIT (incentivized engagement or sub4sub)")
    elif cta == "generic":
        out.append("CTA_GENERIC_ENGAGEMENT (allowed by YouTube; make it specific to the video)")
    if CLICKBAIT.search(desc):
        out.append("MISLEADING_RISK description")
    return out


NICHE = {"DAAS-LUXURY": "luxury watches horology jewelry gemology wine sommelier fashion craftsmanship design travel cars",
         "DAAS-TECH": "tech technology cybersecurity security privacy ai gadgets scams phonetips twofactor totp",
         "DAAS-FINANCE": "finance personalfinance investing investing101 taxes money retirement budgeting",
         "DAAS-BUSINESS": "business smallbusiness entrepreneur taxes taxtips bookkeeping payroll selfemployed startup",
         "MONEY-SYSTEMS": "money personalfinance banking credit budgeting debtfree realestate cashflow",
         "DAAS-FACTS": "facts science earthscience space astronomy nature history didyouknow physics"}


def check_hashtags(job: dict) -> list[str]:
    tags = [str(h) for h in job.get("hashtags", [])]
    out = []
    if not 2 <= len(tags) <= 4:
        out.append(f"HASHTAG_COUNT {len(tags)} (2-4)")
    if len({h.lower() for h in tags}) != len(tags):
        out.append("HASHTAG_DUPLICATE")
    body = " ".join([job.get("title", ""), job.get("description", ""), job.get("script", ""), job.get("channel_key", ""),
                     (job.get("seo") or {}).get("primary_query", "")]).lower().replace(" ", "").replace("-", "")
    for h in tags:
        word = h.lstrip("#").lower()
        parts = [p.lower() for p in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", h.lstrip("#"))] or [word]
        niche = set(NICHE.get(job.get("channel_key", ""), "").split()) | {"shorts"}
        if word not in niche and word not in body and not any(len(p) >= 4 and p in body for p in parts):
            out.append(f"HASHTAG_IRRELEVANT {h}")
    return out


def check_job(job: dict) -> dict:
    title = score_title(job.get("title", ""), job)
    warns = [f"PKG_TITLE_{f}" for f in title["flags"]] + [f"PKG_{f}" for f in check_description(job) + check_hashtags(job)]
    best = best_title(job)
    if job.get("title_candidates") and best and best["title"] != job.get("title"):
        warns.append(f"PKG_TITLE_NOT_BEST_CANDIDATE use: {best['title']}")
    return {"content_id": job.get("content_id"), "title_score": title["score"], "warnings": warns,
            "blocking": [w for w in warns if any(b in w for b in BLOCKING)]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("job"); j.add_argument("path")
    b = sub.add_parser("batch"); b.add_argument("jobs_dir")
    a = ap.parse_args(argv)
    paths = [a.path] if a.cmd == "job" else sorted(glob.glob(str(Path(a.jobs_dir) / "*.json")))
    res = []
    for p in paths:
        job = json.loads(Path(p).read_text())
        res.append({**check_job(job), "ranked": rank_titles(job) if a.cmd == "job" else None})
    json.dump(res if a.cmd == "job" else [{k: v for k, v in r.items() if k != "ranked"} for r in res], sys.stdout, indent=1)
    print()
    return 1 if any(r["blocking"] for r in res) else 0


if __name__ == "__main__":
    raise SystemExit(main())
