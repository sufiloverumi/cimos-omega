"""Spoken form of a script: what the narrator says for symbols the phonemizer reads wrongly.

Applied only to the text handed to Kokoro. The script, titles, on-screen text, word counts and editorial evidence keep the written form.
Measured on kokoro-onnx 0.6.1 (espeak en-us) on 2026-12-21: "$72,000" was spoken "dollar seventy two thousand", "401(k)" as
"four hundred one k", APR as "apra", IRA as "eera", SEC as "seck" and FDIC as one word.
Every rule is a pure text substitution, so the same script always gives the same narration.
"""
from __future__ import annotations

import re

# Conventionally spelled out, but read as a word by the phonemizer. Names said as words (NASA, FINRA, HUD, FICO, SEP, COLA) stay out.
SPELLED = ("AARP", "APR", "APY", "BNIC", "BOI", "CAC", "EIN", "FAA", "FDIC", "GIA", "IDC", "IRA", "SEC", "UHD", "XO")
_SPELLED = re.compile(r"\b(" + "|".join(SPELLED) + r")(s?)\b(?!-[A-Za-z])")

_SCALE = {"k": "thousand", "m": "million", "b": "billion", "t": "trillion"}
_NUM = r"\d[\d,]*(?:\.\d+)?"
_MONEY = re.compile(rf"(?P<neg>[-\u2212])?\$(?P<n>{_NUM})(?:(?P<suffix>[KMBT])\b|\s+(?P<scale>thousand|million|billion|trillion)\b)?(?P<plus>\+)?")
_RANGE = re.compile(rf"\$({_NUM})[-\u2013\u2014]\$?({_NUM})(?![\d-])")
_SPAN = re.compile(rf"\b(from|between|run|runs|cost|costs) \$({_NUM}) (to|and) (?=\${_NUM}(?!\s+(?:thousand|million|billion|trillion)\b|[KMBT]\b))")
_DETERMINER = re.compile(r"\b(?:a|an|the|that|this|each|every|another|its|his|her|their|your|our|own|separate|extra|full|flat)\s+$", re.I)
_FUNCTION = frozenset("""a about above across after against ago all also an and any are as at back because been before below between but by
can cannot could did do does down during each even every extra for forward from generally had has have he her his i if in instead into is it
its just less may might more most must no not now of off on once only or our out over per plus should since so still than that the their then
they this through times to today together too total toward towards under until up versus was we were when where which while who will with
within without would you your applies becomes buys comes counts covers goes remains rises stays""".split())

_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen "
         "nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
_DECADES = {"0": "hundreds", "1": "tens", "2": "twenties", "3": "thirties", "4": "forties", "5": "fifties", "6": "sixties", "7": "seventies",
            "8": "eighties", "9": "nineties"}
_MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
_YEAR = re.compile(rf"(?P<lead>\b(?:[Ii]n|[Ss]ince|until|till|circa|Act|(?:back|up) to|(?:{_MONTHS})(?:\s+\d{{1,2}},)?)\s+)(?P<y>1[1-9]\d\d)\b(?![\d,.]*\d|%|-)")
_DECADE = re.compile(r"\b(1[1-9]|20)(\d)0s\b")
_DOTTED = re.compile(r"\b(?:[A-Za-z]\.){2,4}(\s*$)?")          # each dot is spoken as a pause: "U.S." took 0.4 s longer than "U-S"
_PLAN = re.compile(r"\b40([13])\s?\(?([kb])\)?(?![\w)])", re.I)


def _two(n: int) -> str:
    if n < 20:
        return _ONES[n]
    return _TENS[n // 10] + ("-" + _ONES[n % 10] if n % 10 else "")


def _year(m: re.Match) -> str:
    hi, lo = divmod(int(m["y"]), 100)
    tail = "hundred" if lo == 0 else "oh " + _ONES[lo] if lo < 10 else _two(lo)
    return f"{m['lead']}{_two(hi)} {tail}"


def _decade(m: re.Match) -> str:
    if m[1] == "20" and m[2] in "01":        # "2000s"/"2010s" are read correctly enough and have no short form
        return m[0]
    return f"{_two(int(m[1]))} {_DECADES[m[2]]}"


def _money(m: re.Match) -> str:
    text = m.string
    after = re.match(r"(?:-|\s+)([A-Za-z][\w'’]*)", text[m.end():])
    joined = text[m.end():m.end() + 1] == "-" and after
    adjective = bool(joined or (after and not m["n"].endswith(",") and after[1].lower() not in _FUNCTION and _DETERMINER.search(text[:m.start()])))
    n = m["n"].rstrip(",")
    trail = m["n"][len(n):]
    scale = m["scale"] or (_SCALE[m["suffix"].lower()] if m["suffix"] else "")
    sign = "minus " if m["neg"] else ""
    plus = " plus" if m["plus"] else ""
    cents = re.fullmatch(r"([\d,]+)\.(\d\d)", n)
    if cents and not scale:
        whole, c = cents[1], int(cents[2])
        parts = []
        if whole.replace(",", "").strip("0"):
            parts.append(f"{whole} dollar" + ("" if whole == "1" or adjective else "s"))
        if c or not parts:
            parts.append(f"{c} cent" + ("" if c == 1 or adjective else "s"))
        return sign + " and ".join(parts) + plus + trail
    unit = "dollar" if adjective or (n == "1" and not scale) else "dollars"
    return f"{sign}{n}{' ' + scale if scale else ''} {unit}{plus}{trail}"


def spoken_form(script: str) -> str:
    """The text to synthesize. Text without the listed symbols comes back unchanged."""
    out = _RANGE.sub(r"\1 to $\2", script)              # "$20-$40" -> "20 to $40" -> "20 to 40 dollars"
    out = _SPAN.sub(r"\1 \2 \3 ", out)                      # "from $10,000 to $15,000": the unit is said once, at the end
    out = _MONEY.sub(_money, out)
    out = _PLAN.sub(lambda m: f"four oh {'one' if m[1] == '1' else 'three'} {m[2].upper()}", out)
    out = _DOTTED.sub(lambda m: "-".join(re.findall("[A-Za-z]", m[0])).upper() + ("." if m[1] is not None else ""), out)
    out = re.sub(r"\bP/E\b", "P-E", out)
    out = _DECADE.sub(_decade, out)
    out = _YEAR.sub(_year, out)
    # "A-A" is read "ay uh"; "AA" is read as two clear letters (F-AA, AA-R-P)
    return _SPELLED.sub(lambda m: "-".join(m[1]).replace("A-A", "AA") + ("'s" if m[2] else ""), out)


_ONES = ("", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
         "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
# Narration length, fitted on 27 scripts synthesized with the pinned Kokoro model at speed 0.92 (2026-12-23), then raised 4.5% to match
# three measured pipeline runs. Error is about 2 s, at most 5 s.
_LETTER_S, _PAUSE_S = 0.0753, 0.1273
# produce_one may change the speed once, within 0.80-1.10, to reach 50-59 s. That rescues a first take of about 45-68 s.
FIRST_TAKE_S = (46.0, 66.0)


def _say(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + _ONES[n % 10]
    for size, name in ((10**12, "trillion"), (10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= size:
            return _say(n // size) + name + _say(n % size)
    return ""


def estimate_seconds(script: str) -> float:
    """Expected narration length. A word count cannot see that "$173,000" takes as long to say as six ordinary words."""
    text = re.sub(r"\d[\d,]*", lambda m: _say(int(m[0].replace(",", ""))) or "zero", spoken_form(script))
    return round(_LETTER_S * len(re.findall("[A-Za-z]", text)) + _PAUSE_S * len(re.findall("[.?!:,;]", text)), 1)
