"""Batch 48 (2026-12-14) sources: next_script_batch from the render_request plan (BIZ 1; 1 script), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 23/24. Every source was fetched on 2026-12-14
(UTC) and its `supports` note quotes or paraphrases that page; every figure in the script is copied from a fetched page, and
no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: the Business script ends with a loop callback.
Run: python3 omega-one/batch-48-2026-12-14/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-14"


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
"DAAS-BUSINESS": [
 {"n": 1, "title": "Small Business Set-Asides: The Federal Rule of Two",
  "title_candidates": ["Small Business Set-Asides: The Federal Rule of Two",
                       "Small Business Set-Asides: Contracts Built for Small Firms",
                       "Federal Contracts Under $350,000 Go to Small Businesses",
                       "Rule of Two: Which Federal Contracts Small Firms Get"],
  "script": "Federal contracts above $15,000 and up to $350,000 generally have to go to a small business. That's the Rule of Two, written into federal law. If a contracting officer expects offers from two or more responsible small businesses, competitive on fair market prices, quality and delivery, the agency must award the contract to a small business. Those limits are new. On October 1, 2025, an inflation adjustment raised the micro-purchase threshold from $10,000 to $15,000, and the simplified acquisition threshold from $250,000 to $350,000. Congress requires that adjustment every five years. Below $15,000, agencies can simply buy with a government purchase card. So if your firm qualifies as small, federal contracts from $15,000 to $350,000 are the band built for you. Follow DAAS Business for government contracting rules in plain English.",
  "scenes": [sc("$15,000 to $350,000: small business", "hook number", bars("Federal contract band", [("Micro-purchase limit", 15000), ("Simplified acquisition limit", 350000)], "$", 1)),
             sc("The Rule of Two", "name the rule", num("2", "responsible small businesses expected to offer")),
             sc("Two small offers expected? Small business wins", "how it works", fl("Officer expects 2+ small business offers", "Fair prices, quality, delivery", "Award goes to a small business")),
             sc("New limits since October 1, 2025", "the change", cmp("Before", "$10,000 and $250,000", "Now", "$15,000 and $350,000")),
             sc("Adjusted for inflation every 5 years", "why it changed", tl(("Every 5 years", "inflation adjustment"), ("October 1, 2025", "latest increase"))),
             sc("Under $15,000: purchase card", "below the band", ck("Under $15,000: purchase card", "$15,000 to $350,000: Rule of Two", "Over $350,000: other rules")),
             sc("$15,000 to $350,000: built for you", "loop takeaway", num("$350,000", "top of the small business band"))],
  "sources": [s("https://www.everycrsreport.com/reports/IF13123.html", "Congressional Research Service In Focus IF13123: Acquisition Thresholds for Small Business Contractors (October 1, 2025)",
                "For purchases beyond the limit for purchase cards but beneath the SAT, an agency must award the contract to a small business unless the contracting officer determines there is not a reasonable expectation of obtaining offers from two or more responsible small business concerns that are competitive in terms of fair market prices, quality, and delivery (the Rule of Two; 15 U.S.C. 644(j)(1); 48 C.F.R. 19.502-2(a)); the general SAT is currently set at $350,000, per the most recent inflationary adjustment on October 1, 2025; the SAT was $250,000 prior to that adjustment; purchases below the micro-purchase level (currently $15,000) can be made via a government purchase card; Congress required regular adjustments of statutory acquisition-related thresholds to account for inflation; an adjustment is required every five years (on October 1 of each year evenly divisible by five)."),
              s("https://www.govinfo.gov/content/pkg/FR-2025-08-27/html/2025-16412.htm", "Federal Register, Aug. 27, 2025: Federal Acquisition Regulation: Inflation Adjustment of Acquisition-Related Thresholds",
                "Effective October 1, 2025; the micro-purchase threshold (MPT) at FAR 2.101 is increased from $10,000 to $15,000; the simplified acquisition threshold (SAT) is increased from $250,000 to $350,000; section 1908 requires an adjustment every 5 years (on October 1 of each year evenly divisible by five); the objective is to maintain the status quo by adjusting acquisition-related thresholds for inflation."),
              s("https://www.acquisition.gov/index.php/threshold-changes", "Acquisition.gov: Threshold Changes - October 1st, 2025",
                "Effective date October 1, 2025; Micro-purchase Threshold (MPT): previous $10,000, new $15,000; Simplified Acquisition Threshold (SAT): previous $250,000, new $350,000."),
              s("https://www.acquisition.gov/tableofeffectivedatesforMPTandSAT", "Acquisition.gov: Table of effective dates for MPT and SAT",
                "FAR case 2018-004: MPT $10,000 and SAT $250,000 effective 08/31/2020; FAR case 2024-001: MPT $15,000 and SAT $350,000 effective 10/01/2025.")],
  "primary_query": "small business set-asides", "hashtags": ["#DAASBusiness", "#GovernmentContracting", "#SmallBusiness", "#Shorts"],
  "tags": ["small business set-asides", "rule of two", "simplified acquisition threshold", "micro-purchase threshold", "government contracting for small business"],
  "description": "Small business set-asides explained: federal contracts above $15,000 and up to $350,000 generally go to a small business under the Rule of Two, when a contracting officer expects offers from two or more responsible small businesses at fair market prices, quality and delivery. On October 1, 2025, inflation adjustments raised the micro-purchase threshold from $10,000 to $15,000 and the simplified acquisition threshold from $250,000 to $350,000. Sources: Congressional Research Service IF13123; Federal Register (Aug. 27, 2025); Acquisition.gov. Question for you: have you bid on a federal contract yet?",
  "factors": [78, 74, 72, 80, 82, 70, 84], "rationale": "Government contracting is a core DAAS-Business focus with no script yet in the inventory; most set-aside explainers still quote the pre-October 2025 limits ($10,000 and $250,000) and skip the Rule of Two band, while the recent BIZ inventory is all tax deadlines.",
  "hypothesis": "A number hook with a payoff title and a loop ending tests stayed-to-watch on Business outside tax topics."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
