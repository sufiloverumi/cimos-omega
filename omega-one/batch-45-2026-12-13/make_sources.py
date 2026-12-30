"""Batch 45 (2026-12-13) sources: next_script_batch from the render_request plan (BIZ 1; 1 script), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 23/24. Every source was fetched on 2026-12-13
(UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched page, and
no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: the Business script ends with a loop callback.
Run: python3 omega-one/batch-45-2026-12-13/make_sources.py  (writes source/<CHANNEL>.json)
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
"DAAS-BUSINESS": [
 {"n": 1, "title": "Start-Up Costs Deduction: The $5,000 Limit Ends at $55,000",
  "title_candidates": ["Start-Up Costs Deduction: The $5,000 Limit Ends at $55,000",
                       "Start-Up Costs: Deduct $5,000, Amortize the Rest",
                       "Start-Up Costs Over $50,000 Shrink Your First-Year Deduction",
                       "Start-Up Costs and the 180-Month Rule for New Businesses"],
  "script": "Spend more than $55,000 getting your business ready to open, and you lose the first-year start-up deduction entirely. Start-up costs are expenses you incur before you actually begin business operations, like advertising, travel, surveys and training. The IRS lets you elect to deduct up to $5,000 of them in the year your business begins. Here's the catch. That $5,000 is reduced by the amount your start-up costs exceed $50,000. So the deduction shrinks dollar for dollar, and it's gone completely once costs pass $55,000. Whatever you can't deduct right away gets amortized over 180 months, beginning with the month your business opens. Organizational costs have their own separate $5,000 limit. So total your launch spending before opening day, because past $55,000 your start-up costs get no first-year deduction. Follow DAAS Business for tax rules in plain English.",
  "scenes": [sc("Over $55,000? No first-year deduction", "hook stakes", num("$55,000", "start-up costs where the first-year deduction is gone")),
             sc("Costs before you open", "definition", ck("Advertising", "Travel", "Surveys", "Training")),
             sc("Elect to deduct up to $5,000", "rule", num("$5,000", "first-year start-up deduction")),
             sc("Reduced above $50,000", "phase-out", fl("Costs pass $50,000", "Deduction shrinks dollar for dollar", "Gone past $55,000")),
             sc("The rest: 180 months", "amortize", cmp("First year", "up to $5,000", "Remaining costs", "amortized over 180 months")),
             sc("Organizational costs: own $5,000", "separate limit", cmp("Start-up costs", "up to $5,000", "Organizational costs", "separate $5,000")),
             sc("Total launch spending first", "takeaway", fl("Add up launch costs", "Check the $50,000 line", "Then open"))],
  "sources": [s("https://www.irs.gov/pub/irs-pdf/p583.pdf", "IRS Publication 583 (Rev. December 2024): Starting a Business and Keeping Records",
                "Business start-up costs are the expenses you incur before you actually begin business operations; they may include costs for advertising, travel, surveys, and training; you can elect to deduct up to $5,000 of business start-up costs and up to $5,000 of organizational costs; the $5,000 deduction is reduced by the amount your start-up or organizational costs exceed $50,000; any remaining costs must be amortized (see Instructions for Form 4562)."),
              s("https://www.irs.gov/pub/irs-news/fs-07-24.pdf", "IRS Fact Sheet FS-2007-24 (October 2007): start-up expenses of direct sellers",
                "Start-up expenses are capital expenses and are not deductible unless the seller elects to deduct the expenses; the election is made by attaching a statement to the return for the year the business begins; the deduction is limited to $5,000, reduced by the amount the start-up expenses exceed $50,000; the remainder may be deducted ratably over the 180-month period beginning with the month the business begins."),
              s("https://www.wolterskluwer.com/en/expert-insights/startup-costs-and-organizational-expenses-are-deducted-over-180-months", "Wolters Kluwer: Start-up costs and organizational expenses are deducted over 180 months",
                "You are able to deduct up to $5,000 of your qualifying start-up costs; the first-year deduction starts to phase out when your expenses reach $50,000; if you have more than $55,000 in expenses, all of your expenses must be amortized over the 180-month period; amortization runs over a period of 180 months, beginning with the month in which your business opens; you incur start-up expenses before your business is born; incorporation expenses cannot be deducted as start-up costs.")],
  "primary_query": "start-up costs deduction", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#TaxTips", "#Shorts"],
  "tags": ["start-up costs deduction", "business start-up costs", "deduct startup expenses", "180 month amortization", "irs publication 583"],
  "description": "Start-up costs deduction rules: the IRS lets you elect to deduct up to $5,000 of costs you incur before opening, like advertising, travel, surveys and training. That $5,000 shrinks by every dollar your start-up costs exceed $50,000, so past $55,000 there's no first-year deduction, and the rest is amortized over 180 months. Organizational costs have a separate $5,000 limit. Sources: IRS Publication 583; IRS Fact Sheet FS-2007-24; Wolters Kluwer. Question for you: are you launching a business in the new year? Not tax advice.",
  "factors": [80, 72, 74, 76, 80, 72, 84], "rationale": "Many new businesses launch in January; most launch Shorts say pre-opening costs are fully deductible and skip the election, the $50,000 phase-out, the $55,000 cutoff and the 180-month amortization.",
  "hypothesis": "A stakes hook with a number title and a loop ending tests stayed-to-watch on Business."}],
}

for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
