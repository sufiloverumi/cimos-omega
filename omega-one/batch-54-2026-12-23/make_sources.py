"""Batch 54 (2026-12-23) sources: next_script_batch from the render_request plan (BIZ 1, FIN 1;
2 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24. Every source was fetched in this run
(2026-12-23 UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched
page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched. Content IDs continue after batch 53: BIZ -002, FIN -001 for 20261223.
E7: both scripts end with a content-true loop callback (the last three BIZ and FIN scripts all ended with a payoff or question).
Run: python3 omega-one/batch-54-2026-12-23/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-23"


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
 {"n": 2, "title": "Accountable Plan: 3 Rules That Keep Reimbursements Tax-Free",
  "title_candidates": ["Accountable Plan: Why Some Reimbursements Become Wages",
                       "Accountable Plan Rules: Reimburse Employees Tax-Free",
                       "Employee Expense Reimbursement: The IRS Accountable Plan",
                       "Accountable Plan vs Nonaccountable Plan: What Changes"],
  "script": "Reimburse an employee without an accountable plan, and the IRS treats that money as taxable wages. "
            "Under an accountable plan, reimbursements are excluded from wages and not subject to withholding. "
            "The plan needs three rules. First, a business connection to the expense. "
            "Second, adequate accounting, with receipts, within a reasonable period. "
            "Third, the employee returns any excess within a reasonable period. "
            "The IRS gives safe harbors. Advances within 30 days of the expense. "
            "Accounting within 60 days after it's paid. Excess returned within 120 days. "
            "Miss a rule, and it's generally treated as nonaccountable, reported as pay in W-2 box 1. "
            "And since 2017, most employees can't deduct unreimbursed work expenses. "
            "So write the three rules down, and keep reimbursements out of taxable wages. "
            "Follow DAAS Business for expense and payroll rules small employers miss.",
  "scenes": [sc("No plan? Reimbursements become wages", "hook stake", cmp("Accountable plan", "Excluded from wages", "No accountable plan", "Taxable wages")),
             sc("Excluded from wages, no withholding", "the benefit", ck("Not wages", "No withholding", "Not in W-2 box 1")),
             sc("Three rules", "requirements", ck("Business connection", "Adequate accounting", "Return any excess")),
             sc("IRS safe harbors", "timing", bars("Fixed date safe harbors", [("Advance", 30), ("Account", 60), ("Return excess", 120)], "days", 2)),
             sc("Miss a rule: box 1 wages", "consequence", fl("Rule missed", "Nonaccountable plan", "Reported as pay in box 1")),
             sc("Employees can't deduct it", "why it matters", cmp("Before 2018", "Form 2106 for most employees", "Since 2017 suspension", "Only listed categories")),
             sc("Write the three rules down", "loop takeaway", fl("Written plan", "Receipts in 60 days", "Excess back in 120 days"))],
  "sources": [s("https://www.irs.gov/publications/p463", "IRS Publication 463 (2025), Travel, Gift, and Car Expenses, chapter 6: Accountable Plans",
                "To be an accountable plan, the arrangement must include all of these rules: expenses must have a business connection; you must adequately account to your employer within a reasonable period of time; you must return any excess reimbursement or allowance within a reasonable period of time. Safe harbors treated as a reasonable period: you receive an advance within 30 days of the time you have an expense; you adequately account within 60 days after they were paid or incurred; you return any excess reimbursement within 120 days after the expense was paid or incurred; or a periodic statement (at least quarterly) and you comply within 120 days. You adequately account with a record entered at or near the time, along with documentary evidence (such as receipts). Reimbursements that fail to meet all three rules are generally treated as reimbursed under a nonaccountable plan; excess not returned within a reasonable time is treated as paid under a nonaccountable plan. If you meet the three rules, your employer shouldn't include any reimbursements in box 1 of your Form W-2; nonaccountable reimbursements are combined with wages and reported in box 1 of Form W-2; reimbursements under nonaccountable plans are reported as pay. Due to the suspension of miscellaneous itemized deductions subject to the 2% floor, employees who don't fit a listed category may not use Form 2106; the suspension applies to tax years beginning after 2017."),
              s("https://www.irs.gov/pub/irs-pdf/p5137.pdf", "IRS Publication 5137 (Rev. 10-2022), Fringe Benefit Guide: Nontaxable Benefits Provided Under an Accountable Plan",
                "Three requirements: there is a business connection to the expenditure; there is adequate accounting by the recipient within a reasonable period of time; excess reimbursements or advances are returned within a reasonable period of time. Payments under an accountable plan are excluded from wages and are not subject to withholding, and are not reported on Form W-2. Nonaccountable plan payments are taxable wages subject to all withholding. Fixed date method: the advance must be made within 30 days of when an expense is paid or incurred; the expense must be substantiated within 60 days after it is paid or incurred; any excess must be returned within 120 days after the expense is paid or incurred."),
              s("https://www.irs.gov/pub/irs-drop/rr-03-106.pdf", "IRS Revenue Ruling 2003-106 (accountable plan requirements)",
                "Cites the three accountable plan elements: business connection, substantiation, and return of excess; amounts paid under an accountable plan are excluded from the employee's gross income and are exempt from the withholding and payment of employment taxes; if an arrangement does not satisfy one or more of these requirements, amounts are subject to withholding and payment of employment taxes; an expense substantiated within 60 days after it is paid or incurred is treated as substantiated within a reasonable period.")],
  "primary_query": "accountable plan", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#Payroll", "#Shorts"],
  "tags": ["accountable plan", "accountable plan rules", "employee expense reimbursement", "nonaccountable plan", "tax-free reimbursement", "IRS Publication 463"],
  "description": "Accountable plan rules: under an IRS accountable plan, employee expense reimbursements are excluded from wages and not subject to withholding. The plan needs a business connection, adequate accounting within a reasonable period, and return of any excess. IRS safe harbors: advances within 30 days, accounting within 60 days, excess returned within 120 days. Miss a rule and the payment is generally treated as nonaccountable and reported as pay in box 1 of Form W-2. Sources: IRS Publication 463 (2025), chapter 6; IRS Publication 5137; Rev. Rul. 2003-106. Question for you: does your business have a written reimbursement policy?",
  "factors": [80, 74, 72, 78, 82, 70, 78], "rationale": "Business payroll track (seasonal: year-end expense reports and new-year payroll setup in the next 7 days): Business covers meals, mileage, gifts, home office and payroll forms but no reimbursement plan; most accountable-plan videos skip the IRS 30/60/120-day safe harbors and that a missed rule turns the payment into box 1 wages.",
  "hypothesis": "A contrast stake hook with a keyword-first payoff title and a loop ending lifts stayed-to-watch on Business."}],
"DAAS-FINANCE": [
 {"n": 1, "title": "IRA Rollover Rule: 60 Days, and Only One a Year",
  "title_candidates": ["IRA Rollover Rule: 60 Days, and Only One a Year",
                       "IRA Rollover Rules: The Limit the IRS Can't Waive",
                       "One IRA Rollover per Year: What Counts and What Doesn't",
                       "IRA Rollover vs Direct Transfer: Why the Method Matters"],
  "script": "The IRS can waive a missed 60-day rollover deadline, but never the one-rollover-per-year rule. "
            "You have 60 days from receiving an IRA distribution to roll it over. "
            "Since 2015, you get only one rollover between IRAs in any 12-month period, across all your IRAs, Roth, SEP and SIMPLE included. "
            "A second is taxable income, may face the 10% early withdrawal tax, and left in an IRA, can be an excess contribution taxed 6% yearly. "
            "What doesn't count? Trustee-to-trustee transfers, Roth conversions, and rollovers to or from employer plans. "
            "Plan payouts sent to you face 20% withholding you must replace from other funds. "
            "The IRS says direct rollovers are generally to your advantage. "
            "This is education, not advice. "
            "So move money directly, and the once-a-year rollover rule never applies. "
            "Follow DAAS Finance for retirement account rules with sources.",
  "scenes": [sc("Missed 60 days? Waivable. This rule? Never", "hook stake", cmp("60-day deadline", "IRS may waive", "One rollover per year", "IRS can't waive")),
             sc("60 days to roll it over", "deadline", tl(("Day 0", "IRA distribution received"), ("Day 60", "rollover deadline"))),
             sc("One rollover per 12 months", "the rule", ck("All your IRAs counted together", "Traditional and Roth", "SEP and SIMPLE")),
             sc("A second one costs you", "consequences", bars("Possible costs of a second rollover", [("Early withdrawal tax", 10), ("Excess contribution tax, yearly", 6)], "%", 0)),
             sc("These don't count", "exceptions", ck("Trustee-to-trustee transfers", "Roth conversions", "To or from employer plans")),
             sc("Plan payout to you: 20% withheld", "withholding trap", cmp("Paid to you", "20% withheld, replace it", "Direct rollover", "No withholding")),
             sc("Move it directly", "loop takeaway", fl("Ask for a direct rollover", "Or trustee-to-trustee transfer", "No once-a-year limit"))],
  "sources": [s("https://www.irs.gov/retirement-plans/plan-participant-employee/rollovers-of-retirement-plan-and-ira-distributions", "IRS: Rollovers of retirement plan and IRA distributions (last reviewed May 31, 2026)",
                "You have 60 days from the date you receive an IRA or retirement plan distribution to roll it over; beginning after January 1, 2015, you can make only one rollover from an IRA to another (or the same) IRA in any 12-month period, regardless of the number of IRAs you own; the limit applies by aggregating all of an individual's IRAs, including SEP and SIMPLE IRAs as well as traditional and Roth IRAs; the one-per-year limit does not apply to trustee-to-trustee transfers to another IRA, rollovers from traditional IRAs to Roth IRAs (conversions), IRA-to-plan, plan-to-IRA or plan-to-plan rollovers; a second rollover must be included in gross income, you may be subject to the 10% early withdrawal tax, and amounts paid into an IRA may be an excess contribution taxed at 6% per year as long as they remain in the IRA; retirement plan distributions paid to you are subject to mandatory withholding of 20%, even if you intend to roll over later, and you must use other funds to make up for the amount withheld; withholding does not apply if you roll over directly; the IRS may waive the 60-day rollover requirement in certain situations."),
              s("https://taxmap.irs.gov/taxmap/pubs/p590a-008.htm", "IRS Publication 590-A, Contributions to IRAs: Can You Move Retirement Plan Assets?",
                "You generally must make the rollover contribution by the 60th day after the day you receive the distribution; trustee-to-trustee transfers between IRAs aren't limited and conversions aren't limited; the once-a-year limit doesn't apply to eligible rollover distributions from an employer plan; if an eligible rollover distribution is paid directly to you, the payer must withhold 20% of it, and you can make up the amount withheld with funds from other sources; if you decide to roll over any part of a distribution, the direct rollover option will generally be to your advantage; the IRS can waive only the 60-day rollover requirement, for example, the IRS can't waive the IRA one-rollover-per-year rule."),
              s("https://www.irs.gov/pub/irs-drop/a-14-32.pdf", "IRS Announcement 2014-32: Application of One-Per-Year Limit on IRA Rollovers",
                "The IRS will apply the Bobrow interpretation of section 408(d)(3)(B) (one rollover per year across all of an individual's IRAs) for distributions that occur on or after January 1, 2015; the one-rollover-per-year limitation does not apply to a rollover to or from a qualified plan, nor to trustee-to-trustee transfers; a rollover from a traditional IRA to a Roth IRA (a conversion) is not subject to the limitation.")],
  "primary_query": "IRA rollover rule", "hashtags": ["#DAASFinance", "#RetirementPlanning", "#IRA", "#Shorts"],
  "tags": ["IRA rollover rule", "one rollover per year rule", "60-day rollover", "IRA rollover vs transfer", "direct rollover", "20% withholding rollover"],
  "description": "IRA rollover rule: you have 60 days to roll over an IRA distribution, and since 2015 only one IRA-to-IRA rollover is allowed in any 12-month period across all your IRAs. The IRS may waive a missed 60-day deadline, but it can't waive the one-rollover-per-year rule. Trustee-to-trustee transfers, Roth conversions and rollovers to or from employer plans don't count; plan payouts sent to you face 20% withholding. Education only, not advice. Sources: IRS rollovers page; IRS Publication 590-A; IRS Announcement 2014-32. Question for you: have you ever moved an IRA by check instead of a direct transfer?",
  "factors": [80, 74, 72, 78, 82, 70, 78], "rationale": "Finance retirement track (seasonal: year-end and new-year job changes and account consolidations in the next 7 days): Finance covers contribution limits, RMDs, Roth conversions and inherited IRAs but not rollovers; most rollover videos give the 60 days without the aggregation across all IRAs, the IRS saying it can't waive the once-a-year rule, or the 20% withholding make-up.",
  "hypothesis": "A stakes hook (deadline) with a keyword-first number title and a loop ending lifts stayed-to-watch on Finance."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
