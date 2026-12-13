"""Batch 44 (2026-12-13) sources: next_script_batch from the render_request plan (FAC 1, MON 1; 2 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24. Every source was fetched on 2026-12-13
(UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched page, and
no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: the Facts script ends with a loop callback.
Run: python3 omega-one/batch-44-2026-12-13/make_sources.py  (writes source/<CHANNEL>.json)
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
"DAAS-FACTS": [
 {"n": 1, "title": "Why Frozen Pipes Burst: Trapped Water, Not the Ice",
  "title_candidates": ["Why Frozen Pipes Burst: Trapped Water, Not the Ice",
                       "Why Frozen Pipes Burst Where There Is No Ice",
                       "Frozen Pipes and the Pressure That Splits Them",
                       "Why a Dripping Faucet Stops Frozen Pipes Bursting"],
  "script": "Ice doesn't burst a frozen pipe; the liquid water trapped behind it does. When water freezes, it expands about 9% in volume. Ice usually plugs one spot first. Water caught between that ice blockage and a closed faucet has nowhere to go. As more ice forms, it pushes on that trapped water, and water barely compresses. Pressure climbs until the pipe ruptures, usually at a spot with little or no ice. Upstream of the clog, pressure stays too low to break it. The typical danger point is about 20 degrees Fahrenheit, in pipes in attics, crawl spaces and exterior walls. That's why a dripping faucet helps: it relieves the pressure. So on the coldest nights, let one tap drip, because trapped water, not ice, splits the pipe. Follow DAAS Facts for everyday science.",
  "scenes": [sc("Trapped water bursts pipes, not ice", "hook contrast", cmp("Ice", "forms the plug", "Trapped water", "does the damage")),
             sc("Water expands about 9%", "expansion", num("9%", "volume increase when water freezes")),
             sc("Ice plug meets closed faucet", "trap", fl("Ice plug", "Trapped water", "Closed faucet")),
             sc("Water barely compresses", "pressure", fl("More ice forms", "Pushes trapped water", "Pressure climbs", "Pipe ruptures")),
             sc("It splits where there's no ice", "location", cmp("Upstream of the clog", "not enough pressure", "Between ice and faucet", "rupture zone")),
             sc("Danger point: about 20 F", "risk", ck("About 20 degrees Fahrenheit", "Attics", "Crawl spaces", "Exterior walls")),
             sc("A drip relieves the pressure", "takeaway", fl("Coldest night", "Let one tap drip", "Pressure relieved"))],
  "sources": [s("https://www.livescience.com/43408-why-do-freezing-pipes-burst.html", "Live Science: Why do freezing pipes burst?",
                "Ice creates pressure inside the pipes that can cause a rupture; an immense amount of water pressure builds between the ice blockage and the faucet; the pipe ruptures under the pressure, usually at a spot where there's little or no ice; upstream of the clog, pipes generally aren't in danger of bursting because the pressure isn't great enough; the typical danger point is at temperatures of about 20 degrees Fahrenheit (minus 7 degrees Celsius); pipes most at risk are exposed, outside building insulation or in unheated areas like basements, attics and crawl spaces; letting the water run, even at a trickle, helps prevent the pressure from building to dangerous levels."),
              s("https://www.jlconline.com/how-to/plumbing/understanding-how-water-pipes-freeze_o", "Journal of Light Construction: Understanding How Water Pipes Freeze (2022)",
                "Water expands when it freezes, increasing in volume about 9% from its liquid state; expanding ice doesn't push against the pipe walls to cause the rupture, instead it's high-pressure liquid water that does the damage; a 1-atmosphere increase in pressure results in only a 0.005% reduction in volume (water barely compresses); the break happens where water is trapped between the ice and a closed valve."),
              s("https://www.thisoldhouse.com/plumbing/how-a-frozen-pipe-bursts", "This Old House: How a Frozen Pipe Bursts",
                "When water freezes, it expands by approximately 9% in volume, which alone isn't typically enough to burst a pipe; a blockage traps unfrozen water between this ice blockage and a closed faucet; as more ice forms, it pushes against this trapped water, increasing the pressure; insulate pipes in unheated areas such as basements, attics and exterior walls; allowing faucets to drip relieves pressure in the pipes and keeps water moving."),
              s("https://home.howstuffworks.com/home-improvement/plumbing/what-causes-pipes-to-burst-when-they-freeze-.htm", "HowStuffWorks: What causes pipes to burst when they freeze?",
                "Water expanding into ice doesn't burst pipes directly; the problem occurs when a pipe becomes blocked by ice, causing a buildup in water pressure; temperatures below 20 degrees Fahrenheit put water in pipes at risk; keep pipes away from unheated attics, crawl spaces and exterior walls; a steady drip from a faucet helps, and the real benefit is relieving the pressure.")],
  "primary_query": "why frozen pipes burst", "hashtags": ["#DAASFacts", "#Science", "#WinterTips", "#Shorts"],
  "tags": ["why frozen pipes burst", "frozen pipes", "burst pipe", "dripping faucet", "winter plumbing science"],
  "description": "Why frozen pipes burst: water expands about 9% as it freezes, but the ice plug isn't what splits the pipe. Liquid water trapped between the ice and a closed faucet builds pressure until the pipe ruptures where there's little or no ice. The 20 F danger point, the riskiest spots and why a drip helps. Sources: Live Science; Journal of Light Construction; This Old House; HowStuffWorks. Question for you: do you drip a faucet on freezing nights?",
  "factors": [82, 72, 74, 76, 80, 72, 84], "rationale": "Hard freezes arrive across the US in mid-December; most Shorts say expanding ice bursts pipes. Ours shows the trapped-water pressure mechanism and why the break happens where there's no ice.",
  "hypothesis": "A contrast hook with a descriptive title and a loop ending tests stayed-to-watch on Facts."}],
"MONEY-SYSTEMS": [
 {"n": 1, "title": "Balance Transfer Rules: The 6-Month Minimum and Its Catch",
  "title_candidates": ["Balance Transfer Rules: The 6-Month Minimum and Its Catch",
                       "Balance Transfer Fees and the New Purchase Trap",
                       "Balance Transfer Intro Rates: What the Law Requires",
                       "Balance Transfer Cards: Why Shopping on Them Costs You"],
  "script": "A balance transfer's intro rate must last at least six months, unless you're more than 60 days late. Your issuer must also disclose the rate that applies after it ends. Now the catches. First, the fee: usually a percentage of the amount you transfer or a fixed amount, whichever is more. Second, if the intro rate is variable, it can still change during those six months when its index, like the prime rate, moves. Third, new purchases on the same card get no grace period, so they're charged interest until you pay the entire balance, transferred amount included. And if you're more than 60 days late, the issuer can raise the rate on all balances. Will you keep shopping on your transfer card? Follow The Money Systems for credit rules with sources.",
  "scenes": [sc("Intro rate: at least 6 months", "hook number", num("6 months", "minimum intro rate period")),
             sc("Issuer must disclose both rates", "disclosure", cmp("Intro rate", "how long it lasts", "After the intro", "rate disclosed")),
             sc("Catch 1: the transfer fee", "fee", cmp("Percentage of transfer", "or", "Fixed amount", "whichever is more")),
             sc("Catch 2: variable intro rates move", "variable", fl("Prime rate moves", "Index changes", "Intro rate changes")),
             sc("Catch 3: no grace on purchases", "purchases", cmp("Transferred balance", "intro rate", "New purchases", "interest right away")),
             sc("60+ days late: rate rises", "penalty", tl(("Day 1-60", "late"), ("Day 61+", "rate can rise on all balances"))),
             sc("Keep the transfer card for the transfer", "takeaway", ck("Don't shop on it", "Pay on time", "Know the post-intro rate"))],
  "sources": [s("https://www.consumerfinance.gov/ask-cfpb/how-long-can-i-keep-a-low-rate-on-a-balance-transfer-or-other-introductory-rate-en-15/", "CFPB: How long can I keep a low rate on a balance transfer or other introductory rate?",
                "The introductory rate has to stay in effect for at least six months, unless you are more than 60 days late on a payment; the card issuer is required to tell you how long you will have the introductory rate and what rate applies after the introductory period; if the introductory rate is variable, it can still change during the first six months if the index on which it is based (for example, the prime rate) changes."),
              s("https://www.consumerfinance.gov/ask-cfpb/what-do-i-need-to-know-if-im-thinking-about-consolidating-my-credit-card-debt-en-1861/", "CFPB: What do I need to know about consolidating my credit card debt?",
                "The balance transfer fee is usually a certain percentage of the amount you transfer or a fixed amount, whichever is more; if you use the same credit card to make new purchases, you won't get a grace period for those purchases and you will have to pay interest until you pay the entire balance off in full, including the transferred balance; if you're more than 60 days late on a payment, the credit card company can increase your interest rate on all balances, including the transferred balance."),
              s("https://www.helpwithmybank.gov/help-topics/credit-cards/balance-transfers/balance-transfer-promo-rate.html", "OCC HelpWithMyBank: How long does a promotional balance transfer rate stay in effect?",
                "The promotional rate must generally stay in effect for at least six months; the bank is required to tell you clearly the rate that will apply after the promotional period is over."),
              s("https://www.consumerfinance.gov/archive/blog/you-could-still-end-up-paying-interest-on-a-zero-percent-interest-credit-card-offer/", "CFPB blog (archived, 2014): You could still end up paying interest on a zero percent interest credit card offer",
                "Any additional purchases you make with the card may get charged regular interest right away; if you don't pay off your entire balance by the due date, you will lose your grace period; the only way to avoid those charges is to pay off your whole balance, including the promotional balance and the new purchases, by the payment due date.")],
  "primary_query": "balance transfer", "hashtags": ["#TheMoneySystems", "#CreditCards", "#DebtFree", "#Shorts"],
  "tags": ["balance transfer", "balance transfer fee", "intro apr rules", "credit card grace period", "cfpb credit card rules"],
  "description": "Balance transfer rules: the intro rate must last at least six months unless you're more than 60 days late, and the issuer must disclose the rate that follows. Three catches: the transfer fee, variable intro rates, and new purchases with no grace period. Sources: CFPB (two Ask CFPB answers and a blog post); OCC HelpWithMyBank. Question for you: do you use your transfer card for new purchases? Education only.",
  "factors": [82, 72, 72, 76, 82, 72, 86], "rationale": "January is peak season for moving holiday card debt to 0% transfer offers; most Shorts sell the 0% rate and skip the six-month legal floor, the fee formula and the new-purchase trap the CFPB warns about.",
  "hypothesis": "A number hook (the measured winner) with a number title and a question ending tests average percentage viewed on Money Systems."}],
}

for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
