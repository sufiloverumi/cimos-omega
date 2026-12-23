"""Batch 43 (2026-12-12) sources: next_script_batch from the render_request plan (BIZ 3, FAC 2, FIN 2, MON 2, LUX 1, TEC 1;
11 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 13/24. Every source was fetched on 2026-12-12
(UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched page, and
no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: one loop ending in each multi-script
channel, plus Luxury.
Run: python3 omega-one/batch-43-2026-12-12/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-12"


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


IRS_W9 = s("https://irs.gov/instructions/iw9", "IRS: Instructions for the Requester of Form W-9 (Rev. 03/2024)",
           "Form W-9 (or an acceptable substitute) is used by persons required to file information returns with the IRS to get the payee's correct name and TIN; the backup withholding rate is 24% for reportable payments; a payor must deduct, withhold, and deposit with IRS 24% of reportable payments made to that payee until the cause of the backup withholding is remedied; causes: a payee fails to furnish a taxpayer identification number (TIN); IRS provides notification that a payee's TIN is incorrect; notified payee underreporting of interest or dividends; payee failure to certify that the payee is not subject to backup withholding; if you don't collect backup withholding from affected payees as required, you may become liable for any uncollected amount.")
IRS_BW = s("https://www.irs.gov/newsroom/heres-what-taxpayers-should-know-about-backup-withholding", "IRS Tax Tip 2021-156: Here's what taxpayers should know about backup withholding",
           "The current percentage is 24 percent; payments that may be subject to backup withholding include commissions, fees or other payments for work done as an independent contractor, dividends, interest payments, royalty payments, rents, profits or other gains, attorneys fees, and payment card and third-party network transactions; applies if a payee has not provided a TIN or provided an obviously invalid TIN, or the IRS notified the payer that the TIN does not match IRS records.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 5, "title": "Backup Withholding: Why Payers Keep 24% Without a W-9",
  "title_candidates": ["Backup Withholding: Why Payers Keep 24% Without a W-9",
                       "Backup Withholding and the Form W-9 Explained",
                       "What Backup Withholding Means for Freelancers"],
  "script": "Payers must withhold 24% of what they owe you if you skip one form. It's called backup withholding, and the form is the W-9, which collects your correct name and taxpayer identification number. A payer must hold back 24% of reportable payments in four cases: you don't furnish a TIN, the IRS says your TIN is incorrect, the IRS flags underreported interest or dividends, or you fail to certify you're not subject to it. It can hit contractor fees, interest, dividends, royalties, rents and payment card transactions. Payers who skip it may owe the uncollected amount themselves, and it continues until the cause is fixed. So when a client asks for your W-9, send it, or 24% of what they owe you gets withheld. Follow DAAS Business for tax forms that protect your cash flow.",
  "scenes": [sc("Skip one form, lose 24%", "hook number", num("24%", "backup withholding rate")),
             sc("The form: W-9", "what", ck("Your correct name", "Your taxpayer ID number")),
             sc("Four triggers", "causes", ck("No TIN furnished", "IRS says TIN is incorrect", "Underreported interest or dividends", "No certification")),
             sc("Payments it can hit", "scope", ck("Contractor fees", "Interest and dividends", "Royalties and rents", "Card transactions")),
             sc("Payers can owe it too", "payer", cmp("Payer withholds", "deposits 24% with IRS", "Payer skips it", "may owe the amount")),
             sc("Until the cause is fixed", "duration", fl("Trigger", "24% withheld", "Cause fixed", "Withholding stops")),
             sc("Send your W-9", "takeaway", fl("Client asks", "Send W-9", "Paid in full"))],
  "sources": [IRS_W9, IRS_BW],
  "primary_query": "backup withholding", "hashtags": ["#DAASBusiness", "#Freelance", "#SmallBusinessTaxes", "#Shorts"],
  "tags": ["backup withholding", "form w-9", "24 percent withholding", "taxpayer identification number", "freelancer taxes"],
  "description": "Backup withholding: payers must withhold 24% of reportable payments when a payee doesn't furnish a correct TIN on Form W-9, the IRS flags the TIN, or the payee fails to certify. Which payments it hits and why payers can owe it. Sources: IRS Form W-9 requester instructions; IRS Tax Tip 2021-156. Question for you: has a client ever asked you for a W-9 in December?",
  "factors": [80, 72, 72, 76, 84, 70, 86], "rationale": "Year-end is when clients collect W-9s before January 1099s; most Shorts treat the W-9 as paperwork and never mention the 24% consequence or the four IRS triggers.",
  "hypothesis": "A number hook (the measured winner) with a number title and a loop ending lifts average percentage viewed on Business."},
 {"n": 6, "title": "Section 179 Deduction: Is Buying Equipment by Dec 31 Enough?",
  "title_candidates": ["Section 179 Deduction: Is Buying Equipment by Dec 31 Enough?",
                       "Section 179 and the Placed in Service Rule",
                       "Section 179 Deduction Rules for Year End Equipment"],
  "script": "Buying equipment before December 31 isn't enough for a Section 179 deduction. The property must be placed in service during the tax year, not simply purchased. For 2026, the maximum Section 179 deduction is $2,560,000, and the phase-out begins at $4,090,000 of equipment purchases. Those limits trace to the One Big Beautiful Bill, which doubled the cap to $2.5 million with a $4 million threshold, adjusted for inflation. Two more limits apply. The deduction can't exceed your taxable income from an active business. And business use must be more than 50%; at 50% or less, the write-off isn't allowed. Separately, 100% bonus depreciation returned for property acquired and placed in service after January 19, 2025. Is your new machine actually set up and running yet? Follow DAAS Business for year-end tax rules.",
  "scenes": [sc("Buying isn't enough for Section 179", "hook contrast", cmp("Purchased", "not enough", "Placed in service", "qualifies")),
             sc("Placed in service this tax year", "rule", fl("Buy", "Install and use", "Deduct")),
             sc("2026 limit: $2,560,000", "limit", bars("Section 179, 2026", [["Maximum deduction ($M)", 2.56], ["Phase-out starts ($M)", 4.09]], "$M", 0)),
             sc("Doubled by the 2025 law", "law", bars("Section 179 cap ($M)", [["After the law", 2.5], ["Phase-out threshold", 4.0]], "$M", 0)),
             sc("Capped by business income", "income", ck("Can't exceed taxable business income", "Income from an active business")),
             sc("Business use over 50%", "use", cmp("Over 50% business use", "eligible", "50% or less", "not allowed")),
             sc("Set up by December 31?", "takeaway", tl(("December 31", "equipment in service"), ("Tax return", "Section 179 claimed")))],
  "sources": [s("https://www.blockadvisors.com/resource-center/small-business-tax-prep/section-179-expensing/", "Block Advisors (Mar 6, 2026): Section 179 Deduction Guide 2026: Limits, Qualifications, and Examples",
                "The maximum deduction for 2026 (taxes filed in 2027) is $2,560,000 of expenditures; the beginning phaseout starts at $4,090,000; these amounts adjust for inflation each year; businesses must place eligible property into service, not simply purchase the property, during the tax year in question; the write-off is not allowed if business use is 50% or less; the amount of taxable income from an active trade or business limits the Section 179 tax deduction."),
              s("https://warrenaverett.com/insights/one-big-beautiful-bill-section-179-expensing/", "Warren Averett (Jul 31, 2025): The One Big Beautiful Bill Breakdown: Section 179",
                "The One Big Beautiful Bill doubles the maximum deduction to $2.5 million with a phase-out threshold of $4 million in equipment purchases; the increased limits apply to property placed in service in taxable years beginning after December 31, 2024; these limits will continue to be adjusted for inflation."),
              s("https://www.cpapracticeadvisor.com/2025/10/08/2025-tax-law-improves-incentives-for-business-property-obbba/170328/", "CPA Practice Advisor (Oct 8, 2025): New Tax Law Improves Incentives for Business Property",
                "The OBBBA boosts the annual Section 179 deduction limit to $2.5 million and the phase-out threshold jumps to $4 million, indexed for inflation beginning in 2026; the Section 179 deduction can't exceed a taxpayer's net taxable income from business activities; it reinstates 100% first-year bonus depreciation for qualified property acquired and placed in service after January 19, 2025.")],
  "primary_query": "section 179 deduction", "hashtags": ["#DAASBusiness", "#Section179", "#SmallBusinessTaxes", "#Shorts"],
  "tags": ["section 179 deduction", "section 179 2026", "placed in service", "equipment tax deduction", "bonus depreciation"],
  "description": "Section 179 deduction for 2026: up to $2,560,000, with the phase-out starting at $4,090,000, but only for equipment placed in service during the tax year, not just bought by December 31. Business income and over-50% business use limits too. Sources: Block Advisors; Warren Averett; CPA Practice Advisor. Question for you: is your year-end equipment already installed?",
  "factors": [82, 74, 72, 76, 84, 70, 86], "rationale": "December is peak 'buy equipment for the write-off' season; most Shorts say 'buy before December 31' and skip the placed-in-service rule, the 2026 limits and the 50% business-use test.",
  "hypothesis": "A contrast hook with a question title tests whether correcting a common year-end belief lifts stayed-to-watch on Business."},
 {"n": 7, "title": "Sales Tax Nexus Rules for Online Sellers After Wayfair",
  "title_candidates": ["Sales Tax Nexus Rules for Online Sellers After Wayfair",
                       "Sales Tax Nexus and Why Online Shops Collect It Across States",
                       "What Sales Tax Nexus Means for Online Sellers"],
  "script": "Selling online can create a sales tax duty in states you've never visited, and missing it is a costly risk. On June 21, 2018, the Supreme Court decided South Dakota v. Wayfair. It ended the physical presence requirement the Court had reexamined in Quill in 1992. South Dakota's law reached sellers that deliver more than $100,000 of goods or services into the state, or engage in 200 or more separate transactions there. Since then, many states have adopted similar or higher thresholds. The test counts sales delivered into a state, not where your business is based. That's why a strong holiday season can carry a small shop over a line it didn't know existed. Track sales by state every month, and check each state's threshold before you cross it. Follow DAAS Business for tax rules in plain English.",
  "scenes": [sc("Sales tax in states you've never visited", "hook stakes", cmp("Where you're based", "one state", "Where you sell", "many states")),
             sc("Wayfair: June 21, 2018", "case", tl(("1992", "Quill physical presence rule"), ("2018", "Wayfair ends it"))),
             sc("No office required", "rule", cmp("Before 2018", "physical presence", "After Wayfair", "economic nexus")),
             sc("South Dakota's thresholds", "threshold", ck("More than $100,000 delivered into the state", "Or 200+ separate transactions")),
             sc("Many states followed", "spread", fl("South Dakota", "Similar thresholds", "Higher thresholds")),
             sc("Sales delivered into the state count", "test", fl("Customer's state", "Your sales there", "Threshold check")),
             sc("Track sales by state monthly", "takeaway", ck("Sales by state", "Each state's threshold", "Check before you cross it"))],
  "sources": [s("https://law.justia.com/cases/federal/us/585/17-494", "Justia: South Dakota v. Wayfair, Inc., 585 U.S. ___ (2018), No. 17-494",
                "Decided June 21, 2018; Justice Kennedy delivered the opinion of the Court; the South Dakota Act applies to sellers that deliver more than $100,000 of goods or services into the State or engage in 200 or more separate transactions for the delivery of goods or services into the State; in 1992, the Court reexamined the physical presence rule in Quill."),
              s("https://www.minneapolisfed.org/article/2019/the-wayfair-decision-what-is-it-and-why-south-dakota", "Federal Reserve Bank of Minneapolis (Dec 19, 2019): The Wayfair decision: What is it, and why South Dakota?",
                "A landmark case decided by the U.S. Supreme Court in June 2018 requiring all but the smallest remote sellers to pay state and local sales taxes; it overturned the precedent set in Quill Corp. v. North Dakota; South Dakota's thresholds are $100,000 in gross sales in a year or 200 transactions; many other states have arrived at similar thresholds."),
              s("https://tax.thomsonreuters.com/blog/nexus-considerations-in-a-post-wayfair-world/", "Thomson Reuters Checkpoint: Nexus Considerations in a Post Wayfair World",
                "Wayfair eradicated the decades-old physical presence requirement for sales and use tax nexus; South Dakota's test: gross revenue from sales delivered into the state exceeding $100,000, or 200 or more separate transactions; a number of states adopted laws with sales thresholds similar to or exceeding South Dakota's.")],
  "primary_query": "sales tax nexus", "hashtags": ["#DAASBusiness", "#SalesTax", "#Ecommerce", "#Shorts"],
  "tags": ["sales tax nexus", "economic nexus", "south dakota v wayfair", "online seller sales tax", "remote seller rules"],
  "description": "Sales tax nexus after South Dakota v. Wayfair (June 21, 2018): a state can require remote sellers to collect sales tax with no physical presence. South Dakota's test was more than $100,000 delivered into the state or 200+ transactions, and many states followed. Sources: Justia (Supreme Court opinion); Minneapolis Fed; Thomson Reuters. Question for you: do you track your sales by state?",
  "factors": [80, 72, 74, 76, 82, 72, 86], "rationale": "Holiday order spikes push small online shops past state thresholds; competitor Shorts name 'nexus' without the case, the date or the exact South Dakota test.",
  "hypothesis": "A stakes hook with a descriptive title (the measured winner) and a payoff ending tests stayed-to-watch on Business."}],
"DAAS-FACTS": [
 {"n": 5, "title": "Why Static Shocks Get Worse in Winter Homes",
  "title_candidates": ["Why Static Shocks Get Worse in Winter Homes",
                       "Static Shocks in Winter and the Humidity Behind Them",
                       "What Causes More Static Shocks in Cold Weather"],
  "script": "Cold air at 57% humidity can drop to just 7% once it's heated to room temperature. That's why winter brings more static shocks. Colder air holds less moisture, and heating it adds none. In humid weather, surfaces carry a thin film of water that lets charge leak away. When indoor humidity falls, that conducting film disappears, so charge builds up on you as you move around. Touch a doorknob and it jumps across as a tiny spark, at surprisingly high voltages, thousands of volts. For comparison, the Mojave Desert averages 28% relative humidity, far more than that heated room. Two fixes help: run a humidifier, or carry a key or coin and touch it to metal first, so the spark leaves through the metal. Follow DAAS Facts for the science of everyday winter.",
  "scenes": [sc("57% outside, 7% inside", "hook number", bars("Relative humidity", [["Cold outdoor air", 57], ["Same air heated", 7]], "%", 1)),
             sc("Cold air holds less water", "cause", fl("Cold air", "Little moisture", "Heated indoors", "Very dry")),
             sc("A thin water film leaks charge", "humid", cmp("Humid day", "water film drains charge", "Dry day", "charge builds up")),
             sc("Charge builds as you move", "build", fl("Walk", "Charge builds", "No film to drain it")),
             sc("Thousands of volts, tiny spark", "spark", num("1000s", "volts in a static spark")),
             sc("Drier than the Mojave", "compare", bars("Relative humidity", [["Mojave average", 28], ["Heated winter room", 7]], "%", 1)),
             sc("Humidifier, or touch with a key", "takeaway", ck("Run a humidifier", "Touch metal with a key or coin"))],
  "sources": [s("https://www.mcgill.ca/oss/article/environment-general-science/how-can-i-stop-getting-static-shocks", "McGill Office for Science and Society (Feb 20, 2020): How can I stop getting static shocks?",
                "The number one factor influencing how many zaps you get is humidity; what was a relative humidity of 57% at -16 C becomes a relative humidity of only 7% at 20 C; the average relative humidity of the Mojave Desert is 28%; run a humidifier; carry a metal object like a coin, key or paper clip and touch it to something metal in your house."),
              s("https://www.pa.uky.edu/sciworks/THE/heat/static.htm", "University of Kentucky Physics & Astronomy: Why do static shocks happen in the winter?",
                "Solid surfaces attract water, and in high humidity actually have a thin film of water covering their surfaces; when the humidity inside is low, the conducting film does not occur, and we start getting static shocks; the amount of water the air can hold depends strongly on the temperature, so the air inside your house is likely to be very dry in the winter; the voltages can be surprisingly high, thousands of volts."),
              s("https://www.foxweather.com/learn/when-sparks-fly-how-static-electricity-can-be-a-shock-to-your-system", "FOX Weather (Aug 23, 2021): When sparks fly: How static electricity can be a shock to your system",
                "Water vapor acts as its own conductor, and moist air will help neutralize any static buildup; the zaps are more prevalent on dry, low humidity days; colder air holds less moisture than warmer air.")],
  "primary_query": "static shock in winter", "hashtags": ["#DAASFacts", "#Science", "#Winter", "#Shorts"],
  "tags": ["static shock in winter", "why static shocks", "static electricity", "dry winter air", "humidity and static"],
  "description": "Static shocks in winter: cold air at 57% relative humidity can fall to 7% once heated indoors, drier than the Mojave Desert's 28% average, so the thin water film that drains charge disappears. Two fixes that work. Sources: McGill Office for Science and Society; University of Kentucky; FOX Weather. Question for you: which doorknob zaps you most?",
  "factors": [82, 76, 74, 74, 82, 72, 86], "rationale": "Peak heating season starts now; most static Shorts say 'dry air' and stop. Ours gives the measured 57% to 7% drop, the water-film mechanism and the Mojave comparison.",
  "hypothesis": "A number hook (the measured winner) with a descriptive title (the measured winner) lifts average percentage viewed on Facts."},
 {"n": 6, "title": "Road Salt Below 15 Degrees: Why It Barely Melts Ice",
  "title_candidates": ["Road Salt Below 15 Degrees: Why It Barely Melts Ice",
                       "Road Salt in Extreme Cold and Why It Slows Down",
                       "How Cold Is Too Cold for Road Salt?"],
  "script": "Road salt doesn't stop working at freezing; it slows to a crawl below 15 degrees Fahrenheit. Salt melts ice by lowering the freezing point of water, making brine. At 30 degrees, one pound of salt melts about 46 pounds of ice. At 20 degrees, that same pound melts only about nine pounds. Near one degree, about four. Melting also slows, so highway crews treat 15 to 20 degrees as the practical limit. Below minus six, salt's eutectic temperature, it won't melt ice at all. Other deicers go colder: magnesium chloride is practical to minus ten, calcium chloride to minus twenty. At home, a 12-ounce coffee mug holds about a pound of salt, enough for 250 square feet. That's why road salt slows to a crawl below 15 degrees. Follow DAAS Facts for winter science.",
  "scenes": [sc("Road salt slows below 15 degrees", "hook contrast", cmp("At freezing", "salt melts ice", "Below 15 F", "a crawl")),
             sc("Salt lowers the freezing point", "mechanism", fl("Salt", "Brine", "Lower freezing point", "Ice melts")),
             sc("One pound of salt melts...", "melt", bars("Pounds of ice melted per pound of salt", [["At 30 F", 46], ["At 20 F", 9], ["At 1 F", 4]], "lb", 0)),
             sc("Practical limit: 15 to 20 F", "limit", num("15-20 F", "practical limit for rock salt")),
             sc("Below minus 6 F: nothing", "eutectic", tl(("15 F", "slow"), ("-6 F", "no melting at all"))),
             sc("Colder options exist", "alternatives", bars("Lowest practical temperature (F)", [["Rock salt", 15], ["Magnesium chloride", -10], ["Calcium chloride", -20]], "F", 0)),
             sc("One mug covers 250 sq ft", "takeaway", num("250 sq ft", "per 12-oz mug of salt (about 1 lb)"))],
  "sources": [s("https://www.cargill.com/at-what-temperature-does-rock-salt-stop-working", "Cargill: At What Temperature Does Rock Salt Stop Working?",
                "Salt will melt ice all the way down to its eutectic temperature of -6 F; in the highway deicing world the practical working temperature of salt is generally considered to be above 15 F or even 20 F; at 30 F, 1 pound of salt will melt about 46 pounds of ice; at 20 F, 1 pound of salt will only melt about 9 pounds of ice; at +1 F, 1 pound of salt will only melt about 4 pounds of ice; the ice melting speed of rock salt becomes impractically slow at colder temperatures."),
              s("https://stormwater.pca.state.mn.us/How_salt_works_and_overview_of_deicing_chemicals", "Minnesota Pollution Control Agency, Minnesota Stormwater Manual: How salt works and overview of deicing chemicals",
                "Deicers work by lowering the freeze point of water; rock salt can melt to -6 F pavement temperatures but the colder the pavement the slower it works; the lowest practical melting temperature for dry rock salt is 15-degree pavement temperature; magnesium chloride's lowest practical melting pavement temperature is -10 F; calcium chloride's lowest practical melting pavement temperature is -20 F."),
              s("https://mnltap.umn.edu/node/24351", "Minnesota LTAP (University of Minnesota) Winter Salt Guide: Homeowners - Application Rates",
                "A 12-oz coffee mug holds about one pound of salt, enough for 250 square feet; applying more salt than needed does not melt ice faster."),
              s("https://mnltap.umn.edu/guides/smartwintersalt/homeowners/pavement/deicing-use", "Minnesota LTAP (University of Minnesota) Winter Salt Guide: Pavement Temperature and Deicer Use",
                "Rock salt is effective down to about 15 F and becomes practically ineffective below 15 F; below -6 F (the eutectic temperature), it will not work at all.")],
  "primary_query": "road salt temperature", "hashtags": ["#DAASFacts", "#Winter", "#Science", "#Shorts"],
  "tags": ["road salt temperature", "does salt work in extreme cold", "rock salt", "deicing", "eutectic temperature"],
  "description": "Road salt temperature limits: at 30 F one pound of salt melts about 46 pounds of ice, at 20 F about 9, and below 15 F it slows to a crawl; below -6 F it stops entirely. Colder deicers and how much salt your driveway needs. Sources: Cargill; Minnesota Pollution Control Agency; University of Minnesota LTAP. Question for you: does your town switch deicers in a deep freeze?",
  "factors": [80, 74, 74, 74, 82, 72, 86], "rationale": "First deep freezes of the season hit this week; most explainers stop at 'salt lowers the freezing point'. Ours gives the pounds-melted curve, the 15 F practical limit and the mug-per-250-square-feet rule.",
  "hypothesis": "A contrast hook with a number title and a loop ending tests stayed-to-watch on Facts."}],
"DAAS-FINANCE": [
 {"n": 5, "title": "HSA Limits 2027: $4,500 Alone vs $9,000 for Family",
  "title_candidates": ["HSA Contribution Limits for 2027 Explained",
                       "HSA Limits 2027: $4,500 Self-Only, $9,000 Family",
                       "HSA Contribution Rules for Next Year"],
  "script": "In 2027, you can put up to $4,500 into an HSA with self-only coverage. Family coverage allows $9,000. Those are the IRS limits from Revenue Procedure 2026-24, up $100 and $250 from 2026. If you're 55 or older, you can add a $1,000 catch-up contribution, which is set by statute and doesn't rise with inflation. To contribute at all, you need a high deductible health plan. In 2027, that means a deductible of at least $1,750 for self-only or $3,500 for family coverage, and out-of-pocket maximums no higher than $8,700 or $17,400. If your employer takes HSA contributions from payroll, update your election before January so the new limit is used. This is education, not advice. Which 2027 HSA limit applies to your coverage? Follow DAAS Finance for rules with sources.",
  "scenes": [sc("2027 HSA: $4,500 self-only", "hook number", num("$4,500", "2027 HSA limit, self-only coverage")),
             sc("Family coverage: $9,000", "family", bars("2027 HSA limits", [["Self-only", 4500], ["Family", 9000]], "$", 1)),
             sc("Up $100 and $250", "change", cmp("Self-only", "up $100", "Family", "up $250")),
             sc("Age 55+: $1,000 catch-up", "catchup", num("$1,000", "catch-up, set by statute")),
             sc("You need an HDHP", "eligibility", ck("Deductible at least $1,750 / $3,500", "Out-of-pocket max $8,700 / $17,400")),
             sc("Plan payroll before January", "plan", fl("New limit", "Adjust payroll", "January")),
             sc("Education, not advice", "disclaimer", ck("IRS Rev. Proc. 2026-24", "Check your plan's coverage type"))],
  "sources": [s("https://www.irs.gov/pub/irs-drop/rp-26-24.pdf", "IRS Rev. Proc. 2026-24: 2027 inflation-adjusted amounts for HSAs",
                "For calendar year 2027, the annual limitation on deductions for an individual with self-only coverage under a high deductible health plan is $4,500; for family coverage, $9,000; a high deductible health plan has an annual deductible not less than $1,750 for self-only coverage or $3,500 for family coverage, and out-of-pocket expenses that do not exceed $8,700 for self-only coverage or $17,400 for family coverage."),
              s("https://www.journalofaccountancy.com/news/2026/jun/hsa-inflation-adjusted-maximum-contribution-amounts-for-2027-announced/", "Journal of Accountancy (Jun 1, 2026): HSA inflation-adjusted maximum contribution amounts for 2027 announced",
                "The self-only limit will be $4,500, a $100 increase from 2026; the family maximum contribution will be $9,000, which is $250 higher than the current limit; the $1,000 catch-up contribution for individuals age 55 or older is unchanged because it is set by statute; HDHP minimum deductible $1,750 self-only or $3,500 family; out-of-pocket maximum $8,700 self-only or $17,400 family.")],
  "primary_query": "hsa limits 2027", "hashtags": ["#DAASFinance", "#HSA", "#PersonalFinance", "#Shorts"],
  "tags": ["hsa limits 2027", "hsa contribution limit", "health savings account", "hdhp deductible 2027", "hsa catch-up"],
  "description": "HSA limits 2027: $4,500 for self-only and $9,000 for family coverage (IRS Rev. Proc. 2026-24), plus a $1,000 catch-up at 55+, and the HDHP deductible and out-of-pocket thresholds you need to qualify. Sources: IRS Rev. Proc. 2026-24; Journal of Accountancy. Question for you: will you change your payroll HSA amount for 2027? Education only, not investment advice.",
  "factors": [82, 72, 72, 76, 84, 70, 86], "rationale": "Payroll elections for 2027 take effect in January; many Shorts still quote 2026 limits. Ours gives the IRS 2027 numbers plus the HDHP thresholds that decide eligibility.",
  "hypothesis": "A number hook (the measured winner) with a number title and a question ending tests average percentage viewed on Finance."},
 {"n": 6, "title": "Inherited IRA Ten Year Rule and Who Is Exempt From It",
  "title_candidates": ["Inherited IRA Ten Year Rule and Who Is Exempt From It",
                       "Inherited IRA Rules for Adult Children and Spouses",
                       "What the Inherited IRA Ten Year Rule Requires"],
  "script": "An inherited IRA isn't yours to stretch for life unless you fit one of three groups. When the owner died after 2019, most designated beneficiaries must empty the entire account by the end of the 10th year following the year of death. The exceptions are eligible designated beneficiaries: a spouse or minor child of the owner, a disabled or chronically ill person, or someone not more than 10 years younger than the owner. Newer IRS rules add one twist. If the owner had already started required distributions, most beneficiaries must also take annual withdrawals during those 10 years, starting in 2025. They weren't required for 2021 through 2024. This is education, not advice. So check which of the three groups you fit before you stretch an inherited IRA. Follow DAAS Finance for retirement rules with sources.",
  "scenes": [sc("Inherited IRA: three exempt groups", "hook contrast", cmp("Most heirs", "10-year rule", "Three groups", "exempt")),
             sc("Owner died after 2019", "rule", tl(("Year of death", "clock starts"), ("End of 10th year", "account empty"))),
             sc("Exempt: spouse or minor child", "edb1", ck("Spouse", "Minor child of the owner")),
             sc("Exempt: disabled or chronically ill", "edb2", ck("Disabled", "Chronically ill")),
             sc("Exempt: within 10 years of age", "edb3", ck("Not more than 10 years younger", "Than the account owner")),
             sc("Annual withdrawals from 2025", "twist", tl(("2021-2024", "not required"), ("2025 on", "annual withdrawals if owner had started RMDs"))),
             sc("Education, not advice", "takeaway", ck("Which group do you fit?", "Check before you stretch it"))],
  "sources": [s("https://www.irs.gov/node/4100", "IRS: Retirement topics - Beneficiary (reviewed Aug 1, 2026)",
                "Factors include whether the account owner died after 2019; empty the entire account by the end of the 10th year following the year of the account owner's death; eligible designated beneficiaries: spouse or minor child of the deceased account holder; disabled or chronically ill individual; individual who is not more than 10 years younger than the IRA owner or plan participant."),
              s("https://www.kiplinger.com/taxes/irs-ends-confusion-annual-rmds-required-for-many-inherited-iras", "Kiplinger: IRS Ends Inherited IRA Confusion: Annual RMDs Required for Many",
                "The IRS clarified the 10-year rule for inherited IRAs: most beneficiaries must take annual RMDs throughout the 10 years, with the account fully depleted by the end of the tenth year; this applies where the original account holder had already started taking RMDs before they passed away; for 2021 through 2024, affected beneficiaries didn't have to take RMDs; the rules take effect in 2025.")],
  "primary_query": "inherited ira 10-year rule", "hashtags": ["#DAASFinance", "#Retirement", "#IRA", "#Shorts"],
  "tags": ["inherited ira 10-year rule", "inherited ira rules", "eligible designated beneficiary", "inherited ira rmd", "secure act"],
  "description": "Inherited IRA 10-year rule: for deaths after 2019, most heirs must empty the account by the end of the 10th year, and if the owner had started RMDs, take annual withdrawals from 2025. Spouses, minor children, disabled or chronically ill heirs and those within 10 years of age are exempt. Sources: IRS Retirement topics - Beneficiary; Kiplinger. Question for you: did you know about the annual withdrawal twist? Education only, not investment advice.",
  "factors": [80, 74, 72, 76, 82, 72, 86], "rationale": "Year-end RMD deadlines make inherited-IRA questions spike in December; most Shorts state the 10-year rule but skip the three exempt groups and the annual-withdrawal twist.",
  "hypothesis": "A contrast hook with a descriptive title (the measured winner) and a loop ending lifts stayed-to-watch on Finance."}],
"MONEY-SYSTEMS": [
 {"n": 5, "title": "Store Return Policies and What the Law Actually Requires",
  "title_candidates": ["Store Return Policies and What the Law Actually Requires",
                       "Store Return Policies After the Holidays",
                       "Store Return Rules Every Holiday Shopper Should Know"],
  "script": "California gives shoppers 30 days for a full refund when a store fails to post its refund policy. Elsewhere, Washington's attorney general says no law requires sellers to accept returns unless an item is defective or misrepresented. So the store's posted policy is the deal, and it can differ by item. Time limits vary: some stores allow 14 days, others up to a year. Michigan notes some electronics retailers charge a 15% restocking fee, and special orders can carry 25%. Without a receipt, you might only get the lowest markdown price. California's rule also skips perishables and final sale items. Before you buy a gift, ask for a gift receipt and read the return policy. Do you check the return policy before checkout? Follow The Money Systems for consumer rules with sources.",
  "scenes": [sc("California: 30 days if unposted", "hook number", num("30 days", "California refund window when no policy is posted")),
             sc("No general right to return", "rule", cmp("Defective or misrepresented", "return rights", "Changed your mind", "store policy decides")),
             sc("The posted policy is the deal", "policy", fl("Read policy", "Buy", "Return on its terms")),
             sc("14 days to a year", "limits", tl(("14 days", "some stores"), ("1 year", "others"))),
             sc("Restocking fees: 15% to 25%", "fees", bars("Restocking fee examples", [["Electronics", 15], ["Special orders", 25]], "%", 1)),
             sc("No receipt? Lowest price", "receipt", cmp("With receipt", "price paid", "No receipt", "lowest markdown")),
             sc("Ask for a gift receipt", "takeaway", ck("Gift receipt", "Read the return policy first"))],
  "sources": [s("https://www.oag.ca.gov/consumers/general/refund_policies", "California Attorney General: Refund Policies",
                "Stores that do not give full refunds within seven days of purchase when goods are returned with a receipt must clearly display their policy; if the store does not post its policy, you can return the purchased item with proof of purchase for a full refund within 30 days (California Civil Code section 1723); this does not apply to perishable items or items marked as final sale."),
              s("https://atg.wa.gov/store-refunds-exchanges", "Washington State Attorney General: Store Refunds & Exchanges",
                "No law requires sellers to accept items for refund, exchange or credit unless merchandise is defective or misrepresented; merchants must clearly explain the terms of their return and refund policies; when giving a gift, ask for a gift receipt; many retailers will only refund the lowest markdown price unless you can prove you paid more."),
              s("https://www.michigan.gov/en/consumerprotection/Protect-Yourself/consumer-alerts/shopping/Avoiding-Unhappy-Returns", "Michigan Attorney General: Avoiding Unhappy Returns",
                "Some stores only allow returns up to 14 days after purchase; other stores allow returns as much as one year after purchase; certain electronics retailers charge a 15% restocking fee; a 25% restocking fee can be charged on returned special order products like appliances unless the item is defective; stores that accept returns without a receipt might only refund the item's lowest price.")],
  "primary_query": "store return policies", "hashtags": ["#TheMoneySystems", "#ConsumerRights", "#HolidayShopping", "#Shorts"],
  "tags": ["store return policies", "return policy law", "restocking fee", "gift receipt", "holiday returns"],
  "description": "Store return policies: outside defects or misrepresentation, no law requires a store to take returns, so the posted policy decides; California gives 30 days if no policy is posted. Time limits, 15% to 25% restocking fees and the no-receipt rule. Sources: California, Washington and Michigan Attorneys General. Question for you: do you keep gift receipts? Education only.",
  "factors": [82, 72, 72, 76, 84, 70, 86], "rationale": "Post-holiday returns peak in the next three weeks; most Shorts assume a legal right to return. Ours cites three attorneys general on what the law does and doesn't require.",
  "hypothesis": "A number hook (the measured winner) with a descriptive title (the measured winner) and a question ending tests average percentage viewed on Money Systems."},
 {"n": 6, "title": "Payment App Scams: Why Your Money Is So Hard to Get Back",
  "title_candidates": ["Payment App Scams: Why Your Money Is So Hard to Get Back",
                       "Payment App Scams and How to Avoid Them",
                       "Payment App Safety Rules From the FTC"],
  "script": "Send money to a scammer on a payment app, and you could lose it for good. The FTC says sending money through a payment app is like sending cash: it's very hard to get back. So know who's on the receiving end. Scammers may pose as your bank, but your bank will never contact you to transfer money or ask for passcodes. Some use your contacts to pretend they're someone you've paid before. Anyone who insists you pay only by gift card, crypto, payment app or wire is a red flag. Payments you didn't authorize are different: ask the app and your bank to reverse them. Verify every recipient, because money sent to a scammer on a payment app is hard to get back. Follow The Money Systems for money rules with sources.",
  "scenes": [sc("Payment app money can vanish", "hook stakes", cmp("Card purchase", "dispute options", "App payment", "like cash")),
             sc("Like sending cash", "ftc", num("Cash", "how the FTC describes app payments")),
             sc("Know who receives it", "verify", fl("Check recipient", "Confirm by known number", "Send")),
             sc("Your bank won't ask this", "bank", ck("Never asks you to transfer money", "Never asks for passcodes")),
             sc("Fake familiar contacts", "contacts", cmp("Real contact", "paid before", "Impostor", "copies the name")),
             sc("Pay-only demands are red flags", "flags", ck("Gift card", "Crypto", "Payment app", "Wire")),
             sc("Unauthorized? Ask for a reversal", "takeaway", fl("Spot it", "Tell app and bank", "Report to FTC"))],
  "sources": [s("https://www.consumer.ftc.gov/consumer-alerts/2023/08/do-you-use-payment-apps-venmo-cashapp-or-zelle-read", "FTC Consumer Alert (Aug 14, 2023): Do you use payment apps like Venmo, CashApp, or Zelle? Read this",
                "Sending money through a payment app is like sending cash, it's very hard to get it back; make sure you know who you're sending money to; your bank will never contact you to tell you to transfer money or to ask for personal information or passcodes; don't pay someone who insists that you can only pay with a gift card, cryptocurrency, a payment app or a wire transfer; if you think you paid a scammer, report it to the app, then to ReportFraud.ftc.gov."),
              s("https://consumer.ftc.gov/making-mobile-payments-protect-yourself-scams", "FTC Consumer Alert: Making mobile payments? Protect yourself from scams",
                "Never send money to anyone you don't recognize; be sure you know who's on the receiving end, otherwise you might lose the money you sent; ask the app company and your bank to reverse any transactions you didn't authorize; scammers with access to your contacts might trick you into thinking they're someone you've given money to before.")],
  "primary_query": "payment app scams", "hashtags": ["#TheMoneySystems", "#ScamAlert", "#ConsumerRights", "#Shorts"],
  "tags": ["payment app scams", "zelle scam", "venmo scam", "cash app scam", "ftc payment app"],
  "description": "Payment app scams: the FTC says sending money by app is like sending cash, very hard to get back. How impostors pose as your bank or a familiar contact, the pay-only red flags, and what to do about payments you didn't authorize. Sources: FTC consumer alerts (2023; mobile payments). Question for you: do you confirm a recipient before you hit send? Education only.",
  "factors": [80, 74, 72, 76, 82, 72, 86], "rationale": "Holiday gift and marketplace payments push app scams up in December; most Shorts list scam types without the FTC's key point that app payments behave like cash.",
  "hypothesis": "A stakes hook with a payoff title and a loop ending tests stayed-to-watch on Money Systems."}],
"DAAS-LUXURY": [
 {"n": 5, "title": "Parmigiano Reggiano Fire Brand and What It Proves",
  "title_candidates": ["Parmigiano Reggiano Fire Brand and What It Proves",
                       "Parmigiano Reggiano Rind Marks and What They Mean",
                       "Reading the Rind of a Real Wheel of Parmesan"],
  "script": "Real Parmigiano Reggiano must age at least 12 months before earning its fire brand. It's made from only milk, salt and rennet, with no additives or preservatives. Production is limited to the provinces of Parma, Reggio Emilia, Modena, Bologna left of the Reno River, and Mantua right of the Po. In its first hours, each wheel gets a casein plate and a band of dotted Parmigiano Reggiano lettering around the rind. At 12 months, each wheel faces a selection examination. Those that pass are hot-iron branded with an indelible mark. From 18 months, dairies can request an extra mark on first-grade cheese. Most wheels sold are 24 to 36 months old. So look for that fire brand: proof Parmigiano Reggiano aged at least 12 months. Follow DAAS Luxury for labels worth reading.",
  "scenes": [sc("Aged 12 months, minimum", "hook number", num("12 months", "minimum maturation")),
             sc("Milk, salt, rennet only", "ingredients", ck("Milk", "Salt", "Rennet", "No additives or preservatives")),
             sc("Five provinces only", "origin", ck("Parma", "Reggio Emilia", "Modena", "Bologna (left of the Reno)", "Mantua (right of the Po)")),
             sc("Casein plate and dotted rind lettering", "birth marks", fl("First hours", "Casein plate", "Dotted lettering")),
             sc("12-month selection exam", "exam", fl("12 months", "Examination", "Pass", "Hot-iron brand")),
             sc("Extra mark from 18 months", "premium", bars("Typical ages (months)", [["Minimum", 12], ["Extra mark possible", 18], ["Most sold", 36]], "mo", 0)),
             sc("Look for the fire brand", "takeaway", ck("Fire brand on the rind", "Dotted lettering", "Casein plate"))],
  "sources": [s("https://parmigianoreggiano.com/faq", "Consorzio del Formaggio Parmigiano Reggiano: FAQ",
                "For Parmigiano Reggiano, the minimum maturation time is 12 months; made of milk, salt and rennet only, with no additives and no preservatives; made only in the provinces of Parma, Reggio Emilia, Modena, Bologna to the left of the Reno River and Mantua to the right of the Po River; most Parmigiano Reggiano on the market is between 24 and 36 months old, with longer ages from 40 months to over 100 months; the grade mark is applied to 12-months old wheels that pass the selection examination."),
              s("https://parmigianoreggiano.com/product-guide-seals-and-marks", "Consorzio del Formaggio Parmigiano Reggiano: Seals and marks",
                "The marks of origin, including the dotted wording Parmigiano Reggiano, are engraved during the first hours of life of the wheels using a stencilling band all around the rind; the casein plate is applied in the very first hours of life; the grade selection mark is engraved at the end of the 12 months of maturation and is hot-iron branded in an indelible way; starting from the 18th month of maturation, dairies may request an additional mark on first-grade Parmigiano Reggiano.")],
  "primary_query": "parmigiano reggiano", "hashtags": ["#DAASLuxury", "#ParmigianoReggiano", "#ItalianFood", "#Shorts"],
  "tags": ["parmigiano reggiano", "parmigiano reggiano rind", "real parmesan", "fire brand cheese", "aged cheese"],
  "description": "Parmigiano Reggiano's fire brand proves a wheel passed its selection exam after at least 12 months of aging. Milk, salt and rennet only, five provinces, the casein plate and dotted rind lettering, and the extra mark from 18 months. Sources: Consorzio del Formaggio Parmigiano Reggiano (FAQ; seals and marks). Question for you: have you ever checked the rind before buying?",
  "factors": [82, 76, 74, 74, 82, 72, 86], "rationale": "Holiday cheese boards make this a top gifting week; most Shorts say 'real Parmesan is from Italy'. Ours reads the rind: the 12-month exam, the fire brand and the origin rules from the Consortium itself.",
  "hypothesis": "A number hook (the measured winner) with a descriptive title (the measured winner) and a loop ending lifts average percentage viewed on Luxury."}],
"DAAS-TECH": [
 {"n": 5, "title": "Wi-Fi Seven Explained for Anyone Buying a New Router",
  "title_candidates": ["Wi-Fi Seven Explained for Anyone Buying a New Router",
                       "Wi-Fi Seven and the Wide Channels Behind It",
                       "What Wi-Fi Seven Changes in a Home Router"],
  "script": "Wi-Fi 7's widest channels, 320 MHz, only work where the 6 GHz band is open to Wi-Fi. That's from the Wi-Fi Alliance, which introduced Wi-Fi CERTIFIED 7 on January 8, 2024. Those channels double today's widest size, to reach multigigabit device speeds. Multi-link operation lets a device send and receive data over multiple links at once. And 4K QAM packs data tighter, for 20% higher transmission rates than 1024 QAM. The Alliance cited an IDC forecast of more than 233 million Wi-Fi 7 devices entering the market in 2024, growing to 2.1 billion by 2028. So two questions decide what you get: does your country open the 6 GHz band, and do your phone and laptop list Wi-Fi 7? Check both before paying for a new router. Follow DAAS Tech for upgrades worth the money.",
  "scenes": [sc("320 MHz needs 6 GHz", "hook number", num("320 MHz", "widest Wi-Fi 7 channel")),
             sc("Certified January 8, 2024", "launch", tl(("Jan 8, 2024", "Wi-Fi CERTIFIED 7 introduced"), ("Today", "routers and devices certified"))),
             sc("Double the widest channel", "width", cmp("Earlier widest channel", "1x width", "Wi-Fi 7 at 320 MHz", "2x width")),
             sc("Multi-link operation", "mlo", fl("Device", "Several links at once", "Router")),
             sc("4K QAM: 20% higher rates", "qam", bars("Relative transmission rate", [["1024 QAM", 100], ["4K QAM", 120]], "%", 1)),
             sc("233 million to 2.1 billion", "adoption", tl(("2024", "233 million devices"), ("2028", "2.1 billion devices"))),
             sc("Check both before buying", "takeaway", ck("6 GHz open in your country?", "Phone and laptop list Wi-Fi 7?"))],
  "sources": [s("https://wi-fi.org/news-events/newsroom/wi-fi-alliance-introduces-wi-fi-certified-7", "Wi-Fi Alliance (Jan 8, 2024): Wi-Fi Alliance introduces Wi-Fi CERTIFIED 7",
                "More than 233 million devices are expected to enter the market in 2024, growing to 2.1 billion devices by 2028 (IDC); 320 MHz channels, available in countries that make the 6 GHz band available to Wi-Fi, double today's widest channel size to facilitate multigigabit device speeds; multi-link operation allows devices to transmit and receive data simultaneously over multiple links; 4K QAM achieves 20% higher transmission rates than 1024 QAM."),
              s("https://www.tomshardware.com/networking/wi-fi-7-standard-is-finalized-wi-fi-alliance-starts-certifying-wi-fi-7-routers-and-other-devices", "Tom's Hardware (Jan 8, 2024): Wi-Fi 7 standard is finalized - Wi-Fi Alliance starts certifying Wi-Fi 7 routers and other devices",
                "The Wi-Fi Alliance began certifying Wi-Fi 7 devices; 320 MHz channels are available in countries that make the 6 GHz band available to Wi-Fi; multi-link operation lets devices transmit and receive over multiple links simultaneously; 4K QAM achieves 20% higher transmission rates than 1024 QAM.")],
  "primary_query": "wi-fi 7", "hashtags": ["#DAASTech", "#WiFi7", "#HomeNetwork", "#Shorts"],
  "tags": ["wi-fi 7", "wifi 7 router", "320 mhz channels", "6 ghz wifi", "multi-link operation"],
  "description": "Wi-Fi 7's 320 MHz channels need the 6 GHz band; multi-link operation and 4K QAM (20% higher rates than 1024 QAM) are the other headline features, per the Wi-Fi Alliance's January 8, 2024 launch. Two checks before you buy a new router. Sources: Wi-Fi Alliance; Tom's Hardware. Question for you: do your devices support Wi-Fi 7 yet?",
  "factors": [82, 76, 74, 74, 82, 72, 86], "rationale": "Wi-Fi 7 routers are a top holiday gadget; most Shorts quote peak speeds. Ours explains what the 320 MHz channel needs and the two checks that decide whether the upgrade pays off.",
  "hypothesis": "A number hook (the measured winner) with a descriptive title (the measured winner) and a payoff ending lifts average percentage viewed on Tech."}],
}

for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
