"""Batch 68 (2027-01-02 UTC) sources: next_script_batch from the render_request plan (BIZ 1, FIN 1; 2 scripts),
GROWTH MODE rules including section 0a.

Written by the scheduled script-writer run because unrendered scripts were 22/24. Every source was fetched in this run
(2027-01-02 UTC, several as stored copies up to a day old) and its `supports` note restates that page. Figures not stated on a
fetched page are left out (no computed evidence entries, so omega-one/policy/ is untouched).
Content IDs: BIZ-20270102-006 (batches 66-67 used 001-005 of the same date), FIN-20270102-001.
Run: python3 omega-one/batch-68-2027-01-02/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2027-01-02"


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


# ---------------------------------------------------------------- sources (all fetched 2027-01-02 UTC)
SHRM_DC = s("https://www.shrm.org/topics-tools/news/benefits-compensation/annual-dependent-care-fsa-limit-increase-2026",
            "SHRM: Annual dependent care FSA limit gets 'long-awaited' boost",
            "Kathryn Mayer, July 16, 2025. The annual dependent care FSA limit rises to $7,500, effective beginning Jan. 1, 2026, a 50% increase over the $5,000 limit in place since 1986, except for a temporary increase during the pandemic. Other limits are indexed for inflation, but that's not the case for dependent care FSAs. Employers are not required to allow workers to contribute the maximum amount. Plans cannot discriminate in favor of highly compensated employees and often have issues passing the 55% average benefits test.")
NLR_DC = s("https://natlawreview.com/article/dependent-care-fsa-limit-increased-7500-2026", "National Law Review (Hill Ward Henderson): Dependent care FSA limit increased to $7,500 for 2026",
           "September 24, 2025. $7,500 (or $3,750 for married couples filing separately) versus $5,000 (or $2,500), for tax years beginning on or after January 1, 2026; the old limit had been in place since 1986 (excluding certain temporary adjustments). An employer who offers a dependent care FSA program is not required to increase the limit under their program. Employers should consider how the increased limit may affect compliance testing, such as the 55% average benefits test.")
POL_DC = s("https://www.polsinelli.com/public-policy-advocacy/publications/new-year-new-dependent-care-fsa-limits",
           "Polsinelli: New year, new dependent care FSA limits: don't forget to amend your plan!",
           "December 9, 2025. From $5,000 to $7,500 (from $2,500 to $3,750 for married individuals filing separately), starting Jan. 1, 2026, the first such increase since 1986. Adopting the increased limit is optional for plan sponsors. Employers must amend plan documents to implement the higher limit.")
HUB_DC = s("https://www.hubinternational.com/hub-resources/employee-benefits-compliance-bulletins/2025/09/dependent-care-assistance-programs-an-employer-guide",
           "HUB International: Dependent care assistance programs: an employer guide",
           "September 18, 2025. DCAPs are most often used for childcare expenses of children who have not reached 13 for the parent to work; expenses qualify only if incurred to enable the taxpayer to be gainfully employed. Except for a one-year increase during the COVID-19 pandemic, the limits had not changed since 1986.")

IRS_IA27 = s("https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts",
             "IRS IR-2026-133: IRS releases tax inflation adjustments for tax year 2027",
             "Nov. 5, 2026 (Rev. Proc. 2026-35). The tax year 2027 adjustments generally apply to tax returns filed in 2028. Standard deduction: $16,600 for single taxpayers, $33,200 for married couples filing jointly (up $1,000 from 2026), $24,925 for heads of household. Top rate 37% for single incomes greater than $661,375 ($793,650 married filing jointly); 35% over $264,550 ($529,100); 32% over $208,325 ($416,650); 24% over $109,125 ($218,250); 22% over $52,025 ($104,050); 12% over $12,800 ($25,600). The lowest rate is 10% for single incomes of $12,800 or less ($25,600 married filing jointly).")
KPMG_IA27 = s("https://kpmg.com/us/en/taxnewsflash/news/2026/11/rev-proc-2026-35-inflation-adjustments-2027.html",
              "KPMG: Rev. Proc. 2026-35: Inflation adjustments for tax year 2027",
              "November 5, 2026. The top income tax rate remains 37% for individual single taxpayers with incomes greater than $661,375 ($793,650 married filing jointly); the same bracket thresholds and standard deduction figures as the IRS release. The adjustments generally apply to tax returns filed in 2028.")
SURG_IA27 = s("https://blog.surgentcpe.com/2027-tax-brackets-standard-deduction-figures", "Surgent CPE: 2027 tax brackets and standard deduction figures",
              "Published 2026-12-21, citing Rev. Proc. 2026-35 and IR-2026-133 (Nov. 5, 2026). Same 2027 thresholds ('income over'). Every threshold moved upward from its 2026 counterpart. Below each threshold, income is taxed at the lower marginal rates that apply up to each respective threshold.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 6, "title": "Dependent Care FSA Limit Raise Isn't Automatic",
  "title_candidates": ["Dependent Care FSA Limit Raise Isn't Automatic", "Dependent Care FSA Limit: The Raise Needs a Plan Amendment",
                       "Dependent Care FSA Limit: Don't Skip the Plan Amendment"],
  "script": "The tax-free cap on employer child care help jumped 50 percent, its first permanent raise since 1986. A dependent care FSA can now shelter up to $7,500 a year, up from $5,000, starting with 2026 tax years, SHRM reports. Here's the catch for owners: the raise is optional. Polsinelli notes employers must amend their plan documents to use it, so an old plan can still stop at $5,000. HUB International explains it covers care for children under 13 so parents can work. And SHRM says this limit is not indexed for inflation, unlike most benefit limits. A bigger cap can also strain the 55 percent average benefits test, which keeps plans from favoring high earners. So read your plan document and confirm which cap it really allows. Follow DAAS Business for the benefit limits small firms must update.",
  "scenes": [sc("$5,000 → $7,500 tax-free", "hook stake", cmp("Old cap", "$5,000", "New cap", "$7,500")),
             sc("First raise since 1986", "the change", bars("Dependent care FSA cap, $", [("Since 1986", 5000), ("From 2026", 7500)], "$", 1)),
             sc("Filing separately: $3,750", "the split", cmp("Old", "$2,500", "New", "$3,750")),
             sc("Optional: amend your plan", "the catch", fl("Law raises the cap", "Employer amends plan", "Workers can use $7,500")),
             sc("Kids under 13, so parents work", "who it covers", ck("Child under 13", "Care while you work", "Tax-free reimbursement")),
             sc("Not indexed to inflation", "the trap", num("$7,500", "fixed cap, not indexed for inflation")),
             sc("Check your plan document", "the action", ck("Which cap does it say?", "55% average benefits test", "Update before claims"))],
  "sources": [SHRM_DC, NLR_DC, POL_DC, HUB_DC],
  "primary_query": "dependent care FSA limit", "hashtags": ["#DAASBusiness", "#EmployeeBenefits", "#SmallBusiness", "#Shorts"],
  "tags": ["dependent care FSA limit", "dependent care FSA $7,500", "DCAP limit", "section 129 limit", "child care benefits", "employee benefits", "small business benefits"],
  "description": "Dependent care FSA limit: the tax-free cap on employer child care help rose from $5,000 to $7,500 ($3,750 if married filing separately) starting with 2026 tax years, the first permanent raise since 1986. It is optional: employers must amend plan documents to use it, and the limit is not indexed for inflation. Sources: SHRM; National Law Review; Polsinelli; HUB International. Question for you: does your plan document still say $5,000?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed number means for a small firm; changed element: the raise only applies if the employer amends the plan. Seasonal: January benefit elections and first 2027 claims. Never covered (checked all batch-*/jobs; the FSA carryover script covers health FSAs, not dependent care). Gap: most clips say '$7,500' and skip that the raise is optional and not indexed.",
  "hypothesis": "A 'your plan may still say the old number' twist on a child care benefit earns more Shorts-feed reach than a plain limit update."}],
"DAAS-FINANCE": [
 {"n": 1, "title": "2027 Tax Brackets: Does a Raise Push All Your Pay Up?",
  "title_candidates": ["2027 Tax Brackets: Does a Raise Push All Your Pay Up?", "2027 Tax Brackets: 37% Starts Above $661,375",
                       "Tax Brackets 2027: Only Dollars Above the Line Pay More", "2027 Tax Brackets for Single Filers, 10% to 37%"],
  "script": "Cross into a higher tax bracket, and only the income above the line pays the higher rate. The IRS set the 2027 brackets in Revenue Procedure 2026-35. For single filers, 10 percent covers income up to $12,800, 12 percent starts above that, and 22 percent starts above $52,025. The top 37 percent rate begins above $661,375 for single filers. KPMG notes that top rate remains 37 percent. Surgent CPE explains that income below each threshold is still taxed at the lower rates up to that line. These 2027 amounts apply to returns filed in 2028. This is education, not advice. Check the IRS table for your filing status before you plan. So a higher bracket only touches the dollars above the line. Follow DAAS Finance for the tax numbers that reset every year.",
  "scenes": [sc("Only income above the line", "hook contrast", cmp("Myth", "All your pay taxed higher", "Fact", "Only dollars above the line")),
             sc("Rev. Proc. 2026-35", "the source", fl("IRS inflation release", "Rev. Proc. 2026-35", "2027 brackets")),
             sc("10%, 12%, 22%", "the first lines", bars("2027 single bracket starts, $", [("12%", 12800), ("22%", 52025), ("24%", 109125)], "$", 1)),
             sc("37% above $661,375", "the top rate", cmp("Single", "Over $661,375", "Married jointly", "Over $793,650")),
             sc("Lower rates still apply", "the mechanism", fl("First $12,800 at 10%", "Next dollars at 12%", "Then 22% and up")),
             sc("Standard deduction: $16,600", "the deduction", cmp("Single", "$16,600", "Married jointly", "$33,200")),
             sc("Only dollars above the line", "loop", num("37%", "top 2027 rate, only on income above the line"))],
  "sources": [IRS_IA27, KPMG_IA27, SURG_IA27],
  "primary_query": "2027 tax brackets", "hashtags": ["#DAASFinance", "#TaxBrackets", "#TaxTips", "#Shorts"],
  "tags": ["2027 tax brackets", "tax brackets 2027", "marginal tax rate", "2027 standard deduction", "Rev. Proc. 2026-35", "federal income tax rates 2027", "how tax brackets work"],
  "description": "2027 tax brackets: rates run from 10% to 37%, and each rate applies only to income above its line. For single filers, 12% starts above $12,800, 22% above $52,025 and 37% above $661,375 ($793,650 married filing jointly). The standard deduction is $16,600 single and $33,200 joint; these apply to returns filed in 2028. Education only, not investment or tax advice. Sources: IRS IR-2026-133 (Rev. Proc. 2026-35); KPMG; Surgent CPE. Question for you: did you think a raise could push all your pay into a higher bracket?",
  "factors": [78, 74, 70, 74, 80, 72, 76],
  "rationale": "Finance new-year official figures format (VARIATION): changed element: a myth-busting contrast hook on how marginal brackets work, with the 2027 IRS thresholds as proof. Never covered (checked all batch-*/jobs; earlier scripts gave the standard deduction and 0% capital gains, not the rate brackets). Seasonal: new tax year starts January 1. Gap: bracket clips list numbers or explain marginal rates with old-year figures; few do both with 2027 numbers.",
  "hypothesis": "A contrast hook that corrects a common bracket myth retains better than another number-first Finance Short."}],
}


for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
