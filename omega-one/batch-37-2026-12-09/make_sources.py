"""Batch 37 (2026-12-09) sources: next_script_batch from the render_request plan (Luxury 1), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 23/24. Topic: platinum jewelry quality marks
under the FTC Jewelry Guides (16 CFR 23.6), a holiday-gift angle no earlier batch covers (gold karats, sterling, vermeil
and hallmarks are covered; platinum is not). Every source was fetched on 2026-12-09 (UTC) and its `supports` note
paraphrases or quotes that page; figures are copied from the fetched text, and no `computed` evidence entries are needed,
so omega-one/policy/ is untouched. E7: loop ending.
Run: python3 omega-one/batch-37-2026-12-09/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-09"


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


ITEMS = {
"DAAS-LUXURY": [
 {"n": 1, "title": "Platinum Jewelry Marks: What Does 950 Pt Mean?",
  "title_candidates": ["Platinum Jewelry Marks: What Does 950 Pt Mean?", "Platinum Ring Stamps: 950, 900 and 850 Explained",
                       "Platinum Jewelry: The FTC 950 Parts Rule", "Platinum or Not? How to Read a Ring Stamp"],
  "script": "Is your platinum ring really 950 parts per thousand pure? Under the FTC Jewelry Guides, section 23.6, a ring stamped just platinum must be. At 850, 900 or 950 parts, the number goes first, as in 900 Pt. Below 850 parts, the mark must also state the other platinum group metals, as in 600 platinum, 350 iridium. Between 500 and 850 parts with a base metal like cobalt, sellers must list every metal with its percentage and disclose that it may not have the same attributes as traditional platinum. Under 500 parts, it shouldn't be called platinum at all. A platinum coating must be labeled as coated or plated. Buying a ring this holiday? Turn the band over and read the number: platinum alone means 950 parts per thousand. Follow DAAS Luxury for more luxury labels decoded.",
  "scenes": [sc("Really 950 parts pure?", "hook stamp", num("950", "parts per thousand pure platinum for an unqualified platinum mark")),
             sc("FTC Jewelry Guides, 23.6", "rule", ck("FTC Jewelry Guides", "16 CFR 23.6", "Platinum quality marks")),
             sc("Number first: 850, 900, 950", "tiers", {"kind": "bars", "title": "Marks with the number first (parts per thousand)", "items": [["850 Pt.", 850], ["900 Pt.", 900], ["950 Pt.", 950]], "unit": "ppt", "highlight": 2}),
             sc("Below 850: name the metals", "pgm", cmp("950 Pt.", "platinum alone", "600 Pt. 350 Ir.", "other metals named")),
             sc("500 to 850: full disclosure", "base metal", ck("Every metal by name", "Percentage of each", "May not match traditional platinum")),
             sc("Under 500: not platinum", "floor", fl("Under 500 parts", "No platinum mark", "No platinum description")),
             sc("Read the number first", "takeaway", fl("Turn the band over", "Find the number", "950 = platinum alone"))],
  "sources": [s("https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-23/section-23.6", "eCFR: 16 CFR 23.6 Misuse of the words platinum, iridium, palladium, ruthenium, rhodium, and osmium (up to date as of 10/22/2026)",
                "Platinum group metals are platinum, iridium, palladium, ruthenium, rhodium and osmium; unqualified Platinum or its abbreviation is misleading unless the item is composed throughout of 950 parts per thousand pure platinum; a platinum surface layer or coating must be qualified as coated; Platinum with a parts-per-thousand number is misleading below 850 parts per thousand pure platinum unless the other platinum group metal content is stated; Platinum may not be used for products not composed throughout of at least 500 parts per thousand pure platinum; 500 to under 850 parts per thousand without 950 parts per thousand platinum group metal needs a clear and conspicuous disclosure of the full composition by name and percentage of each metal and that the product may not have the same attributes as traditional platinum; abbreviations Plat. or Pt.; 850, 900 or 950 parts per thousand may be marked Platinum if preceded by the number, examples 950Pt., 900Pt., 850Pt.; examples 600Pt.350Ir. and 585 Pt., 415 Co."),
              s("https://www.law.cornell.edu/cfr/text/16/23.6", "16 CFR 23.6 Misuse of the words platinum, iridium, palladium, ruthenium, rhodium, and osmium (Cornell LII)",
                "Same rule text: 950 parts per thousand for unqualified Platinum; number-first marks at 850, 900 or 950 parts per thousand; other platinum group metals stated with their parts per thousand when at least 950 parts per thousand platinum group metal and at least 500 parts per thousand pure platinum, example 600Plat.350Irid.; coated or plated items must be qualified."),
              s("https://www.ftc.gov/business-guidance/resources/advertising-platinum-jewelry", "FTC business guidance (December 2010, modified May 29, 2025): Advertising Platinum Jewelry",
                "Plain-language summary of the platinum guides: items with less than 500 parts per thousand pure platinum should not be marked or described as platinum, even with a parts-per-thousand number or percentage; platinum and base metal alloys from 500 to 850 parts per thousand must disclose each metal by name with its percentage and that the item may not have the same attributes as traditional platinum, example 58.5% Platinum, 41.5% Cobalt.")],
  "primary_query": "platinum jewelry", "hashtags": ["#DAASLuxury", "#Platinum", "#FineJewelry", "#Shorts"],
  "tags": ["platinum jewelry", "platinum ring stamp", "950 platinum", "pt950 meaning", "platinum jewelry marks"],
  "description": "Platinum jewelry marks: under the FTC Jewelry Guides (16 CFR 23.6), platinum alone means 950 parts per thousand pure; 850, 900 and 950 marks put the number first; lower blends must name every metal, and under 500 parts it is not platinum. Sources: eCFR 16 CFR 23.6; Cornell LII; FTC. Question for you: what number is stamped inside your ring?",
  "factors": [80, 78, 72, 76, 80, 68, 88], "rationale": "Holiday engagement and gift jewelry season; most platinum Shorts compare price with gold, ours decodes the FTC stamp tiers (950, 850, the 500 floor and coatings).",
  "hypothesis": "A question hook (the measured winner) with a loop ending lifts average percentage viewed on Luxury."}],
}

for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
