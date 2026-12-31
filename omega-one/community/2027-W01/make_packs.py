"""Week 2027-W01 (Mon Jan 4 - Sun Jan 10) Community packs for all six channels.

DAAS-BUSINESS and MONEY-SYSTEMS run again (owner decision 2026-12-30, omega-one/GROWTH_MODE.md section 0).
Every figure was checked against the cited page, read on 2026-12-31 for this pack (supports = what the page states).
The day-4 promo on every channel is the planner's auto_promo from PLAN.json, merged unchanged.
Run from the repo root: PYTHONPATH=src python3 omega-one/community/2027-W01/make_packs.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEK = "2027-W01"
FETCHED = "2026-12-31"
PLAN = json.loads((HERE / "PLAN.json").read_text(encoding="utf-8"))


def S(url, title, supports):
    return {"url": url, "title": title, "supports": supports, "fetched": FETCHED}


# ---------------- DAAS-LUXURY ----------------
CARAT = S("https://4cs.gia.edu/en-us/diamond-carat-weight/", "GIA 4Cs: Diamond Carat Weight",
          "A metric carat is defined as 200 milligrams. Each carat is subdivided into 100 points. Carat measures weight, not size. "
          "If two diamonds are equal in color, clarity and cut, the heavier one would be more rare and the price would likely increase accordingly.")
CFR23 = S("https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-23", "eCFR: 16 CFR Part 23, Guides for the Jewelry, Precious Metals, and Pewter Industries",
          "23.3: when gold plating constitutes at least 1/20th of the weight of the metal in the entire article, the term Gold Filled may be used; "
          "gold plate, overlay and rolled gold plate thresholds are 1/40th; plating of not less than 10 karat fineness. "
          "23.5: solid silver, Sterling Silver, Sterling or Ster. require at least 925/1,000ths pure silver; coin silver requires at least 900/1,000ths pure silver.")
LUX = {
    1: {"type": "image",
        "text": "Five one-carat diamonds together weigh exactly one gram.\n\nA metric carat is 200 milligrams, split into 100 points. So a \"50-point\" stone is half a carat. Carat is weight, not size: a well-cut stone can look larger or smaller than its weight suggests.\n\nSource: GIA.",
        "image": {"headline": "What one carat weighs",
                  "visual": {"kind": "number", "value": "200 mg", "label": "1 metric carat = 100 points"}},
        "hashtags": ["#DAASLuxury", "#Diamonds"],
        "computed": [{"expr": "5*200", "states": 1000}, {"expr": "0.5*100", "states": 50}], "sources": [CARAT]},
    2: {"type": "poll", "text": "Which luxury label should our next Short decode?",
        "poll": {"options": ["Sterling silver stamps", "Gold-filled vs gold-plated", "Diamond carat points", "Watch chronometer tests"]},
        "hashtags": ["#DAASLuxury", "#Craftsmanship"], "sources": []},
    3: {"type": "quiz", "text": "A piece is stamped \"Sterling.\" How much pure silver must it contain under US jewelry guides?",
        "quiz": {"options": ["At least 50%", "At least 75%", "At least 92.5%", "100%"], "correct": 2,
                 "explanation": "The FTC Jewelry Guides say \"Sterling\" needs at least 925/1,000ths pure silver. \"Coin silver\" needs only 900/1,000ths (16 CFR 23.5)."},
        "hashtags": ["#DAASLuxury", "#Silver"],
        "computed": [{"expr": "925/10", "states": 92.5}], "sources": [CFR23]},
    5: {"type": "image",
        "text": "\"Gold filled\" and \"gold plated\" are not the same promise.\n\nUnder the FTC Jewelry Guides, \"Gold Filled\" means the gold layer is at least 1/20th of the metal's weight, and it must be at least 10 karat. Rolled gold plate can carry half that: 1/40th.\n\nSource: 16 CFR Part 23.",
        "image": {"headline": "Gold share by weight, minimum",
                  "visual": {"kind": "compare", "left": {"title": "Gold Filled", "points": ["at least 1/20th", "10 karat or finer"]}, "right": {"title": "Rolled gold plate", "points": ["at least 1/40th", "10 karat or finer"]}}},
        "hashtags": ["#DAASLuxury", "#Gold"], "sources": [CFR23]},
    6: {"type": "text",
        "text": "Two diamonds can match in color, clarity and cut and still differ sharply in price.\n\nGIA says the heavier one is rarer, so its price would likely be higher. That is why stones are weighed to the point, a hundredth of a carat, and why carat measures weight, not how big a stone looks.\n\nSource: GIA.\n\nWe decode one luxury measure per Short; subscribe if you want the next one.",
        "hashtags": ["#DAASLuxury", "#Gemstones"], "sources": [CARAT]},
    7: {"type": "quiz", "text": "A jeweller calls a diamond a \"75-pointer.\" How heavy is it?",
        "quiz": {"options": ["75 milligrams", "Three-quarters of a carat", "7.5 carats", "75 grams"], "correct": 1,
                 "explanation": "One carat is 100 points, so 75 points is 0.75 carat. A carat is 200 milligrams, so that stone weighs 150 milligrams (GIA)."},
        "hashtags": ["#DAASLuxury", "#Diamonds"],
        "computed": [{"expr": "0.75*200", "states": 150}, {"expr": "0.75*100", "states": 75}], "sources": [CARAT]},
}

# ---------------- DAAS-TECH ----------------
USBPD = S("https://www.usb.org/usb-charger-pd", "USB-IF: USB Charger (USB Power Delivery)",
          "delivering up to 240W of power over full featured USB Type-C cable and connector; USB PD was limited to 100W using a solution based on 20V "
          "using USB Type-C cables rated at 5A; new 28V, 36V, and 48V fixed voltages enable up to 140W, 180W and 240W power levels, respectively.")
NIST = S("https://physics.nist.gov/cuu/Units/binary.html", "NIST: Prefixes for binary multiples",
         "kibi Ki 2^10, mebi Mi 2^20, gibi Gi 2^30, tebi Ti 2^40; 1 Kibit = 2^10 bit = 1024 bit; 1 kbit = 10^3 bit = 1000 bit; "
         "approved by the International Electrotechnical Commission (IEC) in December 1998.")
FTCPH = S("https://consumer.ftc.gov/articles/phone-scams", "FTC: Phone Scams",
          "Anyone who insists that you can only pay by wire transfer, gift card, cryptocurrency or payment app is a scammer; "
          "Scammers can make any name or number show up on your caller ID. That's called spoofing; if it looks like the call is from a local number, "
          "it could be a scammer calling from anywhere in the world; no government agency is going to call you out of the blue and ask for sensitive information; hang up.")
TEC = {
    1: {"type": "image",
        "text": "The newest USB-C charging standard can carry up to 240 watts, not 100.\n\nFor years USB Power Delivery topped out at 100W, at 20 volts. New 28V, 36V and 48V levels allow 140W, 180W and 240W, over a full-featured USB-C cable.\n\nSource: USB-IF.",
        "image": {"headline": "USB-C power, by voltage",
                  "visual": {"kind": "bars", "title": "Maximum watts", "items": [["20V", 100], ["28V", 140], ["36V", 180], ["48V", 240]], "highlight": 3}},
        "hashtags": ["#DAASTech", "#USBC", "#Charging"], "sources": [USBPD]},
    2: {"type": "poll", "text": "Which tech number confuses you most?",
        "poll": {"options": ["Charger watts", "Storage that never adds up", "Wi-Fi speeds", "Battery health percent"]},
        "hashtags": ["#DAASTech", "#Gadgets"], "sources": []},
    3: {"type": "quiz", "text": "Your new 1 TB drive shows about 931 GB in your computer. Where did the rest go?",
        "quiz": {"options": ["It's hidden malware", "Nowhere: 1,000 vs 1,024 counting", "The factory kept a backup", "It's reserved for updates"], "correct": 1,
                 "explanation": "Drive makers count a terabyte as 10^12 bytes. Many systems count in powers of 2 (a gibibyte is 2^30 bytes), so 10^12 bytes shows as about 931 (NIST)."},
        "hashtags": ["#DAASTech", "#Storage"],
        "computed": [{"expr": "10**12/2**30", "states": 931.3}], "sources": [NIST]},
    5: {"type": "image",
        "text": "A call from a local number is not proof it's local.\n\nThe FTC says scammers can make any name or number appear on caller ID. That's spoofing. A \"local\" call could come from anywhere in the world.\n\nSource: FTC.",
        "image": {"headline": "Caller ID can be faked",
                  "visual": {"kind": "compare", "left": {"title": "What you see", "points": ["a local number", "a familiar name"]}, "right": {"title": "What it can be", "points": ["a spoofed ID", "a caller anywhere"]}}},
        "hashtags": ["#DAASTech", "#Scams"], "sources": [FTCPH]},
    6: {"type": "text",
        "text": "One payment request tells you it's a scam, whatever the caller says.\n\nThe FTC puts it plainly: anyone who insists you can only pay by wire transfer, gift card, cryptocurrency or a payment app is a scammer. And no government agency will call out of the blue asking for sensitive information. Hang up.\n\nSource: FTC.\n\nWe explain one scam signal at a time; subscribe if you want the next one before it reaches you.",
        "hashtags": ["#DAASTech", "#ScamAlert"], "sources": [FTCPH]},
    7: {"type": "quiz", "text": "A charger and cable both support USB PD at 240W. What voltage gets them there?",
        "quiz": {"options": ["5V", "20V", "28V", "48V"], "correct": 3,
                 "explanation": "USB Power Delivery reaches 240W at its new 48V level. 28V allows 140W and 36V allows 180W; the older ceiling was 100W at 20V (USB-IF)."},
        "hashtags": ["#DAASTech", "#USBC"], "sources": [USBPD]},
}

# ---------------- DAAS-FINANCE (tier C) ----------------
IRS401 = S("https://www.irs.gov/newsroom/401k-limit-increases-to-25500-for-2027-ira-limit-remains-7500", "IRS: 401(k) limit increases to $25,500 for 2027, IRA limit remains $7,500",
           "2027 elective deferral limit for 401(k), 403(b), governmental 457 plans and the Thrift Savings Plan increased to $25,500, up from $24,500 for 2026; "
           "catch-up for age 50 and over increased to $8,500, up from $8,000 for 2026; for 2027, the higher catch-up limit for ages 60, 61, 62 and 63 is $11,750; "
           "the limit on annual contributions to an Individual Retirement Account remains $7,500; IRA catch-up remains $1,100; "
           "SIMPLE limit $17,500, up from $17,000 for 2026.")
SSA = S("https://www.ssa.gov/news/en/cola/factsheets/2027.html", "SSA: 2027 Cost-of-Living Adjustment (COLA) Fact Sheet",
        "3.6 percent COLA for 2027; average retired worker benefit before the COLA $2,095, after $2,170; taxable maximum $184,500 in 2026, $192,300 in 2027; "
        "SSI federal payment standard individual $994/mo in 2026, $1,029/mo in 2027; employee tax rate 7.65 percent: OASDI 6.2 percent, HI 1.45 percent.")
FIN = {
    1: {"type": "image",
        "text": "You can put $25,500 into a 401(k) in 2027, $1,000 more than last year.\n\nThe IRS raised the employee deferral limit from $24,500. It also covers 403(b), most 457 plans and the federal Thrift Savings Plan. Education only.\n\nSource: IRS.",
        "image": {"headline": "401(k) employee limit",
                  "visual": {"kind": "bars", "title": "Elective deferral limit, $", "items": [["2026", 24500], ["2027", 25500]], "highlight": 1}},
        "hashtags": ["#DAASFinance", "#401k", "#Retirement"],
        "computed": [{"expr": "25500-24500", "states": 1000}], "sources": [IRS401]},
    2: {"type": "poll", "text": "Which 2027 money number do you want explained in a Short? Education only.",
        "poll": {"options": ["401(k) catch-up at 60-63", "IRA limit", "Social Security COLA", "SIMPLE IRA limit"]},
        "hashtags": ["#DAASFinance", "#MoneyTips"], "sources": []},
    3: {"type": "quiz", "text": "What happened to the IRA contribution limit when the 401(k) limit rose for 2027?",
        "quiz": {"options": ["It rose to $8,500", "It stayed at $7,500", "It fell to $7,000", "It was removed"], "correct": 1,
                 "explanation": "The IRS says the IRA limit remains $7,500 for 2027, with the age-50 catch-up still $1,100. Education only (IRS)."},
        "hashtags": ["#DAASFinance", "#IRA"], "sources": [IRS401]},
    5: {"type": "image",
        "text": "Savers aged 60 to 63 get a bigger 401(k) catch-up than anyone over 50.\n\nFor 2027 it's $11,750, against $8,500 for other savers 50 and over. The regular limit is $25,500 on top. Education only.\n\nSource: IRS.",
        "image": {"headline": "2027 catch-up, by age",
                  "visual": {"kind": "bars", "title": "Catch-up limit, $", "items": [["Age 50+", 8500], ["Ages 60-63", 11750]], "highlight": 1}},
        "hashtags": ["#DAASFinance", "#Retirement"], "sources": [IRS401]},
    6: {"type": "text",
        "text": "Social Security checks got bigger this month.\n\nThe 2027 adjustment is 3.6%. SSA says the average retired worker's benefit goes from $2,095 to $2,170 a month after the 2027 adjustment, about $75 more. Your own amount depends on your record. Education only.\n\nSource: SSA.\n\nWe turn one official number into plain math each week; subscribe if that helps you plan.",
        "hashtags": ["#DAASFinance", "#SocialSecurity"],
        "computed": [{"expr": "2170-2095", "states": 75}], "sources": [SSA]},
    7: {"type": "quiz", "text": "What's the 2027 employee limit for a SIMPLE IRA, the plan many small employers offer?",
        "quiz": {"options": ["$7,500", "$17,500", "$25,500", "$34,000"], "correct": 1,
                 "explanation": "The SIMPLE limit is $17,500 for 2027, up from $17,000. The 401(k) limit is $25,500 and the IRA limit $7,500. Education only (IRS)."},
        "hashtags": ["#DAASFinance", "#SmallBusiness"], "sources": [IRS401]},
}

# ---------------- DAAS-BUSINESS ----------------
MILE = S("https://www.irs.gov/newsroom/irs-sets-an-increase-in-the-business-standard-mileage-rate-to-76-point-5-cents-per-mile-for-2027", "IRS: business standard mileage rate 76.5 cents per mile for 2027",
         "Beginning Jan. 1, 2027: 76.5 cents per mile driven for business use, up .5 cents from July 2026; 76 cents from July 1 to Dec. 31, 2026, up from the 72.5 cent rate for Jan. 1-June 30, 2026; "
         "22.5 cents per mile for medical purposes; 14 cents per mile driven in service of charitable organizations, equal to the rate in 2026.")
BIZ = {
    1: {"type": "image",
        "text": "Every business mile you drive in 2027 is worth 76.5 cents at tax time.\n\nThat's the new IRS standard mileage rate, up from 76 cents for late 2026 and 72.5 cents for its first half. Keep a log: date, purpose, miles.\n\nSource: IRS.",
        "image": {"headline": "IRS business mileage rate",
                  "visual": {"kind": "bars", "title": "Cents per mile", "items": [["Jan-Jun 2026", 72.5], ["Jul-Dec 2026", 76], ["2027", 76.5]], "highlight": 2}},
        "hashtags": ["#DAASBusiness", "#SmallBusiness", "#Taxes"], "sources": [MILE]},
    2: {"type": "poll", "text": "Which 2027 number matters most to your business?",
        "poll": {"options": ["Mileage rate", "Payroll tax wage cap", "401(k) limits", "Charity mileage"]},
        "hashtags": ["#DAASBusiness", "#Entrepreneur"], "sources": []},
    3: {"type": "quiz", "text": "Up to what salary does an employer pay the 6.2% Social Security tax in 2027?",
        "quiz": {"options": ["$168,600", "$184,500", "$192,300", "No limit"], "correct": 2,
                 "explanation": "SSA set the 2027 taxable maximum at $192,300, up from $184,500. Pay above it owes no Social Security tax; the 1.45% Medicare part has no such cap on this list (SSA)."},
        "hashtags": ["#DAASBusiness", "#Payroll"], "sources": [SSA]},
    5: {"type": "image",
        "text": "10,000 business miles in 2027 equals a $7,650 mileage deduction.\n\nThat's 10,000 times the IRS rate of 76.5 cents. Same miles at early 2026's 72.5 cents: $7,250. Records decide whether you can claim it.\n\nSource: IRS.",
        "image": {"headline": "10,000 business miles",
                  "visual": {"kind": "bars", "title": "Mileage deduction, $", "items": [["At 72.5 cents", 7250], ["At 76.5 cents", 7650]], "highlight": 1}},
        "hashtags": ["#DAASBusiness", "#TaxTips"],
        "computed": [{"expr": "10000*0.765", "states": 7650}, {"expr": "10000*0.725", "states": 7250}], "sources": [MILE]},
    6: {"type": "text",
        "text": "Every paycheck you run costs 7.65% more than the wage itself.\n\nThat's the employer's matching share: 6.2% for Social Security and 1.45% for Medicare, the same rate the employee pays. On a $4,000 paycheck it's $306.\n\nSource: SSA.\n\nWe price one business rule per Short; subscribe if you run payroll.",
        "hashtags": ["#DAASBusiness", "#Payroll"],
        "computed": [{"expr": "4000*0.0765", "states": 306}], "sources": [SSA]},
    7: {"type": "quiz", "text": "Driving for a charity in 2027: what can you count per mile?",
        "quiz": {"options": ["14 cents", "22.5 cents", "76.5 cents", "Nothing"], "correct": 0,
                 "explanation": "The IRS charitable rate is 14 cents a mile, unchanged from 2026. Business miles are 76.5 cents and medical miles 22.5 cents (IRS)."},
        "hashtags": ["#DAASBusiness", "#Charity"], "sources": [MILE]},
}

# ---------------- MONEY-SYSTEMS (tier C) ----------------
FDIC = S("https://www.fdic.gov/resources/deposit-insurance/understanding-deposit-insurance", "FDIC: Understanding Deposit Insurance",
         "FDIC deposit insurance covers $250,000 per depositor, per FDIC-insured bank, for each account ownership category; covered: checking, NOW, savings, "
         "money market deposit accounts, CDs, cashier's checks; not insured: stock investments, bond investments, mutual funds, annuities, life insurance policies, "
         "safe deposit boxes, U.S. Treasury bills, bonds or notes, municipal securities, crypto assets.")
MON = {
    1: {"type": "image",
        "text": "$994 a month last year, $1,029 now: the federal SSI payment just rose $35.\n\nOver 12 months that's $420 more for an individual at the full federal rate. Education only.\n\nSource: SSA.",
        "image": {"headline": "Federal SSI payment, individual",
                  "visual": {"kind": "bars", "title": "Dollars a month", "items": [["2026", 994], ["2027", 1029]], "highlight": 1}},
        "hashtags": ["#TheMoneySystems", "#SSI"],
        "computed": [{"expr": "1029-994", "states": 35}, {"expr": "(1029-994)*12", "states": 420}], "sources": [SSA]},
    2: {"type": "poll", "text": "Which side-by-side money comparison should we run next? Education only.",
        "poll": {"options": ["Savings account vs CD", "Bank vs crypto exchange", "Two pay raises", "Two loan rates"]},
        "hashtags": ["#TheMoneySystems", "#MoneyMath"], "sources": []},
    3: {"type": "quiz", "text": "Your bank fails. Which of these is covered by FDIC insurance?",
        "quiz": {"options": ["Crypto bought through the bank", "A certificate of deposit", "Mutual funds sold at the branch", "Treasury bills"], "correct": 1,
                 "explanation": "CDs are deposits, so FDIC insurance covers them. Crypto, mutual funds and Treasury bills are not FDIC-insured, even when sold by an insured bank. Education only (FDIC)."},
        "hashtags": ["#TheMoneySystems", "#Banking"], "sources": [FDIC]},
    5: {"type": "image",
        "text": "A $192,300 salary pays $483.60 more Social Security tax in 2027 than in 2026.\n\nThe taxable maximum rose from $184,500 to $192,300. The extra $7,800 is taxed at the 6.2% employee rate. Education only.\n\nSource: SSA.",
        "image": {"headline": "Same pay, new wage cap",
                  "visual": {"kind": "compare", "left": {"title": "2026 cap", "points": ["$184,500", "6.2% employee tax"]}, "right": {"title": "2027 cap", "points": ["$192,300", "+$483.60 tax"]}}},
        "hashtags": ["#TheMoneySystems", "#Payroll"],
        "computed": [{"expr": "192300-184500", "states": 7800}, {"expr": "(192300-184500)*0.062", "states": 483.6}], "sources": [SSA]},
    6: {"type": "text",
        "text": "$250,000 is not a limit per person. It's per person, per bank, per ownership category.\n\nThat's the FDIC rule. A single account and a joint account at the same bank are different categories, so each can be insured separately. Education only.\n\nSource: FDIC.\n\nWe run one money rule through real numbers each week; subscribe if you like the math.",
        "hashtags": ["#TheMoneySystems", "#FDIC"], "sources": [FDIC]},
    7: {"type": "quiz", "text": "Age 50 or over in 2027. What's the most you can defer into a 401(k) with catch-up?",
        "quiz": {"options": ["$25,500", "$32,500", "$34,000", "$37,250"], "correct": 2,
                 "explanation": "$25,500 regular limit plus the $8,500 age-50 catch-up is $34,000. Ages 60 to 63 get a larger $11,750 catch-up instead. Education only (IRS)."},
        "hashtags": ["#TheMoneySystems", "#401k"],
        "computed": [{"expr": "25500+8500", "states": 34000}], "sources": [IRS401]},
}

# ---------------- DAAS-FACTS ----------------
SUNRISE = S("https://earthsky.org/tonight/latest-sunrises-for-midnorthern-latitudes-in-early-january/", "EarthSky: Latest sunrises late December and early January",
            "if you're at a mid-northern latitude you've still not experienced your latest sunrise of the year; earliest sunset in early December; "
            "shortest day around December 21; latest sunrise in early January; Earth is tilted 23.5 degrees on its axis and its orbit isn't a perfect circle.")
TAD = S("https://www.timeanddate.com/astronomy/earliest-sunset.html", "timeanddate: Why Isn't the Year's Earliest Sunset on the Winter Solstice?",
        "New York (40 degrees 43' North): latest sunrise January 3 and 4, 2025 at 7:20 am EST; earliest sunset December 7, 2024 at 4:28 pm EST; "
        "explained by two factors: the equation of time and a location's latitude.")
WOLF = S("https://earthsky.org/tonight/january-full-moon-is-the-wolf-moon/", "EarthSky: January Wolf Moon is the closest supermoon of 2027",
         "The crest of the January 2027 full moon will fall at 12:17 UTC on January 22; this will be the closest full supermoon of 2027; "
         "it will lie 222,229 miles (357,644 kilometers) from Earth; average distance 240,000 miles; exceeds the brightness of an average-sized full moon by some 16%; "
         "disk size up to 8% larger.")
SNOW = S("https://www.noaa.gov/stories/how-do-snowflakes-form-science-behind-snow", "NOAA: How do snowflakes form?",
         "a six-sided snowflake; the six arms reflect the internal order of the crystal's water molecules; individual snowflakes all follow slightly different paths "
         "from the sky to the ground; long needle-like crystals at 23 degrees F and very flat plate-like crystals at 5 degrees F; temperature determines the basic shape.")
FAC = {
    1: {"type": "image",
        "text": "The days are getting longer, yet your sunrise is still near its latest of the year.\n\nIn New York the latest sunrise comes around January 3 and 4, at about 7:20 a.m., two weeks after the shortest day of December 21. Earth's tilt and its oval orbit cause the offset.\n\nSources: EarthSky, timeanddate.",
        "image": {"headline": "Latest sunrise is not on the solstice",
                  "visual": {"kind": "compare", "left": {"title": "Shortest day", "points": ["around December 21"]}, "right": {"title": "Latest sunrise", "points": ["January 3-4", "about 7:20 a.m. (New York)"]}}},
        "hashtags": ["#DAASFacts", "#Sunrise", "#Winter"], "sources": [SUNRISE, TAD]},
    2: {"type": "poll", "text": "Which winter question should our next Short answer?",
        "poll": {"options": ["Why snowflakes have six arms", "Why sunrise keeps getting later", "Why frost beats the thermometer", "Why ice is slippery"]},
        "hashtags": ["#DAASFacts", "#Science"], "sources": []},
    3: {"type": "quiz", "text": "Why does almost every snowflake have six arms?",
        "quiz": {"options": ["Wind folds them that way", "The order of its water molecules", "Dust shapes each arm", "It's a myth: most have eight"], "correct": 1,
                 "explanation": "NOAA says the six arms reflect the internal order of the crystal's water molecules. Each flake still takes a slightly different path down, which is why they differ."},
        "hashtags": ["#DAASFacts", "#Snowflakes"], "sources": [SNOW]},
    5: {"type": "image",
        "text": "Mark January 22: the year's closest full supermoon.\n\nThe Wolf Moon will sit 222,229 miles away, against an average near 240,000, and look up to 8% larger and about 16% brighter than an average full moon.\n\nSource: EarthSky.",
        "image": {"headline": "January 22: closest supermoon",
                  "visual": {"kind": "bars", "title": "Earth-Moon distance, miles", "items": [["Average", 240000], ["Jan 22 full moon", 222229]], "highlight": 1}},
        "hashtags": ["#DAASFacts", "#Supermoon", "#WolfMoon"], "sources": [WOLF]},
    6: {"type": "text",
        "text": "The shape of a snowflake tells you the temperature it grew in.\n\nNOAA says long, needle-like crystals form near 23°F, and very flat plates near 5°F. Temperature sets the basic shape; humidity matters less. Catch one on a dark glove this week and look.\n\nSource: NOAA.\n\nWe explain one thing you can see outside each week; subscribe if you want the next one.",
        "hashtags": ["#DAASFacts", "#Snow"], "sources": [SNOW]},
    7: {"type": "quiz", "text": "In New York, which comes first: the earliest sunset or the shortest day?",
        "quiz": {"options": ["The shortest day", "The earliest sunset", "They're the same day", "The latest sunrise"], "correct": 1,
                 "explanation": "The earliest sunset came around December 7 (4:28 p.m.), two weeks before the shortest day. The latest sunrise follows around January 3-4 (timeanddate, EarthSky)."},
        "hashtags": ["#DAASFacts", "#Astronomy"], "sources": [TAD, SUNRISE]},
}

CHANNELS = [("DAAS-LUXURY", "LUX", LUX), ("DAAS-TECH", "TEC", TEC), ("DAAS-FINANCE", "FIN", FIN),
            ("DAAS-BUSINESS", "BIZ", BIZ), ("MONEY-SYSTEMS", "MON", MON), ("DAAS-FACTS", "FAC", FAC)]


def pack(channel, prefix, posts):
    plan = PLAN["channels"][channel]
    promos = {p["post_id"]: p for p in plan["auto_promos"]}
    out = {"schema": 1, "channel_key": channel, "week": WEEK, "status": "PREPARED_NOT_SCHEDULED", "posts": []}
    for i, slot in enumerate(plan["slots"], 1):
        pid = slot["post_id"]
        assert pid == f"{prefix}-P-2027W01-{i:02d}", pid
        if pid in promos:
            out["posts"].append(promos[pid])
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
