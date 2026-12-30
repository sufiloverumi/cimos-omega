"""Batch 46 (2026-12-13) sources: next_script_batch from the render_request plan (MON 1; 1 script), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 23/24. Every source was fetched on 2026-12-13
(UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched page, and
no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: the Money Systems script ends with a loop callback.
Run: python3 omega-one/batch-46-2026-12-13/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-13"


def s(url, title, supports):
    return {"url": url, "title": title, "supports": supports, "retrieved_on": D}


def sc(text, intent, visual):
    return {"text": text, "visual_intent": intent, "visual": visual}


def ck(*items):
    return {"kind": "checklist", "items": list(items)}


def fl(*steps):
    return {"kind": "flow", "steps": list(steps), "loop": False}


def cmp(lt, lp, rt, rp):
    return {"kind": "compare", "left": {"title": lt, "points": [lp]}, "right": {"title": rt, "points": [rp]}}


def num(value, label):
    return {"kind": "number", "value": value, "label": label}


def bars(title, items, unit, hi=0):
    return {"kind": "bars", "title": title, "items": [list(x) for x in items], "unit": unit, "highlight": hi}


def tl(*events):
    return fl(*[f"{a}: {b}" for a, b in events])


ITEMS = {
"MONEY-SYSTEMS": [
 {"n": 2, "title": "Debt Collector Calls: The 7-in-7 Rule Explained",
  "title_candidates": ["Debt Collector Calls: The 7-in-7 Rule Explained",
                       "Debt Collector Calls Limited to 7 in 7 Days",
                       "Debt Collector Calls: What Counts and What Doesn't",
                       "Debt Collector Rules: Calls, Voicemails and Texts"],
  "script": "A collector who calls about one debt more than seven times in seven days risks a presumed violation of law. That's the CFPB's Debt Collection Rule, effective since November 30, 2021. It bars calls within seven days after a phone conversation with you about that debt. Here's what counts. Calls that go to voicemail count toward the cap. Texts and emails don't. Collectors are generally prohibited from contacting you before 8 a.m. or after 9 p.m., or at work if they know you're not allowed personal calls there. You can ask a collector to stop contacting you. Keep a call log with dates and times, because more than seven calls in seven days about one debt is presumed to break the law. Follow The Money Systems for consumer rules with sources.",
  "scenes": [sc("Over 7 calls in 7 days? Presumed violation", "hook stakes", num("7 in 7", "calls per debt before a presumed violation")),
             sc("CFPB rule since November 30, 2021", "rule", tl(("Nov 30, 2021", "Debt Collection Rule effective"), ("Now", "call cap applies"))),
             sc("Per debt: more than 7 calls in 7 days", "cap", num("7", "calls in 7 days, per debt")),
             sc("Talked on the phone? 7-day pause", "cooldown", fl("Phone conversation about the debt", "No calls for 7 days")),
             sc("Voicemails count, texts don't", "what counts", cmp("Counts toward cap", "calls to voicemail", "Doesn't count", "texts and emails")),
             sc("Not before 8 a.m. or after 9 p.m.", "times", ck("Before 8 a.m.: no", "After 9 p.m.: no", "At work if not allowed: no")),
             sc("Keep a call log", "takeaway", ck("Date and time", "Which debt", "Voicemail or answered"))],
  "sources": [s("https://www.consumerfinance.gov/ask-cfpb/when-and-how-often-can-a-debt-collector-call-me-on-the-phone-en-2110/", "CFPB: When and how often can a debt collector call me on the phone?",
                "A debt collector is presumed to violate the law if they call you about a particular debt more than seven times within a seven-day period, or within seven days after engaging in a telephone conversation with you about the particular debt; placing a telephone call includes calls that go into voicemail; the presumptions only apply to telephone calls and don't apply to other forms of communication, including text messages and emails; they are generally prohibited from contacting you before 8 a.m. or after 9 p.m.; if they are aware you are not allowed to receive personal calls at work, they're not allowed to contact you there; you have a right to ask a debt collector to stop contacting you; the limits generally apply per debt."),
              s("https://www.consumerfinance.gov/archive/blog/understand-how-cfpb-debt-collection-rule-impacts-you/", "CFPB blog (archived): Understand how the CFPB's Debt Collection Rule impacts you",
                "On November 30, 2021, the CFPB's new Debt Collection Rule became effective; a collector is presumed to violate the rule by calling more than seven times within a seven-day period, or within seven days after engaging in a phone conversation with you about a particular debt; the presumptions do not apply to texts or emails."),
              s("https://www.consumerfinance.gov/rules-policy/regulations/1006/14/", "12 CFR 1006.14 (Regulation F): Harassing, oppressive, or abusive conduct",
                "A debt collector is presumed to violate the rule by placing a telephone call to a person in connection with the collection of a particular debt more than seven times within seven consecutive days, or within seven consecutive days after having had a telephone conversation with the person about that debt; placing a telephone call includes conveying a ringless voicemail but does not include sending an electronic message such as a text message or an email.")],
  "primary_query": "debt collector calls", "hashtags": ["#TheMoneySystems", "#DebtCollection", "#ConsumerRights", "#Shorts"],
  "tags": ["debt collector calls", "regulation f", "7 in 7 rule", "debt collection rule", "cfpb debt collection"],
  "description": "Debt collector calls are capped: under the CFPB's Debt Collection Rule, effective November 30, 2021, a collector is presumed to break the law by calling about one debt more than seven times in seven days, or within seven days after a phone conversation about it. Voicemails count; texts and emails don't. Calls before 8 a.m. or after 9 p.m. are generally off limits. Sources: CFPB Ask CFPB; CFPB blog; 12 CFR 1006.14. Question for you: has a collector ever called you more than seven times in a week? Education only.",
  "factors": [80, 72, 72, 76, 82, 70, 86], "rationale": "Holiday-season spending pushes more accounts into collections in the new year; most Shorts push scripted phrases to say to collectors and skip the actual Regulation F call cap, the seven-day pause after a conversation, and the voicemail-counts, texts-don't detail.",
  "hypothesis": "A stakes hook with a number title and a loop ending tests stayed-to-watch on Money Systems."}],
}

for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
