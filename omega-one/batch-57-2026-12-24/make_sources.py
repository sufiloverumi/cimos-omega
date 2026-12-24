"""Batch 57 (2026-12-24) sources: next_script_batch from the render_request plan (FAC 1, LUX 1; 2 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 21/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-24 UTC) and its `supports` note quotes or paraphrases that page. Every figure in a
script is copied from a fetched page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content IDs: FAC-20261224-001 and LUX-20261224-001 (no 20261224 IDs existed).
E7: both end on a payoff, because the three most recent FAC scripts hold 2 loops and the three most recent LUX scripts hold 2 loops;
a payoff keeps each channel's upload window at 2 loops of 4.
Run: python3 omega-one/batch-57-2026-12-24/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-24"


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


F = [80, 74, 72, 78, 82, 70, 78]

ITEMS = {
"DAAS-FACTS": [
 {"n": 1, "title": "Why New Year Is January 1: A Roman Law From 153 BC",
  "title_candidates": ["New Year on January 1: Rome Chose It in 153 BC",
                       "Why New Year Is January 1: A Roman Law From 153 BC",
                       "New Year's Day Used to Be in March. Here's Why",
                       "January 1 New Year: How Rome's Officials Moved It"],
  "script": "In 153 BC, Rome began its official year on January 1. "
            "Before that, Romans started the year in March. "
            "That's why September and December mean seventh month and tenth month. "
            "Rome's consuls, its top elected officials, had taken office in March. "
            "A new law made their terms begin on January 1. "
            "The idea: two extra months, January and February, to get organized. "
            "In 46 BC, Julius Caesar's new 365-day calendar kept that date. "
            "January was named for Janus, the god of beginnings, often shown with two faces. "
            "Medieval Europe later moved New Year to December 25 or March 25. "
            "The Gregorian calendar of 1582 eventually brought it back. "
            "England and the American colonies kept March 25 until 1752. "
            "So the midnight countdown celebrates when Roman officials started work. "
            "Follow DAAS Facts for the history hiding inside everyday dates.",
  "scenes": [sc("153 BC: the year starts Jan 1", "hook number", tl(("Before 153 BC", "year starts in March"), ("153 BC", "official year starts January 1"))),
             sc("September = seventh month", "the clue", cmp("September", "seventh month", "December", "tenth month")),
             sc("Consuls moved to January 1", "the reason", fl("Consuls took office in March", "New law, 153 BC", "Terms begin January 1")),
             sc("46 BC: Caesar's 365-day calendar", "the reform", num("365", "days in Julius Caesar's calendar, 46 BC")),
             sc("Janus: god of beginnings", "the name", cmp("Janus", "god of beginnings", "Two faces", "one looks back, one ahead")),
             sc("New Year moved, then returned", "the detour", tl(("Medieval Europe", "December 25 or March 25"), ("1582", "Gregorian calendar"), ("1752", "England and the American colonies"))),
             sc("Midnight honors Rome's officials", "payoff", ck("153 BC: consuls start January 1", "46 BC: Caesar keeps it", "1752: England follows"))],
  "sources": [s("https://www.history.com/articles/new-year-march-ancient-rome", "History.com: Why the New Year once started in March in ancient Rome",
                "Ancient Romans celebrated the start of the year in March for centuries. Their terms began in March. In 153 B.C., a new law was put in place for the officials' tenures to begin on January 1. It is very much an administrative choice. The idea is to give them two extra months, January and February, to get organized. September and December meant seventh month and 10th month, respectively. In 46 B.C. Julius Caesar reformed the calendar; the new 365-day Julian calendar still decreed that their terms would begin on January 1. January was named after Janus, the god of beginnings and transitions. Some used December 25 as the new year, while others used March 25. The introduction of the Gregorian calendar in 1582 eventually led New Year's to return to January 1."),
              s("https://penelope.uchicago.edu/encyclopaedia_Romana/calendar/consuls.html", "Encyclopaedia Romana (University of Chicago): the consular year",
                "From 222 BC they assumed office on March 15 (the Ides of March). In 153 BC, however, consuls began to assume power on January 1 (the Kalends of January). Why the consular year began on January 1 was due to the Second Celtiberian War."),
              s("https://www.nationalgeographic.com/history/article/the-new-year-once-started-in-march-heres-why", "National Geographic: The new year once started in March. Here's why",
                "The calendar year began in March (Martius), named after the Roman god Mars. Named after Janus, the god of time, transitions, and beginnings, January was an invention of the ancient Romans. Janus is typically depicted as having two faces. Only with Gregory's 1582 reform did January 1 really stick as the beginning of the new year, for many."),
              s("https://www.livescience.com/32913-why-does-the-new-year-start-on-january-1st.html", "Live Science: Why does the new year start on January 1st?",
                "That was the day that the two consuls, the highest elected political officials in Rome, took office. Caesar created the Julian calendar in 46 B.C. The holiday was moved around, including Dec. 25 and March 25. This change wasn't officially implemented by England until 1752. Up until then, England and the American colonies had celebrated the new year on March 25.")],
  "primary_query": "why is New Year on January 1", "hashtags": ["#DAASFacts", "#History", "#NewYear", "#Shorts"],
  "tags": ["why is New Year on January 1", "New Year history", "Roman calendar", "153 BC consuls", "Julian calendar", "Janus January", "New Year in March"],
  "description": "Why is New Year on January 1? In 153 BC, Rome's consuls began their terms on January 1 instead of March, giving them two extra months to get organized. That's why September and December mean seventh and tenth month. Julius Caesar's 365-day calendar of 46 BC kept the date; January was named for Janus, god of beginnings. Medieval Europe moved New Year to December 25 or March 25; the Gregorian calendar of 1582 brought it back, and England and the American colonies switched from March 25 in 1752. Sources: History.com; Encyclopaedia Romana (UChicago); National Geographic; Live Science. Question for you: which date would you pick to start the year?",
  "factors": F, "rationale": "Facts seasonal (New Year's Eve in 7 days; Facts pattern: an everyday question, a counterintuitive mechanism): Facts has covered the ball drop and the 1582 skipped days but never why the year starts on January 1; most New Year origin videos credit Caesar alone and skip the 153 BC consular law and the March clue in September-December.",
  "hypothesis": "A number hook (153 BC) with a number title on a seasonal history question holds Facts viewers as well as science explainers."}],
"DAAS-LUXURY": [
 {"n": 1, "title": "Traditional Balsamic Costs $50: Why It Ages 12 Years",
  "title_candidates": ["Traditional Balsamic Costs $50: Why It Ages 12 Years",
                       "Traditional Balsamic of Modena: The 12-Year Rule",
                       "Real Balsamic Vinegar Costs $50 for 100 ml. Here's Why",
                       "Balsamic Vinegar DOP vs IGP: What the Label Means"],
  "script": "Real traditional balsamic costs about $50 for 100 milliliters. "
            "Traditional Balsamic Vinegar of Modena DOP must age no less than 12 years. "
            "After 25 years, it can be called Extravecchio. "
            "The rulebook allows only grape must, cooked in open vats. "
            "Preserved must, or must with any additives, is prohibited. "
            "The grapes, including Lambrusco and Trebbiano, are grown in the province of Modena, where it's aged and bottled. "
            "Families age it in batteries of wooden barrels. "
            "Before sale, it must pass an analytical and sensory examination. "
            "It ships only in the original bottle by designer Giorgetto Giugiaro, with a numbered seal. "
            "Cheaper bottles labeled IGP are generally aged for less time and might contain wine vinegar. "
            "So look for the word Tradizionale and that seal before you pay. "
            "Follow DAAS Luxury for the rules behind famous food labels.",
  "scenes": [sc("$50 for 100 ml", "hook stake", num("$50", "about, for 100 ml of traditional balsamic")),
             sc("At least 12 years", "the rule", bars("Minimum ageing", [("Affinato", 12), ("Extravecchio", 25)], " years", 1)),
             sc("Only cooked grape must", "ingredients", cmp("Allowed", "grape must cooked in open vats", "Prohibited", "preserved must or additives")),
             sc("Made only in Modena", "the place", ck("Grapes grown in the province of Modena", "Aged there", "Bottled there")),
             sc("Batteries of wooden barrels", "the process", fl("Cooked must", "Battery of wooden barrels", "12+ years", "Sensory exam")),
             sc("One bottle, numbered seal", "the package", ck("Original Giugiaro bottle", "Numbered seal", "Passed the exam")),
             sc("DOP vs IGP", "payoff", cmp("Tradizionale DOP", "12+ years, must only", "Balsamic IGP", "less ageing, may contain wine vinegar"))],
  "sources": [s("https://www.balsamicotradizionale.it/en/the-product-specifications", "Consorzio Aceto Balsamico Tradizionale di Modena: the product specifications",
                "In any case no less than 12 years, respecting the traditional procedures. Extravecchio may be used for products that have been aged for no less than 25 years. Must is cooked at atmospheric pressure in open vats. The use of preserved must and/or must containing any additives or additional substances is prohibited. Lambrusco (all varieties and clones); Ancellotta, Trebbiano. The grapes must be grown within the traditional boundaries of the province of Modena. Processing, obligatory ageing and bottling operations must all take place in the province of Modena. Must pass the analytical and sensory examination before it can be marketed. Marked with a non-reusable seal with serial number."),
              s("https://www.balsamicotradizionale.it/en/the-product/", "Consorzio Aceto Balsamico Tradizionale di Modena: the product",
                "At least 12 years for Affinato and at least 25 years for Extravecchio. Every family ages their balsamic vinegar in batteries of wooden barrels. Arrives on your tables only in the original bottle created by designer Giorgetto Giugiaro. The one with numbered seal and certified hologram guaranteed and controlled by the Consorzio di Tutela. Passes an organoleptic exam performed by a panel of expert tasters."),
              s("https://www.atlasobscura.com/foods/traditional-balsamic-vinegar", "Atlas Obscura: Traditional balsamic vinegar",
                "About $50 for a 100-milliliter bottle for affinato. Less expensive bottles are designated as IGP (Protected Geographical Indication); they're generally aged for less time and might contain wine vinegar.")],
  "primary_query": "traditional balsamic", "hashtags": ["#DAASLuxury", "#Balsamic", "#Modena", "#Shorts"],
  "tags": ["traditional balsamic vinegar", "Aceto Balsamico Tradizionale", "balsamic vinegar of Modena DOP", "DOP vs IGP balsamic", "Extravecchio balsamic", "why balsamic is expensive", "Italian food labels"],
  "description": "Traditional balsamic vinegar costs about $50 for 100 ml because Traditional Balsamic Vinegar of Modena DOP must age at least 12 years (Extravecchio: 25). The rules allow only grape must cooked in open vats, no preserved must or additives, grapes grown in the province of Modena, ageing and bottling there, an analytical and sensory exam, the original Giugiaro bottle and a numbered seal. IGP balsamic is generally aged less and might contain wine vinegar. Sources: Consorzio Aceto Balsamico Tradizionale di Modena (specifications; the product); Atlas Obscura. Question for you: have you ever tasted balsamic aged 12 years or more?",
  "factors": F, "rationale": "Luxury pattern (one object, why it costs what it does; holiday food gifts this week): Luxury has covered Parmigiano, Stilton and Iberico rules but never balsamic; most balsamic videos are recipes or taste tests that skip the 12-year legal minimum, the must-only rule and the DOP vs IGP difference.",
  "hypothesis": "A price-stakes hook with a number title on a food-label rule extends the Luxury label-law series that already runs on Champagne, Stilton and Harris Tweed."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
