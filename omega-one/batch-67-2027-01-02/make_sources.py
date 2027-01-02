"""Batch 67 (2027-01-02 UTC) sources: next_script_batch from the render_request plan (BIZ 3, TEC 1, MON 1; 5 scripts),
GROWTH MODE rules including section 0a (Business and Money Systems: changed-number and two-prices formats; no procedure or rule explainers).

Written by the scheduled script-writer run because unrendered scripts were 19/24. Every source was fetched in this run
(2027-01-02 UTC, several as stored copies up to a few days old) and its `supports` note restates that page. Figures not stated on a
fetched page are left out (no computed evidence entries, so omega-one/policy/ is untouched).
Content IDs: BIZ-20270102-003..005, MON-20270102-003 (batch 66 used 001-002 of the same date), TEC-20270102-001.
Run: python3 omega-one/batch-67-2027-01-02/make_sources.py  (writes source/<CHANNEL>.json)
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
IRS_EDU = s("https://www.irs.gov/newsroom/updates-to-frequently-asked-questions-about-educational-assistance-programs",
            "IRS FS-2026-10: Updates to frequently asked questions about educational assistance programs",
            "April 2026. An educational assistance program is a separate written plan of an employer for the exclusive benefit of its employees. The exclusion is $5,250 (adjusted for increases in the cost of living for taxable years beginning after 2026). Principal or interest payments on qualified education loans and other educational assistance combined are limited to $5,250 per calendar year; example: a $2,000 loan payment leaves only $3,250 for other assistance. Amounts over the limit are not excluded under section 127. The program cannot discriminate in favor of officers, shareholders, self-employed or highly compensated employees. Not more than 5 percent of the amounts paid in the year may go to shareholders or owners who own more than 5 percent; if the owners are the only employees, they cannot receive educational assistance under section 127. Unused amounts cannot be carried forward.")
OGL_EDU = s("https://ogletree.com/insights-resources/blog-posts/irs-clarifies-tax-free-educational-assistance-cap-to-adjust-with-inflation-beginning-in-2027/",
            "Ogletree Deakins: IRS clarifies tax-free educational assistance cap to adjust with inflation beginning in 2027",
            "April 28, 2026. The cap is a flat $5,250 for 2026 and is adjusted for inflation beginning in 2027, rounded to the nearest multiple of $50. The 2026 fact sheet removes the sunset date for student loan repayment benefits entirely.")
KIP_EDU = s("https://www.kiplinger.com/taxes/education-tax-changes-hitting-your-wallet", "Kiplinger: 3 education tax changes hitting your wallet in 2027",
            "Published 2026-12-17, updated 2026-12-26. The tax-free employer educational assistance cap is rising from $5,250 to $5,400 per employee in 2027. Student loan repayment under these programs was made permanent by the 2025 tax law. The employer needs a separate written plan document.")

IRS_RP24 = s("https://www.irs.gov/pub/irs-drop/rp-26-24.pdf", "IRS Rev. Proc. 2026-24: 2027 inflation-adjusted amounts for HSAs and excepted benefit HRAs",
             "2027 amounts: the maximum amount newly made available for an excepted benefit HRA is $2,250.")
WORLD_HRA = s("https://www.worldinsurance.com/eb/alerts/2027-hsa-hdhp-dpcsa-hra-limits", "World Insurance: 2027 HSA, HDHP, DPCSA and excepted benefit HRA limits",
              "June 4, 2026, citing IRS Rev. Proc. 2026-24. Excepted benefit HRA maximum employer contribution: $2,200 for 2026, $2,250 for 2027, regardless of the medical plan tier. It is an employer-funded account. Eligible: dental (including orthodontia) and vision, hospital indemnity, critical illness, accident-only, short-term limited-duration insurance and COBRA premiums. Employees do not have to give up their other employer coverage to participate.")
HUB_HRA = s("https://www.hubinternational.com/en-us/hub-resources/employee-benefits-compliance-bulletins/2026/03/excepted-benefit-hras-rules-limits-and-benefits/",
            "HUB International: Excepted benefit HRAs (EBHRAs): rules, limits and benefits",
            "March 27, 2026. An employer-funded HRA; $2,200 per employee for plan years beginning in 2026. The employer must offer a traditional group health plan; the EBHRA is available to employees eligible for that plan, and an employee does not have to enroll (for example, one covered under a spouse's plan may still participate). Reimbursements are made on a tax-free basis. It can reimburse premiums for excepted benefits such as limited-scope dental and vision, COBRA premiums and short-term limited-duration insurance; it cannot reimburse individual health insurance premiums, group health plan premiums other than COBRA, or Medicare Part B or D premiums. Established under the 2019 tri-agency final rules, available for plan years beginning on or after January 1, 2020.")
HCGOV_HRA = s("https://www.healthcare.gov/small-businesses/learn-more/hra-guide/", "HealthCare.gov: Deciding between group coverage and an HRA?",
              "If you offer group coverage, you may be able to reimburse employees for certain health benefits up to $2,200 for plan years beginning in 2026 (adjusted annually for inflation): vision or dental coverage, coinsurance and copayments for individual coverage, short-term health insurance. Not individual coverage premiums, traditional group health plan premiums other than COBRA, or Medicare premiums.")

ASPPA_LIM = s("https://www.asppa-net.org/news/2026/11/breaking-irs-issues-2027-contribution-and-benefits-limits/",
              "ASPPA: IRS issues 2027 contribution and benefits limits",
              "November 12, 2026 (IRS Notice 2026-66). The section 415(c) defined contribution annual additions limit increases to $75,000 for 2027 from $72,000 in 2026. The section 401(a)(17) annual compensation limit increases to $375,000, up from $360,000. The highly compensated employee threshold increases to $170,000 from $160,000. The key employee threshold is $245,000 for 2027, up from $235,000.")
PS_LIM = s("https://www.plansponsor.com/irs-raises-401k-contribution-limit-to-25500-ira-limit-to-7500/",
           "PLANSPONSOR: IRS raises 401(k) contribution limit to $25,500, IRA limit remains $7,500",
           "November 2026. The 401(k) deferral limit is $25,500 for 2027. The threshold for highly compensated employees increased to $170,000 from $160,000.")
IRS_LIM = s("https://www.irs.gov/newsroom/401k-limit-increases-to-25500-for-2027-ira-limit-remains-7500",
            "IRS IR-2026-136: 401(k) limit increases to $25,500 for 2027, IRA limit remains $7,500",
            "November 12, 2026. The amount individuals can contribute to 401(k), 403(b), governmental 457 plans and the TSP increased to $25,500, up from $24,500 for 2026. Full list in Notice 2026-66.")

GIZ_MW = s("https://gizmodo.com/why-does-your-microwave-oven-mess-with-the-wi-fi-connec-1666117933",
           "Gizmodo: Why does your microwave oven mess with the Wi-Fi connection?",
           "George Dvorsky, December 3, 2014. Microwave ovens and Wi-Fi operate on the same frequency, 2.4 GHz. In theory a properly shielded microwave shouldn't leak any radiation, but in reality they leak quite a bit. Changing channels can heighten or lessen the jamming effect; upgrade to Wi-Fi equipment that operates in the 5 GHz band.")
ISP_MW = s("https://www.ispreview.co.uk/index.php/2021/06/microwave-ovens-cause-wifi-confusion-for-uk-consumers.html",
           "ISPreview: Microwave ovens cause WiFi confusion for UK consumers",
           "Mark Jackson, June 30, 2021. A typical microwave oven (2.45GHz) uses 800 watts or more, and a small bit of its energy escapes during use; the effect reaches roughly a couple of metres. You can often mitigate this by switching to the 5GHz band.")
SABC_MW = s("https://www.scienceabc.com/innovation/do-microwaves-interfere-with-wifi-signals.html", "ScienceABC: Do microwaves interfere with WiFi signals?",
            "Updated 2 July 2026. A running microwave operates at 2.45 GHz. Shielding should prevent all microwave radiation from escaping, but in reality it does not. Keeping the router and the microwave a few metres apart helps; the best solution is WiFi equipment that operates in the 5 GHz band, which has a smaller range.")
UT_MW = s("https://users.ece.utexas.edu/~bevans/papers/2011/microwave/WiFiInterferenceICC2011Paper.pdf",
          "Nassar, Lin and Evans (UT Austin and Intel): Stochastic modeling of microwave oven interference in WLANs",
          "Oven emissions are concentrated in the 2.4-2.5 GHz ISM band used by IEEE 802.11g/n. A transceiver experiences oven-generated interference only during half of the AC cycle (1/2 x 1/60 Hz = 8.3 ms in the US), repeating at the mains frequency.")

FRED_BAN = s("https://fred.stlouisfed.org/data/APU0000711211",
             "FRED: Average Price: Bananas (Cost per Pound/453.6 Grams) in U.S. City Average (APU0000711211), data table",
             "BLS average price, dollars per pound, last updated 2026-12-10. Nov 2024 0.622 (62 cents); Nov 2025 0.664; Nov 2026 0.645 (65 cents, latest); Sep 2025 0.670 (67 cents), the highest value in the series; first observation Jan 1980 0.319 (32 cents). Note: average prices are best used to measure the price level in a particular month, not to measure price change over time.")
BLS_BAN = s("https://www.bls.gov/opub/btn/volume-3/slicing-through-fruit-price-volatility.htm",
            "BLS Beyond the Numbers: Slicing through fruit price volatility",
            "December 22, 2014, Stephen B. Reed. Banana prices are exceptionally stable and show little seasonal variation; bananas have been the cheapest and shown the slowest increase. September 2004 to September 2014: bananas rose 24.2 percent, lemons 60.2 percent.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 3, "title": "Educational Assistance 2027: Is $5,400 Tax-Free?",
  "title_candidates": ["Educational Assistance 2027: Is $5,400 Tax-Free?", "Educational Assistance 2027: $5,400 Tax-Free per Worker", "Tax-Free Tuition Help 2027: $5,250 Cap Rises to $5,400",
                       "Employer Tuition Help 2027: Owners Can Get Nothing"],
  "script": "Tax-free tuition help rises to $5,400 per worker in 2027, but owner-only firms get nothing. Kiplinger reports the new cap, up from $5,250, and IRS guidance confirms the limit now adjusts for inflation after 2026. The same cap also covers student loan payments, so classes and loans share one limit. In an IRS example, a $2,000 loan payment left only $3,250 for classes. Here's the twist for small firms: the plan can't favor owners, and owners with more than 5 percent can get at most 5 percent of the year's benefits. If the owners are the only employees, they get none. It must be a separate written plan, and unused amounts don't carry over. So check your written plan before the first 2027 tuition bill arrives. Follow DAAS Business for the tax-free benefits small firms can offer.",
  "scenes": [sc("$5,250 → $5,400 tax-free", "hook stake", cmp("2026 cap", "$5,250", "2027 cap", "$5,400")),
             sc("Now indexed to inflation", "the change", fl("Flat $5,250 cap", "Indexed after 2026", "$5,400 for 2027")),
             sc("Classes + loans: one cap", "the rule", ck("Tuition", "Student loan payments", "One shared limit")),
             sc("$2,000 loan → $3,250 left", "worked example", bars("IRS example, $", [("Loan payment", 2000), ("Left for classes", 3250)], "$", 1)),
             sc("Owners: at most 5%", "the twist", num("5%", "most of the year's benefits for owners over 5%")),
             sc("Owners only? Nothing", "the surprise", cmp("Owners plus staff", "Limited share", "Owners only", "No tax-free help")),
             sc("Written plan, no carryover", "the action", ck("Separate written plan", "Unused amounts lapse", "Check before 2027 bills"))],
  "sources": [KIP_EDU, IRS_EDU, OGL_EDU],
  "primary_query": "educational assistance 2027", "hashtags": ["#DAASBusiness", "#EmployeeBenefits", "#SmallBusiness", "#Shorts"],
  "tags": ["educational assistance 2027", "tax-free tuition assistance", "section 127 limit 2027", "$5,400 educational assistance", "student loan repayment benefit", "employee benefits 2027", "small business benefits"],
  "description": "Educational assistance 2027: tax-free employer tuition help rises to $5,400 per worker, up from $5,250, and the cap now adjusts for inflation. Student loan payments share the same limit. Owners with more than 5% can get at most 5% of the year's benefits, and owner-only firms get none. Sources: Kiplinger; IRS FS-2026-10; Ogletree Deakins. Question for you: does your company help pay for classes or student loans?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number saves a small firm; changed element: the twist that owner-only firms get nothing. Seasonal: January benefits setup and spring tuition bills. Never covered (checked all batch-*/jobs). Gap: most clips repeat the old $5,250 figure and skip the owner limits.",
  "hypothesis": "A new 2027 number plus an owner-specific surprise draws small-business owners from the Shorts feed."},
 {"n": 4, "title": "Excepted Benefit HRA 2027: $2,250 if Workers Skip Your Plan?",
  "title_candidates": ["Excepted Benefit HRA 2027: $2,250 if Workers Skip Your Plan?", "Excepted Benefit HRA 2027: $2,250 for Dental and Vision", "HRA Limit 2027: $2,250 Even if Workers Skip Your Plan",
                       "Excepted Benefit HRA: $2,200 Rises to $2,250 in 2027"],
  "script": "Offer a group health plan, and in 2027 workers can get $2,250 for dental and vision without enrolling. It's called an excepted benefit HRA, and the limit rises from $2,200, under IRS Revenue Procedure 2026-24. Here's the twist: HUB International says the employer must offer a group plan, but workers don't have to join it. So an employee covered on a spouse's plan can still join. It can repay premiums for dental and vision coverage, COBRA, and short-term health plans. It can't repay individual health insurance or Medicare premiums. The employer funds it, and reimbursements are tax-free. It has been available for plan years since 2020. So a group health plan can open up to $2,250 a worker for dental and vision. Follow DAAS Business for the small-firm health benefits that change each year.",
  "scenes": [sc("$2,250 for dental and vision", "hook stake", num("$2,250", "per worker in 2027, excepted benefit HRA")),
             sc("$2,200 → $2,250", "the change", bars("Excepted benefit HRA limit, $", [("2026", 2200), ("2027", 2250)], "$", 1)),
             sc("Offer a plan, no need to enroll", "the twist", cmp("Employer", "Must offer a group plan", "Worker", "Doesn't have to enroll")),
             sc("On a spouse's plan? Still in", "example", fl("Covered by spouse", "Waives your plan", "Still uses the HRA")),
             sc("What it can repay", "covered", ck("Dental and vision premiums", "COBRA", "Short-term plans")),
             sc("What it can't repay", "excluded", ck("Individual health insurance", "Medicare premiums")),
             sc("Employer-funded, tax-free", "loop", cmp("Group health plan", "Required", "Dental and vision", "Up to $2,250"))],
  "sources": [IRS_RP24, WORLD_HRA, HUB_HRA, HCGOV_HRA],
  "primary_query": "excepted benefit HRA 2027", "hashtags": ["#DAASBusiness", "#EmployeeBenefits", "#SmallBusiness", "#Shorts"],
  "tags": ["excepted benefit HRA 2027", "EBHRA limit 2027", "$2,250 HRA", "Rev. Proc. 2026-24", "dental and vision benefits", "small business health benefits", "HRA for employers"],
  "description": "Excepted benefit HRA 2027: employers that offer a group health plan can give each worker up to $2,250 (up from $2,200) for dental, vision, COBRA and short-term plan premiums, tax-free, even if the worker does not enroll in the group plan. It cannot repay individual health insurance or Medicare premiums. Sources: IRS Rev. Proc. 2026-24; World Insurance; HUB International; HealthCare.gov. Question for you: does your company help with dental or vision costs?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number means for a small firm; changed element: a 'works the opposite way' twist (offer the plan, but workers need not enroll). Seasonal: 2027 plan years start in January. Never covered (checked all batch-*/jobs; QSEHRA and FSA are separate scripts). Gap: HRA clips focus on ICHRA and QSEHRA and rarely give the $2,250 EBHRA figure.",
  "hypothesis": "A 'most owners don't know this benefit exists' angle on a small, concrete number earns more Shorts-feed reach than another limit update."},
 {"n": 5, "title": "401(k) Pay Cap 2027: Only $375,000 of Salary Counts",
  "title_candidates": ["401(k) Pay Cap 2027: Only $375,000 of Salary Counts", "Highly Compensated Employee 2027: $170,000 Line",
                       "401(k) 2027: $75,000 Total Cap, $375,000 Pay Limit"],
  "script": "Paid more than $375,000? In 2027, a retirement plan ignores the rest of your salary. ASPPA reports that compensation limit from IRS Notice 2026-66, up from $360,000 last year. Pay above the line never enters the plan's contribution math. Total additions to one worker's account are capped at $75,000. And the pay line for a highly compensated employee rises to $170,000, which PLANSPONSOR also reports. These are limits the plan itself must apply, so a mistake shows up in the plan, not on your pay stub. If you run a small firm's 401(k), send these new numbers to your plan administrator before the first January payroll. So if you're paid more than $375,000, part of your pay is invisible to the plan. Follow DAAS Business for the yearly retirement plan numbers owners should check.",
  "scenes": [sc("Paid over $375,000?", "hook question", num("$375,000", "most pay a plan can count in 2027")),
             sc("$360,000 → $375,000", "the change", bars("Compensation limit, $", [("2026", 360000), ("2027", 375000)], "$", 1)),
             sc("Pay above the line: ignored", "the twist", cmp("Pay up to $375,000", "Counts", "Pay above it", "Left out")),
             sc("Total additions: $75,000", "account cap", cmp("2026", "$72,000", "2027", "$75,000")),
             sc("HCE line: $170,000", "who is 'highly paid'", bars("Highly compensated line, $", [("2026", 160000), ("2027", 170000)], "$", 1)),
             sc("Key employee: $245,000", "another line", num("$245,000", "key employee line, 2027")),
             sc("Paid over $375,000?", "loop", cmp("Pay up to $375,000", "The plan sees it", "Pay above it", "Invisible to the plan"))],
  "sources": [ASPPA_LIM, PS_LIM, IRS_LIM],
  "primary_query": "401(k) compensation limit 2027", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#Retirement", "#Shorts"],
  "tags": ["401(k) compensation limit 2027", "401(a)(17) limit 2027", "415(c) limit 2027", "highly compensated employee 2027", "$375,000 compensation limit", "Notice 2026-66", "small business 401(k)"],
  "description": "401(k) compensation limit 2027: a plan can count only $375,000 of pay (up from $360,000), total additions are capped at $75,000 (from $72,000), and the highly compensated employee line rises to $170,000. The key employee line is $245,000 and the deferral limit $25,500. Sources: ASPPA (IRS Notice 2026-66); PLANSPONSOR; IRS IR-2026-136. Question for you: has your plan administrator sent the 2027 numbers yet?",
  "factors": [76, 72, 70, 72, 80, 70, 72],
  "rationale": "Section 0a Business format (VARIATION): why something normal works the opposite way (pay above a line is invisible to the plan), anchored on changed 2027 numbers. Never covered: earlier scripts covered the $25,500 deferral and the Roth catch-up line, not the compensation, annual-additions or HCE lines (checked all batch-*/jobs). Gap: owner-focused clips rarely mention the $375,000 pay cap.",
  "hypothesis": "A counter-intuitive 'your pay above $375,000 doesn't count' hook reaches high-earning owners better than a limit list."}],
"DAAS-TECH": [
 {"n": 1, "title": "Microwave Killing Your Wi-Fi? Both Use 2.4 GHz",
  "title_candidates": ["Microwave Killing Your Wi-Fi? Both Use 2.4 GHz", "Microwave Wi-Fi Interference: 2.45 GHz vs Your Router",
                       "Wi-Fi Drops When the Microwave Runs? Use 5 GHz"],
  "script": "A running microwave can cost you Wi-Fi speed, because both use the 2.4 gigahertz band. A typical oven runs at 2.45 gigahertz, ISPreview notes, with 800 watts or more inside. Shielding should keep that energy in, but a little escapes, and Gizmodo reports ovens leak quite a bit. Researchers at UT Austin found the interference comes in bursts: in the US, it hits during half of each power cycle, about 8.3 milliseconds at a time. ISPreview says it reaches roughly a couple of meters, so a connection near the kitchen can stutter while the oven runs. The fix: move devices to the 5 gigahertz band, try another channel, or keep the router a few meters from the microwave. So that stutter may not be your internet provider. Follow DAAS Tech for the everyday device numbers behind strange glitches.",
  "scenes": [sc("Microwave vs Wi-Fi", "hook stake", cmp("Microwave oven", "2.45 GHz", "Wi-Fi band", "2.4 GHz")),
             sc("800 watts inside", "the power", num("800 W+", "a typical microwave oven")),
             sc("A little leaks out", "the leak", fl("Shielding holds most", "A little escapes", "Wi-Fi hears noise")),
             sc("Bursts: 8.3 ms", "the pattern", num("8.3 ms", "interference bursts, half of each US power cycle")),
             sc("About a couple of meters", "the range", ck("Router near the kitchen", "Oven running", "Connection stutters")),
             sc("Switch to 5 GHz", "the fix", ck("Use the 5 GHz band", "Try another channel", "Move the router a few meters")),
             sc("Blame the kitchen", "the payoff", cmp("Suspect", "Internet provider", "Often", "The microwave"))],
  "sources": [GIZ_MW, ISP_MW, SABC_MW, UT_MW],
  "primary_query": "microwave Wi-Fi interference", "hashtags": ["#DAASTech", "#WiFi", "#TechTips", "#Shorts"],
  "tags": ["microwave Wi-Fi interference", "microwave 2.4 GHz", "Wi-Fi drops when microwave is on", "2.4 GHz vs 5 GHz", "Wi-Fi interference", "home Wi-Fi tips", "router placement"],
  "description": "Microwave Wi-Fi interference: microwave ovens run at 2.45 GHz, inside the same 2.4 GHz band as Wi-Fi, and a little of their 800+ watts escapes in bursts of about 8.3 ms. Switching to 5 GHz, changing channel or moving the router a few meters helps. Sources: ISPreview; Gizmodo; ScienceABC; Nassar, Lin and Evans (UT Austin). Question for you: does your Wi-Fi slow down when the microwave is on?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Tech proven format variation (VARIATION): an everyday device number that explains a strange behaviour; changed element: two devices sharing one band instead of a single device's spec. Never covered (checked all batch-*/jobs; the 2.4 vs 5 GHz band script is about room placement, not interference). Gap: most clips say 'microwaves interfere' without the 2.45 GHz and 8.3 ms numbers.",
  "hypothesis": "A household glitch everyone has seen, explained with two numbers, beats spec explainers for Tech Shorts-feed views."}],
"MONEY-SYSTEMS": [
 {"n": 3, "title": "Why Do Banana Prices Barely Move? 32 Cents to 65 Cents",
  "title_candidates": ["Why Do Banana Prices Barely Move? 32 Cents to 65 Cents", "Banana Prices: 62 Cents in 2024, 65 Cents Now",
                       "Why Banana Prices Barely Move: 32 Cents to 65 Cents"],
  "script": "A pound of bananas averaged 65 cents in November, up from 62 cents two Novembers ago. Those are BLS city averages, published on the St. Louis Fed's FRED database. The highest month on record was September 2025, at 67 cents, and prices have eased since. When the series began in 1980, a pound cost 32 cents. A Bureau of Labor Statistics study called banana prices exceptionally stable, with little seasonal variation. From 2004 to 2014, bananas rose about 24 percent while lemons rose 60 percent. FRED notes that average prices show a month's price level best, not change over time. This is education, not advice. Check the per-pound price on your shelf tag against these averages. So bananas went from 62 cents to 65 cents a pound. Follow The Money Systems for grocery staples.",
  "scenes": [sc("Bananas: 62¢ → 65¢", "hook two prices", cmp("Nov 2024", "62¢ a pound", "Nov 2026", "65¢ a pound")),
             sc("BLS average, via FRED", "the source", fl("BLS collects prices", "FRED publishes", "U.S. city average")),
             sc("Record: 67¢, Sep 2025", "the peak", bars("Bananas, ¢ per pound", [("Nov 2024", 62), ("Sep 2025", 67), ("Nov 2026", 65)], "¢", 1)),
             sc("1980: 32¢", "the long view", num("32¢", "a pound of bananas, January 1980")),
             sc("Exceptionally stable", "the study", ck("Little seasonal variation", "Cheapest fruit tracked", "Slowest increase")),
             sc("Bananas +24%, lemons +60%", "the contrast", cmp("Bananas, 2004-2014", "+24%", "Lemons, 2004-2014", "+60%")),
             sc("62¢ → 65¢", "loop", cmp("Two years ago", "62¢", "Now", "65¢"))],
  "sources": [FRED_BAN, BLS_BAN],
  "primary_query": "banana prices", "hashtags": ["#TheMoneySystems", "#GroceryPrices", "#GroceryBudget", "#Shorts"],
  "tags": ["banana prices", "banana price per pound", "banana prices 2026", "BLS average price bananas", "grocery prices", "fruit prices", "food budget"],
  "description": "Banana prices: the BLS average for a pound of bananas was 62 cents in November 2024 and 65 cents in November 2026 (FRED), after a series high of 67 cents in September 2025. A BLS study found banana prices exceptionally stable: +24% from 2004 to 2014, versus +60% for lemons. Education only, not financial advice. Sources: FRED (BLS series APU0000711211); BLS Beyond the Numbers. Question for you: what do bananas cost a pound at your store?",
  "factors": [76, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side; changed element: a famously stable staple, with the 1980 price and a fruit contrast. Official BLS series via FRED plus a BLS study. Never covered (checked all batch-*/jobs; earlier MON price videos are eggs, coffee, gas, beef, electricity, chicken, milk). Gap: grocery clips chase big swings; few show what a stable price looks like.",
  "hypothesis": "The cheapest, most stable staple is a relatable price pair that lifts Money Systems' Shorts-feed reach."}],
}


for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
