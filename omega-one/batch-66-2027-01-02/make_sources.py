"""Batch 66 (2027-01-02 UTC) sources: next_script_batch from the render_request plan (BIZ 2, MON 2, FAC 1; 5 scripts),
GROWTH MODE rules including section 0a (Business and Money Systems: changed-number and two-prices formats; no procedure or rule explainers).

Written by the scheduled script-writer run because unrendered scripts were 19/24. Every source was fetched in this run
(2027-01-02 UTC, some as stored copies up to a few days old) and its `supports` note restates that page. Figures not stated on a
fetched page are left out (no computed evidence entries, so omega-one/policy/ is untouched).
Content IDs: <PREFIX>-20270102-001..002.
Run: python3 omega-one/batch-66-2027-01-02/make_sources.py  (writes source/<CHANNEL>.json)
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
MERCER_FSA = s("https://www.mercer.com/insights/law-and-policy/2027-health-fsa-other-health-and-fringe-benefit-limits-now-set/",
               "Mercer: 2027 health FSA, other health, and fringe benefit limits now set",
               "November 6, 2026. IRS Rev. Proc. 2026-35 gives the 2027 limits for health FSAs. Maximum salary reduction contribution: $3,500 (2027), $3,400 (2026), $3,300 (2025). Carryover limit: $700 (2027), $680 (2026). Qualified transportation (parking, transit passes, commuter highway vehicles): $350 a month for 2027, $340 for 2026. QSEHRA maximum 2027: $6,700 self-only, $13,550 family.")
LOCKTON_FSA = s("https://global.lockton.com/us/en/news-insights/irs-announces-health-and-welfare-benefit-plan-limits-for-2027",
                "Lockton: IRS announces health and welfare benefit plan limits for 2027",
                "November 5, 2026. Employees may contribute up to $3,500 to a health FSA, an increase from $3,400 for 2026. The carryover increases from $680 to $700. Qualified parking $350 a month; transit passes and vanpooling $350 a month. Employers may offer these benefits.")
PLOC_FSA = s("https://www.paylocity.com/resources/tax-compliance/alerts/2027-health-fsa-and-other-limits-announced/",
             "Paylocity: 2027 health FSA and other limits announced",
             "November 9, 2026 (Rev. Proc. 2026-35). Health FSA, including a limited purpose health FSA: $3,500 per year (2026: $3,400). Health FSA carryover: $700 (2026: $680). Qualified parking and commuter/transit: $350 per month each (2026: $340).")

KIP_SIMPLE = s("https://www.kiplinger.com/retirement/simple-ira/simple-ira-limits", "Kiplinger: SIMPLE IRA contribution limits for 2026 and 2027",
               "Updated 23 November 2026. 2027: the SIMPLE IRA contribution limit increases to $17,500 (2026: $17,000); age 50+ catch-up stays at $4,000; ages 60-63 catch-up remains $5,250. For employers with 25 or fewer employees, the 2027 limit increases to $19,100, with a $3,850 catch-up for ages 50-59 or 64+ and $5,250 for ages 60-63. A SIMPLE IRA is a retirement plan for self-employed individuals and small businesses with 100 or fewer employees. Employers make a dollar-for-dollar match of up to 3% of a worker's pay or contribute a flat 2% of compensation.")
ASPPA_SIMPLE = s("https://www.asppa-net.org/news/2026/11/breaking-irs-issues-2027-contribution-and-benefits-limits/",
                 "ASPPA: IRS issues 2027 contribution and benefits limits",
                 "November 12, 2026 (IRS Notice 2026-66). SIMPLE deferral limit increased to $17,500, up from $17,000 for 2026; for certain applicable SIMPLE plans $19,100, up from $18,100 for 2026. SIMPLE catch-up remains $4,000 ($3,850 for applicable plans); ages 60-63 catch-up remains $5,250. 401(k) limit $25,500.")
IRS_SIMPLE = s("https://www.irs.gov/retirement-plans/plan-participant-employee/retirement-topics-simple-ira-contribution-limits",
               "IRS: Retirement topics - SIMPLE IRA contribution limits",
               "Last reviewed 06-Mar-2026. Employee salary reduction contributions cannot exceed $17,000 in 2026; catch-up $4,000 in 2026; ages 60-63 higher catch-up $5,250 for 2026. The employer must match dollar-for-dollar up to 3% of compensation or make nonelective contributions of 2% of each eligible employee's compensation.")
TIKR_SIMPLE = s("https://www.tikr.com/blog/if-you-save-in-a-simple-ira-next-years-limit-rises-to-17500-turn-60-and-you-can-put-in-22750",
                "TIKR: If you save in a SIMPLE IRA, next year's limit rises to $17,500",
                "November 2026. The standard SIMPLE IRA limit rises to $17,500 in 2027 from $17,000; catch-up stays at $4,000; ages 60-63 $5,250. The higher limit is $19,100 next year, up from $18,100, with a $3,850 catch-up from age 50.")

FRED_CHK = s("https://fred.stlouisfed.org/data/APU0000706111",
             "FRED: Average Price: Chicken, Fresh, Whole (Cost per Pound/453.6 Grams) in U.S. City Average (APU0000706111), data table",
             "BLS average price, U.S. dollars per pound, last updated 2026-12-10. Nov 2024 2.076 ($2.08); Nov 2025 2.044 ($2.04); Jun 2025 2.086 ($2.09), the highest month in 2025-2026; Nov 2026 2.014 ($2.01), the latest month.")
FRED_CHKS = s("https://fred.stlouisfed.org/series/APU0000706111/",
              "FRED series: Average Price: Chicken, Fresh, Whole, U.S. City Average (APU0000706111)",
              "Latest observation Nov 2026: 2.014 dollars per pound, updated Dec 10, 2026. Source: U.S. Bureau of Labor Statistics.")
ERS_FPO = s("https://ers.usda.gov/data-products/food-price-outlook/summary-findings", "USDA ERS: Food Price Outlook, summary findings",
            "Updated 12/23/2026 (November 2026 CPI). Poultry prices decreased 0.9 percent from October to November 2026 but were 1.4 percent higher in November 2026 than in November 2025; poultry prices are forecast to increase 1.0 percent in 2026. Retail dairy prices decreased 0.7 percent from October to November 2026 but were 1.1 percent higher than in November 2025; dairy prices are forecast to decrease 0.3 percent in 2026. USDA projects milk production will increase in 2026 over 2025, driven by growth in the size of the dairy herd and increased milk output per cow; increases in milk output are expected to put downward pressure on prices for some key dairy products, including cheese and butter. ERS forecasts farm-level milk prices to decrease 4.8 percent in 2026.")
ERS_LDP = s("https://www.ers.usda.gov/media/30538/ldp-m-390.pdf", "USDA ERS: Livestock, Dairy, and Poultry Outlook, December 2026 (LDP-M-390)",
            "December 16, 2026. Projected broiler production for 2026 is 49,331 million pounds, up 2.8 percent; 2027 49,800 million pounds, up 1.0 percent.")

FRED_MILK = s("https://fred.stlouisfed.org/series/APU0000709112",
              "FRED series: Average Price: Milk, Fresh, Whole, Fortified (Cost per Gallon/3.8 Liters) in U.S. City Average (APU0000709112)",
              "BLS average price, dollars per gallon, updated Dec 10, 2026. Nov 2026 4.187 ($4.19, latest); Oct 2026 4.101 ($4.10); Sep 2026 4.106; Aug 2026 4.229; Jul 2026 4.313 ($4.31).")

FWS_BIRD = s("https://www.fws.gov/story/how-do-birds-keep-warm-winter", "U.S. Fish and Wildlife Service: How do birds keep warm in the winter?",
             "Tina Shaw. All birds stay warm by trapping pockets of air around their bodies. Just like people, birds shiver to stay warm. Tree swallows crowd together to share body heat.")
AUD_BIRD = s("https://www.audubon.org/news/how-do-birds-cope-cold-winter-weather", "Audubon: How do birds cope with cold winter weather?",
             "January 24, 2024. When birds fluff up, they create hundreds of air pockets between their feathers that trap heat. A row or cluster of fluffy birds in winter is combining forces to share heat.")
SI_BIRD = s("https://www.si.edu/stories/keeping-warm-winter-birds", "Smithsonian: Keeping warm, winter birds",
            "January 30, 2015. Peter Marra, Smithsonian Migratory Bird Center: birds fluff up in the cold to trap as much air in their feathers as possible; the more trapped air, the warmer the bird. Many small birds, like black-capped chickadees, gather at night and crowd together in a small, tight space to share body heat.")
AAB_BIRD = s("https://www.allaboutbirds.org/news/how-do-birds-survive-the-winter/", "All About Birds (Cornell Lab): How do birds survive the winter?",
             "December 19, 2018, Bernd Heinrich. Birds retain heat by fluffing out their feathers. Their feet cool down to near freezing, close to 30°F. Warm arterial blood headed toward the feet runs next to veins of cooled blood returning to the body, which recovers much of the heat that would otherwise be lost. A bird may have to shiver all night.")
COLBY_BIRD = s("https://web.colby.edu/mainebirds/2007/03/30/23/", "Colby College, Herb Wilson: For the Birds - Adaptations to the Cold",
               "2007. The erected feathers trap pockets of air. On cold nights, black-capped chickadees may allow their body temperature to fall by 10-18 °F. It is not unusual for small birds like chickadees and goldfinches to spend the entire night shivering.")

ITEMS = {
"DAAS-BUSINESS": [
 {"n": 1, "title": "FSA Use It or Lose It? The 2027 Carryover Is $700",
  "title_candidates": ["FSA Use It or Lose It? The 2027 Carryover Is $700", "Health FSA 2027: $3,500 Limit, $700 Carryover",
                       "Health FSA Limit 2027: $3,500, Up From $3,400"],
  "script": "Use it or lose it isn't the whole FSA story: up to $700 can roll over in 2027. Employees can also set aside up to $3,500 in a health FSA for 2027, up from $3,400. Mercer reports the new limit from IRS Revenue Procedure 2026-35, and Lockton and Paylocity list the same figure. The carryover of unused money rose too, from $680, and it applies only in plans that allow a carryover. Lockton describes these as benefits employers may offer, so offering the plan is your choice as the employer. The same IRS update lifts commuter parking and transit benefits to $350 a month each. If you run payroll, check that your benefits setup shows $3,500 before January deductions start. Follow DAAS Business for the benefit limits that reset every January.",
  "scenes": [sc("Not always lose it: $700", "hook stake", cmp("The myth", "Use it or lose it", "2027 carryover", "Up to $700 rolls over")),
             sc("$3,400 → $3,500", "the change", cmp("2026", "$3,400", "2027", "$3,500")),
             sc("Rev. Proc. 2026-35", "the source", fl("IRS Rev. Proc. 2026-35", "New 2027 limits", "Payroll updates")),
             sc("Carryover: $680 → $700", "the twist", bars("Health FSA carryover, $", [("2026", 680), ("2027", 700)], "$", 1)),
             sc("Only if the plan allows", "the condition", ck("Plan allows carryover", "Up to $700", "Into the next year")),
             sc("Commuter: $350 a month", "bonus limit", ck("Parking: $350/month", "Transit: $350/month")),
             sc("Set $3,500 in payroll", "the action", ck("Update the limit", "Check carryover", "Before January deductions"))],
  "sources": [MERCER_FSA, LOCKTON_FSA, PLOC_FSA],
  "primary_query": "FSA carryover 2027", "hashtags": ["#DAASBusiness", "#EmployeeBenefits", "#SmallBusiness", "#Shorts"],
  "tags": ["health FSA limit 2027", "FSA contribution limit 2027", "FSA carryover 2027", "$3,500 FSA", "Rev. Proc. 2026-35", "employee benefits 2027", "small business payroll"],
  "description": "FSA carryover 2027: plans that allow a carryover can roll up to $700 of unused health FSA money into the next year, up from $680, and the health FSA limit is $3,500, up from $3,400 (IRS Rev. Proc. 2026-35). Commuter parking and transit benefits rise to $350 a month each. Sources: Mercer; Lockton; Paylocity. Question for you: does your company's FSA allow a carryover?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number saves a small firm; changed element: an employee benefit limit plus a 'use it or lose it' myth twist. Seasonal: January payroll setup. Never covered (checked all batch-*/jobs; QSEHRA and commuter benefits are separate scripts). Gap: most clips give the $3,500 figure alone, not the carryover change.",
  "hypothesis": "A new January limit paired with a common myth draws more Shorts-feed views than a bare limit."},
 {"n": 2, "title": "SIMPLE IRA 2027: $17,500, or $19,100 at Small Firms",
  "title_candidates": ["SIMPLE IRA 2027: $17,500, or $19,100 at Small Firms", "SIMPLE IRA Limit 2027: 25 or Fewer Workers Get $19,100",
                       "SIMPLE IRA 2027 Limit: $17,500, Up From $17,000"],
  "script": "Most SIMPLE IRA savers can defer $17,500 in 2027, but small firms can allow $19,100. ASPPA and Kiplinger report both from the IRS's 2027 numbers. The higher one applies at firms with 25 or fewer employees, and Kiplinger says firms with up to 100 workers can use it if the employer contributes more. Each limit rose from 2026. Savers 50 and over can still add a catch-up, and those aged 60 to 63 get a bigger one. SIMPLE plans are for businesses with 100 or fewer employees. The IRS says the employer either matches up to 3 percent of pay or contributes 2 percent for every eligible worker. Before January payroll, check which limit your plan uses. So SIMPLE savers get $17,500 or $19,100, and small firms decide. Follow DAAS Business for small-firm numbers that change each January.",
  "scenes": [sc("$17,500 or $19,100?", "hook contrast", cmp("Standard SIMPLE", "$17,500", "25 or fewer workers", "$19,100")),
             sc("25 or fewer employees", "who gets it", fl("25 or fewer employees", "Higher limit", "Up to 100 if employer adds more")),
             sc("2026: $17,000 and $18,100", "the change", bars("SIMPLE deferral limit, $", [("2026 standard", 17000), ("2027 standard", 17500), ("2026 small", 18100), ("2027 small", 19100)], "$", 3)),
             sc("Catch-up: $4,000 or $3,850", "catch-ups", cmp("Standard plan, 50+", "$4,000", "Higher-limit plan, 50+", "$3,850")),
             sc("Ages 60-63: $5,250", "the super catch-up", num("$5,250", "catch-up, ages 60 to 63")),
             sc("3% match or 2% for all", "employer side", ck("100 or fewer employees", "Match up to 3%", "Or 2% for everyone")),
             sc("Firm size decides", "loop", cmp("Bigger firm", "$17,500", "25 or fewer", "$19,100"))],
  "sources": [KIP_SIMPLE, ASPPA_SIMPLE, IRS_SIMPLE, TIKR_SIMPLE],
  "primary_query": "SIMPLE IRA limit 2027", "hashtags": ["#DAASBusiness", "#SmallBusiness", "#Retirement", "#Shorts"],
  "tags": ["SIMPLE IRA limit 2027", "SIMPLE IRA contribution limit 2027", "$19,100 SIMPLE IRA", "SIMPLE IRA catch-up 2027", "small business retirement plan", "Notice 2026-66", "employer match 3%"],
  "description": "SIMPLE IRA limit 2027: most savers can defer $17,500 (up from $17,000), and plans at firms with 25 or fewer employees allow $19,100 (up from $18,100). Catch-ups: $4,000, or $3,850 under the higher limit; $5,250 for ages 60 to 63. Employers match up to 3% or contribute 2% for everyone. Sources: Kiplinger; ASPPA (IRS Notice 2026-66); IRS; TIKR. Question for you: does your small business offer a SIMPLE IRA?",
  "factors": [78, 72, 70, 74, 80, 70, 74],
  "rationale": "Section 0a Business format (VARIATION): what a changed 2027 number means for a small firm; changed element: the hook contrasts two limits split by firm size. Seasonal: 2027 limits start with January payroll. Never covered (checked all batch-*/jobs). Gap: most clips give $17,500 and skip the $19,100 small-firm limit.",
  "hypothesis": "A 'two numbers, your firm size decides' contrast makes a limit topic feel personal to small-business owners."}],
"MONEY-SYSTEMS": [
 {"n": 1, "title": "Whole Chicken Got Cheaper: $2.08 to $2.01 a Pound",
  "title_candidates": ["Whole Chicken Got Cheaper: $2.08 to $2.01 a Pound", "Chicken Prices: $2.01 a Pound, Down From $2.08",
                       "Chicken Prices Peaked at $2.09 in June 2025"],
  "script": "Whole chicken is not pricier than two years ago: it was $2.01 a pound in November 2026, versus $2.08. Those are BLS average prices, published on the St. Louis Fed's FRED database. In November 2025, it was $2.04. So whole chicken has drifted slightly lower, after a high of $2.09 in June 2025. Meanwhile, USDA projects 2026 broiler production up 2.8 percent. But USDA's wider poultry index, which covers more than whole birds, was 1.4 percent higher in November than a year earlier. So the cheaper price is for whole birds. This is education, not advice. Compare the price of a whole bird with cut pieces at your own store each week. Follow The Money Systems for the grocery prices that quietly went down while most headlines only went up.",
  "scenes": [sc("Chicken: $2.08 → $2.01", "hook two prices", cmp("Nov 2024", "$2.08 a pound", "Nov 2026", "$2.01 a pound")),
             sc("BLS average, via FRED", "the source", fl("BLS collects prices", "FRED publishes", "U.S. city average")),
             sc("Nov 2025: $2.04", "the middle year", bars("Whole chicken, $ per pound", [("Nov 2024", 2.08), ("Nov 2025", 2.04), ("Nov 2026", 2.01)], "$", 2)),
             sc("June 2025 high: $2.09", "the peak", num("$2.09", "June 2025, highest month")),
             sc("Broiler output +2.8%", "the supply", num("+2.8%", "projected 2026 broiler production (USDA)")),
             sc("Poultry index: +1.4%", "the twist", cmp("Whole chicken", "Slightly cheaper", "All poultry", "+1.4% in a year")),
             sc("Compare per pound", "the payoff", ck("Whole bird", "Cut pieces", "Price per pound"))],
  "sources": [FRED_CHK, FRED_CHKS, ERS_FPO, ERS_LDP],
  "primary_query": "chicken prices", "hashtags": ["#TheMoneySystems", "#ChickenPrices", "#GroceryBudget", "#Shorts"],
  "tags": ["chicken prices", "whole chicken price per pound", "chicken prices 2026", "BLS average price chicken", "grocery prices", "poultry prices", "food budget"],
  "description": "Chicken prices: the BLS average for a fresh whole chicken was $2.08 a pound in November 2024, $2.04 in November 2025 and $2.01 in November 2026 (FRED), after a June 2025 high of $2.09. USDA's broader poultry index was still 1.4% higher than a year earlier. Education only, not financial advice. Sources: FRED (BLS series APU0000706111); USDA ERS Food Price Outlook; USDA ERS Livestock, Dairy, and Poultry Outlook. Question for you: do you buy whole chickens or cut pieces?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side; changed element: a price that fell, with a contrast title. Official BLS series via FRED plus USDA ERS. Never covered (checked all batch-*/jobs; earlier MON price videos are eggs, coffee, gas, beef, electricity). Gap: grocery clips chase rising prices; few show a staple that got cheaper.",
  "hypothesis": "A 'price that fell' surprise breaks the pattern of rising-price clips and earns more Shorts-feed views."},
 {"n": 2, "title": "Milk Prices: Why $4.19 a Gallon, Down From $4.31?",
  "title_candidates": ["Milk Prices: Why $4.19 a Gallon, Down From $4.31?", "Milk Price per Gallon: $4.31 in July, $4.19 Now",
                       "Milk Prices Fell: More Cows, More Milk per Cow"],
  "script": "A gallon of whole milk averaged $4.19 in November, down from $4.31 in July. Those are BLS city averages, via FRED. Along the way, it dipped to $4.10 in October before ticking back up. Why the slide? USDA's Economic Research Service projects more milk in 2026, from a bigger dairy herd and more milk per cow, and says that output puts downward pressure on cheese and butter prices. It forecasts farm-level milk prices down 4.8 percent this year, and retail dairy prices down 0.3 percent. Still, retail dairy was 1.1 percent higher in November than a year earlier. This is education, not advice. Compare the unit price of gallons and half gallons. So from $4.31 in July to $4.19 now, milk got a little cheaper. Follow The Money Systems for staple prices.",
  "scenes": [sc("Milk: $4.31 → $4.19", "hook two prices", cmp("July 2026", "$4.31 a gallon", "Nov 2026", "$4.19 a gallon")),
             sc("BLS average, via FRED", "the source", fl("BLS collects prices", "FRED publishes", "U.S. city average")),
             sc("October low: $4.10", "the path", bars("Whole milk, $ per gallon", [("Jul", 4.31), ("Aug", 4.23), ("Sep", 4.11), ("Oct", 4.10), ("Nov", 4.19)], "$", 4)),
             sc("More cows, more milk", "the cause", fl("Bigger dairy herd", "More milk per cow", "Downward pressure on prices")),
             sc("Farm milk: −4.8%", "the forecast", cmp("Farm-level milk", "−4.8% in 2026", "Retail dairy", "−0.3% in 2026")),
             sc("Still +1.1% in a year", "the caution", num("+1.1%", "retail dairy, Nov 2026 vs Nov 2025 (USDA)")),
             sc("$4.31 → $4.19", "loop", cmp("July", "$4.31", "November", "$4.19"))],
  "sources": [FRED_MILK, ERS_FPO],
  "primary_query": "milk prices", "hashtags": ["#TheMoneySystems", "#MilkPrices", "#GroceryBudget", "#Shorts"],
  "tags": ["milk prices", "milk price per gallon", "milk prices 2026", "BLS average price milk", "dairy prices", "grocery prices", "food budget"],
  "description": "Milk prices: the BLS average for a gallon of whole milk was $4.31 in July 2026 and $4.19 in November (FRED), after an October dip to $4.10. USDA ERS projects more milk from a bigger herd and more milk per cow, and forecasts farm-level milk prices down 4.8% in 2026. Education only, not financial advice. Sources: FRED (BLS series APU0000709112); USDA ERS Food Price Outlook. Question for you: do you buy milk by the gallon or the half gallon?",
  "factors": [78, 72, 70, 74, 80, 72, 76],
  "rationale": "Section 0a Money Systems format (VARIATION): two real prices side by side; changed element: a within-year comparison with a question title and the cause as payoff. Official BLS series via FRED plus USDA ERS. Never covered (checked all batch-*/jobs). Gap: dairy clips cite farm prices or old egg-style spikes, not the 2026 retail slide.",
  "hypothesis": "A 'why' title on a staple price that fell lifts Money Systems' Shorts-feed reach."}],
"DAAS-FACTS": [
 {"n": 1, "title": "Chickadee Body Temp: Up to 18°F Lower at Night",
  "title_candidates": ["Chickadee Body Temp: Up to 18°F Lower at Night", "Chickadees Drop Their Body Temperature Up to 18°F at Night",
                       "Bird Feet at 30°F: The Winter Trick Behind It"],
  "script": "On cold nights, a chickadee doesn't hold its normal body temperature; it lets it drop 10 to 18 degrees Fahrenheit. That's from biologist Herb Wilson at Colby College. It's one reason the little birds at your feeder look like puffballs this week. Fluffing up creates hundreds of air pockets between the feathers that trap heat, Audubon explains, and the Smithsonian's Peter Marra says the more trapped air, the warmer the bird. Small birds may still shiver all night. Writing for Cornell's All About Birds, Bernd Heinrich says their feet cool to near 30 degrees, while warm blood heading down runs beside cold blood coming back, recovering heat. And chickadees crowd together at night to share warmth. So that round bird is wearing a coat of trapped air. Follow DAAS Facts for the winter tricks outside your window.",
  "scenes": [sc("Up to 18°F lower at night", "hook contrast", num("10–18°F", "chickadee body temperature drop on cold nights")),
             sc("Puffballs at the feeder", "what you see", ck("Round, fluffed birds", "Cold mornings", "This week")),
             sc("Hundreds of air pockets", "the mechanism", fl("Feathers lift", "Air pockets form", "Heat is trapped")),
             sc("More air, more warmth", "the rule", cmp("Sleek feathers", "Less trapped air", "Fluffed feathers", "More trapped air")),
             sc("Shivering all night", "the cost", num("All night", "small birds may shiver to stay warm")),
             sc("Feet near 30°F", "the feet trick", fl("Warm blood flows down", "Passes cold blood coming up", "Heat recovered")),
             sc("A coat of trapped air", "the payoff", ck("Fluff up", "Drop body temperature", "Huddle together"))],
  "sources": [COLBY_BIRD, AUD_BIRD, SI_BIRD, AAB_BIRD, FWS_BIRD],
  "primary_query": "chickadee body temperature", "hashtags": ["#DAASFacts", "#Birds", "#WinterScience", "#Shorts"],
  "tags": ["why do birds fluff up in winter", "chickadee body temperature", "how birds stay warm", "winter birds", "bird feet cold", "countercurrent heat exchange", "backyard birds"],
  "description": "Chickadee body temperature can fall by 10 to 18°F on cold nights (Herb Wilson, Colby College). Why do birds fluff up in winter? Fluffed feathers make hundreds of air pockets that trap heat, and bird feet stay near 30°F because warm blood heading down passes cold blood coming back. Sources: Colby College; Audubon; Smithsonian; All About Birds (Cornell Lab); U.S. Fish and Wildlife Service. Question for you: which birds have you seen fluffed up at your feeder this week?",
  "factors": [80, 74, 72, 78, 82, 72, 78],
  "rationale": "PROVEN Facts format: something the viewer can see outside this week (like 'Autumn Leaves Were Yellow All Summer', 988 views). Never covered (checked all batch-*/jobs; reindeer eyes is the only other winter-animal video). Gap: most clips say 'birds fluff up to stay warm' without the chickadee temperature drop or the 30°F feet.",
  "hypothesis": "A visible backyard winter moment with one surprising number repeats Facts' seasonal winners."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
