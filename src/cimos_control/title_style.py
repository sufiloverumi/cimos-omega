"""Owner rule 2026-12-23: every posted title carries one emoji, every description opens with one, and every new script's
title and description carry a number, "$", days, "million" or a strong keyword.

The emoji is added when the Buffer post is created, so approved videos waiting in stock are covered without changing
their approved record. It is picked from the title's own words, else from the channel's set by a hash of the title.
Numbers and claims are never added here: packaging_score still blocks a figure or power word the script does not support.
"""
from __future__ import annotations

import hashlib
import re

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u231A-\u23FF\u2B50]")
_MARKS = re.compile(EMOJI.pattern[:-1] + "\uFE0F\u200D]")
TITLE_MAX = 100          # YouTube's limit
TOPICS = (
    (r"scams?|fraud\w*|warning|mistakes?|never|don'?t", "⚠️"), (r"mortgage\w*|house|home|rent\w*|closing", "🏠"),
    (r"ira|roth|401\(?k\)?|retire\w*|529|hsa|rmds?", "🏦"), (r"deadline|due|days?|late|hours?", "⏰"),
    (r"champagne|wine|brut", "🍾"), (r"tequila|whisky|whiskey|cognac", "🥃"), (r"beef|ham|iberico", "🥩"),
    (r"cheese|parmigiano\w*", "🧀"), (r"panettone|cake|chocolate", "🍰"), (r"watch\w*|chronomet\w*|clocks?", "⌚"),
    (r"diamonds?|gems?|gold|jewel\w*|pearls?", "💎"), (r"couture|fashion|silk|leather|cashmere", "👗"),
    (r"moon|supermoon|eclipse", "🌕"), (r"stars?|meteors?|planets?|galaxy|space|nasa", "🌠"),
    (r"ocean|sea|water|rain|snow|ice", "🌊"), (r"earth|earthquakes?|volcano\w*", "🌍"),
    (r"phones?|iphone|android", "📱"), (r"tv|hdmi|movies?", "📺"), (r"wi-?fi|router", "📶"),
    (r"passwords?|passkeys?|privacy|security|hack\w*", "🔐"), (r"ai|chatgpt|voice", "🤖"),
    (r"tax\w*|irs|deductions?|1099\S*|w-2|form", "🧾"), (r"credit|debt|loans?|bank\w*|payment\w*", "💳"),
    (r"\w*\$\w*|money|income|gift\w*|sav\w*|cash|costs?|price\w*", "💰"),
)
DEFAULTS = {"DAAS-FINANCE": ("💰", "📈", "🏦"), "MONEY-SYSTEMS": ("💵", "💡", "📊"), "DAAS-BUSINESS": ("💼", "📊", "🚀"),
            "DAAS-TECH": ("💡", "⚡", "🔍"), "DAAS-LUXURY": ("✨", "👑", "💎"), "DAAS-FACTS": ("🤯", "🔍", "😮")}
HOOK = re.compile(
    r"\d|[$%]|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|millions?|billions?"
    r"|days?|weeks?|months?|years?|hours?|minutes?|deadline|free|secret|hidden|never|always|stop|truth|myth|mistakes?"
    r"|warning|surprising|scams?|penalt\w+|limit)\b", re.I)
# Title frameworks (owner approved 2026-12-23): contrast, stakes, curiosity, number. Order matters: the first match names the frame.
EARLY_CHARS = 30           # the hook belongs in the first 30 characters
FRAMES = (
    ("contrast", re.compile(r"\bvs\b|\$[\d,.]+.*\$[\d,.]+|\bnot\b|\bisn'?t\b|\bbut\b|\binstead\b", re.I)),
    ("stakes", re.compile(r"\b(?:never|stop|don'?t|can'?t|miss|lose|without|before|scams?|warning|mistakes?|penalt\w+|deadline|break)\b", re.I)),
    ("curiosity", re.compile(r"\?|\b(?:real reason|why|what|secret|hidden|truth|myth|nobody|only)\b", re.I)),
    ("number", re.compile(r"\d|\$|%")))
# nobody did these things: the videos are AI-narrated, so a first-person claim would be invented
FAKE_STORY = re.compile(r"(?:^|[,:(]\s*|\b(?:[Hh]ow|[Ww]hy|[Ww]hat|[Ww]hen|[Ii]f|and|because)\s+)(?:I(?:'m|'ve|'d)?|[Ww]e)\s+\w|\b[Mm]y\b", re.M)
RULE_FROM = "20261224"     # ids dated before the rule are not failed by it


def pick(title: str, channel_key: str) -> str:
    if "$" in title:
        return "💰"
    for rx, emoji in TOPICS:
        if re.search(rf"(?<!\w)(?:{rx})(?!\w)", title, re.I):
            return emoji
    options = DEFAULTS.get(channel_key, ("✨",))
    return options[int(hashlib.sha256(title.encode()).hexdigest(), 16) % len(options)]


def styled_title(title: str, channel_key: str) -> str:
    if EMOJI.search(title):
        return title
    emoji = pick(title, channel_key)
    return f"{title} {emoji}" if len(title) + len(emoji) + 1 <= TITLE_MAX else title


def styled_description(description: str, title: str, channel_key: str) -> str:
    return description if not description or EMOJI.search(description[:125]) else f"{pick(title, channel_key)} {description}"


def plain(text: str | None) -> str:
    """The text without emoji, for matching a public title with the approved one."""
    return re.sub(r"\s+", " ", _MARKS.sub("", text or "")).strip()


def title_frame(title: str) -> str:
    t = plain(title)
    return next((name for name, rx in FRAMES if rx.search(t)), "none")


def hook_is_early(title: str) -> bool:
    """The number, stake, contrast or question starts within the first 30 characters."""
    t = plain(title)
    return any(m.start() < EARLY_CHARS for rx in (HOOK, *(rx for _, rx in FRAMES)) for m in [rx.search(t)] if m)


def rule_problems(job: dict) -> list[str]:
    m = re.match(r"[A-Z]+-(\d{8})-", job.get("content_id", ""))
    if not m or m.group(1) < RULE_FROM:
        return []
    out = []
    if not HOOK.search(plain(job.get("title"))):
        out.append("TITLE_NO_VIRAL_HOOK (owner rule: a true $ amount, number, days, million, or a strong keyword in every title)")
    elif not hook_is_early(job.get("title", "")):
        out.append(f"TITLE_NO_VIRAL_HOOK_EARLY (put the number, stake or question in the first {EARLY_CHARS} characters)")
    if FAKE_STORY.search(plain(job.get("title"))):
        out.append("TITLE_FAKE_FIRST_PERSON (no 'I did...' or 'my...' titles: the narrator is AI, so the story would be invented)")
    if not HOOK.search(plain(job.get("description"))[:125]):
        out.append("DESC_NO_VIRAL_HOOK (owner rule: the same in the first 125 characters of every description)")
    return out
