"""Week 2026-W51 (Mon Dec 14 - Sun Dec 20) Community packs for all six channels.

Every figure was checked against the cited page, fetched on 2026-12-12 for this pack (supports = what the page states).
Topics come from each channel's recent and upcoming Shorts (job ids in via_job) plus year-end and holiday demand.
The day-4 promo on every channel is the planner's auto_promo from PLAN.json, merged unchanged.
Run from the repo root: PYTHONPATH=src python3 omega-one/community/2026-W51/make_packs.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEK = "2026-W51"
FETCHED = "2026-12-12"
PLAN = json.loads((HERE / "PLAN.json").read_text(encoding="utf-8"))


def S(url, title, supports, job=None):
    d = {"url": url, "title": title, "supports": supports, "fetched": FETCHED}
    if job:
        d["via_job"] = job
    return d


# ---------------------------------------------------------------------------------------------------------- LUXURY
LUX = {
    1: {"type": "image",
        "text": "On a Champagne label, \"Extra Dry\" is sweeter than Brut.\n\nThe Champagne committee's dosage scale: Brut has less than 12 grams of sugar per litre, Extra Dry 12 to 17, Sec 17 to 32 and Demi-sec 32 to 50. Planning a dessert toast this month? Look past Brut.\n\nSource: Comité Champagne (champagne.fr).",
        "image": {"headline": "Extra Dry is sweeter than Brut",
                  "visual": {"kind": "bars", "title": "Max sugar, grams per litre", "items": [["Brut", 12], ["Extra Dry", 17], ["Sec", 32], ["Demi-sec", 50]], "unit": "g/L", "highlight": 1}},
        "hashtags": ["#DAASLuxury", "#Champagne"],
        "sources": [S("https://www.champagne.fr/en/about-champagne/how-champagne-is-made/dosage", "Comité Champagne (champagne.fr): Dosage",
                      "Brut nature: less than 3 grams of sugar per litre and no extra sugar added; Brut: less than 12 grams per litre; Extra dry: 12 to 17 g/L; Sec: 17 to 32 g/L; Demi-sec: 32 to 50 g/L; Doux: more than 50 grams per litre; dosage is cane sugar dissolved in wine (liqueur de dosage), roughly 1 cl per 75 cl bottle for a brut.",
                      "LUX-20261212-004")]},
    2: {"type": "poll",
        "text": "You pick our next label Short. Which luxury label should we decode?",
        "poll": {"options": ["Manuka honey UMF grades", "Swiss Made on a watch dial", "Real vs imitation Murano glass", "Truffle oil vs real truffle"]},
        "hashtags": ["#DAASLuxury", "#Luxury"], "sources": []},
    3: {"type": "quiz",
        "text": "How long must a wheel of Parmigiano Reggiano age, at minimum?",
        "quiz": {"options": ["3 months", "6 months", "12 months", "36 months"], "correct": 2,
                 "explanation": "The Consortium's minimum maturation is 12 months, and the cheese is made from only milk, salt and rennet. Most wheels on the market are 24 to 36 months old (Consorzio del Formaggio Parmigiano Reggiano)."},
        "hashtags": ["#DAASLuxury", "#Parmigiano"],
        "sources": [S("https://www.parmigianoreggiano.com/en-US/faq", "Consorzio del Formaggio Parmigiano Reggiano: FAQ",
                      "The minimum maturation time is 12 months; made of milk, salt and rennet only, with no additives and no preservatives; made only in Parma, Reggio Emilia, Modena, Bologna left of the Reno River and Mantua right of the Po; most Parmigiano Reggiano on the market is between 24 and 36 months old, with older cheeses from 40 to over 100 months.",
                      "LUX-20261212-005")]},
    5: {"type": "image",
        "text": "Since 2005, Italian law has set a minimum recipe for panettone.\n\nTo be sold as a native Italian panettone, it needs at least 20% candied fruit, at least 16% butter, and eggs with at least 4% yolk. Buying one as a gift? The ingredient list tells you more than the box.\n\nSource: Smithsonian Magazine.",
        "image": {"headline": "Panettone's legal minimums",
                  "visual": {"kind": "bars", "title": "Minimum share of the recipe", "items": [["Candied fruit", 20], ["Butter", 16], ["Egg yolk", 4]], "unit": "%", "highlight": 1}},
        "hashtags": ["#DAASLuxury", "#Panettone", "#Christmas"],
        "sources": [S("https://www.smithsonianmag.com/arts-culture/culinary-history-panettone-180971058/", "Smithsonian Magazine: A Culinary History of Panettone",
                      "Since 2005, Italian law has made panettone one of more than a hundred foods with a formal authentication process; a native Italian panettone must contain at least 20% candied fruit, at least 16% butter, and eggs with at least 4% yolk.",
                      "LUX-20261212-002")]},
    6: {"type": "text",
        "text": "A black label on Spanish Ibérico ham isn't decoration: it's a grade.\n\nBlack: pigs 100% Ibérico breed, fed on acorns. Red: acorn-fed, but not pure Ibérico. Green: raised in the countryside on grass and feed. White: raised on a farm on feed only. If the pig is not 100% Ibérico, the label must state its breed percentage, 75% or 50%.\n\nSource: Comunidad de Madrid, under Spain's Ibérico quality standard (Real Decreto 4/2014).\n\nEach Short decodes one premium label; subscribe if you want the next one before your holiday shopping.",
        "hashtags": ["#DAASLuxury", "#Iberico"],
        "sources": [S("https://comunidad.madrid/servicios/salud/productos-ibericos", "Comunidad de Madrid: Productos ibéricos",
                      "Label colors for ham and shoulder: black, pigs 100% Iberian breed fed on acorns; red, pigs raised on acorns but not purebred Iberian; green, pigs raised in the dehesa or countryside and fed grass and feed; white, pigs raised in a feedlot and fed only feed; if not 100% Iberian, the breed percentage must be stated: 75% (mother 100%, father 50%) or 50% (mother 100%, father 100% Duroc); cites Real Decreto 4/2014.",
                      "LUX-20261212-003")]},
    7: {"type": "quiz",
        "text": "What marbling score does a wagyu need to be graded A5?",
        "quiz": {"options": ["BMS 1 to 3", "BMS 4 to 6", "BMS 8 to 12", "Any score, if the yield grade is A"], "correct": 2,
                 "explanation": "On the Beef Marbling Standard, which runs 1 to 12, quality grade 5 starts at BMS 8 and runs to 12. The final quality grade is the lowest of four scores, not an average, so marbling alone can't earn an A5 (Crowd Cow)."},
        "hashtags": ["#DAASLuxury", "#Wagyu"],
        "sources": [S("https://www.crowdcow.com/cooking/breeds/wagyu-grading-a5", "Crowd Cow: A5 Wagyu Grading Explained",
                      "The letter is a yield grade (A above standard, B standard, C below); the quality grade runs 1 to 5 and is set by four sub-scores: marbling, meat color and brightness, firmness and texture, fat color and quality; the final grade is the lowest of the four, not an average; marbling is scored on the Beef Marbling Standard, BMS 1 to 12; A5 covers BMS 8 through 12.",
                      "LUX-20261212-001")]},
}

# ------------------------------------------------------------------------------------------------------------ TECH
TEC = {
    1: {"type": "image",
        "text": "Your power bank belongs in your carry-on, never a checked bag.\n\nThe FAA says spare lithium batteries and power banks ride in carry-on baggage only. The limit is 100 watt hours per battery; with airline approval, you may carry up to two spares of 101 to 160 Wh.\n\nSource: FAA PackSafe.",
        "image": {"headline": "Power banks: carry-on only",
                  "visual": {"kind": "checklist", "items": ["Spare batteries: carry-on only", "Up to 100 Wh per battery", "101-160 Wh: airline approval, two spares max"]}},
        "hashtags": ["#DAASTech", "#HolidayTravel", "#PowerBank"],
        "sources": [S("https://www.faa.gov/hazmat/packsafe/lithium-batteries", "FAA PackSafe: Lithium Batteries",
                      "Spare lithium batteries and power banks must be carried in carry-on baggage only; if a carry-on is checked at the gate, they must be removed and kept in the cabin; lithium ion batteries are limited to a rating of 100 watt hours (Wh) per battery; with airline approval, passengers may carry up to two spare larger lithium ion batteries (101-160 Wh).",
                      "TEC-20261212-001")]},
    2: {"type": "poll",
        "text": "You pick the next Short. Which new-gadget setting should we explain?",
        "poll": {"options": ["TV picture modes that matter", "Router security settings", "Phone backup before you switch", "Smart speaker privacy controls"]},
        "hashtags": ["#DAASTech", "#Gadgets"], "sources": []},
    3: {"type": "quiz",
        "text": "Got a drone as a gift? Above what weight must a recreational drone be registered with the FAA?",
        "quiz": {"options": ["100 grams", "250 grams", "1 kilogram", "5 kilograms"], "correct": 1,
                 "explanation": "The FAA requires registration of recreational aircraft weighing more than 0.55 pound (250 grams), and every registered aircraft must show its registration number on the outside (FAA)."},
        "hashtags": ["#DAASTech", "#Drones"],
        "sources": [S("https://www.faa.gov/faq/do-i-need-register-my-drone-and-if-so-how-do-i-register", "FAA FAQ: Do I need to register my drone and if so, how do I register?",
                      "Federal law requires all drones operated under 14 CFR Part 107 to be registered; the recreational exception requires registration of all aircraft weighing more than .55 pound (0.55 pound, 250 grams); all registered aircraft must have their registration number displayed on the exterior.",
                      "TEC-20261212-002")]},
    5: {"type": "image",
        "text": "The box of a certified Ultra High Speed HDMI cable carries a label you can scan.\n\nIt's a mandatory certification program for cables built for up to 48Gbps, introduced with HDMI 2.1, and the label can be checked with a standard QR code app. Certified cables are also tested for low EMI, so they're less likely to interfere with Wi-Fi.\n\nSource: HDMI Licensing Administrator.",
        "image": {"headline": "Scan the cable box first",
                  "visual": {"kind": "number", "value": "48Gbps", "label": "bandwidth an Ultra High Speed HDMI cable is certified for"}},
        "hashtags": ["#DAASTech", "#HDMI"],
        "sources": [S("https://www.hdmi.org/spec2sub/ultrahdmicables", "HDMI Licensing Administrator: Ultra High Speed HDMI Cable",
                      "The Ultra High Speed HDMI Cable is for system configurations supporting up to 48Gbps maximum bandwidth; it was introduced in the HDMI 2.1 Specification and entered the market in 2020; it is a mandatory certification program; certified cables must carry a Certification Label that can be scanned by standard QR code apps; cables are tested to ensure low EMI, reducing interference with wireless networks, Bluetooth devices and phones.",
                      "TEC-20261212-003")]},
    6: {"type": "text",
        "text": "That \"soap opera\" look on a new TV usually isn't the movie's fault.\n\nMost films are shot at 24 frames per second. Motion smoothing inserts extra images between the real frames, which gives the effect its name: the Soap Opera Effect. Every brand labels it differently: LG TruMotion, Samsung Auto Motion Plus, Sony MotionFlow, Vizio Smooth Motion Effect. Switch it off in picture settings and compare.\n\nSource: Digital Trends.\n\nNext week's Shorts keep decoding settings on new holiday gadgets; subscribe if you're setting one up.",
        "hashtags": ["#DAASTech", "#TVSettings"],
        "sources": [S("https://www.digitaltrends.com/home-theater/what-is-the-soap-opera-effect-in-tvs-and-how-to-turn-it-off/", "Digital Trends: What is the Soap Opera Effect?",
                      "Motion smoothing inserts images in between the actual 30 or 60 frames per second; most films are recorded at 24 frames per second; TVs moved from the native 60Hz refresh rate to 120Hz panels; hence the name, the Soap Opera Effect; LG calls it TruMotion, Samsung Auto Motion Plus, Sony MotionFlow, Vizio Smooth Motion Effect.",
                      "TEC-20261212-004")]},
    7: {"type": "quiz",
        "text": "How do noise-cancelling headphones make a plane's hum fade?",
        "quiz": {"options": ["They play a louder sound over it", "They create a matching wave 180° out of phase", "They block all sound with thicker foam", "They lower the volume of the whole cabin"], "correct": 1,
                 "explanation": "A microphone on the earcup picks up outside noise, and the headphones produce an opposing wave 180 degrees out of phase, known as destructive interference. It works best on lower frequencies like transport noise (BBC Science Focus)."},
        "hashtags": ["#DAASTech", "#Headphones"],
        "sources": [S("https://www.sciencefocus.com/science/how-do-noise-cancelling-headphones-cancel-sounds", "BBC Science Focus: How do noise-cancelling headphones cancel sounds?",
                      "A microphone on the earcup listens for external sound; the headphones create an opposing sound wave that mimics the noise, 180 degrees (180°) out of phase; this is known as destructive interference; it works best with lower frequencies, like transport noise.",
                      "TEC-20261209-001")]},
}

# --------------------------------------------------------------------------------------------- FINANCE (tier C)
FIN = {
    1: {"type": "image",
        "text": "HSA limits rise in 2027: $4,500 for self-only coverage, $9,000 for family.\n\nIf you're 55 or older, the $1,000 catch-up stays the same because it is set by statute. If you contribute through payroll, check your election before January.\n\nEducation only, not advice. Source: IRS Rev. Proc. 2026-24, via Journal of Accountancy.",
        "image": {"headline": "2027 HSA contribution limits",
                  "visual": {"kind": "bars", "title": "2027 limit, dollars", "items": [["Self-only", 4500], ["Family", 9000]], "highlight": 0}},
        "hashtags": ["#DAASFinance", "#HSA"],
        "sources": [S("https://www.journalofaccountancy.com/news/2026/jun/hsa-inflation-adjusted-maximum-contribution-amounts-for-2027-announced/",
                      "Journal of Accountancy: HSA inflation-adjusted maximum contribution amounts for 2027 announced (Rev. Proc. 2026-24)",
                      "IRS Rev. Proc. 2026-24: for 2027 the HSA limit is $4,500 for self-only coverage (up $100) and $9,000 for family coverage (up $250); the $1,000 catch-up for age 55 or older is unchanged because it is set by statute; HDHP minimum deductible $1,750 self-only, $3,500 family; out-of-pocket maximum $8,700 self-only, $17,400 family.",
                      "FIN-20261212-005")]},
    2: {"type": "poll",
        "text": "You pick the next year-end Short. Which money rule should we explain? Education only.",
        "poll": {"options": ["Required minimum distributions", "Tax-loss harvesting basics", "Roth vs traditional IRA", "FSA use-it-or-lose-it deadlines"]},
        "hashtags": ["#DAASFinance", "#YearEnd"], "sources": []},
    3: {"type": "quiz",
        "text": "What's the lifetime cap on moving leftover 529 money into a Roth IRA?",
        "quiz": {"options": ["$7,500", "$15,000", "$35,000", "There is no cap"], "correct": 2,
                 "explanation": "Up to $35,000 per beneficiary, over a lifetime. The 529 must have been open at least 15 years, money added in the last five years doesn't qualify, and each year is limited by the annual IRA limit. Education only (WA529, Washington State)."},
        "hashtags": ["#DAASFinance", "#529Plan"],
        "sources": [S("https://529.wa.gov/get/roth-ira", "WA529 (Washington State): Roth IRA",
                      "Current law allows a lifetime maximum (per beneficiary) of $35,000 to roll from a 529 to a Roth IRA; the 529 account must have been open for at least 15 years; only funds contributed more than five years (5 years) before the rollover, with their earnings, qualify; the annual limit is based on IRA contribution limits: for 2026, $7,500 under 50 and $8,600 at 50 or older.",
                      "FIN-20261212-003")]},
    5: {"type": "image",
        "text": "A 3.8% tax can reach investment income once income passes a fixed line.\n\nIt's the net investment income tax: 3.8% of the lesser of your net investment income or the amount your modified AGI exceeds $200,000 (single or head of household), $250,000 (married filing jointly) or $125,000 (married filing separately). Wages and unemployment compensation aren't included.\n\nEducation only. Source: IRS Topic no. 559.",
        "image": {"headline": "3.8% NIIT: where it starts",
                  "visual": {"kind": "bars", "title": "MAGI threshold, dollars", "items": [["Single / HOH", 200000], ["Joint", 250000], ["Separate", 125000]], "highlight": 0}},
        "hashtags": ["#DAASFinance", "#Taxes"],
        "sources": [S("https://www.irs.gov/taxtopics/tc559", "IRS Topic no. 559: Net investment income tax",
                      "The NIIT is 3.8% on the lesser of net investment income or the excess of MAGI over the threshold: $250,000 married filing jointly or qualifying surviving spouse, $125,000 married filing separately, $200,000 single or head of household; investment income includes interest, dividends, certain annuities, royalties, rents and net gains; it excludes wages, unemployment compensation and income from an active business.",
                      "FIN-20261212-004")]},
    6: {"type": "text",
        "text": "A Roth conversion is final: since 2018 it can never be undone.\n\nUnder the Tax Cuts and Jobs Act, starting January 1, 2018, a conversion from a traditional, SEP or SIMPLE IRA to a Roth IRA can't be recharacterized, and neither can amounts rolled over to a Roth from other retirement plans. If you're weighing a conversion this year, run the tax estimate first.\n\nEducation only, not advice. Source: IRS, Retirement plans FAQs regarding IRAs.\n\nOur next Shorts cover more year-end retirement rules; subscribe if you're reviewing yours before January.",
        "hashtags": ["#DAASFinance", "#RothIRA"],
        "sources": [S("https://www.irs.gov/retirement-plans/retirement-plans-faqs-regarding-iras", "IRS: Retirement plans FAQs regarding IRAs",
                      "Effective January 1, 2018, pursuant to the Tax Cuts and Jobs Act, a conversion from a traditional, SEP or SIMPLE IRA to a Roth IRA cannot be recharacterized; the new law also prohibits recharacterizing amounts rolled over to a Roth IRA from other retirement plans; a 2017 conversion could be recharacterized if done by October 15, 2018.",
                      "FIN-20261212-002")]},
    7: {"type": "quiz",
        "text": "For 2026, what's the most an employer can put into an employee's SEP-IRA?",
        "quiz": {"options": ["The lesser of 25% of pay or $72,000", "10% of pay, with no dollar cap", "A flat $7,500", "Whatever the employee chooses"], "correct": 0,
                 "explanation": "IRS rules cap employer contributions to an employee's SEP-IRA at the lesser of 25% of the employee's compensation or $72,000 for 2026. Education only (IRS)."},
        "hashtags": ["#DAASFinance", "#SelfEmployed"],
        "sources": [S("https://www.irs.gov/retirement-plans/plan-participant-employee/sep-contribution-limits-including-grandfathered-sarseps", "IRS: SEP contribution limits (including grandfathered SARSEPs)",
                      "Contributions an employer can make to an employee's SEP-IRA cannot exceed the lesser of 25% of the employee's compensation, or $72,000 for 2026.",
                      "FIN-20261212-001")]},
}

# -------------------------------------------------------------------------------------------------------- BUSINESS
BIZ = {
    1: {"type": "image",
        "text": "Employers pay a 6% federal unemployment tax on each worker's first $7,000 of wages.\n\nThat's FUTA, filed on Form 940. Pay your state unemployment tax and you may get a credit of up to 5.4%, leaving 0.6%. Form 940 is due January 31, or February 10 if you deposited all FUTA tax when due.\n\nSource: IRS Topic no. 759.",
        "image": {"headline": "FUTA: 6% minus credit = 0.6%",
                  "visual": {"kind": "formula", "lines": ["6.0% FUTA rate", "- 5.4% maximum state credit", "= 0.6% on the first $7,000"]}},
        "computed": [{"expr": "6.0-5.4", "states": 0.6}],
        "hashtags": ["#DAASBusiness", "#Payroll", "#SmallBusiness"],
        "sources": [S("https://www.irs.gov/taxtopics/tc759", "IRS Topic no. 759: Form 940, Employer's Annual Federal Unemployment (FUTA) Tax Return",
                      "The FUTA tax rate is 6.0%; it applies to the first $7,000 paid to each employee as wages during the year; employers may receive a credit of up to 5.4% of FUTA taxable wages; with the maximum 5.4% credit the rate after credit is 0.6%; file if you paid wages of $1,500 or more in any calendar quarter or had employees in 20 or more different weeks; Form 940 is due January 31, or February 10 if all FUTA tax was deposited when due.",
                      "BIZ-20261212-003")]},
    2: {"type": "poll",
        "text": "Year-end is close. Which small-business task are you finishing first?",
        "poll": {"options": ["Sending Forms W-2 and 1099", "Counting year-end inventory", "Reviewing deductible expenses", "Planning next year's budget"]},
        "hashtags": ["#DAASBusiness", "#SmallBusiness"], "sources": []},
    3: {"type": "quiz",
        "text": "When are Forms W-2 due to employees and to the Social Security Administration?",
        "quiz": {"options": ["January 31 for both", "January 31 to employees, March 31 to SSA", "February 15 for both", "April 15 for both"], "correct": 0,
                 "explanation": "January 31 is the deadline for both: distributing W-2s to employees and filing them with SSA. If it falls on a Saturday, Sunday or legal holiday, the filing deadline moves to the next business day (Social Security Administration)."},
        "hashtags": ["#DAASBusiness", "#Payroll"],
        "sources": [S("https://www.ssa.gov/employer/filingDeadlines.htm", "Social Security Administration: Deadline Dates to File W-2s",
                      "January 31st is the deadline to file W-2s using Business Services Online or to submit paper Form W-2; if this date falls on a Saturday, Sunday, or legal holiday, the deadline will be the next business day; January 31st is the deadline to distribute Forms W-2 to employee(s).",
                      "BIZ-20261212-002")]},
    5: {"type": "image",
        "text": "Payment apps don't send a Form 1099-K to every seller.\n\nApps and marketplaces must report when payments for goods or services exceed $20,000 and there are more than 200 transactions, after the One, Big, Beautiful Bill reinstated the earlier threshold. Payment card transactions have no threshold at all.\n\nSource: IRS, Form 1099-K FAQs.",
        "image": {"headline": "Form 1099-K: who gets one",
                  "visual": {"kind": "compare", "left": {"title": "Payment apps", "points": ["over $20,000", "and over 200 transactions"]},
                             "right": {"title": "Card payments", "points": ["no threshold"]}}},
        "hashtags": ["#DAASBusiness", "#Form1099K"],
        "sources": [S("https://www.irs.gov/newsroom/form-1099-k-faqs-general-information", "IRS: Form 1099-K FAQs, General information",
                      "Form 1099-K: a third party settlement organization must report when total gross payments for goods or services to a payee exceed $20,000 and there are more than 200 transactions; the One, Big, Beautiful Bill retroactively reinstated the reporting threshold in effect before the American Rescue Plan Act of 2021; there is no threshold amount for payment card transactions.",
                      "BIZ-20261212-004")]},
    6: {"type": "text",
        "text": "Holiday client lunches are usually only 50% deductible.\n\nThe temporary 100% deduction for restaurant meals covered only the 2021 and 2022 tax years. For 2023 it was no longer in effect, so the general 50% limit for business meals applies again. Keep the itemized receipt.\n\nSource: University of Illinois Tax School.\n\nMore year-end deduction rules are queued for next week's Shorts; subscribe if you run a small business.",
        "hashtags": ["#DAASBusiness", "#TaxDeductions"],
        "sources": [S("https://taxschool.illinois.edu/post/basic-principles-for-meals-deduction/", "University of Illinois Tax School: Basic Principles for Meals Deduction",
                      "Taxpayers are generally subject to a 50% deduction limit for business meals; Congress temporarily allowed taxpayers to deduct 100% of business meals purchased from a qualified restaurant for the 2021 and 2022 tax years; for the 2023 tax year, this provision is no longer in effect.",
                      "BIZ-20261212-001")]},
    7: {"type": "quiz",
        "text": "A client asks for your W-9 and you never send it. What can happen to your payments?",
        "quiz": {"options": ["Nothing until year-end", "They may withhold 24% of what they pay you", "The contract is automatically void", "Only the client is fined"], "correct": 1,
                 "explanation": "If a payee doesn't furnish a TIN, the payer must backup withhold 24% of reportable payments until the cause is fixed. Other triggers include an IRS notice that the TIN is incorrect (IRS, Instructions for the Requester of Form W-9)."},
        "hashtags": ["#DAASBusiness", "#Freelance"],
        "sources": [S("https://www.irs.gov/instructions/iw9", "IRS: Instructions for the Requester of Form W-9",
                      "Form W-9 collects the payee's correct name and TIN; the backup withholding rate is 24% for reportable payments; a payer must backup withhold when the payee does not furnish a TIN, the IRS notifies the payer that the TIN is incorrect, the payee was notified of underreporting of interest or dividends, or the payee fails to certify they are not subject to backup withholding; it continues until the cause is remedied.",
                      "BIZ-20261212-005")]},
}

# --------------------------------------------------------------------------------------- MONEY SYSTEMS (tier C)
MON = {
    1: {"type": "image",
        "text": "Deposit a holiday check, and the first $275 should be available the next business day.\n\nThat's the Regulation CC minimum for most deposits. Cash, U.S. Treasury checks, cashier's checks and checks drawn on your own bank, deposited in person, are due the next business day in full. Other local checks generally by the second business day.\n\nEducation only. Source: Federal Reserve, A Guide to Regulation CC Compliance.",
        "image": {"headline": "Check holds: the $275 rule",
                  "visual": {"kind": "checklist", "items": ["Next business day: the first $275", "Next business day in full: cash and official checks, in person", "Second business day: other local checks"]}},
        "hashtags": ["#TheMoneySystems", "#Banking"],
        "sources": [S("https://www.federalreserve.gov/supervisionreg/guide-regulation-cc-compliance.htm", "Federal Reserve: A Guide to Regulation CC Compliance",
                      "Cash, U.S. Treasury checks, cashier's, certified or teller's checks and on-us checks deposited in person must be made available on the first business day following the banking day of deposit; the EFA Act requires the first $275 of a deposit not already subject to next-day availability to be available by the first business day; funds from local checks must be made available by the second business day.",
                      "MON-20261212-001")]},
    2: {"type": "poll",
        "text": "You choose the next money Short. Which holiday-season rule should we break down? Education only.",
        "poll": {"options": ["Gift card fees and expiration", "Holiday returns without a receipt", "Price adjustments after a sale", "Disputes for gifts that never arrived"]},
        "hashtags": ["#TheMoneySystems", "#ConsumerRights"], "sources": []},
    3: {"type": "quiz",
        "text": "You stop payment on a check by phone and never confirm it in writing. How long does it last?",
        "quiz": {"options": ["24 hours", "14 calendar days", "Six months", "Until you cancel it"], "correct": 1,
                 "explanation": "An oral stop payment order that isn't confirmed in writing lapses after 14 calendar days. A written order often lasts six months and can be renewed for another six. Education only (OCC, HelpWithMyBank.gov)."},
        "hashtags": ["#TheMoneySystems", "#Banking"],
        "sources": [S("https://www.helpwithmybank.gov/help-topics/bank-accounts/stop-payment-orders/stop-payment-check.html", "OCC HelpWithMyBank.gov: Can the bank pay a check after I place a stop payment on it?",
                      "An oral stop payment order not confirmed in writing lapses after 14 calendar days; a written stop payment order often expires after six months and can be renewed for another six months.",
                      "MON-20261212-003")]},
    5: {"type": "image",
        "text": "Rate shopping for a mortgage or car loan can count as just one inquiry.\n\nThe CFPB says inquiries within 14 to 45 days of each other for the same type of loan are treated as no more than a single inquiry, and one inquiry has little impact on your score. Shopping beyond 45 days, or across loan types, generally counts as several.\n\nEducation only. Source: CFPB.",
        "image": {"headline": "Rate shopping: the 45-day window",
                  "visual": {"kind": "compare", "left": {"title": "Within 14 to 45 days", "points": ["same loan type", "counts as one inquiry"]},
                             "right": {"title": "Beyond 45 days", "points": ["or two loan types", "counts as several"]}}},
        "hashtags": ["#TheMoneySystems", "#CreditScore"],
        "sources": [S("https://www.consumerfinance.gov/ask-cfpb/what-kind-of-credit-inquiry-has-no-effect-on-my-credit-score-en-321/", "CFPB: What kind of credit inquiry has no effect on my credit score?",
                      "Credit inquiries within 14 to 45 days of each other for the same type of loan are treated as no more than a single inquiry; a single credit inquiry from a lender will have little impact on your credit score; comparison shopping beyond 45 days, or for two different loan types, generally counts as multiple inquiries.",
                      "MON-20261212-002")]},
    6: {"type": "text",
        "text": "Sending money on a payment app is like handing over cash.\n\nThe FTC says it's very hard to get back, so make sure you know who you're paying. Your bank will never contact you to tell you to transfer money, and anyone who insists you pay only by gift card, cryptocurrency, payment app or wire transfer is a red flag.\n\nEducation only. Source: FTC.\n\nEach Short covers one money rule that protects you; subscribe if you're sending gifts by app this month.",
        "hashtags": ["#TheMoneySystems", "#ScamAlert"],
        "sources": [S("https://consumer.ftc.gov/consumer-alerts/2023/08/do-you-use-payment-apps-venmo-cashapp-or-zelle-read", "FTC Consumer Alert: Do you use payment apps like Venmo, CashApp, or Zelle? Read this",
                      "Sending money through a payment app is like sending cash, it's very hard to get it back; make sure you know who you're sending money to; your bank will never contact you to tell you to transfer money or ask for passcodes; don't pay anyone who insists you can only pay with a gift card, cryptocurrency, a payment app or a wire transfer.",
                      "MON-20261212-006")]},
    7: {"type": "quiz",
        "text": "In California, a store posts no refund policy at all. How long do you have to return an item for a full refund?",
        "quiz": {"options": ["7 days", "14 days", "30 days", "90 days"], "correct": 2,
                 "explanation": "Under California Civil Code section 1723, if a store doesn't clearly post its limited or no-return policy, you can return an item with proof of purchase for a full refund within 30 days. Perishables and final-sale items are excluded. Education only (California Attorney General)."},
        "hashtags": ["#TheMoneySystems", "#HolidayReturns"],
        "sources": [S("https://oag.ca.gov/consumers/general/refunds", "California Attorney General: Refund Policies",
                      "Retailers that won't give a full refund or exchange within seven days (7 days) with a receipt must clearly display their policy; if a store violates Civil Code section 1723 by not displaying it, you can return the item with proof of purchase for a full refund within 30 days; the requirement does not apply to perishable items or items marked as final sale.",
                      "MON-20261212-005")]},
}

# ----------------------------------------------------------------------------------------------------------- FACTS
FAC = {
    1: {"type": "image",
        "text": "Heating winter air can drop its humidity from 57% to just 7%.\n\nThe air holds the same moisture, but warmed from -16 °C to 20 °C its relative humidity collapses, far drier than the Mojave Desert's 28% average. Dry air lets charge build up on you, hence the doorknob zaps. A humidifier helps, or touch a key to metal first.\n\nSource: McGill Office for Science and Society.",
        "image": {"headline": "Why winter brings more zaps",
                  "visual": {"kind": "bars", "title": "Relative humidity, %", "items": [["Outdoor air", 57], ["Same air, heated", 7], ["Mojave average", 28]], "unit": "%", "highlight": 1}},
        "hashtags": ["#DAASFacts", "#Science", "#Winter"],
        "sources": [S("https://www.mcgill.ca/oss/article/environment-general-science/how-can-i-stop-getting-static-shocks", "McGill Office for Science and Society: How can I stop getting static shocks?",
                      "The number one factor in static zaps is humidity; a relative humidity of 57% at -16 C becomes only 7% at 20 C; the average relative humidity of the Mojave Desert is 28%; run a humidifier, or touch a metal object like a coin or key to something metal first.",
                      "FAC-20261212-005")]},
    2: {"type": "poll",
        "text": "Next week's science Short is your call. Which winter mystery should we explain?",
        "poll": {"options": ["Why frost grows feathery patterns", "Why ice is so slippery", "Why lakes freeze from the top down", "Why cold drains phone batteries"]},
        "hashtags": ["#DAASFacts", "#Winter"], "sources": []},
    3: {"type": "quiz",
        "text": "Why do cranberries float when growers flood the bogs?",
        "quiz": {"options": ["They're hollow in the middle", "They have pockets of air inside", "They're coated in wax", "The water is salted"], "correct": 1,
                 "explanation": "Cranberries have pockets of air inside the fruit. Growers flood the bogs, water reels stir the berries loose so they float, and booms round them up. More than 90% of the crop is wet harvested (Massachusetts Cranberries)."},
        "hashtags": ["#DAASFacts", "#Cranberries"],
        "sources": [S("https://www.cranberries.org/fall", "Massachusetts Cranberries: How Cranberries Grow, Fall",
                      "Cranberries have pockets of air inside the fruit; bogs are flooded and water reels nicknamed egg-beaters stir the water so berries float to the surface; booms round up the berries; more than 90% of the crop is wet harvested; dry-harvested fruit is graded on color and ability to bounce.",
                      "FAC-20261212-001")]},
    5: {"type": "image",
        "text": "A pound of road salt melts about 46 pounds of ice at 30°F, but only about 9 at 20°F.\n\nAt +1°F it's about 4 pounds. Salt keeps working down to -6°F, its eutectic temperature, yet road crews treat roughly 15°F as the practical limit.\n\nSource: Cargill.",
        "image": {"headline": "Why salt slows in deep cold",
                  "visual": {"kind": "bars", "title": "Pounds of ice melted per pound of salt", "items": [["At 30°F", 46], ["At 20°F", 9], ["At 1°F", 4]], "unit": "lb", "highlight": 0}},
        "hashtags": ["#DAASFacts", "#Chemistry", "#Winter"],
        "sources": [S("https://www.cargill.com/at-what-temperature-does-rock-salt-stop-working", "Cargill: At What Temperature Does Rock Salt Stop Working?",
                      "Salt melts ice down to its eutectic temperature of -6 F; its practical working temperature is generally considered above 15 F or even 20 F; at 30 F, 1 pound of salt melts about 46 pounds of ice; at 20 F, about 9 pounds; at +1 F, about 4 pounds.",
                      "FAC-20261212-006")]},
    6: {"type": "text",
        "text": "Evergreens do drop needles, just not all at once.\n\nMichigan State University Extension notes that conifers lose their older, more worn-out needles each fall, while larch and tamarack drop every needle. Needles have proportionately less surface area than leaves and better barriers against water loss, which matters when frozen roots can't replace water.\n\nSource: MSU Extension.\n\nMore winter science Shorts run through the solstice; subscribe if you want the next one.",
        "hashtags": ["#DAASFacts", "#Nature"],
        "sources": [S("https://www.canr.msu.edu/news/how_do_trees_survive_in_the_winter", "Michigan State University Extension: How do trees survive in the winter?",
                      "All conifers lose older, more worn-out needles each fall, and tamarack and larch drop all their needles; conifers photosynthesize all year as conditions permit; needles have proportionately less surface area than leaves and better water-loss control barriers; if roots can't replace water lost through needles, tissues die (winter burn).",
                      "FAC-20261212-003")]},
    7: {"type": "quiz",
        "text": "Why does a tongue stick to a frozen metal pole?",
        "quiz": {"options": ["Cold metal is magnetic", "Metal pulls heat fast, so moisture freezes", "Frost on metal acts like glue", "Static electricity holds it"], "correct": 1,
                 "explanation": "Metal conducts heat much better than your tongue, up to 400 times, a Cornell chemist told Live Science, so moisture freezes into tiny pores on both surfaces. Pulling tears skin; warm water poured where they meet should free it."},
        "hashtags": ["#DAASFacts", "#Physics"],
        "sources": [S("https://www.livescience.com/32237-will-your-tongue-really-stick-to-a-frozen-flagpole.html", "Live Science: Will Your Tongue Really Stick to a Frozen Flagpole?",
                      "Cornell chemist Frank DiSalvo: the metal is a much better conductor than your tongue (up to 400 times more powerful) and takes heat faster than the body can replenish it; water freezes in tiny pores and surface irregularities on the tongue and the pole; pulling removes a piece of tongue; pour warm water where the tongue meets the pole and it should come free.",
                      "FAC-20261212-004")]},
}

CHANNELS = [("DAAS-LUXURY", "LUX", LUX), ("DAAS-TECH", "TEC", TEC), ("DAAS-FINANCE", "FIN", FIN),
            ("DAAS-BUSINESS", "BIZ", BIZ), ("MONEY-SYSTEMS", "MON", MON), ("DAAS-FACTS", "FAC", FAC)]


def pack(channel, prefix, posts):
    plan = PLAN["channels"][channel]
    promos = {p["post_id"]: p for p in plan["auto_promos"]}
    out = {"schema": 1, "channel_key": channel, "week": WEEK, "status": "PREPARED_NOT_SCHEDULED", "posts": []}
    for i, slot in enumerate(plan["slots"], 1):
        pid = slot["post_id"]
        assert pid == f"{prefix}-P-2026W51-{i:02d}", pid
        if pid in promos:
            out["posts"].append(promos[pid])                      # planner auto_promo, unchanged
            continue
        body = posts[i]
        assert body["type"] == slot["type"], (pid, body["type"], slot["type"])
        out["posts"].append({"post_id": pid, "day": slot["day"], "time_local": slot["time_local"], **body})
    d = HERE / channel
    d.mkdir(exist_ok=True)
    (d / "pack.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


for ch, pre, posts in CHANNELS:
    pack(ch, pre, posts)
print("6 packs written")
