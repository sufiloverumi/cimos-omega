"""Batch 63 (2027-01-01) sources: next_script_batch from the render_request plan (2 per channel, 12 scripts), GROWTH MODE rules
including section 0a (Business and Money Systems: changed-number and two-prices formats; no procedure or rule explainers).

Written by the scheduled script-writer run because unrendered scripts were 5/24. Every source was fetched in this run
(2027-01-01 UTC, some as stored copies up to a few days old) and its `supports` note restates that page. Figures not stated on a
fetched page are either left out or recorded as `computed` evidence (arithmetic re-run by editorial-v1).
Content IDs: <PREFIX>-20270101-001..002 (BIZ: 001 only; its mileage script was dropped as a duplicate topic).
Run: python3 omega-one/batch-63-2027-01-01/make_sources.py  (writes source/<CHANNEL>.json)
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


# ---------------------------------------------------------------- sources
IRS_MILE = s("https://www.irs.gov/newsroom/irs-sets-an-increase-in-the-business-standard-mileage-rate-to-765-cents-per-mile-for-2027",
             "IRS IR-2026-155: IRS sets an increase in the business standard mileage rate to 76.5 cents per mile for 2027",
             "IR-2026-155, Dec. 28, 2026, Notice 2027-2. Beginning Jan. 1, 2027: 76.5 cents per mile driven for business use; 22.5 cents per mile for medical purposes, a decrease of one cent from July 2026, and 22.5 cents for moving for certain active-duty members of the Armed Forces; 14 cents per mile in service of charitable organizations, equal to the rate in 2026, set by statute. The 2026 business rate was 76 cents from July 1 to Dec. 31, 2026, up from the 72.5 cent rate for Jan. 1-June 30, 2026. The business rate is based on an annual study of the fixed and variable costs of operating an automobile. Taxpayers may instead calculate the actual costs of using their vehicle. To use the standard rate for an owned car they must use it in the first year the automobile is available for business use. For a leased vehicle, the standard mileage rate method must be used for the entire lease period, including renewals.")
TR_MILE = s("https://tax.thomsonreuters.com/news/business-standard-mileage-rate-increases-to-76-5-cents-for-2027/",
            "Thomson Reuters Checkpoint: Business standard mileage rate increases to 76.5 cents for 2027",
            "Notice 2027-2: 76.5 cents per mile for business driving, an increase of 0.5 cents from the rate in the second half of 2026 (76 cents from July 1 to December 31, 2026, up from 72.5 cents for January 1 through June 30, 2026); 22.5 cents for medical and moving; 14 cents for charitable organizations, set by statute. Effective for transportation expenses paid or incurred on or after January 1, 2027.")
SBT_MILE = s("https://smallbiztrends.com/irs-raises-2027-business-mileage-rate-to-76-5-cents-per-mile/",
             "Small Business Trends: IRS Raises 2027 Business Mileage Rate to 76.5 Cents per Mile",
             "76.5 cents per mile, a 0.5-cent uptick from the previous rate; medical and moving 22.5 cents per mile, down from 23.5 cents; charitable rate remains 14 cents. Based on an annual analysis of the fixed and variable costs of vehicle operation; taxpayers can use the standard rate or deduct actual vehicle-related expenses.")

HRM_CT = s("https://www.hrmorning.com/news/connecticut-paid-sick-leave-law/",
           "HRMorning: Connecticut Paid Sick Leave Expands to Nearly All Employers Jan. 1",
           "Under Public Act 24-8, starting Jan. 1, 2027, employers with one or more employees in Connecticut must provide paid sick leave; the current threshold is 11 or more employees. Employees accrue one hour for every 30 hours worked, up to 40 hours a year. Seasonal employees who work 120 days or fewer a year are excluded, as are union members in certain construction-related multiemployer health plans. Employers must keep sick leave records for at least three years. Published 2026-11-20, updated December 6, 2026.")
LIT_CT = s("https://www.littler.com/publication-press/publication/connecticut-make-all-private-employers-provide-paid-sick-leave-2027",
           "Littler: Connecticut to Make All Private Employers Provide Paid Sick Leave by 2027",
           "Signed May 21, 2024. Beginning January 1, 2025, the law applies to employers with 25 or more employees; beginning January 1, 2026, to employers with 11 or more employees; beginning January 1, 2027, to employers with at least one employee. Eligible employees accrue 1 hour of paid sick leave for every 30 hours worked. All private-sector employees are eligible, including per diem or temporary workers, except seasonal and certain unionized construction workers. Employees may begin using paid sick leave on the 120th calendar day of employment. Employers may not require documentation that the leave was taken for a qualifying reason. Employers must give written notice at the time of hire.")
SHRM_CT = s("https://www.shrm.org/topics-tools/employment-law-compliance/connecticut-to-make-all-private-employers-provide-paid-sick-leav",
            "SHRM (reprint of Littler): Connecticut to Make All Private Employers Provide Paid Sick Leave by 2027",
            "Beginning Jan. 1, 2025, 25 or more employees; Jan. 1, 2026, 11 or more employees; Jan. 1, 2027, at least one employee. One hour of paid sick leave for every 30 hours worked; use may begin on the 120th calendar day of employment.")

IRS_INFL = s("https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts",
             "IRS IR-2026-133: IRS releases tax inflation adjustments for tax year 2027",
             "IR-2026-133, Nov. 5, 2026, Revenue Procedure 2026-35. Estates of decedents who die during 2027 have a basic exclusion amount of $15,480,000, up from a total of $15,000,000 for 2026. For calendar year 2027, the annual exclusion for gifts increases to $20,000, up from $19,000 for 2026. The annual exclusion for gifts to a spouse who is not a U.S. citizen increases to $201,000 for 2027, up from $194,000 for 2026.")
ML_EST = s("https://www.morganlewis.com/pubs/2026/11/irs-announces-gift-and-estate-tax-exemption-amounts-2027",
           "Morgan Lewis: IRS Announces Increased Gift and Estate Tax Exemption Amounts for 2027",
           "The estate and gift tax exemption will be $15.48 million per individual for 2027, up from $15 million in 2026. The annual exclusion will be $20,000 per recipient for 2027; married couples can give $40,000 per year per recipient. The first $201,000 of gifts to a non-US-citizen spouse is not a taxable gift. A gift tax return is due on or before April 15 of the following year to report the gift.")
BIPC_EST = s("https://www.bipc.com/irs-publishes-increases-to-exemptions-and-exclusions-for-2027",
             "Buchanan Ingersoll & Rooney: IRS Publishes Increases to Exemptions and Exclusions for 2027",
             "Rev. Proc. 2026-35. 2027 estate, gift and GST exemption: $15,480,000 per individual / $30,960,000 per married couple. Gift tax annual exclusion per donee: $20,000 ($40,000 with gift-splitting). Annual exclusion for gifts to a non-U.S.-citizen spouse: $201,000.")
KIP_GIFT = s("https://www.kiplinger.com/taxes/irs-increases-2027-gift-tax-exclusion",
             "Kiplinger: IRS Gift Tax Limit Gets an Update for 2027",
             "For gifts made in 2027, taxpayers can generally give up to $20,000 per recipient, up from $19,000 in 2026. The lifetime exemption rises to $15.48 million per person in 2027. Amounts above the annual limit generally must be reported on IRS Form 709, typically due on Tax Day of the following year, and they use part of the lifetime exemption.")

SSA_RTEA = s("https://www.ssa.gov/oact/cola/rtea.html", "SSA Office of the Chief Actuary: Exempt Amounts Under the Earnings Test",
             "For people attaining normal retirement age after 2027, the annual exempt amount in 2027 is $25,560; for people attaining it in 2027, $67,920. 2026: $24,480 and $65,160. $1 in benefits is withheld for every $2 of earnings above the lower exempt amount, and $1 for every $3 above the higher exempt amount, which applies only to earnings in months before the month of attaining normal retirement age. Earnings in or after the month you reach normal retirement age do not count. Benefits withheld while you work are not lost: your monthly benefit is increased permanently to account for the months withheld.")
SSA_RTDET = s("https://www.ssa.gov/oact/COLA/rtdet.html", "SSA Office of the Chief Actuary: Determination of Exempt Amounts",
              "The annual exempt amount for 2027 is 12 times the monthly amount $2,130, or $25,560. The higher annual exempt amount for 2027 is 12 times the monthly amount $5,660, or $67,920. 2026 monthly exempt amounts: $2,040 and $5,430.")
MW_RTEA = s("https://moneywise.com/retirement/social-security-earnings-test-exempt-amounts-2027",
            "Moneywise: Social Security will let working retirees under 67 earn $25,560 in 2027",
            "For anyone who won't reach full retirement age in 2027 the limit is $25,560; for those reaching it in 2027, $67,920. $1 withheld for every $2 above the limit, and $1 for every $3 above the higher limit. For someone earning $32,000 in 2027, that would mean $3,220 in benefits withheld. Withheld benefits aren't lost; the SSA recalculates the monthly benefit. Published Nov 8, 2026.")
SM_RTEA = s("https://www.supermoney.com/social-security-earnings-limit-2027", "SuperMoney: Social Security Earnings Limit 2027: $25,560 Explained",
            "Under full retirement age all year: $24,480 in 2026, $25,560 in 2027, $1 for every $2 over. Year you reach full retirement age: $65,160 in 2026, $67,920 in 2027, $1 for every $3 over. Wages, bonuses, commissions and net self-employment income count; pensions, 401(k) or IRA withdrawals, interest, dividends, rental income and capital gains do not. The test goes away at full retirement age.")

KIP_PD = s("https://www.kiplinger.com/retirement/medicare/changes-coming-to-medicare-in-2027", "Kiplinger: 8 Changes Coming to Medicare in 2027",
           "In 2027, the cap on out-of-pocket prescription drug costs is $2,400, a $300 increase over the 2026 limit of $2,100. The maximum Part D deductible for 2027 is $700; the 2026 amount was $615.")
MD_PD = s("https://www.medicaldaily.com/medicare-part-d-2027-cap-deductible-january-costs-481360",
          "Medical Daily: Medicare Part D Cap Rises to $2,400 in 2027, and Costly Prescriptions Could Hit It in January",
          "Beneficiaries will pay up to $2,400 out of pocket for covered prescriptions in 2027, up from $2,100 this year, and then pay nothing more for covered Part D drugs for the rest of the calendar year. The maximum standard deductible rises to $700 from $615. Costs for drugs not on a plan's list generally do not count toward the cap. The Medicare Prescription Payment Plan sends monthly bills that spread out-of-pocket costs across the calendar year; participation is voluntary. Released with the CMS rate announcement.")
OPT_PD = s("https://business.optum.com/en/support/hcp-resources/medicare-part-d-changes-2027.html", "Optum: Understanding 2027 Medicare Part D Changes",
           "The out-of-pocket maximum has increased from $2,100 to $2,400. The deductible has increased from $615 to $700. The Medicare Prescription Payment Plan lets Part D patients spread out-of-pocket medication costs into monthly payments. In the catastrophic stage, patients pay $0 for covered prescriptions for the rest of the year.")
CMS_PD = s("https://www.cms.gov/files/document/2027-announcement.pdf",
           "CMS: Announcement of Calendar Year 2027 Medicare Advantage Capitation Rates and Part C and Part D Payment Policies (April 6, 2026)",
           "CMS will update the defined standard benefit deductible amount and the annual out-of-pocket threshold by multiplying the CY 2026 amounts by the CY 2027 Annual Percentage Increase and rounding as specified by the statute.")

BLS_AP = s("https://www.bls.gov/regions/mid-atlantic/data/averageretailfoodandenergyprices_usandwest_table.htm",
           "BLS: Average Retail Food and Energy Prices, U.S. City Average and West Region",
           "U.S. city average, Nov. 2025 / Nov. 2026 (percent change): eggs, grade A, large, per doz. $2.860 / $2.301 (-19.5); milk, fresh, whole, fortified, per gal. $3.997 / $4.187 (4.8); bread, white, pan, per lb. $1.790 / $1.875 (4.7); ground beef, 100% beef, per lb. $6.540 / $6.761 (3.4).")
BLS_TED = s("https://www.bls.gov/opub/ted/2026/consumer-prices-up-3-7-percent-over-the-year-ended-november-2026.htm",
            "BLS The Economics Daily: Consumer prices up 3.7 percent over the year ended November 2026",
            "Over the year ending November 2026, consumer prices increased 3.7 percent. The food index increased 3.4 percent. Food at home increased 3.1 percent; food away from home increased 3.9 percent. December 17, 2026.")
PUR_FOOD = s("https://ag.purdue.edu/commercialag/home/paer-article/the-november-2026-cpi-and-ppi-reports-what-moved-food-prices-in-november",
             "Purdue PAER: The November 2026 CPI and PPI Reports: What Moved Food Prices in November",
             "In the November 2026 CPI, eggs were 11.8 percent below a year ago; bread rose 1.9 percent in the month; beef and veal are 3.3 percent above a year ago. December 20, 2026.")

SW_MOON = s("https://starwalk.space/en/news/full-moon-january", "Star Walk: Full Moon in January 2027: Wolf Supermoon",
            "The full Moon occurs January 22, at 12:17 UTC (Los Angeles, PST: January 22, 04:17; New York, EST: January 22, 07:17), approximately 357,644 km from Earth's center. It will be the year's closest Full Moon and the first of two full supermoons; January 22 and February 20 are the year's two full supermoons. About 7% larger in diameter and 15% brighter than an average Full Moon. The Moon will be in the constellation Cancer. Traditionally called the Wolf Moon.")
SW_CAL = s("https://starwalk.space/ay/en/fullmoons2027", "Star Walk: When Is the Next Full Moon? Full Moon Calendar 2027",
           "January 22, 2027, 12:17 UTC, Wolf Moon, constellation Cancer, 357,644 km; in 2027 this Full Moon has the year's biggest apparent lunar disk. The Wolf Moon takes its name from the wolf calls heard during northern winter nights. Supermoons in 2027: Jan 22 (357,644 km) and Feb 20 (363,306 km).")
ES_MOON = s("https://earthsky.org/space/what-is-a-supermoon", "EarthSky: What's a supermoon?",
            "Full supermoons starting 2027: Jan 22: 222,229 miles (357,644 kilometers); Feb 20: 225,747 miles (363,306 kilometers). The average Moon distance is 238,900 miles (384,472 km).")

CIMSS = s("https://cimss.ssec.wisc.edu/wxwise/squeak.html", "CIMSS, University of Wisconsin-Madison: Squeaking Snow",
          "When snow is warmer than approximately 14F (-10C), the pressure of your boot partly melts the snow so it flows beneath the boot and no sound is made. When the snow is colder than -10C, the ice crystals beneath your boot are crushed, making a squeaking, or creaking, sound.")
MPR_SNOW = s("https://www.mprnews.org/story/2010/01/05/why-does-snow-squeak-underfoot", "MPR News: Why does snow squeak underfoot?",
             "Two answers: pressure and temperature. Below about 14 degrees Fahrenheit the snow crystals break and crash into each other as you step on them; in warmer snow the crystals slide quietly by each other as they are compacted.")
SA_SNOW = s("https://www.scientificamerican.com/article/why-does-snow-squeak-when-stepped-on/", "Scientific American: Why Does Snow Squeak When Stepped On?",
            "W. Craig Carter, a materials scientist at the Massachusetts Institute of Technology, thinks tiny bonds between snowflakes crack as the snow is compressed. He calls it still just an idea; the squeak is little studied and less understood.")
LS_SNOW = s("https://www.livescience.com/physics-mathematics/why-does-snow-squeak-when-you-walk-on-it", "Live Science: Why does snow squeak when you walk on it?",
            "MIT's W. Craig Carter: many tiny bonds between crystals break on a very small scale all at once. Near freezing, crystals are coated with a liquid-like film and are so slippery that nothing breaks, so you won't hear anything at all.")

BBN = s("https://broadbandnow.com/guides/mbps-vs-mbps", "BroadbandNow: Megabits (Mbps) vs Megabytes (MBps): What's The Difference?",
        "One byte equals eight bits, so divide the advertised internet plan's speed by eight. Bits (lowercase b) measure connection speed; bytes (uppercase B) measure data storage. 100 Mbps = 12.5 MB/s; 1 Gbps (1,000 Mbps) = 125 MB/s. Most ISPs advertise in Mbps because it features a higher numerical value, and it's the standard unit for telecommunications transmission. Wi-Fi interference, older hardware or network congestion often lowers this number slightly. Updated Nov 20, 2026.")
TT = s("https://www.techtarget.com/searchnetworking/definition/Mbps", "TechTarget: megabits per second (Mbps)",
       "A byte is 8 bits. Megabit is expressed with a lowercase b and megabyte with an uppercase B. 100 Mbps divided by 8 bits in a byte is 12.5 MBps. The fastest file download speed is usually about 12 MBps. Due to overhead, a network will never fully reach its maximum potential.")
HSI = s("https://www.highspeedinternet.com/resources/megabits-vs-megabytes-and-why-it-matters", "HighSpeedInternet.com: Megabits vs. Megabytes",
        "A byte is a group of eight bits. 1,000 megabits per second divided by 8 = 125 megabytes per second. Internet providers list plans in megabits and gigabits.")

ANK = s("https://www.anker.com/blogs/power-banks/why-10000mah-power-bank-not-actually-10000mah", "Anker: Why Your 10,000mAh Power Bank Isn't Actually 10,000mAh",
        "Cell storage is calculated at 3.7V, whereas rated output is calculated at the USB standard of 5.0V. That's 37 Watt-hours in a normal 10,000mAh cell at 3.7V; 37 Wh / 5V = 7.4Ah = 7,400mAh, so a 10,000mAh charger can never provide more than 7,400mAh at 5V. Boost converters operate at roughly 85% to 90% efficiency, meaning 10% to 15% of the power is lost, partly as heat. A 10,000mAh power bank will have an actual capacity of 6,000mAh to 6,500mAh.")
AA = s("https://www.androidauthority.com/why-your-power-bank-feels-small-3675437/", "Android Authority: Why your 10,000mAh power bank isn't actually 10,000mAh",
       "Nominal voltage is typically 3.7-3.85V for a Li-Ion pack; multiply the mAh rating by the nominal voltage for watt-hours. A good setup rarely beats 85-90% end-to-end efficiency; cheaper models can be in the 70s or below. A charge and a half, or thereabouts, ends up being much more realistic.")

TT_WR = s("https://timeandtidewatches.com/watch-waterproof-guide/", "Time+Tide: How waterproof is your watch?",
          "Most water resistance testing by watchmakers is dry or static tests, which don't use water at all; laboratory conditions are never the same as the real world. 30 metres does not mean water resistant to 30 metres below sea level. Once a watch gets to 200 metres, chances are it's a fit-for-purpose dive watch. ISO 6425 dive watches must withstand being statically submerged in 125% of their water-resistant rating. Rubber gaskets harden and lose their integrity.")
TIMEX = s("https://timex.com/Water-Resistance-Ratings.html", "Timex: Water Resistance Ratings",
          "Most Timex watches come with a water-resistant rating of 30m, 50m, 100m or 200m. 30m: washing hands. 50m: washing hands, light swimming. 100m: light swimming, snorkelling, poolside diving, surfing. 200m: also recreational scuba diving.")
GN_WR = s("https://gulfnews.com/best-buys/why-a-30m-water-resistant-watch-is-not-a-swimming-watch-1.500639358", "Gulf News: Why a 30m water-resistant watch is not a swimming watch",
          "ISO 22810 sets requirements and test methods for water resistant watches. The metre figure on a watch is best treated as a resistance classification, not a target depth. For regular swimming, 100m or 10 bar gives a useful margin.")
SJX = s("https://watchesbysjx.com/2018/05/the-beginners-guide-to-water-resistance-and-wristwatches.html", "SJX Watches: The Beginner's Guide to Water-Resistance and Wristwatches",
        "Over time rubber gaskets can flatten, or become brittle and crack. Regular water-resistance testing on a yearly basis can prevent such problems.")

GIA_4C = s("https://4cs.gia.edu/en-us/diamond-color/", "GIA 4Cs: What is Diamond Color",
           "The normal color range goes from D for colorless to Z for light yellow, light brown, or light gray. In 1953, GIA introduced the GIA D-to-Z Color Scale. To avoid confusion, comparison, or association with previous systems, GIA begins with the letter D. Stones are compared to masterstones with established color grades under controlled lighting.")
GIA_C = s("https://www.gia.edu/gia-about/4cs-color", "GIA: 4Cs Color D-to-Z",
          "Earlier systems used letters (A, B and C, with multiple A's for the best stones) and Arabic (0, 1, 2, 3) and Roman (I, II, III) numerals; GIA wanted to start fresh. Diamonds are color-graded by comparing them to stones of known color under controlled lighting. Many of these color distinctions are so subtle as to be invisible to the untrained eye, but these slight differences make a very big difference in diamond quality and price. Diamonds are valued by how closely they approach colorlessness.")
GIA_GG = s("https://www.gia.edu/cn/articles/winter-2008-color-grading-d-to-z-diamonds-king", "GIA Gems & Gemology: Color Grading D-to-Z Diamonds at the GIA Laboratory",
           "Since its introduction in the early 1950s, GIA's D-to-Z scale has been used to color grade diamonds, using color reference diamonds (master stones) for visual comparison.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 1, "title": "Connecticut Paid Sick Leave: Never Too Small to Comply",
  "title_candidates": ["Connecticut Paid Sick Leave: Never Too Small to Comply", "Connecticut Paid Sick Leave: Now Even One-Worker Firms", "Connecticut Paid Sick Leave: Small Firms Can't Skip It Now"],
  "script": "Since January 1, no Connecticut employer is too small for paid sick leave, not even one with a single worker. The law phased in: 25 or more workers in 2025, 11 or more in 2026, and now one or more. Workers earn one hour of paid sick leave for every 30 hours worked, up to 40 hours a year. Temporary workers count too, but seasonal workers with 120 days or fewer a year are excluded. New hires can use their leave from day 120. And an employer can never demand documentation of the reason. For a small shop, that means written notice at hiring, tracking accrual, and keeping records for three years. Put your policy in writing before your next hire. Follow DAAS Business for the state laws that reach the smallest employers.",
  "scenes": [sc("Connecticut: paid sick leave for every employer", "hook stake", num("1+", "employees: Connecticut's paid sick leave threshold from Jan 1, 2027")),
             sc("25, then 11, now 1", "the phase-in", bars("Employer size covered", [("2025", 25), ("2026", 11), ("2027", 1)], "employees or more", 2)),
             sc("1 hour per 30 worked, up to 40", "the accrual", fl("30 hours worked", "1 hour earned", "Cap: 40 hours a year")),
             sc("Who counts", "coverage", cmp("Covered", "Nearly all private-sector workers, temps too", "Excluded", "Seasonal, 120 days or fewer")),
             sc("Use from day 120", "the waiting period", num("Day 120", "when new hires can start using leave")),
             sc("No proof of reason required", "the documentation rule", ck("No documentation demand", "Written notice at hire", "Track accrual", "Keep records 3 years")),
             sc("Put the policy in writing", "the action", ck("Written notice at hire", "Accrual tracking", "Records for 3 years"))],
  "sources": [HRM_CT, LIT_CT, SHRM_CT],
  "primary_query": "Connecticut paid sick leave", "hashtags": ["#DAASBusiness", "#PaidSickLeave", "#SmallBusiness", "#Shorts"],
  "tags": ["Connecticut paid sick leave", "Connecticut paid sick leave 2027", "paid sick leave small business", "Public Act 24-8", "sick leave accrual", "employer compliance 2027", "Connecticut employers"],
  "description": "Connecticut paid sick leave 2027: from January 1, employers with even 1 employee must provide paid sick leave under Public Act 24-8 (25+ employees in 2025, 11+ in 2026). Workers accrue 1 hour per 30 hours worked, up to 40 hours a year, and can use it from their 120th day; seasonal workers with 120 days or fewer are excluded; employers may not require documentation of the reason and must keep records for 3 years. Sources: HRMorning; Littler; SHRM. Question for you: does your business have a written sick leave policy yet?",
  "factors": [76, 72, 70, 74, 78, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): a changed 2027 rule that costs a small firm; changed element: a state law instead of a federal figure. Seasonal: effective January 1, 2027. Never covered by Business (checked all batch-*/jobs). Gap: most coverage is law-firm text; few Shorts show the one-employee threshold with the 30:1 accrual and 40-hour cap.",
  "hypothesis": "A state-specific 'now even one employee' stake reaches a narrower but higher-intent audience than Business's generic tax topics."}],
"MONEY-SYSTEMS": [
 {"n": 1, "title": "Medicare Part D Cap 2027: $2,400, Up From $2,100",
  "title_candidates": ["Medicare Part D Cap 2027: $2,400, Up From $2,100",
                       "Part D Drug Cap 2027 Rises $300 to $2,400",
                       "Medicare Drug Cap: $2,100 Last Year, $2,400 in 2027",
                       "Part D Deductible 2027: $615 Becomes $700"],
  "script": "Medicare's Part D drug cap rises from $2,100 to $2,400 in 2027, a $300 jump. Once your out-of-pocket costs for covered drugs reach $2,400, you pay nothing more for covered Part D drugs for the rest of the year. The deductible rises too, from $615 to $700, and $700 is the most a plan's deductible can be. CMS updates both each year by a set annual percentage increase. Drugs not on your plan's list generally don't count toward the cap. If big costs hit in January, the Medicare Prescription Payment Plan can spread them into monthly bills, and joining is voluntary. This is education, not advice. So Medicare's drug cap rises by $300 this year, and the deductible rises with it. Follow The Money Systems for the yearly price changes that hit retirement budgets.",
  "scenes": [sc("Part D cap: $2,100 → $2,400", "hook two prices", cmp("2026 cap", "$2,100", "2027 cap", "$2,400")),
             sc("After $2,400: $0 for covered drugs", "the payoff", fl("Covered drug costs add up", "Reach $2,400", "$0 for the rest of the year")),
             sc("Deductible: $615 → $700", "the deductible", cmp("2026 deductible", "$615", "2027 deductible", "$700")),
             sc("Set by a yearly increase", "the rule", fl("2026 amounts", "Annual percentage increase", "2027 amounts")),
             sc("Off-list drugs don't count", "the catch", ck("Covered drugs count", "Drugs not on the plan list generally don't")),
             sc("Spread costs monthly: optional", "the tool", fl("Big January bill", "Payment plan", "Monthly bills")),
             sc("Drug cap: +$300 in 2027", "loop", cmp("Drug cap 2026", "$2,100", "Drug cap 2027", "$2,400"))],
  "sources": [KIP_PD, MD_PD, OPT_PD, CMS_PD],
  "primary_query": "Medicare Part D cap 2027", "hashtags": ["#TheMoneySystems", "#Medicare", "#Budget", "#Shorts"],
  "tags": ["Medicare Part D cap 2027", "Part D out-of-pocket maximum 2027", "$2,400 drug cap", "Part D deductible 2027", "Medicare Prescription Payment Plan", "Medicare 2027 costs", "retirement budget"],
  "description": "Medicare Part D cap 2027: the out-of-pocket cap on covered prescription drugs rises to $2,400, a $300 increase from $2,100 in 2026, after which you pay nothing more for covered Part D drugs for the year. The maximum deductible rises from $615 to $700. Drugs not on your plan's list generally don't count; the Medicare Prescription Payment Plan can spread costs into monthly bills. Education only, not medical or financial advice. Sources: Kiplinger; Medical Daily; Optum; CMS CY 2027 Rate Announcement. Question for you: do you hit your drug cap early in the year?",
  "factors": [78, 74, 70, 76, 80, 70, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side with one calculation; changed element: a yearly cap instead of a shelf price. Seasonal: resets January 1, 2027. Different topic from MON-20261230-001 (Part B premium). Never covered as a Part D topic. Gap: most clips give the cap only, not the $0 after it, the off-list exception or the payment plan.",
  "hypothesis": "A January price reset with both numbers in the title lifts Money Systems' Shorts-feed views."},
 {"n": 2, "title": "Eggs $2.86 to $2.30: Why Your Grocery Bill Still Rose",
  "title_candidates": ["Egg Prices Fell 19.5% in a Year, but Milk Rose 4.8%",
                       "Eggs $2.86 to $2.30: Why Your Grocery Bill Still Rose",
                                              "Cheaper Eggs, Pricier Milk: BLS Grocery Prices for 2026"],
  "script": "Eggs got cheaper over the past year, but milk and bread did not. BLS average prices show a dozen grade A large eggs at $2.86 in November 2025 and $2.30 in November 2026. That's a 19.5 percent drop in a single year. A gallon of whole milk went the other way, from about $4.00 to $4.19, up 4.8 percent. White bread rose 4.7 percent, to about $1.88 a pound, and ground beef rose 3.4 percent. Overall, BLS says food at home rose 3.1 percent in the year to November. So one cheaper item can hide a rising grocery bill. This is education, not advice. When you compare receipts, check the price of each item, not only the total at the bottom. Follow The Money Systems for the grocery prices that moved this year.",
  "scenes": [sc("Eggs down, milk up", "hook contrast", cmp("Eggs", "-19.5%", "Milk", "+4.8%")),
             sc("Eggs: $2.86 → $2.30", "the two prices", cmp("Nov 2025", "$2.86 a dozen", "Nov 2026", "$2.30 a dozen")),
             sc("Eggs: -19.5% in a year", "the calculation", num("-19.5%", "grade A large eggs per dozen, Nov 2025 to Nov 2026")),
             sc("Milk and bread went up", "the other direction", bars("Price change, Nov 2025 to Nov 2026", [("Eggs", -19.5), ("Bread", 4.7), ("Milk", 4.8)], "%", 0)),
             sc("Food at home: +3.1%", "the total", num("+3.1%", "food at home, 12 months to November 2026 (BLS)")),
             sc("One cheap item hides the total", "the lesson", fl("Eggs fall", "Milk and bread rise", "Bill still up")),
             sc("Check each item, not the total", "the action", ck("Compare item prices", "Note what fell", "Note what rose"))],
  "sources": [BLS_AP, BLS_TED, PUR_FOOD],
  "primary_query": "egg prices", "hashtags": ["#TheMoneySystems", "#GroceryPrices", "#Budget", "#Shorts"],
  "tags": ["egg prices", "egg prices 2026", "grocery prices", "milk prices", "BLS average prices", "food at home inflation", "grocery budget"],
  "description": "Egg prices fell 19.5% in a year: BLS average prices show grade A large eggs at $2.86 a dozen in November 2025 and $2.30 in November 2026 (-19.5%), while whole milk rose 4.8% to $4.19 a gallon and white bread 4.7% to $1.88 a pound. Food at home rose 3.1% over the year. Education only, not financial advice. Sources: BLS Average Retail Food and Energy Prices; BLS The Economics Daily; Purdue PAER. Question for you: which grocery item changed most on your receipt?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side with one calculation (its best: '$4.80 vs. $6'); changed element: the same item a year apart, against items moving the other way. Official BLS data. Never covered (checked all batch-*/jobs). Gap: most egg-price clips cover the 2025 spike, not the fall with milk and bread rising.",
  "hypothesis": "A familiar grocery price with two real numbers beats Money Systems' 1-view median in the Shorts feed."}],
"DAAS-FACTS": [
 {"n": 1, "title": "Wolf Moon 2027: The Year's Closest Full Moon Is January 22",
  "title_candidates": ["Wolf Moon 2027: The Year's Closest Full Moon Is January 22",
                       "January 22 Wolf Supermoon: Closest Full Moon of 2027",
                       "Wolf Moon 2027: 357,644 km Away, 15% Brighter",
                       "The Closest Full Moon of 2027 Arrives January 22"],
  "script": "On January 22, the Wolf Moon becomes the closest full Moon of 2027, about 357,644 kilometers from Earth's center. That makes it a supermoon. Star Walk says it looks about 7 percent larger and 15 percent brighter than an average full Moon. The exact full phase comes at 12:17 UTC. That's 4:17 in the morning Pacific time, or 7:17 Eastern. It sits in the constellation Cancer. The name Wolf Moon comes from the wolf calls heard on northern winter nights. February 20 brings the second and last full supermoon of the year, a little farther away at 363,306 kilometers. So if you only step out for one full Moon this winter, pick this one. January 22 is the closest full Moon of 2027. Follow DAAS Facts for the sky dates worth setting an alarm for.",
  "scenes": [sc("Jan 22: closest full Moon of 2027", "hook date", num("357,644 km", "Earth's center to the Moon, Jan 22, 2027")),
             sc("7% larger, 15% brighter", "the size", bars("vs an average full Moon", [("Larger", 7), ("Brighter", 15)], "%", 1)),
             sc("12:17 UTC = 4:17 PT, 7:17 ET", "the time", ck("12:17 UTC", "4:17 a.m. Pacific", "7:17 a.m. Eastern")),
             sc("In the constellation Cancer", "where", num("Cancer", "the constellation behind the Moon")),
             sc("Named for winter wolf calls", "the name", fl("Northern winter nights", "Wolf calls", "Wolf Moon")),
             sc("Supermoons of 2027: Jan 22, Feb 20", "the pair", bars("Full supermoon distance", [("Jan 22", 357644), ("Feb 20", 363306)], "km", 0)),
             sc("Closest of 2027: January 22", "loop", num("Jan 22", "the closest full Moon of 2027"))],
  "sources": [SW_MOON, SW_CAL, ES_MOON],
  "primary_query": "wolf moon 2027", "hashtags": ["#DAASFacts", "#WolfMoon", "#Supermoon", "#Shorts"],
  "tags": ["wolf moon 2027", "January full moon 2027", "supermoon January 22", "closest full moon 2027", "supermoon 2027", "full moon tonight", "night sky January"],
  "description": "Wolf Moon 2027: the January 22 full Moon is the closest of the year, about 357,644 km (222,229 miles) from Earth's center, and the first of two full supermoons (the second is February 20). Full at 12:17 UTC (4:17 a.m. PT, 7:17 a.m. ET), in Cancer, about 7% larger and 15% brighter than an average full Moon (Star Walk). Sources: Star Walk; EarthSky. Question for you: will you see it before sunrise or after moonrise?",
  "factors": [82, 76, 72, 80, 84, 72, 80],
  "rationale": "PROVEN Facts format: a dated sky event (Geminid peak night 854 views). Queued in GROWTH_MODE section 7 (2026-12-29) and research/LATEST.md. Differs from FAC-20261222-001 (what a supermoon is, the Dec 23 Moon): this is the January 22 event with its date, times and the February pair. Gap: most clips call it 'the only supermoon'; the sources show two.",
  "hypothesis": "A dated sky event three weeks out gets search traffic through January 22."},
 {"n": 2, "title": "Why Does Snow Squeak Below 14 Degrees? Crushed Crystals",
  "title_candidates": ["Why Does Snow Squeak Below 14 Degrees? Crushed Crystals",
                       "Snow Squeaks Only Below 14°F: Here's the Physics",
                       "Squeaky Snow Means It's Below 14 Degrees",
                       "Why Snow Squeaks in Deep Cold but Stays Quiet Near Freezing"],
  "script": "Fresh snow isn't noisy until the air drops below about 14 degrees Fahrenheit, or minus 10 Celsius. Then every step squeaks. In milder snow, the pressure of your boot partly melts the crystals, so the snow flows and slides quietly under your foot. Below that temperature, there's no melting. The ice crystals under your boot are crushed instead, and that crushing is the squeak. MIT materials scientist Craig Carter suggests tiny bonds between the flakes snap all at once as the snow packs down. He calls it an idea, not a proven answer. Near freezing, a slippery film coats the crystals, nothing breaks, and you hear nothing at all. So that squeak under your boot is a cold-weather thermometer you can hear. Follow DAAS Facts for the winter science you can hear outside.",
  "scenes": [sc("Snow squeaks below 14°F", "hook number", num("14°F", "about -10°C: below this, snow squeaks")),
             sc("Milder snow: it melts and flows", "warm case", fl("Boot pressure", "Crystals partly melt", "Snow flows quietly")),
             sc("Colder snow: crystals crush", "cold case", fl("Boot pressure", "No melting", "Crystals crushed", "Squeak")),
             sc("Warm vs cold snow", "the contrast", cmp("Above 14°F", "Quiet", "Below 14°F", "Squeaks")),
             sc("Tiny bonds snapping?", "the hypothesis", ck("MIT's Craig Carter: bonds between flakes break", "Still an idea, not proven")),
             sc("Near freezing: slippery, silent", "the opposite", num("32°F", "near freezing, a liquid-like film: nothing breaks")),
             sc("Squeak = colder than 14°F", "the payoff", num("Squeak", "means the air is below about 14°F"))],
  "sources": [CIMSS, MPR_SNOW, SA_SNOW, LS_SNOW],
  "primary_query": "why does snow squeak", "hashtags": ["#DAASFacts", "#Snow", "#WinterScience", "#Shorts"],
  "tags": ["why does snow squeak", "squeaky snow", "snow squeak temperature", "winter science", "snow crystals", "cold weather facts", "snow sounds"],
  "description": "Why does snow squeak? Below about 14°F (-10°C), boot pressure no longer melts the snow, so the ice crystals are crushed and squeak (CIMSS, University of Wisconsin); in milder snow they melt slightly and slide quietly. MIT's Craig Carter suggests tiny bonds between flakes snap at once, but calls it an idea, not proven. Sources: CIMSS; MPR News; Scientific American; Live Science. Question for you: how cold was it the last time your snow squeaked?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Facts format: something the viewer can hear outside this week (like 'Autumn Leaves Were Yellow All Summer', 988 views). Never covered (checked all batch-*/jobs). Gap: most clips state one theory as fact; this gives the temperature line and says plainly the squeak is little studied.",
  "hypothesis": "An everyday winter sense (sound) with a specific temperature performs like Facts' winter-science winners."}],
"DAAS-FINANCE": [
 {"n": 1, "title": "Estate Tax Exemption 2027: $15.48 Million per Person",
  "title_candidates": ["Estate Tax Exemption 2027: $15.48 Million per Person",
                       "Estate Tax 2027: $15.48 Million Each, $30.96 Million a Couple",
                       "Gift and Estate Exemption 2027 Rises to $15.48 Million",
                       "Estate Tax Limit 2027: Up $480,000 to $15.48 Million"],
  "script": "The federal estate and gift tax exemption rises to $15.48 million per person in 2027. That's up from $15 million in 2026, set by the IRS in Revenue Procedure 2026-35. It's the amount a person can pass on, during life or at death, before federal estate or gift tax applies. For a married couple, it's double that. The yearly gift exclusion also rises, to $20,000 per recipient, up from $19,000. Gifts above that generally must be reported on Form 709, and they use up part of the lifetime exemption. Gifts to a spouse who isn't a U.S. citizen have their own annual limit: $201,000 in 2027. This is education, not advice. So in 2027 the federal estate and gift tax exemption is $15.48 million per person. Follow DAAS Finance for the official limits that reset each January.",
  "scenes": [sc("Exemption 2027: $15.48 million", "hook number", num("$15.48M", "federal estate and gift tax exemption per person, 2027")),
             sc("$15M → $15.48M", "the change", cmp("2026", "$15 million", "2027", "$15.48 million")),
             sc("During life or at death", "what it covers", fl("Lifetime gifts", "Estate at death", "Shared $15.48M exemption")),
             sc("Married couple: $30.96 million", "couples", num("$30,960,000", "combined for a married couple (Rev. Proc. 2026-35)")),
             sc("Annual gift exclusion: $20,000", "the yearly limit", bars("Annual exclusion per recipient", [("2026", 19000), ("2027", 20000)], "$", 1)),
             sc("Above it: Form 709", "the rule", fl("Gift over $20,000", "Report on Form 709", "Uses lifetime exemption")),
             sc("Non-citizen spouse: $201,000", "the exception", num("$201,000", "annual exclusion, gifts to a non-citizen spouse, 2027"))],
  "sources": [IRS_INFL, ML_EST, BIPC_EST, KIP_GIFT],
  "primary_query": "estate tax exemption 2027", "hashtags": ["#DAASFinance", "#EstateTax", "#TaxPlanning", "#Shorts"],
  "tags": ["estate tax exemption 2027", "gift tax exemption 2027", "$15.48 million exemption", "annual gift exclusion 2027", "Rev. Proc. 2026-35", "Form 709", "estate planning 2027"],
  "description": "Estate tax exemption 2027: the federal estate and gift tax basic exclusion is $15.48 million per person ($30.96 million for a married couple), up from $15 million in 2026 (IRS Rev. Proc. 2026-35). The annual gift exclusion rises to $20,000 per recipient (from $19,000); gifts above it are generally reported on Form 709. Gifts to a non-citizen spouse: $201,000 a year. Education only, not investment, tax or legal advice. Sources: IRS IR-2026-133; Morgan Lewis; Buchanan Ingersoll & Rooney; Kiplinger. Question for you: did you know lifetime gifts and your estate share one exemption?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Finance format: a new-year official limit with the number in the title ('How Much Can You Gift in 2026? $19,000', 993 views). New topic: the lifetime exemption (FIN-20261205-002 covered only the 2026 annual exclusion). Seasonal: takes effect January 1, 2027. Gap: most clips give the number without the shared lifetime/estate link or the non-citizen spouse limit.",
  "hypothesis": "A new-year official limit with a large dollar figure repeats Finance's best format."},
 {"n": 2, "title": "Social Security Earnings Limit 2027: $25,560 Before Cuts",
  "title_candidates": ["Social Security Earnings Limit 2027: $25,560 Before Cuts",
                                              "Social Security Earnings Test 2027: $1 Withheld per $2",
                       "Earnings Limit 2027: $25,560, or $67,920 the Year You Hit FRA"],
  "script": "Claim Social Security early and keep working, and earnings over $25,560 can cost you benefits in 2027. That's the Social Security Administration's 2027 limit. Above it, $1 of benefits is withheld for every $2 you earn. Earn $32,000 and about $3,220 is held back. In the year you reach full retirement age, the limit jumps to $67,920, and only $1 is withheld for every $3 over it. From the month you reach that age, the test stops. Wages and net self-employment income count. Pensions, investment income and IRA withdrawals don't. And withheld benefits aren't lost: your monthly benefit is raised later to account for them. This is education, not advice. Check your expected 2027 pay against the limit before you claim. Follow DAAS Finance for the Social Security numbers that change every year.",
  "scenes": [sc("Earn over $25,560? Benefits withheld", "hook stake", num("$25,560", "2027 earnings limit before full retirement age")),
             sc("$24,480 → $25,560", "the change", cmp("2026", "$24,480", "2027", "$25,560")),
             sc("$1 withheld per $2 over", "the rule", fl("Earn over $25,560", "$1 withheld per $2", "Benefit reduced")),
             sc("Earn $32,000: $3,220 withheld", "worked example", num("$3,220", "withheld on $32,000 of 2027 earnings")),
             sc("FRA year: $67,920, $1 per $3", "the higher limit", bars("2027 earnings limits", [("Before FRA", 25560), ("FRA year", 67920)], "$", 1)),
             sc("What counts, what doesn't", "earnings", cmp("Counts", "Wages, net self-employment", "Doesn't count", "Pensions, investments, IRA withdrawals")),
             sc("Withheld, not lost", "the payoff", fl("Benefits withheld", "Reach full retirement age", "Monthly benefit raised"))],
  "sources": [SSA_RTEA, SSA_RTDET, MW_RTEA, SM_RTEA],
  "primary_query": "Social Security earnings limit 2027", "hashtags": ["#DAASFinance", "#SocialSecurity", "#Retirement", "#Shorts"],
  "tags": ["Social Security earnings limit 2027", "earnings test 2027", "$25,560 earnings limit", "working while collecting Social Security", "retirement earnings test", "full retirement age", "Social Security 2027"],
  "description": "Social Security earnings limit 2027: if you claim before full retirement age and work, $1 of benefits is withheld for every $2 earned over $25,560 (up from $24,480). In the year you reach full retirement age the limit is $67,920, with $1 withheld per $3 over it; the test stops in the month you reach that age. Wages and net self-employment income count; withheld benefits raise your monthly benefit later. Education only, not investment advice. Sources: SSA Office of the Chief Actuary (rtea, rtdet); Moneywise; SuperMoney. Question for you: are you planning to work while claiming early?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Finance format: a new-year official limit with the figure in the title. Never covered (checked all batch-*/jobs; the COLA video FIN-20261208-002 is a different topic). Seasonal: 2027 limits apply from January. Gap: most clips state the limit and skip that withheld benefits are credited back later.",
  "hypothesis": "A 2027 Social Security figure with the stake ('before cuts') performs like Finance's new-year limit winners."}],
"DAAS-LUXURY": [
 {"n": 1, "title": "Water Resistant Watch Warning: The Rating Isn't a Dive Depth",
  "title_candidates": ["Water Resistant Watch Warning: The Rating Isn't a Dive Depth", "Water Resistant Watch: Never Treat the Rating as a Depth", "Water Resistance Warning: Lab Tests Aren't Your Pool"],
  "script": "A 30-meter watch is a risk in the pool, even though 30 meters sounds deep. That number isn't a diving depth. Most makers test water resistance with dry, static pressure tests in a lab. So the meter figure is a resistance class, not a target depth. Timex lists 30 meters for washing hands, 50 meters for light swimming, 100 meters for snorkeling, and 200 meters for recreational scuba diving. Time and Tide says a watch rated 200 meters is likely a real dive watch, and under the ISO 6425 divers' standard, a watch must survive 125 percent of its rating. Rubber gaskets can flatten or crack, so SJX suggests a yearly water-resistance test. So a 30-meter watch belongs near the sink, not in the pool. Follow DAAS Luxury for the watch specs that mean less than they say.",
  "scenes": [sc("30m watch: a pool risk", "hook stake", num("30 m", "a resistance class, not a safe depth")),
             sc("Dry, static lab tests", "how it's tested", fl("Dry pressure test", "Lab conditions", "Not real water movement")),
             sc("Class, not depth", "the meaning", cmp("What buyers think", "Safe to 30 meters", "What it means", "Resistance class")),
             sc("30, 50, 100, 200 meters", "the ladder", ck("30m: washing hands", "50m: light swimming", "100m: snorkeling", "200m: recreational scuba")),
             sc("Dive watches: tested to 125%", "the diver standard", num("125%", "of rating, ISO 6425 divers' watches")),
             sc("Gaskets age: test yearly", "maintenance", fl("Rubber gaskets", "Flatten or crack", "Yearly pressure test")),
             sc("30m: sink yes, pool no", "loop", cmp("30 meters", "Sink and rain", "Pool", "Choose 100m or more"))],
  "sources": [TT_WR, TIMEX, GN_WR, SJX],
  "primary_query": "water resistant watch", "hashtags": ["#DAASLuxury", "#Watches", "#WatchCollector", "#Shorts"],
  "tags": ["water resistant watch", "30m water resistance", "watch water resistance ratings", "can I swim with my watch", "ISO 6425 dive watch", "ISO 22810", "watch gaskets"],
  "description": "Water resistant watch warning: a 30 m rating is a resistance class from dry, static lab tests, not a depth you can dive to. Timex lists 30 m for washing hands, 50 m for light swimming, 100 m for snorkeling and 200 m for recreational scuba; ISO 6425 dive watches must survive 125% of their rating, and gaskets age, so test yearly. Sources: Time+Tide; Timex; Gulf News; SJX Watches. Question for you: what rating is on the back of your watch?",
  "factors": [82, 76, 72, 80, 82, 72, 80],
  "rationale": "PROVEN Luxury format: how a watch measure works (watch power reserve, 685 views). Never covered (checked all batch-*/jobs). Gap: most clips list the ratings without saying they come from dry, static lab tests.",
  "hypothesis": "A watch number that means something different than it says repeats Luxury's best format."},
 {"n": 2, "title": "Diamond Color Scale: The Hidden Reason the Top Grade Is D",
  "title_candidates": ["Diamond Color Scale: The Hidden Reason the Top Grade Is D", "Diamond Color Scale: Why the Best Grade Is D, Not A", "Diamond Color Grades: Why GIA Skipped A, B and C"],
  "script": "The diamond color scale skips A, B and C and starts at the letter D. GIA introduced its D-to-Z scale in 1953. Before that, sellers used letters like A, B and C, with extra A's for the best stones, or numbers. GIA began at D to avoid confusion or association with those older systems. The scale runs from D, colorless, to Z, light yellow, brown or gray. Graders compare each diamond with master stones of known color, under controlled lighting. Many steps are so subtle they're invisible to the untrained eye. Yet GIA says these slight differences make a very big difference in quality and price, because diamonds are valued by how close they come to colorless. So D is the top color grade, not the fourth. Follow DAAS Luxury for the gem grades behind the price tag.",
  "scenes": [sc("Diamond color grades start at D", "hook statement", num("D", "the top grade on GIA's color scale")),
             sc("GIA's D-to-Z scale: 1953", "the origin", num("1953", "GIA introduced the D-to-Z color scale")),
             sc("Old systems: AAA, 0-3, I-III", "the old mess", ck("A, B, C (AAA for the best)", "Arabic numerals 0, 1, 2, 3", "Roman numerals I, II, III")),
             sc("Start fresh at D", "the reason", fl("Many old systems", "Confusion", "GIA starts at D")),
             sc("D colorless → Z light yellow", "the range", cmp("D", "Colorless", "Z", "Light yellow, brown or gray")),
             sc("Graded against master stones", "the method", fl("Diamond", "Master stones of known color", "Controlled lighting", "Grade")),
             sc("Subtle to the eye, big in price", "the payoff", cmp("To the untrained eye", "Often invisible", "In price", "A very big difference"))],
  "sources": [GIA_4C, GIA_C, GIA_GG],
  "primary_query": "diamond color scale", "hashtags": ["#DAASLuxury", "#Diamonds", "#GIA", "#Shorts"],
  "tags": ["diamond color scale", "diamond color grades", "GIA D to Z", "why diamond color starts at D", "D color diamond", "diamond buying guide", "4Cs of diamonds"],
  "description": "Diamond color scale: GIA's D-to-Z scale, introduced in 1953, starts at D to avoid confusion with older systems that used A, B and C (with extra A's), plus Arabic and Roman numerals. D is colorless and Z is light yellow, brown or gray; diamonds are graded against master stones under controlled lighting, and small differences invisible to the untrained eye make a big difference in price. Sources: GIA 4Cs; GIA; Gems & Gemology. Question for you: would you pay more for a D than a G you can't tell apart?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Luxury format: how a gem measure works. Never covered (carat and cut grades covered; color not). Gap: few clips answer why the scale starts at D, with GIA's own reason.",
  "hypothesis": "A curiosity question about a familiar luxury grade performs like Luxury's measurement winners."}],
"DAAS-TECH": [
 {"n": 1, "title": "100 Mbps Internet but 12.5 MB/s Downloads? Here's Why",
  "title_candidates": ["100 Mbps Internet but 12.5 MB/s Downloads? Here's Why",
                       "Mbps vs MB/s: Why 100 Mbps Downloads at 12.5 MB/s",
                       "Internet Speed Math: Divide Mbps by 8",
                       "Your 1 Gig Plan Downloads at 125 MB/s, Not 1,000"],
  "script": "A 100 megabit internet plan doesn't download at 100 megabytes a second, and that's not a fault. Internet speed is sold in megabits per second, with a small b. Files are measured in megabytes, with a capital B. One byte is eight bits, so divide the advertised number by eight. 100 megabits per second is 12.5 megabytes per second at most. A gigabit plan, 1,000 megabits, tops out near 125 megabytes per second. BroadbandNow says providers advertise in megabits partly because the number is higher. Real downloads land a little lower still, because Wi-Fi interference, older hardware and network congestion take a share. So a 100 megabit plan that downloads at about 12 megabytes a second is doing its job. Follow DAAS Tech for the device numbers that look wrong but aren't.",
  "scenes": [sc("100 Mbps ≠ 100 MB/s", "hook contrast", cmp("Plan", "100 Mbps", "Download", "12.5 MB/s")),
             sc("Small b vs capital B", "the notation", cmp("Mb", "megabits: speed", "MB", "megabytes: files")),
             sc("1 byte = 8 bits", "the rule", num("÷ 8", "megabits to megabytes")),
             sc("Plan speed → download speed", "the table", bars("Max download, MB/s", [("100 Mbps", 12.5), ("1,000 Mbps", 125)], "MB/s", 0)),
             sc("Why ISPs quote megabits", "the reason", ck("Bigger number", "Standard unit for transmission")),
             sc("Wi-Fi, hardware, congestion", "real-world losses", fl("Advertised speed", "Wi-Fi and hardware", "Congestion", "A bit lower")),
             sc("100 Mbps ≈ 12 MB/s: working", "loop", num("12 MB/s", "a normal download on a 100 Mbps plan"))],
  "sources": [BBN, TT, HSI],
  "primary_query": "Mbps vs MB/s", "hashtags": ["#DAASTech", "#InternetSpeed", "#TechTips", "#Shorts"],
  "tags": ["Mbps vs MB/s", "megabits vs megabytes", "internet speed vs download speed", "why is my download slow", "100 Mbps download speed", "gigabit internet speed", "bits and bytes"],
  "description": "Mbps vs MB/s: internet plans are sold in megabits per second (small b) and files are measured in megabytes (capital B); 1 byte = 8 bits, so a 100 Mbps plan downloads at up to 12.5 MB/s and a 1,000 Mbps plan at about 125 MB/s. Wi-Fi interference, older hardware and congestion lower it slightly. Sources: BroadbandNow; TechTarget; HighSpeedInternet.com. Question for you: what speed does your last big download show?",
  "factors": [80, 76, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Tech format: why a device number looks wrong (best: storage sizes, 214 views). Never covered (GB vs GiB and 1TB vs 931GB are storage; this is network speed). Gap: most clips give the ÷8 rule without the gigabit case and the letter-case check.",
  "hypothesis": "A 'number looks wrong' Tech topic with both figures in the title beats Tech's device-topic median."},
 {"n": 2, "title": "Power Bank Capacity: Why Your Phone Never Gets It All",
  "title_candidates": ["Power Bank Capacity: Why Your Phone Never Gets It All", "Power Bank Capacity Warning: The Label Never Reaches Your Phone", "Power Bank Capacity: The Voltage Math Behind the Label"],
  "script": "A 10,000 milliamp-hour power bank can lose over a third of that number before it reaches your phone. Here's the math. The rating is measured at the battery cell's 3.7 volts. But USB delivers power at 5 volts. The energy stays the same, so the milliamp-hours shrink. 10,000 at 3.7 volts is 37 watt-hours. Divide by 5 volts, and it can never deliver more than 7,400 milliamp-hours. Then the boost converter loses another 10 to 15 percent, partly as heat, according to Anker. That's why Anker puts the real output of a 10,000 milliamp-hour bank at about 6,000 to 6,500 milliamp-hours. Android Authority says a charge and a half is more realistic than two full charges for many phones. When you shop, compare watt-hours. Follow DAAS Tech for the battery numbers printed on your gadgets.",
  "scenes": [sc("10,000 mAh in, ~6,000 out", "hook stake", cmp("Label", "10,000 mAh", "Reaches phone", "About 6,000-6,500 mAh")),
             sc("Rated at 3.7V, delivered at 5V", "the voltage", cmp("Cell", "3.7 V", "USB", "5 V")),
             sc("10,000 × 3.7V = 37 Wh", "the energy", num("37 Wh", "energy in a 10,000 mAh, 3.7 V cell")),
             sc("37 Wh ÷ 5V = 7,400 mAh", "the conversion", fl("37 Wh", "÷ 5 V", "7,400 mAh maximum")),
             sc("Converter loses 10-15%", "the loss", num("10-15%", "lost in the boost converter, partly as heat")),
             sc("Real output: 6,000-6,500 mAh", "the result", bars("mAh", [("Label", 10000), ("At 5 V", 7400), ("Real", 6000)], "mAh", 2)),
             sc("Compare watt-hours", "the action", ck("Check Wh on the label", "Expect about 1.5 phone charges", "Compare Wh, not just mAh"))],
  "sources": [ANK, AA],
  "primary_query": "power bank capacity", "hashtags": ["#DAASTech", "#PowerBank", "#TechTips", "#Shorts"],
  "tags": ["10000 mAh power bank", "power bank capacity", "why power bank doesn't fully charge phone", "mAh vs Wh", "power bank real capacity", "3.7V vs 5V", "portable charger"],
  "description": "Power bank capacity: a 10,000 mAh rating is measured at the cell's 3.7 V, but USB delivers at 5 V, so 37 Wh becomes at most 7,400 mAh, and the boost converter loses another 10-15% (Anker). Real output is about 6,000-6,500 mAh, roughly a charge and a half for many phones. Compare watt-hours, not just mAh. Sources: Anker; Android Authority. Question for you: how many charges does your power bank really give?",
  "factors": [80, 74, 72, 78, 80, 72, 78],
  "rationale": "PROVEN Tech format: why a device number looks wrong. Never covered (TEC-20261212-001 was about carry-on rules, not capacity). Gap: most clips say 'conversion loss' without the 3.7 V to 5 V math.",
  "hypothesis": "A label-vs-reality battery number repeats the storage-size winner's pattern."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
