"""Batch 51 (2026-12-22) sources: next_script_batch from the render_request plan (FIN 1, MON 1;
2 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24. Every source was fetched in this run
(2026-12-22 UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched
page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched. Content IDs continue at FIN -004 and MON -005 because batches 49-50 used them;
E7: the MON script ends with a loop callback (its channel window has the other endings).
Run: python3 omega-one/batch-51-2026-12-22/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-22"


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
"DAAS-FINANCE": [
 {"n": 4, "title": "Roth IRA Income Limit 2027: Can You Still Contribute?",
  "title_candidates": ["Roth IRA Income Limits 2027: The $173,000 Cutoff",
                       "Roth IRA Income Limits 2027 Explained",
                       "Roth IRA Phase-Out 2027: $158,000 to $173,000",
                       "Roth IRA Income Limit 2027: Can You Still Contribute?"],
  "script": "Earn over $173,000 as a single filer in 2027, and you can't contribute to a Roth IRA at all. The IRS raised the Roth IRA income phase-out range to between $158,000 and $173,000 for singles and heads of household, up from $153,000 to $168,000 for 2026. For married couples filing jointly, it's $250,000 to $260,000, up from $242,000 to $252,000. The test uses your modified adjusted gross income. Below the range, you can contribute the full $7,500, plus a $1,100 catch-up at age 50 and older. Inside the range, your maximum is reduced. Married and filing separately? That range stays $0 to $10,000, with no cost-of-living adjustment. These income limits don't apply to traditional IRAs. Estimate your 2027 income before you contribute. This is education, not advice. Follow DAAS Finance for retirement rules before tax season.",
  "scenes": [sc("Over $173,000? No Roth IRA", "hook number", num("$173,000", "2027 single filer cutoff")),
             sc("Singles: $158,000-$173,000", "single range", bars("Single phase-out start", [("2026", 153000), ("2027", 158000)], "$", 1)),
             sc("Joint: $250,000-$260,000", "joint range", cmp("2026 joint", "$242,000-$252,000", "2027 joint", "$250,000-$260,000")),
             sc("Measured on modified AGI", "the test", fl("Estimate income", "Modified AGI", "Compare with the range")),
             sc("Below it: $7,500 + $1,100", "full limit", bars("2027 IRA limits", [("Contribution", 7500), ("Catch-up at 50+", 1100)], "$", 0)),
             sc("Separate filers: $0-$10,000", "MFS", num("$0-$10,000", "no cost-of-living adjustment")),
             sc("Traditional IRAs: no income cap", "takeaway", ck("Estimate 2027 income", "Check your range", "Education, not advice"))],
  "sources": [s("https://www.irs.gov/newsroom/401k-limit-increases-to-25500-for-2027-ira-limit-remains-7500", "IRS IR-2026-136 (Nov. 12, 2026): 401(k) limit increases to $25,500 for 2027, IRA limit remains $7,500",
                "The limit on annual contributions to an Individual Retirement Account remains $7,500; the IRA catch-up contribution limit for individuals aged 50 and over remains $1,100; the income phase-out range for taxpayers making contributions to a Roth IRA is increased to between $158,000 and $173,000 for singles and heads of household, up from between $153,000 and $168,000 for 2026; for married couples filing jointly, the income phase-out range is increased to between $250,000 and $260,000, up from between $242,000 and $252,000 for 2026; the phase-out range for a married individual filing a separate return who makes contributions to a Roth IRA is not subject to an annual cost-of-living adjustment and remains between $0 and $10,000."),
              s("https://www.kiplinger.com/taxes/2027-ira-and-401-k-contribution-limits-are-set", "Kiplinger (Dec. 1, 2026): 2027 IRA and 401(k) Contribution Limits Are Set",
                "You can only make the maximum contribution to your Roth IRA if your modified adjusted gross income is below the threshold set for the year; for 2027, single and head-of-household filers with a MAGI below $158,000 (up from $153,000); the maximum contribution is reduced if MAGI is between $158,000 and $173,000; these taxpayers can't contribute to a Roth IRA at all if their MAGI exceeds $173,000; joint filers with a MAGI below $250,000 can contribute the full $7,500 for 2027; catch-up $1,100 ($8,600 total); the above income limits do not apply to traditional IRAs."),
              s("https://www.irs.gov/irb/2026-48_irb", "IRS Internal Revenue Bulletin 2026-48 (Nov. 23, 2026), Notice 2026-66",
                "Notice 2026-66 gives the 2027 cost-of-living adjusted retirement plan and IRA amounts; the income ranges for determining eligibility to make deductible contributions to traditional IRAs, to contribute to Roth IRAs and to claim the Saver's Credit all increased for 2027.")],
  "primary_query": "Roth IRA income limits", "hashtags": ["#DAASFinance", "#RothIRA", "#RetirementPlanning", "#Shorts"],
  "tags": ["Roth IRA income limits 2027", "Roth IRA phase-out 2027", "Roth IRA MAGI limit", "Roth IRA contribution limit 2027", "IRA limit 2027", "backdoor Roth"],
  "description": "Roth IRA income limits 2027: the phase-out range rises to $158,000-$173,000 for singles and heads of household (from $153,000-$168,000) and $250,000-$260,000 for joint filers (from $242,000-$252,000), measured on modified AGI. Below the range you can put in the full $7,500, plus $1,100 at 50+; married filing separately stays $0-$10,000. Education only, not advice. Sources: IRS IR-2026-136; Kiplinger; IRS Internal Revenue Bulletin 2026-48. Question for you: which side of the range will your 2027 income land on?",
  "factors": [84, 76, 72, 82, 84, 72, 82], "rationale": "Finance T21 priority 3 (GROWTH_MODE section 7): new-year contribution planning; Finance already covers the 2027 IRA limit and the Roth catch-up, but not the Roth IRA income phase-out, and most posts give only the single range without the 2026 comparison or the fixed $0-$10,000 separate-filer range.",
  "hypothesis": "A hard-cutoff number hook with a keyword-first number title lifts stayed-to-watch on Finance in the new-year window."}],
"MONEY-SYSTEMS": [
 {"n": 5, "title": "Adjustable-Rate Mortgage Caps Explained With 5/1/5",
  "title_candidates": ["Adjustable-Rate Mortgage Caps: How 5% Can Become 10%",
                       "Adjustable-Rate Mortgage Caps Explained With 5/1/5",
                       "ARM Rate Caps: What 5/1/5 Means for Your Payment",
                       "Adjustable-Rate Mortgage: Know Your Highest Payment"],
  "script": "A 5% adjustable-rate mortgage can reach 10%, but its caps show how. The CFPB says an ARM's rate is an index plus a margin, an extra percentage the lender adds. Caps limit how far it can move. Lenders often show three numbers, like 5/1/5. The first caps the first change after the fixed period, the second each later change, and the third the change over the loan's life. In the CFPB's sample, a $350,000 loan starts at 5% with 5/1/5 caps, so the maximum is 5% plus 5, or 10%. Principal and interest is $1,878.88 a month for seven years, then can reach $2,854 in years 8 and 9. Ask for your highest possible payment. Its caps show how high 5% can reach. Follow The Money Systems for the loan math behind your payment.",
  "scenes": [sc("5% today, up to 10% later", "hook two numbers", cmp("Initial rate", "5%", "Maximum rate", "10%")),
             sc("Rate = index + margin", "how the rate is set", fl("Index", "+ lender's margin", "ARM interest rate")),
             sc("Caps limit every move", "caps", ck("Initial adjustment cap", "Subsequent adjustment cap", "Lifetime cap")),
             sc("5/1/5: three caps", "notation", fl("5: first change", "1: each later change", "5: over the loan's life")),
             sc("$350,000 at 5%: max 10%", "CFPB sample", bars("CFPB sample ARM", [("Initial rate", 5), ("Lifetime cap", 5), ("Maximum rate", 10)], "%", 2)),
             sc("$1,878.88 to $2,854", "payment change", bars("Principal and interest", [("Years 1-7", 1878.88), ("Years 8-9 max", 2854)], "$", 1)),
             sc("5% today, 10% at most", "loop takeaway", ck("Ask for the highest payment", "Compare caps across lenders", "Check the Loan Estimate"))],
  "sources": [s("https://www.consumerfinance.gov/ask-cfpb/what-are-rate-caps-with-an-adjustable-rate-mortgage-arm-and-how-do-they-work-en-1951/", "CFPB Ask: What are rate caps with an adjustable-rate mortgage (ARM), and how do they work?",
                "There are three kinds of caps: an initial adjustment cap on the first change after the fixed-rate period, commonly two or five percent; a subsequent adjustment cap on the adjustment periods that follow, most commonly one or two percent; a lifetime adjustment cap, most commonly five percent, over the life of the loan; compare rate caps when comparing ARMs; ask the lender to calculate the highest payment you may ever have to pay on the loan you are considering; it is also on the Loan Estimate."),
              s("https://files.consumerfinance.gov/f/documents/cfpb_charm-booklet-web.pdf_202610.pdf", "CFPB Consumer Handbook on Adjustable-Rate Mortgages (last updated September 2026)",
                "Interest rate = index + margin; the margin is an extra percentage that the lender adds to the index; sometimes lenders show caps as three numbers, such as 2/1/5 or 5/1/5: the first is the maximum change at the end of the initial fixed term, the second the maximum for each subsequent change, the third the maximum change over the life of the loan; with an initial rate of 5% and 5/1/5 caps, the maximum rate can be 5% initial + 5% cap = 10%; sample Loan Estimate: loan amount $350,000, initial interest rate 5%, minimum/maximum interest rate 2.75% / 10%, first change beginning of 85th month, principal and interest $1,878.88 in years 1-7, $1,506 min to $2,854 max in years 8-9; what is the maximum my payment could be?")],
  "primary_query": "adjustable-rate mortgage", "hashtags": ["#TheMoneySystems", "#Mortgage", "#RealEstate", "#Shorts"],
  "tags": ["adjustable-rate mortgage", "ARM rate caps", "5/1/5 caps", "ARM index and margin", "adjustable rate mortgage explained", "CFPB ARM"],
  "description": "Adjustable-rate mortgage caps in one CFPB example: the rate is an index plus the lender's margin, and caps like 5/1/5 limit the first change, each later change and the lifetime change. A $350,000 loan at 5% with 5/1/5 caps can reach 10%; principal and interest of $1,878.88 can rise to as much as $2,854 in years 8-9. Ask your lender for the highest possible payment. Education only. Sources: CFPB Ask CFPB (ARM rate caps); CFPB Consumer Handbook on Adjustable-Rate Mortgages. Question for you: do you know your loan's caps?",
  "factors": [80, 76, 72, 78, 80, 72, 80], "rationale": "Real-estate math is the Money Systems core; no MON script covers ARMs, and most ARM explainers name the caps without the CFPB's own 5/1/5 example or the payment jump from $1,878.88 to $2,854.",
  "hypothesis": "A two-number hook (5% today, 10% at most) with a payoff title and a loop ending lifts stayed-to-watch on Money Systems."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
