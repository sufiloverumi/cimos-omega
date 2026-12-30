"""Batch 62 (2026-12-30) sources: next_script_batch from the render_request plan (BIZ 3, MON 2; 5 scripts), GROWTH MODE rules
including section 0a (owner decision 2026-12-30: Business and Money Systems produce again; no procedure or rule explainers).

Written by the scheduled script-writer run because unrendered scripts were 19/24. Every source was fetched in this run
(2026-12-30 UTC) and its `supports` note restates that page. Every figure in the scripts is copied from a fetched page, so no
`computed` evidence entries are needed and omega-one/policy/ is untouched.
Content IDs: BIZ-20261230-001..003, MON-20261230-001..002.
Run: python3 omega-one/batch-62-2026-12-30/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-30"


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


F = [80, 74, 72, 78, 82, 70, 78]

POL = s("https://www.polsinelli.com/polsinelli-at-work/jan-1-2027-minimum-wage-update-state-and-local-increases",
        "Polsinelli: Jan. 1, 2027 Minimum Wage Update: State and Local Increases",
        "Sixteen states will increase their minimum wage on Jan. 1, 2027. Washington will have the highest statewide rate at $17.73 per hour. New York does not change on January 1: the minimum wage will remain $17.00 in New York City, Long Island and Westchester County and $16.00 elsewhere in the state. New York exempt salary threshold: $1,275.00 per week ($66,300 annually) downstate and $1,199.10 per week ($62,353.20 annually) elsewhere in the state. Los Angeles and Chicago adjust on July 1.")
OGL = s("https://ogletree.com/insights-resources/blog-posts/2027-state-and-major-locality-minimum-wage-updates/",
        "Ogletree Deakins: 2027 State and Major Locality Minimum Wage Updates",
        "The federal minimum wage remains $7.25 per hour for nontipped employees, and $2.13 per hour for tipped employees. States raising on January 1, 2027 (16): Arizona, California, Colorado, Connecticut, Maine, Michigan, Minnesota, Montana, Nebraska, New Jersey, Ohio, Rhode Island, South Dakota, Vermont, Virginia, Washington. Washington $17.13 to $17.73 (no tip credit); California $16.90 to $17.40; Arizona $15.15 to $15.65, tipped cash wage $12.15 to $12.65; Colorado $15.16 to $15.71, tipped cash wage $12.14 to $12.69; Seattle $22.14.")
EBG = s("https://www.ebglaw.com/workforce-bulletin/state-minimum-wage-and-exemption-thresholds-to-increase-on-january-1-2027",
        "Epstein Becker Green Workforce Bulletin: State Minimum Wage and Exemption Thresholds to Increase on January 1, 2027",
        "16 states and many local jurisdictions will raise their minimum wage requirements effective January 1, 2027. Washington $17.13 to $17.73; California $16.90 to $17.40; Arizona $15.15 to $15.65; Colorado $15.16 to $15.71. Exempt (executive, administrative, professional) salary thresholds for 2027: California $70,304.00 to $72,384.00; Colorado $57,783.96 to $59,863.96; Washington $80,168.40 to $82,976.40 for employers with 50 or fewer employees and $80,168.40 to $92,196.00 for 51 or more employees.")
ITEMS = {
"DAAS-BUSINESS": [
 {"n": 1, "title": "Minimum Wage 2027: 16 States Rise, Washington Hits $17.73",
  "title_candidates": ["Minimum Wage 2027: 16 States Rise, Washington Hits $17.73",
                       "Minimum Wage Jan 1: $17.73 in Washington, $7.25 Federal",
                       "Minimum Wage Raises in 16 States: Update Payroll by Jan 1",
                       "New Minimum Wage on Jan 1: California $17.40, Arizona $15.65"],
  "script": "On January 1, 16 states raise their minimum wage, and Washington's new statewide rate hits $17.73 an hour. The federal minimum stays $7.25, so your state's number is the one that changes payroll. California moves up to $17.40. Arizona and Colorado rise too. Tipped staff count as well, because some states set their own cash wage for them, far above the federal tipped minimum of $2.13. New York is the surprise. It does not change on January 1, so employers there keep their current rates for now. Cities can set their own, higher numbers, like Seattle at $22.14. So a small firm has two places to check, the state and the city, before the first payroll run of the year. Follow DAAS Business for the 2027 numbers that change a small firm's costs.",
  "scenes": [sc("16 states: new minimum wage Jan 1", "hook number", num("$17.73", "Washington's statewide minimum wage from January 1, 2027")),
             sc("Federal $7.25 vs your state", "the contrast", cmp("Federal minimum", "$7.25 an hour", "Washington 2027", "$17.73 an hour")),
             sc("New 2027 state rates", "the rates", bars("Minimum wage from Jan 1, 2027", [("WA", 17.73), ("CA", 17.40), ("CO", 15.71), ("AZ", 15.65)], "$/hour", 0)),
             sc("Tipped cash wages rise too", "tipped staff", bars("Tipped cash wage, 2027", [("CO", 12.69), ("AZ", 12.65), ("Federal", 2.13)], "$/hour", 0)),
             sc("New York: no change Jan 1", "the exception", cmp("NYC, Long Island, Westchester", "$17", "Rest of New York", "$16")),
             sc("Cities can go higher: Seattle $22.14", "local rates", num("$22.14", "Seattle's 2027 minimum wage")),
             sc("Update payroll before the first run", "the action", ck("Find your state's 2027 rate", "Check your city", "Update tipped cash wages", "Run payroll at the new rate"))],
  "sources": [POL, OGL, EBG],
  "primary_query": "minimum wage 2027", "hashtags": ["#DAASBusiness", "#MinimumWage", "#SmallBusiness", "#Shorts"],
  "tags": ["minimum wage 2027", "minimum wage increase January 1 2027", "Washington minimum wage 2027", "California minimum wage 2027", "tipped minimum wage", "small business payroll", "state minimum wage"],
  "description": "Minimum wage 2027: 16 states raise their minimum wage on January 1, and Washington's statewide rate becomes $17.73 an hour (from $17.13). California goes to $17.40, Arizona to $15.65 and Colorado to $15.71; Arizona's tipped cash wage rises to $12.65 and Colorado's to $12.69. The federal minimum stays $7.25 ($2.13 tipped). New York does not change on January 1 ($17 downstate, $16 elsewhere). Sources: Polsinelli; Ogletree Deakins; Epstein Becker Green. Question for you: which state's new rate hits your payroll?",
  "factors": [80, 74, 70, 78, 80, 70, 76], "rationale": "Section 0a Business format: what a changed 2027 number costs a small firm. Seasonal: takes effect January 1, 2027 (two days out). Never covered by Business (checked all batch-*/jobs). Gap: most clips list every state; this one gives the four biggest moves, the tipped cash wage most miss, and the New York non-change.",
  "hypothesis": "A changed 2027 number with the dollar figure in the title, two days before it takes effect, beats Business's 9-view median."},
 {"n": 2, "title": "Exempt Salary 2027: Can a Salaried Job Still Owe Overtime?",
  "title_candidates": ["Salaried but Owed Overtime? California's Line Is $72,384",
                       "Salaried but Owed Overtime? The $72,384 Line in California",
                                              "Exempt Salary 2027: Can a Salaried Job Still Owe Overtime?"],
  "script": "Paying someone a salary doesn't make them exempt from overtime, and California's 2027 salary line is $72,384. For executive, administrative and professional exemptions, several states set a minimum yearly salary, and it moves on January 1. That's up from $70,304. Washington splits by employer size, and its line for larger employers reaches $92,196. Pay an exempt manager below the line for their state, and the exemption can fail. That can turn a fixed salary back into overtime pay. It works the opposite way from what many owners assume: a job title and a salary don't decide it on their own. The pay line does. So before you call a role salaried and exempt, check it against California's $72,384, or your own state's line. Follow DAAS Business for the payroll lines that move every January.",
  "scenes": [sc("Salary ≠ exempt: CA line $72,384", "hook stake", num("$72,384", "California's 2027 exempt salary line")),
             sc("Exemptions need a minimum salary", "the rule", ck("Executive", "Administrative", "Professional", "Minimum salary, set by state")),
             sc("California: $70,304 → $72,384", "California", cmp("2026", "$70,304", "2027", "$72,384")),
             sc("2027 exempt salary lines", "the states", bars("Exempt salary line, 2027", [("WA 51+", 92196), ("WA ≤50", 82976), ("CA", 72384), ("CO", 59864)], "$/year", 2)),
             sc("New York: $1,275 a week downstate", "New York", cmp("Downstate", "$1,275 a week", "Rest of state", "$1,199.10 a week")),
             sc("Below the line? Exemption can fail", "the opposite", fl("Salaried role", "Paid below the state line", "Overtime can be owed")),
             sc("Check every role vs $72,384", "loop", fl("Salaried role", "Compare with your state's line", "Exempt only if it clears"))],
  "sources": [EBG, POL],
  "primary_query": "exempt salary threshold 2027", "hashtags": ["#DAASBusiness", "#Overtime", "#SmallBusiness", "#Shorts"],
  "tags": ["exempt salary threshold 2027", "California exempt salary 2027", "salaried overtime", "Washington exempt salary 2027", "Colorado exempt salary", "exempt vs non-exempt", "overtime rules for employers"],
  "description": "Exempt salary threshold 2027: in California, an exempt employee needs at least $72,384 a year (from $70,304), so a salary alone doesn't decide it. Colorado's line rises to $59,863.96; Washington's is $82,976.40 for employers with 50 or fewer workers and $92,196 for larger ones. New York stays at $1,275 a week downstate and $1,199.10 elsewhere. Sources: Epstein Becker Green; Polsinelli. Question for you: do your salaried roles clear your state's 2027 line?",
  "factors": [78, 76, 70, 76, 80, 70, 76], "rationale": "Section 0a Business format: why something normal in business works the opposite way (Business's best video, FUTA), here a salary that still owes overtime. Seasonal: the thresholds move on January 1, 2027. Never covered (checked all batch-*/jobs). Gap: most clips cover the federal threshold only; this one gives the state lines that actually changed.",
  "hypothesis": "An opposite-belief hook with a 2027 dollar line beats the plain rate-list format."},
 {"n": 3, "title": "SAM.gov Registration Is Free: Never Pay for It",
  "title_candidates": ["SAM.gov Registration Is Free: Never Pay for It",
                       "Never Pay for SAM.gov: Registration and Renewal Are Free",
                       "SAM.gov Renewal Costs $0: Don't Pay $597 for It",
                       "SAM.gov Warning: Paid Registration Sites Charge for a Free Form",
                       "Never Pay for SAM.gov Registration: The Free Routes"],
  "script": "Some websites have charged $597 to register a business on SAM.gov, a federal registration that is always free. The General Services Administration says the government will never ask you to pay to register, update your registration or renew. Renewal is required every year, and it's free too. NBC News reported one site charging $597, and a charity that paid $599 for something it could have done for free. Many targets are very small businesses, five or ten people. Free help exists. SBA offices and business centers, and procurement technical assistance centers, help with registrations and renewals at no cost. GSA's test is simple: if a link doesn't end in dot gov, it's not from the government. So bookmark SAM.gov itself, and renew there. Follow DAAS Business for the government contracting steps that cost nothing.",
  "scenes": [sc("Paid $597 for a free registration", "hook stake", num("$597", "what one site charged for a free SAM.gov registration")),
             sc("SAM.gov: always free", "the rule", ck("Register: free", "Update: free", "Renew: free")),
             sc("Renew every year, still free", "the renewal", fl("Register", "Renew every year", "Never pay")),
             sc("$597 and $599 for free work", "the cost", bars("Fees paid for a free registration", [("Site fee", 597), ("Charity paid", 599), ("SAM.gov", 0)], "$", 2)),
             sc("Free help: SBA and PTACs", "the free route", ck("SBA offices", "Business centers", "Procurement technical assistance centers")),
             sc("Not .gov? Not the government", "the test", cmp("Ends in .gov", "Official", "Anything else", "Not the government")),
             sc("Bookmark SAM.gov, renew there", "the action", fl("Open SAM.gov directly", "Renew yearly", "Pay nothing"))],
  "sources": [s("https://content.govdelivery.com/accounts/USGSA/bulletins/358af1f", "GSA bulletin: Don't Take the Bait: Beware of Misleading Marketing, Imposters, and Phishing",
                "Registration in SAM.gov is always free. There are some third-party companies that will offer to help register your entity in SAM.gov for a fee. The government will never ask you to pay to register, update your registration, or renew. You never need to pay to register, renew your registration, or fix registration errors. If they don't end with .gov, it's not from the government. Sent 05/04/2023."),
              s("https://www.nbcnews.com/business/corporations/google-ads-entice-small-companies-to-pay-for-help-feds-provide-free-rcna65122", "NBC News: Google ads entice small companies to pay for help feds provide free",
                "Not only are the SAM.gov registrations and annual renewals free, but also one-on-one assistance is available at no cost through government-funded nonprofit groups. The site charged $597 for registrations. A charity paid $599 for a service it later learned could have been completed for free. A lot of the businesses that fall prey are very small, mom-and-pop businesses, maybe five or 10 people. SBA offices and business centers offer no-cost assistance with SAM.gov registrations and renewals; procurement technical assistance centers (PTACs) provide free help with registrations and annual renewals."),
              s("https://content.govdelivery.com/accounts/USSSATTW/bulletins/4054ec9", "Social Security Ticket to Work bulletin: SAM Registration and Renewal Are Free",
                "An active System for Award Management (SAM) registration is required and must be renewed annually. There is no charge for creating or renewing a SAM account if you use the SAM website. Some third-party companies may offer to register or renew SAM accounts for a significant fee. Sent 01/30/2026.")],
  "primary_query": "SAM.gov registration free", "hashtags": ["#DAASBusiness", "#GovernmentContracting", "#SmallBusiness", "#Shorts"],
  "tags": ["SAM.gov registration free", "SAM.gov renewal", "SAM.gov scam", "government contracting for small business", "SAM registration fee", "PTAC free help", "federal contractor registration"],
  "description": "SAM.gov registration is free: registering, updating and the yearly renewal cost nothing, and GSA says the government will never ask you to pay. NBC News reported a site charging $597 and a charity that paid $599 for work it could have done free. SBA offices, business centers and procurement technical assistance centers help at no cost; if a link doesn't end in .gov, it's not the government. Sources: GSA bulletin; NBC News; SSA Ticket to Work bulletin. Question for you: has a paid SAM.gov offer reached your inbox?",
  "factors": [76, 74, 70, 74, 78, 72, 74], "rationale": "EXPERIMENT (section 0a 10%): a scam-warning frame for government contracting, a channel focus with no video yet. Never covered (EIN-is-free is a different registration). Gap: few clips name the actual fee charged and the free help routes.",
  "hypothesis": "A dollar-loss warning on a free government step gets more Shorts-feed views than Business's rule explainers."}],
"MONEY-SYSTEMS": [
 {"n": 1, "title": "Medicare Part B 2027: Did Your Premium Jump to $209.40?",
  "title_candidates": ["Medicare Part B 2027: Did Your Premium Jump to $209.40?",
                       "Medicare Part B 2027: $202.90 Becomes $209.40 a Month",
                       "Medicare Part B Premium 2027: Up $6.50, Less Than the COLA",
                                              "Medicare Part B Deductible 2027: $283 to $292"],
  "script": "Medicare Part B's standard premium rises from $202.90 to $209.40 a month in 2027, up $6.50. That's 3.2 percent, set in a CMS notice in the Federal Register. The yearly Part B deductible rises too, from $283 to $292. Now set it beside Social Security. The 2027 cost-of-living raise is 3.6 percent. That makes this the first year since 2023 that the Part B increase is smaller than the raise. Still, if your premium comes out of your benefit check, the higher premium reduces that raise right away. So check your January statement for the new amount, and update your budget. This is education, not advice. Two prices, one gap: a Part B premium of $202.90 last year, $209.40 now. Follow The Money Systems for the yearly prices that reset your budget.",
  "scenes": [sc("Part B: $202.90 → $209.40", "hook two prices", cmp("2026", "$202.90 a month", "2027", "$209.40 a month")),
             sc("Up $6.50, or 3.2%", "the increase", num("$6.50", "monthly increase, 3.2%, CMS notice")),
             sc("Deductible: $283 → $292", "the deductible", cmp("2026 deductible", "$283", "2027 deductible", "$292")),
             sc("Part B 3.2% vs COLA 3.6%", "the comparison", bars("2027 increase", [("COLA", 3.6), ("Part B", 3.2)], "%", 1)),
             sc("First time since 2023", "the twist", num("2023", "last year the Part B rise was smaller than the COLA")),
             sc("Higher premium comes out of the raise", "the effect", fl("COLA raise", "Premium deducted from check", "Smaller raise")),
             sc("$202.90 then, $209.40 now", "loop", cmp("Last year", "$202.90", "Now", "$209.40"))],
  "sources": [s("https://public-inspection.federalregister.gov/2026-23601.pdf", "Federal Register (CMS-8094-N): Medicare Part B monthly actuarial rates, premium rates and annual deductible for 2027",
                "The standard monthly Part B premium rate for all enrollees for 2027 is $209.40. The 2027 premium is 3.2 percent or $6.50 higher than the 2026 standard premium rate of $202.90. The Part B annual deductible for 2027 is $292.00 for all beneficiaries. Scheduled to be published in the Federal Register on 2026-11-19."),
              s("https://401kspecialistmag.com/2027-medicare-part-b-premium-increase-smaller-than-social-security-cola/", "401(k) Specialist: 2027 Medicare Part B Premium Increase Smaller Than Social Security COLA",
                "Medicare Part B premiums will rise by 3.2% in 2027, increasing by $6.50 per month to $209.40, from $202.90 in 2026. The annual deductible will be $292 in 2027, an increase of $9 from $283 in 2026. CMS announced on Nov. 17. The Social Security Administration announced Oct. 14 the COLA would be 3.6% for 2027. It is the first time since 2023 that the percentage increase in the standard Part B premium (3.2%) is smaller than the COLA. The additional $6.50 in Part B premiums will immediately reduce that increase for beneficiaries whose premiums are deducted from their checks."),
              s("https://www.kbtx.com/2026/11/18/heres-how-much-medicare-part-b-premiums-are-increasing-2027/", "KBTX: Here's how much Medicare Part B premiums are increasing in 2027",
                "The standard monthly premium for Medicare Part B enrollees will be $209.40 for 2027. That is a $6.50 increase from $202.90 this year. The annual deductible will be $292 in 2027. The current deductible is $283.")],
  "primary_query": "Medicare Part B premium 2027", "hashtags": ["#TheMoneySystems", "#Medicare", "#Budget", "#Shorts"],
  "tags": ["Medicare Part B premium 2027", "Part B premium $209.40", "Medicare Part B deductible 2027", "Medicare 2027 costs", "Social Security COLA 2027", "Medicare premium increase", "retirement budget"],
  "description": "Medicare Part B premium 2027: the standard premium is $209.40 a month, up $6.50 (3.2%) from $202.90, and the annual deductible rises from $283 to $292 (CMS notice in the Federal Register). The 2027 Social Security COLA is 3.6%, the first year since 2023 that the Part B increase is smaller; for premiums deducted from benefit checks, the $6.50 reduces that raise right away. Education only, not financial or medical advice. Sources: Federal Register CMS-8094-N; 401(k) Specialist; KBTX. Question for you: did your January statement show the new amount?",
  "factors": [80, 74, 70, 76, 82, 70, 78], "rationale": "Section 0a Money Systems format borrowed (VARIATION): two real prices side by side with one comparison (its best: '$4.80 vs. $6'). Changed element: a yearly price reset instead of a shelf price, with the calculation stated by the sources ($6.50, 3.2%) so no computed evidence is needed. Seasonal: takes effect January 2027. Never covered on any channel as a Part B topic (the Finance COLA video is a different topic).",
  "hypothesis": "Two official prices in the title, on a bill viewers see in January, lift Money Systems' Shorts-feed views above its 1-view median."},
 {"n": 2, "title": "Why Do Generic Drugs Cost 80-85% Less? Same Medicine",
  "title_candidates": ["Why Do Generic Drugs Cost 80-85% Less? Same Medicine",
                       "Generic Drugs: Why the Same Medicine Costs 80-85% Less",
                       "Generic vs Brand Name: Same Active Ingredient, 80-85% Less",
                       "Why Generic Drugs Cost 80-85% Less Than the Brand",
                       "The Hidden Reason Generics Cost 80-85% Less"],
  "script": "Generic drugs typically cost 80 to 85 percent less than brand-name drugs, according to FDA estimates. Yet the medicine inside is the same. The FDA says a generic has the same active ingredients, strength, dosage form and route as the brand. It must meet the same quality standards, and the FDA reviews it before approval to make sure it works the same. So why the lower price? Generic makers don't need to repeat the costly clinical trials that established the drug's safety and effectiveness. They show it's equivalent instead. You're not paying less for a weaker pill. You're skipping the cost of trials already done. Ask your pharmacist or doctor whether a generic version exists. This is education, not advice. Follow The Money Systems for the price gaps hiding in everyday bills.",
  "scenes": [sc("Generics: 80-85% less", "hook number", num("80-85%", "how much less generics typically cost (FDA estimates, via FTC)")),
             sc("Same medicine inside", "the claim", cmp("Brand name", "Active ingredient", "Generic", "Same active ingredient")),
             sc("Same strength, form and route", "the match", ck("Same active ingredients", "Same strength", "Same dosage form", "Same route")),
             sc("Same quality standards, FDA review", "the safety", fl("Same quality standards", "FDA review before approval", "Works the same as the brand")),
             sc("Why cheaper?", "the question", cmp("Brand", "Ran the clinical trials", "Generic", "No repeat trials")),
             sc("Show equivalence, skip repeat trials", "the reason", fl("Brand's trials done", "Generic shows equivalence", "Lower cost")),
             sc("Ask: is there a generic?", "the action", ck("Ask your pharmacist", "Ask your doctor", "Compare the two prices"))],
  "sources": [s("https://consumer.ftc.gov/articles/generic-drugs-low-cost-prescriptions", "FTC Consumer Advice: How To Get Generic Drugs and Low-Cost Prescriptions",
                "Generic drugs typically cost 80-85% less, according to estimates from the Food and Drug Administration (FDA). Generics have the same active ingredients as the brand-name drugs they're based on."),
              s("https://www.fda.gov/drugs/generic-drugs/generic-drugs-questions-answers", "FDA: Generic Drugs Questions and Answers",
                "Generic drugs contain the same active ingredients as the brand drug, with the same strength, dosage form (tablet, liquid, etc.), and route of administration. Generic drugs must meet the same scientific standards for quality as the brand drugs. FDA conducts a rigorous review of generic drugs before approving them to ensure the generic drugs work the same as the brand drug. Generic drug companies do not need to repeat the costly clinical trials that establish a drug's safety and effectiveness; they show therapeutic equivalence instead. Content current as of 09/18/2026.")],
  "primary_query": "generic drugs cost less", "hashtags": ["#TheMoneySystems", "#Prescriptions", "#SaveMoney", "#Shorts"],
  "tags": ["generic drugs cost less", "generic vs brand name drugs", "why are generic drugs cheaper", "FDA generic drugs", "prescription savings", "same active ingredient", "lower drug costs"],
  "description": "Generic drugs cost less: generics typically cost 80-85% less than brand-name drugs, by FDA estimates cited by the FTC, yet the FDA says they contain the same active ingredients, strength, dosage form and route, meet the same quality standards and are reviewed before approval. They cost less because makers don't repeat the costly clinical trials; they show equivalence instead. Education only, not medical or financial advice. Sources: FTC Consumer Advice; FDA Generic Drugs Q&A. Question for you: have you compared a generic and brand price at the pharmacy?",
  "factors": [76, 74, 70, 74, 78, 72, 74], "rationale": "EXPERIMENT (section 0a 10%): a 'same product, two prices, why' format on an everyday bill, with regulator sources (FDA, FTC). Never covered (checked all batch-*/jobs). Gap: most clips say 'generics are the same' without the one reason they cost less.",
  "hypothesis": "A percent-off price gap on an everyday purchase reaches the Shorts feed better than Money Systems' rule explainers."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
