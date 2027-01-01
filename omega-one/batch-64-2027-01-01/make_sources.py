"""Batch 64 (2027-01-01) sources: next_script_batch from the render_request plan (2 per channel, 12 scripts), GROWTH MODE rules
including section 0a (Business and Money Systems: changed-number and two-prices formats; no procedure or rule explainers).

Written by the scheduled script-writer run because unrendered scripts were 11/24. Every source was fetched in this run
(2027-01-01 UTC, some as stored copies up to a few days old) and its `supports` note restates that page. Figures not stated on a
fetched page are either left out or recorded as `computed` evidence (arithmetic re-run by editorial-v1).
Content IDs: <PREFIX>-20270101-003..004 (001-002 are batch 63).
Run: python3 omega-one/batch-64-2027-01-01/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2027-01-01"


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




# ---------------------------------------------------------------- sources (all fetched 2027-01-01 UTC)
MERCER = s("https://www.mercer.com/insights/law-and-policy/2027-health-fsa-other-health-and-fringe-benefit-limits-now-set/",
           "Mercer: 2027 health FSA, other health, and fringe benefit limits now set",
           "November 6, 2026. Monthly qualified parking, transit passes, or commuter highway vehicles: $350 (2027), $340 (2026), $325 (2025). QSEHRA maximum reimbursement: self-only $6,700 (2027) / $6,450 (2026); family $13,550 (2027) / $13,100 (2026). Health FSA maximum salary reduction contribution $3,500 (2027) / $3,400 (2026); maximum health FSA carryover $700 / $680.")
PAYROLL = s("https://payroll.org/news-resources/news/news-detail/2026/11/06/irs-announces-2027-colas-for-transportation-fringes-fsa-deferrals",
            "PayrollOrg: IRS announces 2027 COLAs for transportation fringes, FSA deferrals",
            "11/06/26. The monthly amounts excludable from gross income for qualified parking and transit increase to $350 per month ($340 in 2026). Health FSA salary reduction limit increases to $3,500 ($3,400 in 2026); carryover increases to $700 ($680 in 2026).")
LOCKTON = s("https://global.lockton.com/us/en/news-insights/irs-announces-health-and-welfare-benefit-plan-limits-for-2027",
            "Lockton: IRS announces health and welfare benefit plan limits for 2027",
            "November 5, 2026. $350 for qualified parking and $350 for transit passes and vanpooling; the limit applies separately to parking and to the combined transit and commuter highway vehicle benefit. Health FSA: employees may contribute up to $3,500, an increase from $3,400 for 2026; carryover increases from $680 to $700.")
DOT_TSB = s("https://www.transportation.gov/sites/dot.gov/files/2026-11/TSB_2027-02_DOT_Transit_Benefit_Increase-to-%24350.pdf",
            "DOT TSB 2027-02: Transit Benefit Increase to $350",
            "November 10, 2026. Effective January 1, 2027, the maximum mass transit exclusion from income has been set by the IRS at $350 (Rev. Proc. 2026-35, section 3.18, IRC 132(f)).")
PKEEP = s("https://www.peoplekeep.com/blog/qsehra-contribution-limits", "PeopleKeep: 2027 QSEHRA contribution limits",
          "Published November 9, 2026. 2027 limits: $6,700 for self-only employees ($558.33 per month) and $13,550 for employees with a family ($1,129.16 per month). 2026: $6,450 ($537.50 per month) and $13,100 ($1,091.66 per month). Any organization with fewer than 50 full-time equivalent employees (FTEs) can offer a QSEHRA to their W-2 employees; it must be offered to all W-2 full-time employees. Employees must have qualifying minimum essential coverage (MEC) to participate. Reimbursements are tax-free for the employer and employee.")

USIC_COF = s("https://www.usinflationcalculator.com/inflation/coffee-prices-by-year-and-adjust-for-inflation",
             "US Inflation Calculator: Coffee Prices by Year (BLS average price, 100% ground roast)",
             "In November 2026, the U.S. average price of a pound of ground coffee was $9.329, 0.9% higher than the previous month and 0.8% higher than a year earlier. Annual averages per pound: 2025 $8.180 (+29.4% over 2024), 2024 $6.322, 2023 $6.156, 2022 $5.891. Source: BLS average price for 100% ground roast coffee, all sizes.")
FRED_COF = s("https://fred.stlouisfed.org/series/APU0000717311",
             "FRED: Average Price: Coffee, 100%, Ground Roast, All Sizes (Cost per Pound/453.6 Grams) in U.S. City Average (APU0000717311)",
             "Latest observation Nov 2026: 9.329 U.S. dollars per pound (not seasonally adjusted, monthly; updated Dec 10, 2026). Oct 2026 9.249; Sep 2026 9.332.")
BLS_AP2 = s("https://www.bls.gov/regions/mid-atlantic/data/AverageRetailFoodAndEnergyPrices_USandWest_Table.htm",
            "BLS: Average Retail Food and Energy Prices, U.S. City Average and West Region",
            "U.S. city average, Nov. 2025 / Oct. 2026 / Nov. 2026: coffee, 100% ground roast, per lb $9.258 / $9.249 / $9.329 (0.8% from Nov. 2025); gasoline, unleaded regular, per gallon $3.228 / $4.454 / $3.948 (22.3% from Nov. 2025).")
EIA_GAS = s("https://www.eia.gov/PETROLEUM/GASDIESEL/index.php", "EIA: Gasoline and Diesel Fuel Update",
            "Release December 29, 2026. U.S. regular gasoline, week of 12/28/26: $3.318 per gallon (12/21/26 $3.324; 12/14/26 $3.393). Change from year ago: +$0.507 per gallon.")
AAA_GAS = s("https://gasprices.aaa.com/national-average-falls-12-cents-in-one-week/", "AAA: National average falls 12 cents in one week",
            "November 5, 2026: the national average for a gallon of regular gasoline is $4.10 ($4.1003), down 12 cents from last week; one year ago $3.0790. Before 2026, the national average had never gone above $4 per gallon during the month of November.")
SA_GAS = s("https://stockanalysis.com/news/us-gas-prices-record-november-2026/", "StockAnalysis: Gas prices set November record at $3.82",
           "Dec 4, 2026: US drivers paid an average of $3.82 per gallon for regular gasoline in November, the highest November on record (AAA). A year ago the national average was below $3 a gallon.")

SAN_MARS = s("https://www.skyatnightmagazine.com/advice/skills/mars-opposition", "Sky at Night: Mars reaches opposition in February 2027",
             "Mars reaches opposition on 19 February 2027, marking the best time to observe the Red Planet. Mars opposition occurs roughly every 26 months. Previous: 16 January 2025; next: 25 March 2029. The weeks around opposition are a special time to catch the planet.")
NEP_MARS = s("https://nakedeyeplanets.com/mars-oppositions.htm", "Naked Eye Planets: Oppositions of Mars",
             "2027: February 19, in Leo, declination +15.2, magnitude -1.2, apparent diameter 13.8 arcseconds, 54% of maximum size, 0.6780 AU from Earth. Distance at opposition ranges from 0.3728 AU (34.6 million miles or 55.7 million km) at perihelion to 0.6780 AU (63 million miles or 101.4 million km) at aphelion; magnitude -2.9 at perihelion to -1.2 at aphelion. The opposition of 2027 is equally poor as 2012. In 2003 Mars came closer than for almost 60,000 years, apparent diameter 25.1 arcseconds.")
ALPO_MARS = s("https://alpo-astronomy.org/jbeish/2027_MARS.htm", "ALPO: The 2026-2027 Aphelic Apparition of Mars",
              "Opposition at 1545 UT on February 19, 2027, apparent disk diameter 13.8 arcsec; closest approach 0014 UT on February 20 at 0.6779190 AU, 63,016,511 miles (101,415,244 km). Considered aphelic because the orbital longitude at opposition is only 4.5 degrees from aphelion.")
RMG_OPP = s("https://www.rmg.co.uk/discover/explore/space-stargazing/planet-opposition-dates-definition", "Royal Museums Greenwich: What is planet opposition?",
            "Opposition: the Earth finds itself directly between the Sun and another planet. An opposition of Mars happens roughly every 27 months. Mars: 19 February 2027.")
ES_OPP = s("https://earthsky.org/astronomy-essentials/what-is-opposition-astronomy", "EarthSky: What is opposition in astronomy?",
           "Opposition means a planet is opposite the sun as viewed from Earth. Mars will be in opposition on February 19, 2027. Martian oppositions happen about every 27 months.")

PT_ICE = s("https://physicstoday.aip.org/news/icicle-ripples", "Physics Today: Icicle ripples (January 2003)",
           "Ridges on icicles always measure about 1 cm from peak to peak, similar regardless of variations in air temperature, humidity, icicle thickness, or growth rate. Researchers at Hokkaido University (N. Ogawa, Y. Furukawa, Phys. Rev. E 66, 041202, 2002): heat diffuses from the thin water sheath into colder air (Laplace instability) while flow in the thin water layer evens out temperature.")
SN_ICE = s("https://www.sciencenews.org/article/icicle-waves-go-flow", "Science News: Icicle waves go with the flow (Dec 10, 2002)",
           "The distance between surface bulges always averages around 1 centimeter, no matter how thick the icicle is. Naohisa Ogawa and Yoshinori Furukawa of Hokkaido University, Sapporo, report in the October 2002 Physical Review E. A thin film of meltwater flows down the icicle and refreezes; bulges lose heat faster and collect more ice, while churned water over the bulges counteracts this.")
UVA_ICE = s("https://iop.uva.nl/content/news/2023/02/why-icicles-are-rippled.html", "University of Amsterdam: Why icicles are rippled (6 Feb 2023)",
            "Ripples are always around one centimetre wide. The crucial factor in the formation of icicle ripples turned out to be the concentration of salt; the icicle was surrounded by a thin film of liquid, salty water whose flow created the regular ripples. Using pure water, the layer of salty liquid water was absent, and the formation process looked more like a dripping candle. Published 2023 in Physical Review Applied.")
ARX_ICE = s("https://arxiv.org/abs/cond-mat/9907381", "arXiv: Waves on Icicles (Ogawa and Furukawa)",
            "Most of these wave patterns are at intervals of about 1 cm; the wavelength can be determined by Laplace instability of the heat field in the atmosphere and by thermal diffusion in thin-layer streams.")

RP2635 = s("https://www.irs.gov/pub/irs-drop/rp-26-35.pdf", "IRS Rev. Proc. 2026-35 (tax year 2027 inflation adjustments)",
           "Section 3.03: maximum zero rate amounts for 2027: married filing jointly $102,100; married filing separately $51,050; head of household $68,350; all other individuals $51,050. Maximum 15 percent rate amounts: $633,600 joint; $316,800 separate; $598,400 head of household; $563,200 all other individuals. Section 3.05(1): for 2027, the maximum child tax credit under section 24(a) is $2,300. Section 3.05(2): the refundable amount under section 24(d)(1)(A) is $1,800. Released November 5, 2026.")
KIP_CTC27 = s("https://www.kiplinger.com/taxes/irs-just-raised-the-child-tax-credit-for-2027", "Kiplinger: IRS Increases Tax Credits for Families and Workers for 2027",
              "November 18, 2026. The child tax credit is worth $2,300 per qualifying child for 2027 taxes; the maximum refundable portion is worth $1,800, more than for 2026 tax returns. Both the child and the taxpayer (parent or guardian) must have Social Security numbers.")
KIP_CTCFAQ = s("https://www.kiplinger.com/taxes/child-tax-credit-faqs", "Kiplinger: Child Tax Credit 2026 and 2027: How Much Is It and What's Changed?",
               "For 2026 the maximum credit is $2,200 per qualifying child and the refundable portion up to $1,700. The credit phases out above $200,000 for a single filer or head of household and $400,000 for married filing jointly; it is reduced by $50 for every $1,000 above the income cap. An ITIN isn't enough for the child. The 2027 credit is worth $2,300 per qualifying child.")
NBC_CTC = s("https://www.nbcconnecticut.com/news/national-international/irs-announces-increase-child-tax-credit-deductions-for-2027/3793186/",
            "NBC: IRS announces increase to child tax credit, deductions for 2027",
            "November 6, 2026. The maximum credit will be $2,300 per qualifying child with a valid Social Security number; the maximum refundable portion will be $1,800, an increase of $100 from the previous year. The adjustments are reflected in tax returns filed in 2028.")
KIP_CG27 = s("https://www.kiplinger.com/taxes/irs-updates-capital-gains-tax-thresholds-for-2027", "Kiplinger: IRS Updates Capital Gains Tax Thresholds for 2027",
             "November 19, 2026. Long-term capital gains tax rates remain at 0%, 15%, and 20%, but the income thresholds have shifted. Married filing jointly 0% threshold rises from $98,900 in 2026 to $102,100 in 2027; the 20% threshold from $613,700 to $633,600. The thresholds are adjusted for inflation each year.")
SM_CG27 = s("https://www.supermoney.com/zero-percent-capital-gains-2027", "SuperMoney: 0% Capital Gains Tax in 2027",
            "0% long-term capital gains limits: married filing jointly $98,900 in 2026, rising to $102,100 in 2027; head of household $66,200 to $68,350; single $49,450 to $51,050.")
TSC_CG27 = s("https://tscpatax.com/articles/capital-gains-tax-rates-2027", "TS CPA: Capital Gains Tax Rates 2027",
             "Rev. Proc. 2026-35 section 3.03: 2027 0% rate up to $51,050 single, $102,100 married filing jointly, $68,350 head of household; 20% starts above $563,200 single and $633,600 joint. 2026: $49,450 single, $98,900 joint, $66,200 head of household.")

GIA_CL4 = s("https://4cs.gia.edu/en-us/diamond-clarity/", "GIA 4Cs: Diamond Clarity",
            "1 universal system, 11 grades, all under 10x magnification. Every diamond is evaluated under 10x magnification. Internal and surface-reaching characteristics are called inclusions; external features are called blemishes. Flawless (FL): no inclusions and no blemishes visible. Scale: FL, IF, VVS1, VVS2, VS1, VS2, SI1, SI2, I1, I2, I3. Many blemishes and inclusions are not visible to the naked eye. Most diamonds you see in jewelry stores fall between VS and SI.")
GIA_CL = s("https://www.gia.edu/gia-about/4cs-clarity", "GIA: 4Cs Clarity",
           "Known as Flawless diamonds, these are exceptionally rare. Most jewelers have never even seen one. None is absolutely perfect under 10x magnification. Diamonds without these birthmarks are rare, and rarity affects a diamond's value. Most diamonds fall into the VS or SI categories.")
GIA_CLQ = s("https://4cs.gia.edu/en-us/blog/diamond-clarity-grading-4cs-qa", "GIA 4Cs blog: Diamond Clarity Grading Q&A",
            "The GIA Clarity Scale has six categories, some of which are divided, for a total of 11 specific grades. Flawless: no inclusions and no blemishes are visible to a skilled grader using 10x magnification.")

FHS_J = s("https://www.fhs.swiss/eng/jewels.html", "Federation of the Swiss Watch Industry FH: What are the jewels of a watch?",
          "Jewels serve as bearings for the different gears of a watch. The rubies originally used have long since been replaced by synthetic sapphires. A standard mechanical watch displaying hours, minutes and seconds should in principle contain at least fifteen jewels.")
FRAT_J = s("https://www.fratellowatches.com/you-asked-us-why-do-watches-have-jewels/", "Fratello: You asked us: why do watches have jewels?",
           "Jewels are almost always made from synthetic ruby (corundum). The presence of more jewels does not necessarily mean a better-quality watch; during the up-jeweling period some brands added non-functional jewels to movements to increase the jewel count.")
BOBS_J = s("https://www.bobswatches.com/rolex-blog/resources/jewels-purpose-watch-movements.html", "Bob's Watches: The Purpose of Jewels in Watch Movements",
           "The average mechanical watch will utilize 17 jewels. Ruby is second only to diamonds in hardness. Jewels make your watch run better but don't necessarily make it worth more.")

TR_4K = s("https://www.techradar.com/news/what-is-4k-resolution-ultra-hd", "TechRadar: What is 4K resolution?",
          "4K resolution, the way most TV companies define it, is 3840 x 2160 pixels, or 2160p. 4K screens have about 8 million pixels, around four times what a 1080p set can display. It's called 4K because the images are around 4,000 pixels wide. The digital cinema standard is 4096 x 2160.")
TH_4K = s("https://www.tomshardware.com/news/4k-definition,37642.html", "Tom's Hardware: What Is 4K / UHD Resolution?",
          "DCI defines 4K resolution as 4096 x 2160, but this resolution is rare in consumer products. TVs labeled 4K have a 3840 x 2160 resolution, officially considered Ultra HD (UHD).")
SAM_4K = s("https://www.samsung.com/ae/tvs/tv-buying-guide/what-is-4k-tv/", "Samsung: What is 4K TV?",
           "A 4K TV has a resolution of 3,840 x 2,160 pixels and can deliver four times the detail of Full HD. 1080p: approx. 2 million pixels; 4K: approx. 8 million pixels, four times as many as FHD. The K simply stands for thousand, pointing to the nearly 4,000 horizontal pixels.")

HIS_TV = s("https://uk.hisense.com/news-and-blogs/measure-tv-size", "Hisense: How to measure TV size",
           "TV screen sizes are measured diagonally across the visible display area from corner to corner, not across the screen. Do not include the bezel, the frame or the stand. Approximate widths: 55-inch about 48 inches, 65-inch about 57 inches, 75-inch about 66 inches; figures can vary slightly between models. The method is used by TV manufacturers worldwide and provides a consistent way to compare screen sizes.")
BBY_TV = s("https://blog.bestbuy.ca/tv-audio-home-theatre/how-wide-is-a-65-inch-tv", "Best Buy Canada: How wide is a 65-inch TV?",
           "TVs are measured diagonally from corner to corner, not across width or height. 65-inch TV: width 56.7 inches (144 cm), height 32.0 inches (81.3 cm), depth 2-3 inches without stand.")
IC_TV = s("https://inchcalculator.com/169-tv-dimensions/", "Inch Calculator: 16:9 TV Dimensions",
          "16:9 screens: screen width = 16 x diagonal / sqrt(16^2 + 9^2). 55-inch: 47.9 x 27 inches; 65-inch: 56.7 x 31.9 inches; 75-inch: 65.4 x 36.8 inches.")
BBY_TVG = s("https://blog.bestbuy.ca/tv-audio-home-theatre/how-tvs-are-measured-a-comprehensive-guide-on-tv-dimensions", "Best Buy Canada: How TVs are measured",
            "TV size refers to the diagonal length of the screen, from one corner to its opposite; it provides a consistent standard regardless of the actual proportions of the TV.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 3, "title": "Commuter Benefits 2027: Can You Give $350 a Month Tax-Free?",
  "title_candidates": ["Commuter Benefits 2027: Can You Give $350 a Month Tax-Free?", "Transit Benefit 2027: $350 a Month, Up From $340",
                       "Parking and Transit Benefits 2027: $350 Each, Tax-Free"],
  "script": "From January 1, a business can give each worker up to $350 a month for transit, tax-free. That's up from $340 in 2026, set by the IRS in Revenue Procedure 2026-35. Parking has its own separate $350 monthly limit, apart from transit and vanpools. Those amounts are excluded from the worker's gross income. For a small firm, it's a benefit that doesn't add to anyone's taxable pay. The same IRS update lifts the health FSA limit to $3,500, up from $3,400, and the most a plan can carry over to $700. So three numbers set your 2027 benefits: $350 for transit, $350 for parking, and $3,500 for a health FSA. Update your benefits notice before the next payroll. Follow DAAS Business for the 2027 numbers that change what a small payroll costs.",
  "scenes": [sc("$350 a month, tax-free", "hook number", num("$350", "monthly tax-free transit benefit per worker, 2027")),
             sc("$340 → $350", "the change", cmp("2026", "$340 a month", "2027", "$350 a month")),
             sc("Parking: its own $350", "the second limit", cmp("Transit and vanpool", "$350 a month", "Parking", "$350 a month, separate")),
             sc("Not in gross income", "the tax effect", fl("Employer pays transit", "Up to $350 a month", "Excluded from gross income")),
             sc("Health FSA: $3,500", "the FSA", bars("Health FSA limit", [("2026", 3400), ("2027", 3500)], "$", 1)),
             sc("Carryover: $700", "the carryover", num("$700", "maximum health FSA carryover, 2027")),
             sc("Update your benefits notice", "the action", ck("$350 transit", "$350 parking", "$3,500 health FSA"))],
  "sources": [MERCER, PAYROLL, LOCKTON, DOT_TSB],
  "primary_query": "commuter benefits 2027", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#EmployeeBenefits", "#Shorts"],
  "tags": ["commuter benefits 2027", "transit benefit limit 2027", "qualified parking limit 2027", "$350 transit benefit", "health FSA limit 2027", "Rev. Proc. 2026-35", "small business benefits"],
  "description": "Commuter benefits 2027: employers can give each worker up to $350 a month for transit and a separate $350 for parking, excluded from gross income (up from $340 in 2026, IRS Rev. Proc. 2026-35). The health FSA limit rises to $3,500 (from $3,400) and the maximum carryover to $700. Sources: Mercer; PayrollOrg; Lockton; U.S. DOT. Question for you: does your business offer a transit or parking benefit yet?",
  "factors": [76, 72, 70, 74, 78, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number saves a small firm; changed element: a fringe-benefit limit instead of a tax rate. Seasonal: effective January 1, 2027. Never covered (checked all batch-*/jobs). Gap: most coverage is HR-vendor tables; few Shorts put transit, parking and FSA 2027 figures in one small-firm checklist.",
  "hypothesis": "A new-year dollar limit framed as a tax-free benefit repeats Finance's new-year-limit winner for a business audience."},
 {"n": 4, "title": "Under 50 Employees? QSEHRA Pays Up to $13,550 Tax-Free",
  "title_candidates": ["Under 50 Employees? QSEHRA Pays Up to $13,550 Tax-Free", "QSEHRA 2027: Small Firms Can Reimburse $6,700 Tax-Free",
                       "QSEHRA Limits 2027: $6,700 Self-Only, $13,550 Family"],
  "script": "A business with fewer than 50 employees can reimburse up to $6,700 of a worker's health costs tax-free in 2027. It's called a QSEHRA, short for qualified small employer health reimbursement arrangement. This year's limits are $6,700 for a worker with self-only coverage and $13,550 for a worker with a family. Both went up from last year. PeopleKeep says the reimbursements are tax-free for both the employer and the employee. There are conditions. The firm must stay under 50 full-time equivalent employees, and it has to offer the benefit to all of its full-time W-2 workers. Each employee also needs qualifying health coverage of their own to take part. So a small team can cover up to $6,700 of health costs per worker this year, tax-free. Follow DAAS Business for the small-firm benefits that grew in 2027.",
  "scenes": [sc("Under 50 staff: $6,700 tax-free", "hook stake", num("$6,700", "2027 QSEHRA limit, self-only")),
             sc("QSEHRA", "the name", fl("Small employer", "Health reimbursement arrangement", "Tax-free reimbursements")),
             sc("$6,700 self-only, $13,550 family", "the limits", bars("2027 QSEHRA limits", [("Self-only", 6700), ("Family", 13550)], "$", 0)),
             sc("Up from $6,450 and $13,100", "the change", cmp("2026", "$6,450 / $13,100", "2027", "$6,700 / $13,550")),
             sc("Tax-free both ways", "the tax effect", cmp("Employer", "Tax-free", "Employee", "Tax-free")),
             sc("The conditions", "eligibility", ck("Fewer than 50 full-time equivalents", "Offer to all full-time W-2 workers", "Employee has qualifying coverage")),
             sc("$6,700 per worker, tax-free", "loop", num("$6,700", "per worker, tax-free, 2027"))],
  "sources": [PKEEP, MERCER],
  "primary_query": "QSEHRA", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#HealthBenefits", "#Shorts"],
  "tags": ["QSEHRA 2027", "QSEHRA limits 2027", "small business health reimbursement", "QSEHRA contribution limits", "health benefits small business", "$6,700 QSEHRA", "HRA for small employers"],
  "description": "QSEHRA 2027: businesses with fewer than 50 full-time equivalent employees can reimburse up to $6,700 (self-only) or $13,550 (family) of health costs, up from $6,450 and $13,100 in 2026; reimbursements are tax-free for employer and employee. It must be offered to all full-time W-2 employees, who need qualifying coverage. Sources: PeopleKeep; Mercer. Question for you: how does your small business help with health costs today?",
  "factors": [76, 72, 70, 74, 78, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number saves a small firm; changed element: a health benefit instead of a payroll tax. Never covered (checked all batch-*/jobs). Seasonal: 2027 limits apply from January 1. Gap: most QSEHRA content is vendor sales copy; few Shorts state the 2027 figures with the monthly equivalent and the fewer-than-50 rule.",
  "hypothesis": "A 'fewer than 50 employees' stake with a dollar figure reaches small-business owners better than generic tax topics."}],
"MONEY-SYSTEMS": [
 {"n": 3, "title": "Coffee Prices: $6.32 in 2024, $9.33 Now",
  "title_candidates": ["Coffee Prices: $6.32 in 2024, $9.33 Now", "Coffee $6.32 to $9.33 a Pound: It Stayed High",
                       "Coffee Costs $3 More a Pound Than in 2024"],
  "script": "Ground coffee averaged $6.32 a pound in 2024. In November 2026, the BLS average was $9.33. That's about $3 more for the very same pound of coffee. Most of the jump came fast: the 2025 average was $8.18, up 29.4 percent over 2024. And the price hasn't come back down. November's price was only 0.8 percent above a year earlier, so the high price has quietly become the normal price. For a household that buys coffee every week, that extra $3 a pound shows up on every receipt. This is education, not advice. Compare the price per pound, not the price of the bag, because bag sizes differ. So coffee went from $6.32 to $9.33 a pound, and it is holding there. Follow The Money Systems for the grocery prices that rose and stayed.",
  "scenes": [sc("Coffee: $6.32 → $9.33", "hook two prices", cmp("2024 average", "$6.32 a pound", "Nov 2026", "$9.33 a pound")),
             sc("+$3 a pound", "the calculation", num("+$3", "per pound, 2024 average to Nov 2026")),
             sc("2025: $8.18, +29.4%", "the jump", bars("Coffee, $ per pound", [("2024", 6.32), ("2025", 8.18), ("Nov 2026", 9.33)], "$", 2)),
             sc("Only +0.8% this year", "the plateau", num("+0.8%", "Nov 2026 vs Nov 2025")),
             sc("On every weekly receipt", "household view", fl("Weekly coffee", "$3 more a pound", "Every receipt")),
             sc("Price per pound, not per bag", "the action", ck("Check the unit price", "Compare per pound", "Ignore bag size")),
             sc("$6.32 → $9.33, holding", "loop", cmp("2024", "$6.32", "Now", "$9.33"))],
  "sources": [USIC_COF, FRED_COF, BLS_AP2],
  "primary_query": "coffee prices", "hashtags": ["#TheMoneySystems", "#CoffeePrices", "#Budget", "#Shorts"],
  "tags": ["coffee prices", "coffee prices 2026", "price of coffee per pound", "BLS coffee price", "grocery prices", "food inflation", "grocery budget"],
  "description": "Coffee prices: BLS average ground coffee was $6.32 a pound in 2024 and $9.33 in November 2026, about $3 more; the 2025 average was $8.18 (+29.4%), and November 2026 was only 0.8% above a year earlier, so the price has held. Education only, not financial advice. Sources: US Inflation Calculator (BLS series); FRED; BLS Average Retail Food and Energy Prices. Question for you: has your coffee habit changed since prices rose?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side with one calculation; changed element: a two-year span that shows a price rising and holding. Official BLS series. Never covered (checked all batch-*/jobs; MON-20270101-002 is eggs and milk). Gap: most coffee-price clips cover futures markets, not the shelf price a household pays.",
  "hypothesis": "A daily-habit price with two real numbers in the title lifts Money Systems' Shorts-feed views."},
 {"n": 4, "title": "Gas Prices: $3.23 Last November, $3.95 This November",
  "title_candidates": ["Gas Prices: $3.23 Last November, $3.95 This November", "Gas Prices Up 22.3% in a Year: $3.95 a Gallon",
                       "Gas Prices Hit a November Record: $3.82"],
  "script": "Regular gas cost 22.3 percent more this November than it did a year earlier. The BLS average price was $3.23 a gallon in November 2025 and $3.95 in November 2026. AAA's own tally put November at $3.82 a gallon, the highest November on record. On November 5, AAA's national average reached $4.10, and before 2026 it had never topped $4 in any November. Prices have eased since then. The EIA's weekly average for December 28 was $3.32 a gallon, still above a year ago. So the pump price has come down from the peak, but not back to last year. This is education, not advice. To see your own added spending, compare a year of fuel receipts, not a single fill-up. Follow The Money Systems for the pump prices that reshape a monthly budget.",
  "scenes": [sc("Gas: +22.3% in a year", "hook number", cmp("Nov 2025", "$3.23 a gallon", "Nov 2026", "$3.95 a gallon")),
             sc("BLS: $3.23 → $3.95", "the two prices", num("+22.3%", "regular gasoline, Nov 2025 to Nov 2026 (BLS)")),
             sc("AAA: $3.82, a November record", "the record", num("$3.82", "AAA November 2026 average, highest November on record")),
             sc("Nov 5: $4.10", "the peak", ck("Nov 5, 2026: $4.10", "First November above $4")),
             sc("Dec 28: $3.32", "the latest", bars("Regular gas, $ per gallon", [("Nov 5", 4.10), ("Nov avg (AAA)", 3.82), ("Dec 28 (EIA)", 3.32)], "$", 2)),
             sc("Down from peak, above last year", "the takeaway", fl("November peak", "Prices ease", "Still above a year ago")),
             sc("Compare a year of receipts", "the action", ck("Collect fuel receipts", "Compare year over year", "Not one fill-up"))],
  "sources": [BLS_AP2, AAA_GAS, SA_GAS, EIA_GAS],
  "primary_query": "gas prices", "hashtags": ["#TheMoneySystems", "#GasPrices", "#Budget", "#Shorts"],
  "tags": ["gas prices", "gas prices 2026", "average gas price", "EIA gasoline price", "gas price vs last year", "fuel budget", "cost of a fill-up"],
  "description": "Gas prices rose 22.3% in a year: the BLS average for regular gasoline was $3.23 a gallon in November 2025 and $3.95 in November 2026. AAA says November averaged $3.82, the highest November on record, and the EIA weekly average was $3.32 on December 28, still above a year ago. Education only, not financial advice. Sources: BLS; AAA; StockAnalysis; EIA. Question for you: how many gallons do you buy in a typical month?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side with one calculation; changed element: fuel instead of groceries, with a record month. Official BLS and EIA data. Never covered (checked all batch-*/jobs). Gap: most gas-price clips give today's average without the year-ago price beside it.",
  "hypothesis": "A fill-up cost everyone recognises beats Money Systems' 1-view median in the Shorts feed."}],
"DAAS-FACTS": [
 {"n": 3, "title": "Mars Opposition 2027: Why Will Mars Look So Small?",
  "title_candidates": ["Mars Opposition 2027: Why Will Mars Look So Small?", "Mars Opposition 2027: February 19, but Mars Looks Small", "Mars at Opposition February 19: Only 54% of Its Best Size",
                       "Mars Opposition 2027 Is 101 Million Kilometers Away"],
  "script": "On February 19, Mars reaches opposition, its best showing since January 2025, yet it will look unusually small. Opposition means Earth lies directly between the Sun and the planet Mars. This one happens near the far point of Mars's orbit, so Mars comes only to about 101 million kilometers, or 63 million miles. Its disk will be 13.8 arcseconds wide, only 54 percent of its largest possible size. It will shine at magnitude minus 1.2, in the constellation Leo. At its closest oppositions, Mars comes within about 56 million kilometers and gets much brighter, as it did in 2003. Oppositions return roughly every 26 months. So on any clear night in mid-February, find a bright orange point in Leo. Follow DAAS Facts for the planet dates worth stepping outside for.",
  "scenes": [sc("Feb 19: Mars at opposition", "hook date", num("Feb 19", "Mars opposition, 2027")),
             sc("Earth between Sun and Mars", "the definition", fl("Sun", "Earth", "Mars")),
             sc("101 million km away", "the distance", bars("Mars at opposition, million km", [("Closest", 55.7), ("2027", 101.4)], "million km", 1)),
             sc("13.8 arcseconds: 54%", "the size", num("54%", "of Mars's largest possible size")),
             sc("Magnitude -1.2, in Leo", "where", ck("Magnitude -1.2", "Constellation Leo")),
             sc("Every ~26 months", "the cycle", fl("Jan 2025", "Feb 2027", "Mar 2029")),
             sc("Look for orange in Leo", "the payoff", num("Leo", "find the bright orange point, mid-February"))],
  "sources": [SAN_MARS, NEP_MARS, ALPO_MARS, RMG_OPP, ES_OPP],
  "primary_query": "Mars opposition 2027", "hashtags": ["#DAASFacts", "#Mars", "#NightSky", "#Shorts"],
  "tags": ["Mars opposition 2027", "Mars February 2027", "Mars closest to Earth 2027", "planet viewing February", "Mars in Leo", "night sky 2027", "aphelic opposition"],
  "description": "Mars opposition 2027: on February 19 Earth passes directly between the Sun and Mars, the best time to see the planet, but this opposition is near aphelion: about 101 million km (63 million miles) away, 13.8 arcseconds wide (54% of its maximum size) and magnitude -1.2 in Leo. Oppositions come roughly every 26 months. Sources: Sky at Night; Naked Eye Planets; ALPO; Royal Museums Greenwich; EarthSky. Question for you: have you ever seen Mars through a telescope?",
  "factors": [82, 76, 72, 80, 84, 72, 80],
  "rationale": "PROVEN Facts format: a dated sky event (Geminid peak night 854 views). Never covered (checked all batch-*/jobs; earlier sky videos are the Moon, Venus, meteors). Gap: most Mars-opposition clips say 'closest to Earth' without saying 2027 is a far, small opposition.",
  "hypothesis": "A dated planet event seven weeks out gets search traffic through February 19."},
 {"n": 4, "title": "Why Do Icicles Have Ripples? One Centimeter Apart",
  "title_candidates": ["Why Do Icicles Have Ripples? One Centimeter Apart", "Icicle Ripples: Why Every Icicle Grows Them",
                       "Icicle Ripples: Salt and a Thin Water Film"],
  "script": "Look at an icicle and you'll see ripples spaced about one centimeter apart, on thick icicles and thin ones. Physics Today reports the spacing stays similar whatever the air temperature, humidity, thickness or growth rate. So what sets it? A thin film of water flows down the icicle and freezes as it goes. In 2002, Hokkaido University researchers Naohisa Ogawa and Yoshinori Furukawa modeled it. Bulges lose heat to the cold air faster and grow, while the flowing film evens the temperature out. The balance lands near one centimeter. In 2023, a University of Amsterdam team found salt matters too. With pure water, the salty film was missing, and the icicle grew more like a dripping candle. So every rippled icicle carries a one-centimeter ruler. Follow DAAS Facts for the winter science hanging outside your window.",
  "scenes": [sc("Icicle ripples: ~1 cm apart", "hook number", num("1 cm", "spacing of icicle ripples")),
             sc("Same spacing, any icicle", "the surprise", ck("Any air temperature", "Any humidity", "Any thickness", "Any growth rate")),
             sc("A thin film of water", "the mechanism", fl("Water film flows down", "Freezes as it goes", "Ripples form")),
             sc("Bulges vs the film", "the balance", cmp("Bulges", "Lose heat faster, grow", "Flowing film", "Evens temperature out")),
             sc("Hokkaido, 2002", "the model", num("2002", "Ogawa and Furukawa's icicle model")),
             sc("Amsterdam, 2023: salt matters", "the salt", cmp("Salty water", "Regular ripples", "Pure water", "Like a dripping candle")),
             sc("A built-in 1 cm ruler", "loop", num("1 cm", "the ruler on every rippled icicle"))],
  "sources": [PT_ICE, SN_ICE, UVA_ICE, ARX_ICE],
  "primary_query": "icicle ripples", "hashtags": ["#DAASFacts", "#Icicles", "#WinterScience", "#Shorts"],
  "tags": ["icicle ripples", "why icicles have ripples", "icicle science", "winter science", "how icicles form", "physics of ice", "icicles"],
  "description": "Icicle ripples are spaced about 1 centimeter apart whatever the icicle's thickness or the air temperature (Physics Today). A thin water film flows down and freezes; Hokkaido University researchers modeled the balance in 2002, and a University of Amsterdam team found in 2023 that salt in the film matters, with pure-water icicles growing more like a dripping candle. Sources: Physics Today; Science News; University of Amsterdam; arXiv. Question for you: have you ever noticed the ripples on an icicle?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Facts format: something the viewer can see outside this week (like 'Autumn Leaves Were Yellow All Summer', 988 views). Never covered (checked all batch-*/jobs). Gap: few Shorts give the 1 cm constant together with the 2023 salt finding.",
  "hypothesis": "A winter object everyone can check outside, with one surprising number, performs like Facts' seasonal winners."}],
"DAAS-FINANCE": [
 {"n": 3, "title": "Child Tax Credit 2027: $2,300 per Child, Up $100",
  "title_candidates": ["Child Tax Credit 2027: $2,300 per Child, Up $100", "Child Tax Credit 2027: $2,300, With $1,800 Refundable",
                       "2027 Child Tax Credit Rises to $2,300 per Child"],
  "script": "The child tax credit rises to $2,300 per child for 2027, $100 more than for 2026. The IRS set it in Revenue Procedure 2026-35, released in November. The refundable portion rises to $1,800, from $1,700. Both the child and the taxpayer claiming the credit must have valid Social Security numbers, and an ITIN isn't enough for the child. Kiplinger says the credit starts shrinking above $200,000 of income for single filers and $400,000 for married couples filing jointly, by $50 for every $1,000 over. These new amounts will show up on the tax returns people file next year, not this spring. This is education, not advice. Before you plan, confirm each child's Social Security number and compare your expected income with those limits. Follow DAAS Finance for the family tax numbers that reset each year.",
  "scenes": [sc("Child tax credit 2027: $2,300", "hook number", num("$2,300", "per qualifying child, tax year 2027")),
             sc("$2,200 → $2,300", "the change", cmp("2026", "$2,200", "2027", "$2,300")),
             sc("Refundable: $1,800", "the refundable part", bars("Refundable portion per child", [("2026", 1700), ("2027", 1800)], "$", 1)),
             sc("SSNs required", "the rule", ck("Child: Social Security number", "Taxpayer: Social Security number", "ITIN not enough for the child")),
             sc("Phase-out: $200,000 / $400,000", "the income limit", cmp("Single", "$200,000", "Married filing jointly", "$400,000")),
             sc("-$50 per $1,000 over", "the phase-out rate", fl("Income over the limit", "Each $1,000", "Credit minus $50")),
             sc("Check SSNs and income", "the action", ck("Each child's SSN", "Expected 2027 income", "Returns filed in 2028"))],
  "sources": [RP2635, KIP_CTC27, KIP_CTCFAQ, NBC_CTC],
  "primary_query": "child tax credit 2027", "hashtags": ["#DAASFinance", "#ChildTaxCredit", "#TaxTips", "#Shorts"],
  "tags": ["child tax credit 2027", "$2,300 child tax credit", "refundable child tax credit 2027", "Rev. Proc. 2026-35", "child tax credit phase out", "family tax credits 2027", "tax year 2027"],
  "description": "Child tax credit 2027: $2,300 per qualifying child, up $100 from $2,200 (IRS Rev. Proc. 2026-35), with a refundable portion of $1,800 (from $1,700). Child and taxpayer need Social Security numbers; the credit phases out above $200,000 single or $400,000 joint, by $50 per $1,000 over (Kiplinger). Claimed on returns filed in 2028. Education only, not investment or tax advice. Sources: IRS; Kiplinger; NBC. Question for you: did your family claim the credit last year?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Finance format: a new-year official limit with the number in the title ('How Much Can You Gift in 2026? $19,000', 993 views). Never covered (checked all batch-*/jobs). Seasonal: the 2027 figure was set in November for the new year. Gap: most clips give $2,300 without the refundable part and the SSN rule.",
  "hypothesis": "A family tax figure with the number in the title repeats Finance's best format."},
 {"n": 4, "title": "0% Capital Gains 2027: Up to $102,100 for Couples",
  "title_candidates": ["0% Capital Gains 2027: Up to $102,100 for Couples", "0% Capital Gains Tax 2027: $51,050 Single, $102,100 Joint",
                       "Capital Gains Tax 2027: Pay 0% Under $102,100"],
  "script": "Married couples can have up to $102,100 of taxable income in 2027 and still pay 0% on long-term gains. That's the IRS limit in Revenue Procedure 2026-35, up from $98,900 for 2026. For single filers, the 0% bracket runs to $51,050. The rates themselves don't change. Long-term gains are still taxed at zero, 15 or 20 percent, depending on taxable income. Only the income lines moved, adjusted for inflation. Above the 0% line, the next dollars of gain are taxed at 15 percent. This is education, not advice. Before you sell an investment this year, estimate your 2027 taxable income first. So a married couple at or under $102,100 of taxable income in 2027 pays a 0% federal rate on long-term gains. Follow DAAS Finance for the tax thresholds that move every January.",
  "scenes": [sc("Couples: 0% up to $102,100", "hook stake", num("$102,100", "2027 0% capital gains limit, married filing jointly")),
             sc("$98,900 → $102,100", "the change", cmp("2026", "$98,900", "2027", "$102,100")),
             sc("Single $51,050, HoH $68,350", "other filers", bars("2027 0% limit", [("Single", 51050), ("Head of household", 68350), ("Joint", 102100)], "$", 2)),
             sc("Rates: 0, 15, 20%", "the rates", fl("0%", "15%", "20%")),
             sc("Adjusted for inflation", "why it moved", fl("2026 limits", "Inflation adjustment", "2027 limits")),
             sc("Estimate 2027 income first", "the action", ck("Estimate taxable income", "Compare with $102,100", "Then decide when to sell")),
             sc("$102,100: 0% on long-term gains", "loop", num("0%", "up to $102,100 taxable income, couples, 2027"))],
  "sources": [RP2635, KIP_CG27, SM_CG27, TSC_CG27],
  "primary_query": "0% capital gains 2027", "hashtags": ["#DAASFinance", "#CapitalGains", "#TaxPlanning", "#Shorts"],
  "tags": ["0% capital gains 2027", "capital gains tax 2027", "capital gains brackets 2027", "long-term capital gains rate", "0% capital gains bracket", "Rev. Proc. 2026-35", "tax planning 2027"],
  "description": "0% capital gains 2027: married couples pay 0% on long-term capital gains with taxable income up to $102,100 (from $98,900 in 2026), single filers up to $51,050 and heads of household up to $68,350 (IRS Rev. Proc. 2026-35). Education only, not investment or tax advice. Sources: IRS; Kiplinger; SuperMoney; TS CPA. Question for you: did you know the 0% bracket goes this high?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Finance format: a new-year official limit with the figure in the title. Never covered (FIN-20261208-001 is the $3,000 loss cap, a different rule). Seasonal: 2027 thresholds apply from January. Gap: most clips list brackets without stating that the rates are unchanged and only thresholds moved.",
  "hypothesis": "A 0% figure with a six-figure threshold in the title performs like Finance's new-year limit winners."}],
"DAAS-LUXURY": [
 {"n": 3, "title": "Diamond Clarity: Why Most Jewelers Never See Flawless",
  "title_candidates": ["Diamond Clarity: Why Most Jewelers Never See Flawless", "Diamond Clarity Scale: 11 Grades, and Flawless Is Rare",
                       "Diamond Clarity Grades: 11 Steps From FL to I3"],
  "script": "Most jewelers have never seen a flawless diamond, the top of GIA's 11 clarity grades. Every stone is judged under 10x magnification. Features inside the stone are inclusions, and features on the surface are blemishes. The scale runs from Flawless and Internally Flawless, through VVS1 and VVS2, VS1 and VS2, SI1 and SI2, down to I1, I2 and I3. Flawless means no inclusions and no blemishes visible to a skilled grader at 10x. GIA calls flawless diamonds exceptionally rare, and rarity affects a diamond's value. Yet many inclusions and blemishes can't be seen with the naked eye. That's why most diamonds in jewelry stores fall in the VS and SI grades. So the top grade on that 11-step scale is one most jewelers never hold. Follow DAAS Luxury for the gem grades hiding behind the price.",
  "scenes": [sc("Flawless: most jewelers never see one", "hook stake", num("11", "GIA clarity grades")),
             sc("Judged at 10x", "the method", num("10x", "magnification for every grade")),
             sc("Inclusions vs blemishes", "the terms", cmp("Inclusions", "Inside the stone", "Blemishes", "On the surface")),
             sc("FL to I3", "the scale", fl("FL, IF", "VVS1, VVS2", "VS1, VS2", "SI1, SI2", "I1, I2, I3")),
             sc("Flawless = nothing at 10x", "the top", ck("No inclusions", "No blemishes", "Skilled grader, 10x")),
             sc("Most stores: VS and SI", "the reality", cmp("Rare", "FL", "Typical in stores", "VS and SI")),
             sc("11 grades, top one rare", "loop", num("FL", "the grade most jewelers never hold"))],
  "sources": [GIA_CL4, GIA_CL, GIA_CLQ],
  "primary_query": "diamond clarity scale", "hashtags": ["#DAASLuxury", "#Diamonds", "#GIA", "#Shorts"],
  "tags": ["diamond clarity scale", "diamond clarity grades", "flawless diamond", "VVS vs VS diamond", "GIA clarity", "4Cs of diamonds", "diamond buying guide"],
  "description": "Diamond clarity scale: GIA grades clarity in 11 grades under 10x magnification, from Flawless (FL) and Internally Flawless (IF) through VVS, VS and SI to I1-I3. Flawless diamonds are exceptionally rare; most jewelers have never seen one, and most diamonds in stores fall in VS and SI because many inclusions can't be seen by the naked eye. Sources: GIA 4Cs; GIA. Question for you: could you tell a VS2 from a VVS1 without a loupe?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Luxury format: how a gem measure works (watch power reserve 685 views). Never covered (carat, cut and color covered; clarity not). Gap: few clips give all 11 grades with GIA's own rarity line.",
  "hypothesis": "A gem grade with a surprising rarity claim performs like Luxury's measurement winners."},
 {"n": 4, "title": "Watch Jewels: Are the 17 Rubies in Your Watch for Show?",
  "title_candidates": ["Watch Jewels: Are the 17 Rubies in Your Watch for Show?", "Watch Jewels: Why a Watch Has 17 Synthetic Rubies", "17 Jewels in a Watch: They're Bearings, Not Decoration",
                       "Watch Jewels Explained: 17 Rubies That Fight Friction"],
  "script": "A typical mechanical watch has 17 jewels inside, and not one of them is there for decoration. They're bearings. The Swiss watch federation says jewels serve as bearings for the different gears of a watch. The first were real rubies, long since replaced by synthetic stones. Fratello says they're almost always synthetic ruby, a crystal called corundum, and Bob's Watches says ruby is second only to diamond in hardness. The federation also says a standard watch showing hours, minutes and seconds should contain at least fifteen jewels. So is a higher count always better? No. Fratello says more jewels don't necessarily mean a better watch, and some brands once added non-functional jewels just to raise the count. Ask what each stone actually does, not the count. Follow DAAS Luxury for the watch parts you never see.",
  "scenes": [sc("17 jewels, zero decoration", "hook stake", num("17", "jewels in a typical fully jeweled watch")),
             sc("Jewels are bearings", "the job", fl("Gear", "Jewel bearing", "Smooth turning")),
             sc("Real rubies → synthetic", "the material", cmp("Originally", "Real rubies", "Today", "Synthetic ruby or sapphire")),
             sc("Second only to diamond", "the hardness", num("#2", "ruby hardness, after diamond")),
             sc("At least 15 jewels", "the minimum", bars("Jewels", [("Minimum (FH)", 15), ("Typical", 17)], "jewels", 1)),
             sc("More jewels ≠ better", "the catch", cmp("Functional jewels", "Reduce friction", "Added jewels", "Just raise the count")),
             sc("Ask what they do", "the action", ck("Functional?", "Where in the movement?", "Not just the count"))],
  "sources": [FHS_J, FRAT_J, BOBS_J],
  "primary_query": "watch jewels", "hashtags": ["#DAASLuxury", "#Watches", "#WatchCollector", "#Shorts"],
  "tags": ["watch jewels", "17 jewels watch", "why watches have jewels", "jewel bearings", "synthetic ruby watch", "mechanical watch movement", "watch jewel count"],
  "description": "Watch jewels: a typical mechanical watch has 17 jewels, synthetic ruby bearings for its gears; the Swiss watch federation says a standard watch should have at least fifteen. Ruby is second only to diamond in hardness, but more jewels don't necessarily mean a better watch, and some brands once added non-functional jewels to raise the count. Sources: FH Swiss watch federation; Fratello; Bob's Watches. Question for you: how many jewels does your watch list on the dial?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Luxury format: how a watch measure works (watch power reserve 685 views). Never covered (checked all batch-*/jobs). Gap: most clips say 'rubies reduce friction' without the fifteen-jewel minimum or the non-functional-jewel caveat.",
  "hypothesis": "A number printed on many dials, explained, repeats Luxury's best format."}],
"DAAS-TECH": [
 {"n": 3, "title": "4K TV Resolution: It's 3,840 Pixels Wide, Not 4,000",
  "title_candidates": ["4K TV Resolution: It's 3,840 Pixels Wide, Not 4,000", "4K vs UHD: Why Your 4K TV Is 3,840 Pixels",
                       "4K TV Is 3,840 x 2,160: Where the K Comes From"],
  "script": "Your 4K TV isn't actually 4,000 pixels wide. It's 3,840. Consumer 4K, also called Ultra HD, is 3,840 by 2,160 pixels. The name comes from that width being close to 4,000, and Samsung says the K simply stands for thousand. Digital cinema uses a different standard: DCI 4K is 4,096 by 2,160, and Tom's Hardware says that's rare in consumer products. So the TV version is a little narrower than the cinema one. What you do get is four times the pixels of a 1080p Full HD set, about 8 million against about 2 million. TechRadar puts it at around four times what a 1080p set can display. So a 4K TV at 3,840 pixels wide is doing what its label promises. Follow DAAS Tech for the screen numbers decoded in seconds.",
  "scenes": [sc("4K ≠ 4,000 pixels", "hook contrast", cmp("Name", "4K", "Actual width", "3,840 pixels")),
             sc("UHD: 3,840 × 2,160", "the spec", num("3,840 × 2,160", "consumer 4K, Ultra HD")),
             sc("K = thousand", "the name", fl("About 4,000 wide", "K for thousand", "4K")),
             sc("Cinema 4K: 4,096 wide", "the other 4K", cmp("DCI cinema", "4,096 × 2,160", "TV (UHD)", "3,840 × 2,160")),
             sc("4× the pixels of 1080p", "the gain", bars("Pixels, millions (approx.)", [("1080p", 2), ("4K UHD", 8)], "million", 1)),
             sc("4× the detail", "the math", fl("1080p: ~2 million", "× 4", "4K: ~8 million")),
             sc("3,840: working as labeled", "loop", num("3,840", "pixels wide: a true consumer 4K TV"))],
  "sources": [TR_4K, TH_4K, SAM_4K],
  "primary_query": "4K TV resolution", "hashtags": ["#DAASTech", "#4KTV", "#TechTips", "#Shorts"],
  "tags": ["4K TV resolution", "4K vs UHD", "3840 x 2160", "what is 4K", "DCI 4K 4096", "4K vs 1080p", "Ultra HD TV"],
  "description": "4K TV resolution: consumer 4K (Ultra HD) is 3,840 x 2,160 pixels, not 4,000 wide; the name comes from the nearly 4,000 horizontal pixels, while cinema DCI 4K is 4,096 x 2,160 and rare in consumer products. UHD has four times the pixels of 1080p Full HD, about 8 million. Sources: TechRadar; Tom's Hardware; Samsung. Question for you: what resolution does your TV's settings menu show?",
  "factors": [80, 76, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Tech format: why a device number looks wrong (best: storage sizes, 214 views). Never covered (checked all batch-*/jobs). Gap: most clips explain 4K vs 1080p without the 3,840-vs-4,096 naming gap.",
  "hypothesis": "A 'label doesn't match the number' TV topic beats Tech's device-topic median."},
 {"n": 4, "title": "How Wide Is a 65 Inch TV? Only About 56.7 Inches",
  "title_candidates": ["How Wide Is a 65 Inch TV? Only About 56.7 Inches", "65 Inch TV Is Only 56.7 Inches Wide: Measure First", "65-Inch TV Dimensions: 56.7 Wide, 32 Tall",
                       "TV Size Warning: 65 Inches Is the Diagonal"],
  "script": "A 65-inch TV is only about 56.7 inches wide, so don't measure your wall for 65. TV sizes are measured diagonally, corner to corner across the visible screen. The bezel, frame and stand aren't included. On a standard 16 by 9 screen, Best Buy lists a 65-inch at about 56.7 inches wide and 32 inches tall. A 55-inch is about 48 by 27. A 75-inch is about 65.4 by 36.8, so even it is narrower than its size. Best Buy says diagonal sizing gives one consistent standard, whatever a TV's proportions. Hisense adds that the frame isn't part of the number, and widths vary slightly between models. So before you buy, check the width and height on the spec sheet, not the size in the name. Follow DAAS Tech for the screen specs that hide in plain sight.",
  "scenes": [sc("65-inch TV: 56.7 wide", "hook stake", cmp("Size name", "65 inches", "Actual width", "56.7 inches")),
             sc("Measured corner to corner", "the rule", fl("Top corner", "Diagonal", "Opposite corner")),
             sc("No bezel, frame or stand", "what's excluded", ck("Bezel: not included", "Frame: not included", "Stand: not included")),
             sc("65-inch: 56.7 × 32", "the dimensions", num("56.7 × 32", "inches, 65-inch 16:9 screen")),
             sc("55, 65, 75: widths", "the table", bars("Screen width, inches", [("55-inch", 47.9), ("65-inch", 56.7), ("75-inch", 65.4)], "in", 1)),
             sc("One standard, any shape", "why diagonal", fl("Any proportions", "Diagonal size", "Consistent comparison")),
             sc("Check width and height", "the action", ck("Spec-sheet width", "Spec-sheet height", "Not the size in the name"))],
  "sources": [BBY_TV, IC_TV, HIS_TV, BBY_TVG],
  "primary_query": "how wide is a 65 inch TV", "hashtags": ["#DAASTech", "#TVBuying", "#TechTips", "#Shorts"],
  "tags": ["65 inch TV dimensions", "how wide is a 65 inch TV", "TV size measured diagonally", "TV dimensions by size", "75 inch TV width", "55 inch TV dimensions", "TV buying guide"],
  "description": "65 inch TV dimensions: TV sizes are measured diagonally across the visible screen, without the bezel, frame or stand, so a 65-inch 16:9 TV is only about 56.7 inches wide and 32 tall. A 55-inch is about 48 x 27 and a 75-inch about 65.4 x 36.8. Check the spec-sheet width before you buy. Sources: Best Buy Canada; Inch Calculator; Hisense. Question for you: did your last TV fit the space you measured?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Tech format: why a device number looks wrong. Never covered (checked all batch-*/jobs). Seasonal: post-holiday TV purchases. Gap: most clips give one size; this gives three and the excluded bezel.",
  "hypothesis": "A size-name vs real-width contrast repeats the storage-size winner's pattern."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
