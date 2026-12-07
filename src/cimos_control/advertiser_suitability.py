"""Advertiser-suitability screen for scripts, titles and descriptions (YouTube advertiser-friendly content guidelines,
support.google.com/youtube/answer/6162278). Deterministic, offline, $0.

Two levels:
- BLOCK: profanity, sexual or graphic terms. These risk limited or no ads on a monetized Short, and none of our six
  niches needs them. The batch lint fails.
- REVIEW: guideline categories where educational context is usually fine (scams explained to protect viewers, historical
  wars, legal drugs in medicine). Advice only: the writer confirms that the framing is educational and non-graphic.
Lexical screening finds candidates; it is not a judgment of the whole video.
"""
from __future__ import annotations

import re

BLOCK = {
    "inappropriate_language": r"\b(?:fuck\w*|shit\w*|bitch\w*|asshole|bastard|damn(?:ed)?|crap|wtf|f\*+k|s\*+t)\b",
    "adult_content": r"\b(?:porn\w*|nude|nudity|xxx|onlyfans|erotic\w*)\b",   # not "sex" (demographics) or "naked eye"
    "graphic_violence": r"\b(?:gore|gory|decapitat\w*|dismember\w*|mutilat\w*|bloodbath|massacre)\b",
}
REVIEW = {
    "violence": r"\b(?:kill(?:ed|ing|s)?|murder\w*|shoot(?:ing)?|stabb\w*|bomb\w*|terror\w*|war crimes?)\b",
    "harmful_or_dangerous": r"\b(?:overdose|suicide|self-harm|poison(?:ed|ing)?|explosive)\b",
    "recreational_drugs": r"\b(?:cocaine|heroin|meth|marijuana|cannabis|weed|lsd)\b",
    "firearms": r"\b(?:gun|guns|rifle|firearm|ammo|ammunition)\b",
    "dishonest_behavior": r"\b(?:hack (?:into|someone)|steal (?:a|someone)|launder\w*|evade tax\w*|fake (?:id|reviews?))\b",
    "tobacco_alcohol": r"\b(?:vape|vaping|cigarette\w*|tobacco|whiskey|vodka|drunk)\b",
    "shocking": r"\b(?:corpse|dead body|disgusting|horrific)\b",
    "adult_themes": r"\b(?:sexual(?:ly)?|harass\w*|abuse)\b",
}


def screen(job: dict) -> dict:
    text = " ".join([job.get("title", ""), job.get("description", ""), job.get("script", "")])
    block = {k: sorted(set(m.lower() for m in re.findall(p, text, re.I))) for k, p in BLOCK.items()}
    review = {k: sorted(set(m.lower() for m in re.findall(p, text, re.I))) for k, p in REVIEW.items()}
    return {"block": {k: v for k, v in block.items() if v}, "review": {k: v for k, v in review.items() if v}}


def lint(job: dict) -> list[str]:
    r = screen(job)
    return ([f"AD_SUITABILITY_BLOCK {k}: {', '.join(v)}" for k, v in r["block"].items()]
            + [f"AD_SUITABILITY_REVIEW {k}: {', '.join(v)} (keep it educational and non-graphic)" for k, v in r["review"].items()])
