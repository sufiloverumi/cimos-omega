"""Batch 65 (2027-01-01) sources: next_script_batch from the render_request plan (BIZ 2, MON 2, FAC 1, FIN 1, TEC 1, LUX 1; 8 scripts),
GROWTH MODE rules including section 0a (Business and Money Systems: changed-number and two-prices formats; no procedure or rule explainers).

Written by the scheduled script-writer run because unrendered scripts were 16/24. Every source was fetched in this run
(2027-01-01 UTC, some as stored copies up to a few days old) and its `supports` note restates that page. Figures not stated on a
fetched page are left out (no computed evidence entries, so omega-one/policy/ is untouched).
Content IDs: <PREFIX>-20270101-005..006 (001-004 are batches 63 and 64, written the same day).
Run: python3 omega-one/batch-65-2027-01-01/make_sources.py  (writes source/<CHANNEL>.json)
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
IRS_MILE = s("https://www.irs.gov/newsroom/irs-sets-an-increase-in-the-business-standard-mileage-rate-to-765-cents-per-mile-for-2027",
             "IRS IR-2026-155: IRS sets an increase in the business standard mileage rate to 76.5 cents per mile for 2027",
             "Dec. 28, 2026. Beginning Jan. 1, 2027, the standard mileage rate for business use is 76.5 cents per mile, up .5 cents from July 2026 (the rate was 72.5 cents for January to June 2026 and 76 cents from July 1, 2026). Medical and moving 22.5 cents; charitable 14 cents. Notice 2027-2. The business rate is based on an annual study of the fixed and variable costs of operating an automobile. The rates apply to electric, hybrid, gasoline and diesel vehicles. Taxpayers may instead choose to calculate the actual costs of using their vehicle. Taxpayers using the standard mileage rate for a vehicle they own must use the rate in the first year the automobile is available for business use; they can choose the standard mileage rate or actual expenses in later years.")
KPMG_MILE = s("https://kpmg.com/us/en/taxnewsflash/news/2026/12/tnf-notice-2027-2-standard-mileage-rates-for-2027.html",
              "KPMG: Notice 2027-2: Standard mileage rates for 2027",
              "December 28, 2026. Business rate 76.5 cents per mile, up four cents from 2026 (72.5 cents). 36 cents of the 76.5 cents per mile rate in 2027 is attributable to depreciation (up from 35 cents per mile for 2026). Medical and moving 22.5 cents; charitable 14 cents, unchanged.")
IRS_MILE26 = s("https://www.irs.gov/newsroom/irs-sets-2026-business-standard-mileage-rate-at-725-cents-per-mile-up-25-cents",
               "IRS IR-2025-128: IRS sets 2026 business standard mileage rate at 72.5 cents per mile",
               "Dec. 29, 2025 (historical content). Beginning Jan. 1, 2026, the business standard mileage rate is 72.5 cents per mile, up 2.5 cents from 2025. Taxpayers may instead choose to calculate the actual costs of using their vehicle.")

EY_FUTA = s("https://taxnews.ey.com/news/2026-2476", "EY Tax News 2026-2476: FUTA credit reduction applies only in California for 2026",
            "18 November 2026. A FUTA credit reduction applies only in California. California employers are subject to a net FUTA rate of 2.1% for 2026 (credit reduction 1.5%); on $7,000 of wages the FUTA tax is $147, an additional $105 per employee ($147 - $42). The regular FUTA rate is 0.6% ($42). The increase in FUTA tax is due on February 1, 2027. A reduction applies if the loan balance is not repaid in full by November 10. The Virgin Islands repaid its loan in 2026.")
PORG_FUTA = s("https://payroll.org/news-resources/news/news-detail/2026/11/13/california-faces-futa-credit-reduction-for-2026",
              "PayrollOrg: California faces FUTA credit reduction for 2026",
              "11/13/26. California is subject to a FUTA credit reduction of 1.5% for 2026 because it could not pay back federal loans by the November 10, 2026, deadline. The additional tax is due February 1, 2027 (because January 31, 2027, is a Sunday).")
EDD_FUTA = s("https://edd.ca.gov/en/Payroll_Taxes/federal-unemployment-tax-act", "California EDD: Federal Unemployment Tax Act",
             "For wages employers paid in 2026: federal law provides employers with a 5.4 percent tax credit toward the 6.0 percent FUTA tax; California's credit is reduced by 1.5 percent to a 3.9 percent credit for the 2026 tax year, so California employers will pay an extra $105 per employee. California began borrowing money from the federal government on June 3, 2020.")
PLOC_FUTA = s("https://www.paylocity.com/resources/tax-compliance/alerts/2026-futa-credit-reduction-states-announced/",
              "Paylocity: 2026 FUTA credit reduction states announced",
              "November 25, 2026. California is the only state subject to a FUTA credit reduction for 2026, increasing annual federal unemployment taxes by $105 per employee. The standard FUTA tax rate is 6.0% on the first $7,000 of wages, with a credit of 5.4%.")

FRED_BEEF = s("https://fred.stlouisfed.org/data/APU0000703112",
              "FRED: Average Price: Ground Beef, 100% Beef (Cost per Pound/453.6 Grams) in U.S. City Average (APU0000703112), data table",
              "BLS average price, U.S. dollars per pound, last updated 2026-12-10. Nov 2024 5.628 ($5.63); Nov 2025 6.540 ($6.54); Aug 2026 6.923 ($6.92), the highest month in the table; Nov 2026 6.761 ($6.76), the latest month. BLS note: average prices are best used to measure the price level in a particular month, not to measure price change over time.")
FRED_BEEFG = s("https://fred.stlouisfed.org/graph/?g=JQdF",
               "FRED graph: Average Price: Ground Beef, 100% Beef, U.S. City Average (APU0000703112)",
               "Source: U.S. Bureau of Labor Statistics, retrieved from FRED, Federal Reserve Bank of St. Louis; series of the average price of 100% ground beef per pound.")
SCRIPPS_BEEF = s("https://www.scrippsnews.com/life/food-and-drink/beef-prices-stuck-at-record-highs-headed-into-christmas",
                 "Scripps News: Beef prices stuck at record highs headed into Christmas",
                 "December 22, 2025. Causes: the smallest U.S. cattle herd in 75 years, a prolonged drought across key cattle states, record-high feed costs, and tariffs and restrictions on beef imports.")

FRED_ELEC = s("https://fred.stlouisfed.org/data/APU000072610",
              "FRED: Average Price: Electricity per Kilowatt-Hour in U.S. City Average (APU000072610), data table",
              "BLS average price, U.S. dollars per kWh, last updated 2026-12-10. Nov 2024 0.176 (17.6 cents); Nov 2025 0.189 (18.9 cents); Jun 2026 0.198 (19.8 cents), the highest month in the table; Nov 2026 0.194 (19.4 cents), the latest month.")
FRED_ELECG = s("https://fred.stlouisfed.org/graph/?g=1OkEo",
               "FRED graph: Average Price: Electricity per Kilowatt-Hour in U.S. City Average, percent change from year ago",
               "BLS series APU000072610 shown as percent change from a year ago: September 2026 +4.3%, May 2026 +7.7%.")
UDIVE_ELEC = s("https://www.utilitydive.com/news/gas-electricity-prices-rising-energy-information/811103/",
               "Utility Dive: Gas and electricity prices rising (EIA data)",
               "February 2, 2026. Demand for natural gas in the U.S. rose in 2025, taking prices with it. The Henry Hub natural gas price rose 88.5% in November 2025. The average residential price of electricity rose 5.5% in November.")

USDA_LPO = s("https://www.usda.gov/sites/default/files/documents/2026AOF-livestock-poultry-outlook.pdf",
             "USDA Agricultural Outlook Forum 2026: Livestock and Poultry Outlook",
             "February 19, 2026. The cattle inventory contracted for the seventh consecutive year during 2025, to 86.2 million head on January 1, 2026 (86.5 million a year earlier). Commercial beef production fell 4 percent in 2025.")
ERS_CYC = s("https://www.ers.usda.gov/amber-waves/2025/march/livestock-production-cycles-affect-long-term-price-outlook-for-cattle-hogs-and-chickens",
            "USDA ERS Amber Waves: Livestock production cycles affect long-term price outlook for cattle, hogs, and chickens",
            "March 17, 2025. Cattle cycles last about 10 years. U.S. cattle inventories are expected to reach a low point in 2025, about 86 million head, the lowest cattle inventory since 1951. High retail beef prices could continue for several years.")
EIA_END = s("https://www.eia.gov/electricity/monthly/update/end-use.php", "EIA Electricity Monthly Update: End Use",
            "Released December 22, 2026 (October 2026 data). The residential average revenue per kWh was 18.64 cents in October 2026, up 3.8 percent from October 2025. All four sectors saw increases in average revenues per kWh compared to last October.")

IRS_IA27 = s("https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts",
             "IRS IR-2026-133: IRS releases tax inflation adjustments for tax year 2027",
             "Nov. 5, 2026 (Rev. Proc. 2026-35). The maximum Earned Income Tax Credit amount is $8,496 for qualifying taxpayers who have three or more qualifying children, up from $8,231 for tax year 2026. Rev. Proc. 2026-35 contains a table with the maximum EITC amount for other categories, income thresholds and phase-outs. The 2027 adjustments generally apply to tax returns filed in 2028.")
IRS_IAIDX = s("https://www.irs.gov/newsroom/inflation-adjusted-tax-items-by-tax-year", "IRS: Inflation-adjusted tax items by tax year",
              "The 2027 entry links IR-2026-133, the tax year 2027 inflation adjustments release. Last reviewed 03-Dec-2026.")
KIP_EITC = s("https://www.kiplinger.com/taxes/earned-income-tax-credit", "Kiplinger: Earned Income Tax Credit (EITC) 2026-2027: How Much Will You Get?",
             "Updated 13 November 2026. Tax year 2027 maximum credit: no children $685, one child $4,573, two children $7,552, three or more children $8,496 (all other filers). 2026: $664, $4,427, $7,316, $8,231. You must work and have earned income; the credit phases out as income rises, with phase-out amounts that depend on filing status and number of children.")

DPR_48 = s("https://www.dpreview.com/articles/1933877365/iphone-15-camera-tricks-and-tips/", "DPReview: The best camera settings for iPhone 15 and iPhone 15 Pro",
           "January 29, 2024. The iPhone 15 and 15 Pro have a 48MP main sensor, and the default resolution is set to 24MP. Pixel binning groups sets of nearby pixels to act like a single, larger pixel. iPhone 15: Settings > Camera > Formats > Resolution Control; Pro: ProRAW & Resolution Control; then tap the HEIF Max control in the Camera app. 48MP is available only at the 1x main camera; resolution is reduced whenever Night mode, Macro mode or the flash is enabled.")
PSCI_48 = s("https://www.popsci.com/diy/iphone-15-camera-48mp", "Popular Science: How to unlock the hidden, more powerful camera on the iPhone 15",
            "October 20, 2023. Default settings only allow the iPhone 15 to take 24MP snaps. Pixel binning combines multiple pixels to capture more light, and it keeps file size down; Apple's menu estimates about 10MB for a 48MP JPEG and 75MB for a 48MP ProRAW.")
TR_48 = s("https://www.techradar.com/phones/i-tested-the-best-iphone-and-galaxy-cameras-and-more-heres-why-200mp-is-overkill-and-which-setting-id-recommend-instead",
          "TechRadar: I tested the best iPhone and Galaxy cameras: why 200MP is overkill",
          "Updated 20 June 2025. In a bright, sunny-day test, the iPhone 16 Pro Max 48MP photo offered no real benefit over the 12MP shots; one 48MP ProRAW file was 65MB, the same shot at 12MP only 5MB.")

BOBS_BEAT = s("https://www.bobswatches.com/rolex-blog/editorial/do-rolex-watches-tick.html", "Bob's Watches: Do Rolex watches tick?",
              "Modified 2026-01-05. Rolex mechanical movements tick at 8 times per second, creating the illusion of a smooth sweeping motion: 28,800 BPH divided by 3,600 seconds per hour = 8 beats per second = 4 Hz. A quartz watch sends pulses to the motor once per second, so the seconds hand jumps forward. Rolex calibers 3135 and 3235 operate at 28,800 BPH.")
FRAT_BEAT = s("https://fratellowatches.com/you-asked-us-which-watches-sweep", "Fratello: You asked us which watches sweep",
              "May 8, 2020. A sweep is a visual trick: the eye perceives the seconds hand to be continuously moving, but it is not. 36,000vph equates to 10 ticks per second (28,800vph works out as eight ticks per second). Generally speaking, mechanical watches sweep and quartz timepieces tick.")
T1916_BEAT = s("https://www.the1916company.com/blog/what-high-beat-means-in-watchmaking-and-some-modern-favorites.html",
               "The 1916 Company: What high beat means in watchmaking",
               "June 1, 2026. Almost all modern watches have a rate of 28,800 vph, 8 ticks per second, 4Hz; some manufacturers make watches at 36,000 vph (5Hz), such as the Zenith El Primero (1969) and Grand Seiko Hi-Beat. A higher frequency means the rate is not as easily disturbed by position, temperature or shocks; high-beat movements tend to produce more wear and a lower power reserve.")

ACCU_SNOW = s("https://www.accuweather.com/en/weather-news/why-does-it-become-so-quiet-after-a-fresh-snowfall/70000676",
              "AccuWeather: Why does it become so quiet after a fresh snowfall?",
              "Light, fluffy snow on the ground acts as a sound absorber, dampening sound waves much like commercial sound-absorbing products. David Herrin (University of Kentucky): snow is porous, and porous materials absorb sound well; sound absorption for snow is between 0.5 and 0.9; usually it takes a couple of inches of snow, but even an inch can be reasonably absorbing, especially at higher frequencies. When the snow surface melts and refreezes it can become hard and reflect sound waves, causing sounds to travel farther and become clearer (NSIDC).")
CBC_SNOW = s("https://amp.cbc.ca/radio/quirks/jan-18-ancient-gum-preserves-genome-a-living-robot-wolf-puppies-play-fetch-and-more-1.5429990/why-does-a-snowfall-damp-sound-so-well-1.5429998",
             "CBC Quirks and Quarks: Why does a snowfall damp sound so well?",
             "Corjan Buma (Acoustical Consultants Inc., University of Alberta): snow has excellent acoustic damping properties because it is so porous; acoustic energy is converted to heat energy. Absorption is rated from zero to one; a thick blanket of fresh snow registers about 0.9. The sound of a nearby busy road can be almost completely inaudible. As snow settles and the crust hardens, its sound absorbing ability decreases dramatically.")
LPM_SNOW = s("https://lpm.org/news/2016-01-21/why-is-it-so-quiet-after-it-snows", "Louisville Public Media: Why is it so quiet after it snows?",
             "January 21, 2016. David Herrin, University of Kentucky: snow is a pretty good sound absorber, comparable to many of the foams and fibers used inside cars and buildings. If snow becomes smooth and hard, the surface reflects sound waves, which may make sounds seem clearer and travel farther (NSIDC).")
FOX_SNOW = s("https://www.foxweather.com/learn/learn-world-sound-different-after-snowstorm", "Fox Weather: Why the world sounds so different after a snowstorm",
             "December 5, 2026. Fresh snow is absorptive; the deeper and more powdery the snow, the more absorptive it becomes. When snow melts and refreezes it turns from absorptive to reflective, and sounds that were muffled become amplified. Fewer people are out and about.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 5, "title": "IRS Mileage Rate 2027: 76.5 Cents, Up From 72.5",
  "title_candidates": ["IRS Mileage Rate 2027: 76.5 Cents, Up From 72.5", "Mileage Rate 2027: Each Business Mile Is Worth 76.5 Cents",
                       "IRS Mileage Rate 2027: 36 Cents of It Is Depreciation"],
  "script": "Every business mile you drive in 2027 can be deducted at 76.5 cents. That's the IRS standard mileage rate from January 1, set in Notice 2027-2. It rose in steps: 72.5 cents at the start of 2026, 76 cents from July, and now 76.5. KPMG notes that 36 cents of each mile counts as depreciation. The IRS bases the rate on a yearly study of the fixed and variable costs of running a car, and it applies to electric, hybrid, gas and diesel vehicles. You can deduct your real car expenses instead. But if you own the car, the IRS says you must use the standard rate in its first business year to keep that choice in later years. Log each trip's date, miles and purpose. Follow DAAS Business for the small-firm numbers the IRS resets every January.",
  "scenes": [sc("76.5¢ per business mile", "hook number", num("76.5¢", "IRS business mileage rate, 2027")),
             sc("72.5¢ → 76¢ → 76.5¢", "the steps", bars("Business rate, cents per mile", [("Jan 2026", 72.5), ("Jul 2026", 76), ("2027", 76.5)], "¢", 2)),
             sc("36¢ is depreciation", "the depreciation part", num("36¢", "of each 76.5¢ mile is depreciation (KPMG)")),
             sc("Fixed + variable costs", "how it is set", fl("Annual IRS study", "Fixed and variable car costs", "One rate per mile")),
             sc("Electric, hybrid, gas, diesel", "which cars", ck("Electric", "Hybrid", "Gas", "Diesel")),
             sc("First year decides", "the catch", cmp("Year one: standard rate", "Keeps both options later", "Year one: actual costs", "Standard rate lost for an owned car")),
             sc("Log date, miles, purpose", "the action", ck("Date", "Miles", "Business purpose"))],
  "sources": [IRS_MILE, KPMG_MILE, IRS_MILE26],
  "primary_query": "IRS mileage rate 2027", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#TaxTips", "#Shorts"],
  "tags": ["IRS mileage rate 2027", "standard mileage rate 2027", "76.5 cents per mile", "business mileage deduction", "Notice 2027-2", "mileage vs actual expenses", "small business taxes 2027"],
  "description": "IRS mileage rate 2027: business miles are deductible at 76.5 cents from January 1 (Notice 2027-2), up from 72.5 cents in early 2026 and 76 cents from July 2026; 36 cents of it is depreciation. You can deduct real car expenses instead, but for a car you own the standard rate must be used in its first business year to keep the choice later. Sources: IRS IR-2026-155; KPMG; IRS IR-2025-128. Question for you: do you track business miles with an app or a paper log?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number saves a small firm; changed element: a per-mile deduction instead of a benefit limit. Seasonal: effective January 1, 2027, announced December 28. Earlier 'IRS Mileage Rate 2026' covered the choice of method; this covers the new 2027 number, its mid-2026 step and the depreciation share. Gap: most clips give the rate alone, without the July 2026 step or the first-year rule.",
  "hypothesis": "A brand-new January number with a deduction stake draws searchers checking the rate this week."},
 {"n": 6, "title": "California FUTA 2026: $147 per Worker, Not $42",
  "title_candidates": ["California FUTA 2026: $147 per Worker, Not $42", "California Employers Owe $105 More FUTA per Worker",
                       "FUTA Credit Reduction 2026: Why California Pays 2.1%", "California FUTA Tax 2026: The $105 Surprise"],
  "script": "California employers owe $147 of federal unemployment tax per worker for 2026, not the usual $42. Normally FUTA is 6 percent of the first $7,000 of wages, with a 5.4 percent credit for state unemployment tax, so the net is 0.6 percent, or $42. But California has borrowed from the federal government for unemployment benefits since June 3, 2020, and didn't repay by the November 10 deadline. So its credit drops by 1.5 percent, to 3.9 percent. The net rate becomes 2.1 percent, an extra $105 per worker. Paylocity and EY say California is the only state with a reduction for 2026. The extra tax is due February 1, 2027. So for every California employee, budget $147, not $42. Follow DAAS Business for the payroll taxes that quietly grow for small firms.",
  "scenes": [sc("$147 per worker, not $42", "hook contrast", cmp("Usual FUTA", "$42 per worker", "California 2026", "$147 per worker")),
             sc("6% − 5.4% = 0.6%", "the normal math", fl("6% FUTA on $7,000", "5.4% state credit", "0.6% net = $42")),
             sc("Borrowing since June 3, 2020", "the cause", ck("Federal unemployment loans", "Not repaid by November 10")),
             sc("Credit: 5.4% → 3.9%", "the reduction", cmp("Normal credit", "5.4%", "California 2026", "3.9%")),
             sc("Net 2.1%: +$105", "the cost", bars("FUTA per worker, $", [("Usual", 42), ("California 2026", 147)], "$", 1)),
             sc("Only California", "who", num("1", "state with a 2026 FUTA credit reduction")),
             sc("$147, not $42", "loop", num("$147", "FUTA per California worker, due February 1, 2027"))],
  "sources": [EY_FUTA, PORG_FUTA, EDD_FUTA, PLOC_FUTA],
  "primary_query": "California FUTA credit reduction", "hashtags": ["#DAASBusiness", "#Payroll", "#SmallBusiness", "#Shorts"],
  "tags": ["California FUTA 2026", "FUTA credit reduction 2026", "FUTA tax rate California", "$105 per employee FUTA", "Form 940 2026", "federal unemployment tax", "small business payroll taxes"],
  "description": "California FUTA 2026: because the state did not repay its federal unemployment loans by November 10, its FUTA credit drops from 5.4% to 3.9%, so employers pay a net 2.1% on the first $7,000 of wages, $147 per worker instead of $42, an extra $105. California is the only state with a reduction for 2026; the extra tax is due February 1, 2027. Sources: EY; PayrollOrg; California EDD; Paylocity. Question for you: did your payroll software already add the $105?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed number costs a small firm; changed element: a state-specific cost instead of a benefit or deduction. Builds on Business's best video (FUTA, 63 views) without repeating it: that video explained why employers pay FUTA; this one gives the 2026 California surcharge. Seasonal: due February 1, 2027. Gap: payroll-vendor alerts, few Shorts with the $42 vs $147 contrast.",
  "hypothesis": "A concrete per-worker dollar surprise tied to the channel's best-performing topic lifts Business views."}],
"MONEY-SYSTEMS": [
 {"n": 5, "title": "Ground Beef Prices: Why $6.76 a Pound Now?",
  "title_candidates": ["Ground Beef Prices: Why $6.76 a Pound Now?", "Ground Beef $5.63 to $6.76 a Pound in Two Years",
                       "Ground Beef Prices Hit $6.92 in August, Then Held", "Beef Prices: U.S. Cattle Herd Shrank 7 Years in a Row"],
  "script": "Ground beef averaged $6.76 a pound in November 2026, up from $5.63 two Novembers earlier. Those are BLS average prices, published on the St. Louis Fed's FRED database. In November 2025, it was $6.54. So most of the jump came during 2025, and this year the price mostly held, after a high of $6.92 in August. Why? USDA says the cattle herd shrank for a seventh straight year in 2025, to 86.2 million head, and beef production fell 4 percent. Scripps News also reported drought and record feed costs. One caution: BLS says average prices show the level in a month, not exact change over time. This is education, not advice. Compare the price per pound across stores and package sizes. Follow The Money Systems for the grocery prices that climbed and stayed high.",
  "scenes": [sc("Ground beef: $5.63 → $6.76", "hook two prices", cmp("Nov 2024", "$5.63 a pound", "Nov 2026", "$6.76 a pound")),
             sc("BLS average price, via FRED", "the source", fl("BLS collects prices", "FRED publishes", "U.S. city average")),
             sc("Nov 2025: $6.54", "the middle year", bars("Ground beef, $ per pound", [("Nov 2024", 5.63), ("Nov 2025", 6.54), ("Nov 2026", 6.76)], "$", 2)),
             sc("August high: $6.92", "the peak", num("$6.92", "August 2026, highest month")),
             sc("7 years of herd decline", "the cause", num("86.2 million", "U.S. cattle, January 1, 2026 (USDA)")),
             sc("Level, not exact change", "the caution", cmp("Average price", "The level in a month", "CPI", "Change over time")),
             sc("Compare per pound", "the action", ck("Price per pound", "Across stores", "Across package sizes"))],
  "sources": [FRED_BEEF, USDA_LPO, ERS_CYC, FRED_BEEFG, SCRIPPS_BEEF],
  "primary_query": "ground beef prices", "hashtags": ["#TheMoneySystems", "#BeefPrices", "#GroceryBudget", "#Shorts"],
  "tags": ["ground beef prices", "beef prices 2026", "price of ground beef per pound", "BLS average price beef", "grocery prices", "cattle herd", "food budget"],
  "description": "Ground beef prices: the BLS average for 100% ground beef was $5.63 a pound in November 2024, $6.54 in November 2025 and $6.76 in November 2026 (FRED), after an August 2026 high of $6.92. USDA says the cattle herd shrank for a seventh straight year in 2025, to 86.2 million head. Education only, not financial advice. Sources: FRED (BLS series APU0000703112); USDA; USDA ERS; Scripps News. Question for you: have you switched cuts or stores because of beef prices?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side; changed element: the hook is a question title with the reason (the herd) as the payoff. Official BLS series via FRED. Never covered (checked all batch-*/jobs; earlier MON price videos are eggs, coffee, gas). Gap: beef-price clips cite the record headline but rarely the two-year shelf price with the 2026 plateau.",
  "hypothesis": "A staple price with a 'why' title earns more Shorts-feed views than a bare two-price title."},
 {"n": 6, "title": "Electricity Prices: 17.6 Cents Then, 19.4 Cents Now",
  "title_candidates": ["Electricity Prices: 17.6 Cents Then, 19.4 Cents Now", "Electricity Cost per kWh: 19.4 Cents, Up From 17.6",
                       "Electricity Prices Peaked at 19.8 Cents in June"],
  "script": "Electricity now averages 19.4 cents a kilowatt-hour, up from 17.6 cents in November 2024. That's the BLS city average, via FRED. In November 2025, it was 18.9 cents. So the faster climb came during 2025, and this year added a smaller step. The peak so far was June 2026, at 19.8 cents. Utility Dive, citing EIA data, tied the 2025 rise to natural gas, whose Henry Hub price was up 88.5 percent that November. EIA's own data shows home electricity at 18.64 cents in October, up 3.8 percent in a year. This is education, not advice. Check the cents per kilowatt-hour on your own bill, not only the total. So from 17.6 to 19.4 cents, each kilowatt-hour now costs more. Follow The Money Systems for the utility prices hiding inside monthly bills.",
  "scenes": [sc("17.6¢ → 19.4¢ per kWh", "hook two prices", cmp("Nov 2024", "17.6¢ per kWh", "Nov 2026", "19.4¢ per kWh")),
             sc("BLS average, via FRED", "the source", fl("BLS collects prices", "FRED publishes", "U.S. city average")),
             sc("Nov 2025: 18.9¢", "the middle year", bars("Electricity, cents per kWh", [("Nov 2024", 17.6), ("Nov 2025", 18.9), ("Nov 2026", 19.4)], "¢", 2)),
             sc("June peak: 19.8¢", "the peak", num("19.8¢", "June 2026, highest month")),
             sc("Natural gas +88.5%", "the cause", num("+88.5%", "Henry Hub gas, November 2025 (Utility Dive, EIA)")),
             sc("Read cents per kWh", "the action", ck("Find the kWh rate", "Not only the total", "Compare with last year")),
             sc("17.6¢ → 19.4¢", "loop", cmp("Then", "17.6¢", "Now", "19.4¢"))],
  "sources": [FRED_ELEC, EIA_END, UDIVE_ELEC, FRED_ELECG],
  "primary_query": "electricity prices", "hashtags": ["#TheMoneySystems", "#ElectricityPrices", "#Budget", "#Shorts"],
  "tags": ["electricity prices", "electricity price per kWh", "electricity prices 2026", "BLS electricity price", "utility bills", "natural gas prices", "household budget"],
  "description": "Electricity prices: the BLS U.S. city average was 17.6 cents per kWh in November 2024, 18.9 cents in November 2025 and 19.4 cents in November 2026 (FRED), with a June 2026 peak of 19.8 cents. EIA puts October 2026 residential power at 18.64 cents, up 3.8% in a year, and Utility Dive tied the 2025 rise to natural gas. Education only, not financial advice. Sources: FRED (BLS series APU000072610); EIA; Utility Dive. Question for you: what cents-per-kWh rate does your own bill show?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side; changed element: a utility rate instead of a grocery or fuel price. Official BLS series via FRED. Never covered (checked all batch-*/jobs). Seasonal: winter heating bills arrive in January. Gap: most clips quote one state's rate or the EIA residential figure, not the two-year BLS price.",
  "hypothesis": "A bill everyone gets, with two real rates, reaches more of the Shorts feed than procedure topics did."}],
"DAAS-FACTS": [
 {"n": 5, "title": "Why Is It So Quiet After Snow? Even 1 Inch Absorbs Sound",
  "title_candidates": ["Why Is It So Quiet After Snow? Even 1 Inch Absorbs Sound", "Quiet After Snow: Fresh Snow Absorbs Sound Like Foam",
                       "Fresh Snow Absorbs Sound: Why Icy Snow Makes It Loud", "Snow Silence: Sound Absorption Up to 0.9"],
  "script": "Fresh snow can make a busy road almost inaudible, and even one inch of it starts soaking up sound. Snow is porous. Sound waves enter the tiny spaces between the flakes and get absorbed instead of bouncing back. Engineer Corjan Buma told CBC the sound energy becomes heat. Engineers rate absorption from zero to one. David Herrin, at the University of Kentucky, puts snow between 0.5 and 0.9, comparable to the foams used inside cars and buildings. He says a couple of inches usually does it, but even an inch helps, especially with higher sounds. Then the snow melts and refreezes. The hard, icy surface reflects sound instead, so noises seem clearer and travel farther. So the quiet lasts while snow stays fresh. Follow DAAS Facts for the winter sounds science can explain.",
  "scenes": [sc("Even 1 inch absorbs sound", "hook stake", num("1 inch", "of fresh snow starts absorbing sound")),
             sc("Snow is porous", "the mechanism", fl("Sound enters the gaps", "Absorbed, not reflected", "Quieter street")),
             sc("Sound becomes heat", "the physics", num("→ heat", "acoustic energy converted to heat (CBC)")),
             sc("Absorption: 0.5 to 0.9", "the scale", bars("Sound absorption (0 to 1)", [("Snow, low", 0.5), ("Snow, high", 0.9), ("Perfect absorber", 1)], "", 1)),
             sc("Like car and building foam", "the comparison", cmp("Fresh snow", "Absorbs sound", "Acoustic foam", "Absorbs sound")),
             sc("Melt, refreeze, reflect", "the twist", cmp("Fresh, soft snow", "Absorbs: quiet", "Icy crust", "Reflects: sounds carry")),
             sc("Quiet while it's fresh", "the payoff", ck("Fresh snow: quiet", "Packed or icy: louder"))],
  "sources": [ACCU_SNOW, CBC_SNOW, LPM_SNOW, FOX_SNOW],
  "primary_query": "why is it quiet after snow", "hashtags": ["#DAASFacts", "#Snow", "#WinterScience", "#Shorts"],
  "tags": ["why is it quiet after snow", "snow absorbs sound", "snow acoustics", "winter science", "why snow is quiet", "sound absorption", "fresh snow"],
  "description": "Why is it so quiet after snow? Fresh snow is porous and absorbs sound: acoustics engineers rate it about 0.5 to 0.9 on a 0-to-1 absorption scale, like the foams in cars and buildings, and even an inch helps. Once it melts and refreezes, the icy surface reflects sound, so noises carry farther. Sources: AccuWeather (David Herrin, University of Kentucky); CBC Quirks and Quarks; Louisville Public Media; Fox Weather. Question for you: have you noticed sounds carry farther once snow turns icy?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Facts format: something the viewer can notice outside this week (like 'Autumn Leaves Were Yellow All Summer', 988 views). Never covered (checked all batch-*/jobs; earlier snow videos are squeak, whiteness, six sides). Gap: most clips stop at 'snow absorbs sound' without the 0.5-0.9 rating and the icy-snow reversal.",
  "hypothesis": "A sensory winter moment with one number repeats Facts' seasonal winners."}],
"DAAS-FINANCE": [
 {"n": 5, "title": "EITC 2027: Up to $8,496 for Families With 3 Kids",
  "title_candidates": ["EITC 2027: Up to $8,496 for Families With 3 Kids", "Earned Income Credit 2027: $8,496, Up From $8,231",
                       "EITC 2027 Amounts: $685, $4,573, $7,552 or $8,496", "Earned Income Tax Credit 2027: What Each Family Size Gets"],
  "script": "Working families with three or more children can get an earned income tax credit of up to $8,496 for 2027. That's up from $8,231 for 2026, according to the IRS inflation release. Kiplinger's 2027 table lists $685 with no children, and higher amounts for one or two. The credit is for people who work and have earned income, and it phases out as income rises, at levels set by filing status and number of children. These 2027 amounts apply to tax returns filed in 2028, not this spring. This is education, not advice. Before you plan, check the IRS table for your family size and filing status. So the top credit is $8,496, for a family with three or more kids. Follow DAAS Finance for the family credits that reset every year.",
  "scenes": [sc("EITC 2027: up to $8,496", "hook number", num("$8,496", "maximum EITC, 3+ children, tax year 2027")),
             sc("$8,231 → $8,496", "the change", cmp("2026", "$8,231", "2027", "$8,496")),
             sc("By family size", "the table", bars("2027 maximum EITC, $", [("No children", 685), ("1 child", 4573), ("2 children", 7552), ("3+ children", 8496)], "$", 3)),
             sc("Must have earned income", "who qualifies", ck("Work", "Earned income", "Income under the limit")),
             sc("Phases out as income rises", "the phase-out", fl("Income rises", "Credit shrinks", "Limit by filing status and children")),
             sc("Returns filed in 2028", "the timing", cmp("This spring", "2026 amounts", "2028 returns", "2027 amounts")),
             sc("$8,496 for 3+ kids", "loop", num("$8,496", "top 2027 EITC, three or more children"))],
  "sources": [IRS_IA27, IRS_IAIDX, KIP_EITC],
  "primary_query": "EITC 2027", "hashtags": ["#DAASFinance", "#EITC", "#TaxTips", "#Shorts"],
  "tags": ["EITC 2027", "earned income tax credit 2027", "$8,496 EITC", "EITC maximum 2027", "earned income credit table", "family tax credits 2027", "Rev. Proc. 2026-35"],
  "description": "EITC 2027: the maximum earned income tax credit is $8,496 for families with three or more qualifying children, up from $8,231 for 2026 (IRS IR-2026-133). Kiplinger lists $685 with no children, $4,573 with one and $7,552 with two. The credit phases out as income rises and applies to returns filed in 2028. Education only, not investment or tax advice. Sources: IRS; Kiplinger. Question for you: did you know the EITC can be claimed with no children?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Finance format: a new-year official limit with the number in the title ('How Much Can You Gift in 2026? $19,000', 993 views). Never covered (checked all batch-*/jobs). Seasonal: 2027 figures set for the new year; EITC Awareness season. Gap: most clips give one figure; this gives all four family sizes with the IRS top figure.",
  "hypothesis": "A family credit with the dollar figure in the title repeats Finance's best format."}],
"DAAS-TECH": [
 {"n": 5, "title": "iPhone 24MP vs 48MP: Turn On Resolution Control",
  "title_candidates": ["iPhone 15 Camera Is 48MP, Photos Are 24MP",
                       "48MP iPhone Photos: The Hidden Setting to Turn On", "iPhone 24MP vs 48MP: Turn On Resolution Control"],
  "script": "Your iPhone 15 saves 24-megapixel photos from a 48-megapixel camera, by default. DPReview and Popular Science confirm that default. The reason is pixel binning: the sensor groups nearby pixels to act like one larger pixel, which captures more light. It also keeps files small: Apple estimates about 10 megabytes per 48MP JPEG. To get full resolution, open Settings, Camera, Formats, and turn on Resolution Control, or ProRAW and Resolution Control on Pro models. Then tap Max in the Camera app. DPReview adds that 48MP works only on the 1x main camera, and Night mode, macro and flash lower the resolution. In TechRadar's sunny test, 48MP gave no real benefit over 12MP. So the 24MP default is a choice, not a smaller camera. Follow DAAS Tech for the phone specs that look wrong on paper.",
  "scenes": [sc("48MP camera, 24MP photos", "hook stake", cmp("Camera sensor", "48MP", "Default photo", "24MP")),
             sc("Pixel binning", "the reason", fl("Nearby pixels", "Grouped as one", "More light")),
             sc("48MP JPEG ≈ 10MB", "file size", num("≈10MB", "one 48MP JPEG (Apple menu estimate)")),
             sc("Settings › Camera › Formats", "how to switch", ck("Settings", "Camera", "Formats", "Resolution Control")),
             sc("Tap Max", "in the app", num("Max", "tap it in the Camera app")),
             sc("Only at 1x", "the limits", ck("1x main camera only", "Not Night mode", "Not macro or flash")),
             sc("24MP: a choice", "loop", cmp("Default", "24MP by design", "Max", "48MP when you need it"))],
  "sources": [DPR_48, PSCI_48, TR_48],
  "primary_query": "iPhone 24MP vs 48MP", "hashtags": ["#DAASTech", "#iPhone", "#TechTips", "#Shorts"],
  "tags": ["iPhone 48MP camera", "iPhone 24MP default", "iPhone resolution control", "48MP iPhone photos", "pixel binning", "iPhone 15 camera settings", "ProRAW"],
  "description": "iPhone 24MP vs 48MP: the iPhone 15 line saves 24MP photos by default because pixel binning groups pixels to gather more light and keeps files smaller (about 10MB for a 48MP JPEG). Turn on Resolution Control in Settings > Camera > Formats, then tap Max; 48MP works only on the 1x camera. Sources: DPReview; Popular Science; TechRadar. Question for you: what resolution are your iPhone photos saved at right now?",
  "factors": [80, 76, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Tech format: why a device number looks wrong (best: storage sizes, 214 views). Never covered (checked all batch-*/jobs). Seasonal: new phones from the holidays. Gap: most clips give the toggle but not why 24MP is the default or the 1x-only limit.",
  "hypothesis": "A 'spec says 48, photo says 24' contrast repeats the storage-size winner's pattern."}],
"DAAS-LUXURY": [
 {"n": 5, "title": "Watch Seconds Hand: It Ticks 8 Times a Second",
  "title_candidates": ["Watch Seconds Hand: It Ticks 8 Times a Second",
                       "Watch Seconds Hand: Quartz Ticks Once, This Ticks 8", "Mechanical Watch Sweep Is a Trick: 8 Ticks a Second"],
  "script": "Your watch's sweeping seconds hand ticks 8 times a second; it only looks smooth. Most modern watch movements beat at 28,800 vibrations an hour. Bob's Watches does the math: 28,800 divided by 3,600 seconds is 8 beats a second, or 4 hertz. Fratello calls the sweep a visual trick: your eye blends those tiny jumps. A typical quartz watch pulses once a second, so its hand visibly jumps. High-beat movements, like the Zenith El Primero, run at 36,000 an hour, which Fratello puts at 10 ticks a second. The 1916 Company says faster beats are harder to disturb by shocks or position, but tend to bring more wear and a lower power reserve. So faster isn't automatically better. Look closely at your own watch's seconds hand. Follow DAAS Luxury for the numbers ticking inside fine watches.",
  "scenes": [sc("Ticks 8 times a second", "hook stake", num("8", "ticks per second, mechanical watch")),
             sc("28,800 per hour", "the rate", num("28,800", "vibrations per hour, most modern movements")),
             sc("28,800 ÷ 3,600 = 8", "the math", fl("28,800 per hour", "÷ 3,600 seconds", "8 per second = 4 Hz")),
             sc("The sweep is a trick", "the illusion", cmp("What you see", "One smooth glide", "What happens", "8 tiny jumps")),
             sc("Quartz: once a second", "the contrast", bars("Ticks per second", [("Quartz", 1), ("28,800", 8), ("36,000", 10)], "", 1)),
             sc("High beat: 36,000", "high beat", ck("Zenith El Primero", "10 ticks a second")),
             sc("Faster isn't always better", "the trade-off", cmp("Higher beat", "Harder to disturb", "The cost", "More wear, less reserve"))],
  "sources": [BOBS_BEAT, FRAT_BEAT, T1916_BEAT],
  "primary_query": "watch seconds hand sweep", "hashtags": ["#DAASLuxury", "#Watches", "#Horology", "#Shorts"],
  "tags": ["watch beat rate", "28800 vph", "why watch hands sweep", "mechanical vs quartz watch", "watch frequency", "high beat watch", "Zenith El Primero"],
  "description": "Watch seconds hand sweep: most modern mechanical watches beat at 28,800 vibrations an hour, 8 ticks a second (4 Hz), so the hand only looks smooth; quartz watches jump once a second, and high-beat movements like the Zenith El Primero tick 10 times a second at 36,000. Faster beats resist shocks better but bring more wear and less power reserve. Sources: Bob's Watches; Fratello; The 1916 Company. Question for you: can you count the ticks on your own watch?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Luxury format: how a watch measure works (watch power reserve, 685 views). Never covered (checked all batch-*/jobs; jewels, power reserve, COSC and water resistance are different measures). Gap: most clips say 'mechanical watches sweep' without the 8-ticks arithmetic and the wear trade-off.",
  "hypothesis": "A surprising watch number the viewer can check on their wrist repeats Luxury's best format."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
