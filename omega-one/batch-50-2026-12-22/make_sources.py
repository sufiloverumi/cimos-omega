"""Batch 50 (2026-12-22) sources: next_script_batch from the render_request plan (MON 2, FAC 2, LUX 2, TEC 2, FIN 1, BIZ 1;
10 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 14/24. Every source was fetched in this run
(2026-12-22 UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched
page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched. Content IDs continue at -003 because
batch 49 used 20261222-001 and -002. E7: one script per two-script channel ends with a loop callback to its hook.
Run: python3 omega-one/batch-50-2026-12-22/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-22"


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


# ---------------------------------------------------------------- shared sources
S_CD_ASK = s("https://consumerfinance.gov/ask-cfpb/what-should-i-do-if-i-do-not-get-a-closing-disclosure-three-days-before-my-mortgage-closing-en-1911",
             "CFPB Ask: What should I do if I do not get a Closing Disclosure three days before my mortgage closing?",
             "Your lender is required to send you a Closing Disclosure that you must receive at least three business days before your closing; if you have not received this document, you should request one from your lender immediately; you should also not go through with the closing until you receive and review the Closing Disclosure; compare them to your Loan Estimate; make sure that there are no errors and that you understand the reason for any increase in fees or discrepancies.")
S_CD_BLOG = s("https://www.consumerfinance.gov/about-us/blog/know-before-you-owe-closing-disclosure/",
              "CFPB blog: Know Before You Owe: Closing Disclosure",
              "The Closing Disclosure is a five-page form that helps you understand the key features, costs, and risks of your mortgage loan; the rule requires lenders to send you the Closing Disclosure at least three business days before you finalize your loan; this gives you time to compare your Closing Disclosure to your Loan Estimate.")
S_LE = s("https://www.consumerfinance.gov/ask-cfpb/slug-en-1995", "CFPB Ask: What is a Loan Estimate?",
         "A Loan Estimate is a three-page form that you receive after applying for a mortgage; the lender must provide you a Loan Estimate within three business days of receiving your application; it includes the estimated interest rate, monthly payment, and total closing costs for the loan; all lenders are required to use the same standard Loan Estimate form, which makes it easier to compare mortgage loans.")
S_FTC_TS = s("https://www.consumer.ftc.gov/articles/0346-tech-support-scams", "FTC: How To Spot, Avoid, and Report Tech Support Scams",
             "Scams often start with a fake pop-up warning that looks like it's from a well-known company and urges you to call a phone number; real security pop-up warnings and messages will never ask you to call a phone number; legitimate tech companies won't contact you by phone, email, or text message to tell you there's a problem with your computer; scammers ask for remote access to your computer and pretend to scan it for viruses; they often insist that you pay with gift cards, a wire transfer, a bank transfer, cryptocurrency, or a payment app, which is like using cash: once you pay, it's hard to get your money back; report it at ReportFraud.ftc.gov.")

ITEMS = {
"MONEY-SYSTEMS": [
 {"n": 3, "title": "Debt-to-Income Ratio: Why $2,000 on $6,000 Is 33%",
  "title_candidates": ["Debt-to-Income Ratio: Why $2,000 on $6,000 Is 33%",
                       "Debt-to-Income Ratio Explained With One CFPB Example",
                       "DTI Ratio: The 36% Guideline and the 43% Ceiling",
                       "Debt-to-Income Ratio: What Lenders See Before You Apply"],
  "script": "$2,000 of debt payments on $6,000 of income: that's a 33% debt-to-income ratio. The Consumer Financial Protection Bureau defines DTI as all your monthly debt payments divided by your gross monthly income. Its example: a $1500 mortgage, a $100 auto loan and $400 of other debts make $2,000 a month. Divide by $6,000 of gross income, and the DTI is 33%. Lenders use it to judge your ability to repay, and their limits differ. The CFPB's planning tool suggests homeowners keep total DTI at 36 percent or less, mortgage included, though some lenders go up to 43 percent or higher. For renters, leaving rent out, the guide is 15-20 percent or less. Run your own two numbers before you apply. Follow The Money Systems for the loan math lenders run on you.",
  "scenes": [sc("$2,000 on $6,000 = 33% DTI", "hook two numbers", cmp("Monthly debt payments", "$2,000", "Gross monthly income", "$6,000")),
             sc("DTI: debts divided by income", "definition", fl("Add monthly debt payments", "Divide by gross monthly income", "Debt-to-income ratio")),
             sc("$1500 + $100 + $400 = $2,000", "worked example", bars("Monthly debt payments", [("Mortgage", 1500), ("Auto loan", 100), ("Other debts", 400)], "$", 0)),
             sc("$2,000 / $6,000 = 33%", "result", num("33%", "debt-to-income ratio")),
             sc("Lenders set different limits", "why it matters", ck("Measures ability to repay", "Limits differ by lender", "Limits differ by loan")),
             sc("Homeowners: 36% guide, 43% ceiling", "benchmarks", bars("CFPB planning guides", [("Homeowners", 36), ("Some lenders", 43), ("Renters", 20)], "%", 0)),
             sc("Run your two numbers first", "takeaway", fl("Total monthly debts", "Gross monthly income", "Check DTI before applying"))],
  "sources": [s("https://www.consumerfinance.gov/ask-cfpb/what-is-a-debt-to-income-ratio-why-is-the-43-debt-to-income-ratio-important-en-1791/",
                "CFPB Ask: What is a debt-to-income ratio?",
                "Your debt-to-income ratio (DTI) is all your monthly debt payments divided by your gross monthly income; this number is one way lenders measure your ability to manage the monthly payments to repay the money you plan to borrow; different loan products and lenders will have different DTI limits; example: if you pay $1500 a month for your mortgage and another $100 a month for an auto loan and $400 a month for the rest of your debts, your monthly debt payments are $2,000; if your gross monthly income is $6,000, then your debt-to-income ratio is 33 percent ($2,000 is 33% of $6,000)."),
              s("https://files.consumerfinance.gov/f/documents/cfpb_your-money-your-goals_debt_income_calc_tool_2018-11_ADA.pdf",
                "CFPB Your Money, Your Goals: Debt-to-income calculator",
                "Divide your total monthly debt payment by your gross monthly income, before taxes and insurance, and multiply by 100; homeowners: consider maintaining a debt-to-income ratio for all debts of 36 percent or less, your home mortgage is included; some lenders will go up to 43 percent or higher; renters: consider maintaining a debt-to-income ratio for all debts of 15-20 percent or less, your rent is not included; lenders use your debt-to-income ratio when considering your loan application.")],
  "primary_query": "debt-to-income ratio", "hashtags": ["#TheMoneySystems", "#Mortgage", "#DebtToIncome", "#Shorts"],
  "tags": ["debt-to-income ratio", "DTI ratio", "how to calculate DTI", "43 percent DTI", "mortgage approval", "CFPB DTI"],
  "description": "Debt-to-income ratio in one example: $2,000 of monthly debt payments on $6,000 of gross monthly income is a 33% DTI (CFPB). The CFPB's planning tool suggests 36% or less for homeowners, mortgage included (some lenders go to 43% or higher), and 15-20% or less for renters, rent excluded. Education only. Sources: CFPB Ask CFPB; CFPB Your Money, Your Goals DTI tool. Question for you: what does your own DTI come to?",
  "factors": [80, 76, 72, 78, 80, 72, 80], "rationale": "Loan-approval math is core Money Systems cash-flow content; no batch covers DTI, and most explainers quote 43% as a law without the CFPB's own worked example or the separate homeowner and renter guides.",
  "hypothesis": "A two-number worked-example hook ($2,000 on $6,000) with the payoff number in sentence one lifts stayed-to-watch on Money Systems."},
 {"n": 4, "title": "Closing Disclosure: The 3-Business-Day Mortgage Rule",
  "title_candidates": ["Closing Disclosure Late? Don't Close Your Mortgage Yet",
                       "Loan Estimate and Closing Disclosure Timing",
                       "Closing Disclosure Rules: Two Forms, Two Deadlines",
                       "Closing Disclosure and Loan Estimate Deadlines Explained"],
  "script": "Before you close a mortgage, your lender owes you two forms, each on a three-business-day deadline. First, the lender must provide your Loan Estimate within three business days of receiving your application. It's a three-page form with the estimated rate, payment and closing costs, on one standard form for easy comparison. Second, you must receive the Closing Disclosure at least three business days before your closing. It's a five-page form covering the key features, costs and risks of the loan. Compare it with your Loan Estimate, check for errors and ask why any fee increased. If it hasn't arrived, the CFPB says request one immediately and don't close until you review it. Two forms, two deadlines: make your lender meet both. Follow The Money Systems for the cash math behind every closing.",
  "scenes": [sc("2 forms, 3 business days each", "hook stakes", cmp("Loan Estimate", "3 business days after applying", "Closing Disclosure", "3 business days before closing")),
             sc("Loan Estimate: 3 business days", "first deadline", tl(("Application", "lender receives it"), ("3 business days", "Loan Estimate due"))),
             sc("3 pages: rate, payment, costs", "what it shows", ck("Estimated interest rate", "Monthly payment", "Total closing costs")),
             sc("Closing Disclosure: 3 days before", "second deadline", tl(("Closing Disclosure", "received"), ("3 business days", "then closing"))),
             sc("5 pages: features, costs, risks", "what it shows", num("5 pages", "Closing Disclosure")),
             sc("Compare it to your Loan Estimate", "use the days", ck("Check for errors", "Ask why fees increased", "Match the Loan Estimate")),
             sc("No disclosure? Don't close", "loop takeaway", fl("Request it immediately", "Review it", "Then close"))],
  "sources": [S_LE, S_CD_ASK, S_CD_BLOG],
  "primary_query": "closing disclosure", "hashtags": ["#TheMoneySystems", "#Mortgage", "#HomeBuying", "#Shorts"],
  "tags": ["closing disclosure", "loan estimate", "three day rule mortgage", "mortgage closing", "TRID", "CFPB closing disclosure"],
  "description": "Closing Disclosure rules: your lender must provide a three-page Loan Estimate within three business days of your application, and you must receive the five-page Closing Disclosure at least three business days before closing. Compare the two for errors and fee increases; if it hasn't arrived, the CFPB says request it and don't close until you review it. Education only. Sources: CFPB Ask CFPB (Loan Estimate; Closing Disclosure); CFPB blog. Question for you: did your last lender meet both deadlines?",
  "factors": [78, 74, 70, 78, 78, 72, 80], "rationale": "Closing costs are the biggest one-time cash event in real-estate math; no MON script covers the two TRID deadlines, and most home-buying Shorts mention only the Closing Disclosure, not the paired Loan Estimate clock or what to do when it is late.",
  "hypothesis": "A stakes hook (two forms, a deadline) with a question title and a loop ending holds viewers on Money Systems."}],
"DAAS-FACTS": [
 {"n": 3, "title": "Quadrantid Meteor Shower 2027: 100 an Hour, Brief Peak",
  "title_candidates": ["Quadrantid Meteor Shower 2027: 100 an Hour, Brief Peak",
                       "Quadrantid Meteor Shower 2027: When to Watch",
                       "Quadrantids 2027: The Meteor Shower With a 6-Hour Peak",
                       "Quadrantid Meteor Shower: Why Its Peak Is So Short"],
  "script": "The Quadrantids can top 100 meteors an hour, but the peak lasts only about 4-6 hours. For 2027, EarthSky says the peak is predicted around 3:30 UTC on January 4, which is the evening of January 3 in North America. A thin waning crescent Moon won't wash out much. The shower's chief parent isn't a comet but an asteroid named 2003 EH1. The name comes from Quadrans Muralis, a constellation created in 1795 and dropped in 1922, and the meteors now appear to come from Boötes. That radiant sits far to the north, so the shower isn't great from the Southern Hemisphere. Before dawn is the best time to watch, no matter where you are. Miss those few hours, and you wait another year. Follow DAAS Facts for the sky events worth setting an alarm for.",
  "scenes": [sc("100 an hour, for 4-6 hours", "hook contrast", bars("Quadrantids 2027", [("Meteors per hour", 100), ("Peak hours", 6)], "", 0)),
             sc("Peak: Jan 4, 3:30 UTC", "timing", tl(("Jan 3 evening", "North America"), ("Jan 4, 3:30 UTC", "predicted peak"))),
             sc("Thin waning crescent Moon", "moon", num("Crescent", "little moonlight")),
             sc("Parent: asteroid 2003 EH1", "origin", cmp("Most famous showers", "named for their radiant", "Quadrantids", "asteroid 2003 EH1")),
             sc("A constellation dropped in 1922", "the name", tl(("1795", "Quadrans Muralis created"), ("1922", "dropped"), ("Today", "radiant in Boötes"))),
             sc("Best from the north, before dawn", "where and when", ck("Northern Hemisphere", "Before dawn", "Dark sky")),
             sc("Miss it, wait a year", "payoff", fl("Check your time zone", "Go out before dawn", "Look northeast"))],
  "sources": [s("https://earthsky.org/astronomy-essentials/everything-you-need-to-know-quadrantid-meteor-shower/", "EarthSky: 2027 Quadrantid meteor shower has narrow peak on January 3-4 (Dec 18, 2026)",
                "Some 100 meteors per hour under a dark sky; an exceedingly narrow peak, in this case lasting only about 4-6 hours; AMS and IMO predicting 3:30 UTC on January 4, the evening of January 3 for North America; the moon in a waning crescent phase; the chief object that spawns the Quadrantids is an asteroid named 2003 EH1; Quadrans Muralis was created by Lalande in 1795 and dropped by the IAU in 1922; the radiant appears in the constellation Boötes; the radiant is far north, so the shower isn't great for the Southern Hemisphere; before dawn is the best time to watch, no matter where you are."),
              s("https://starwalk.space/en/news/20056067-5690-9270-BC92-E3218DE7E486", "Star Walk: Quadrantids 2027: The First Major Meteor Shower of the Year",
                "Peak of activity: January 4, around 3:30 GMT/UTC; meteors/hour: 120; the peak will last only about six hours; thin waning crescent Moon; parent body: asteroid 2003 EH1; radiant location: constellation Bootes; the name comes from the now-defunct constellation Quadrans Muralis, introduced by Jerome Lalande in 1795; visible from the Northern Hemisphere; active December 28 to January 12.")],
  "primary_query": "Quadrantid meteor shower", "hashtags": ["#DAASFacts", "#MeteorShower", "#Astronomy", "#Shorts"],
  "tags": ["Quadrantid meteor shower", "Quadrantids 2027", "meteor shower January 2027", "2003 EH1", "best time to see meteors"],
  "description": "Quadrantid meteor shower 2027: up to about 100 meteors an hour, but the peak lasts only about 4-6 hours, predicted around 3:30 UTC on January 4 (the evening of January 3 in North America), under a thin crescent Moon. Its parent is asteroid 2003 EH1, and its name comes from a constellation dropped in 1922. Sources: EarthSky; Star Walk. Question for you: will you set an alarm for it?",
  "factors": [82, 78, 74, 76, 80, 74, 78], "rationale": "Seasonal: the first major shower of 2027 peaks within two weeks; no batch covers it, and most posts give a date without the few-hour peak, the asteroid parent or the vanished constellation behind the name.",
  "hypothesis": "A contrast hook (100 an hour, but only hours long) with a number title lifts stayed-to-watch on Facts sky-event Shorts."},
 {"n": 4, "title": "New Year's Eve Ball Drop: It Began With Sailors in 1829",
  "title_candidates": ["Why a Ball Drops on New Year's Eve: Sailors' Clocks",
                       "New Year's Ball Drop: It Began as a Signal for Ships",
                       "The Ball Drop Was a Navy Time Signal First",
                       "Times Square Ball Drop History Starts With Sailors"],
  "script": "The Times Square ball drop copies a signal sailors once used to set their ship clocks. Knowing the correct time let sailors work out their longitude. In 1829, Royal Navy Captain Robert Wauchope set up a time ball mechanism in Portsmouth, England, and in 1833 the Royal Observatory at Greenwich put a time ball on its roof, which still drops at 1 p.m. Captains watched it fall and checked their chronometers. New York got one in 1877, on the Western Union building. In 1907, the first New Year's Eve ball descended in Times Square: iron and wood, 700 pounds, 100 light bulbs. It has dropped every year except 1942 and 1943, during wartime dimouts. So every New Year's countdown ends on a signal built for sailors' clocks. Follow DAAS Facts for the history hiding inside holiday traditions.",
  "scenes": [sc("The ball drop was a ship signal", "hook statement", cmp("Then", "time ball for sailors", "Now", "New Year's Eve ball")),
             sc("Correct time = longitude", "why sailors cared", fl("Know the exact time", "Compare with local time", "Find longitude")),
             sc("1829 Portsmouth, 1833 Greenwich", "first time balls", tl(("1829", "Portsmouth time ball"), ("1833", "Greenwich time ball"))),
             sc("Ball falls, captains check clocks", "how it worked", fl("Ball drops at 1 p.m.", "Captains watch", "Chronometers checked")),
             sc("New York's time ball: 1877", "New York", num("1877", "Western Union building time ball")),
             sc("1907: 700 pounds, 100 bulbs", "first New Year's ball", ck("Iron and wood", "700 pounds", "100 light bulbs")),
             sc("Skipped only 1942 and 1943", "loop payoff", tl(("1907", "first drop"), ("1942-1943", "wartime dimouts"), ("Today", "still dropping")))],
  "sources": [s("https://southstreetseaportmuseum.org/time-balls/", "South Street Seaport Museum: Time Balls (Oct 31, 2024)",
                "Knowing the correct time enabled sailors to determine their longitude; in 1829, Royal Navy Captain Robert Wauchope set up a time ball mechanism in Portsmouth, England; in 1833 the Royal Observatory in Greenwich erected its own time ball that is still active today; when captains saw the ball drop they checked their chronometers against the official time; New Yorkers first got their own real time ball in September of 1877, on the Western Union Building at 195 Broadway."),
              s("https://www.smithsonianmag.com/smart-news/the-first-ever-times-square-ball-drop-was-held-atop-the-new-york-times-headquarters-on-this-day-in-1907-starting-a-cherished-tradition-180985753/",
                "Smithsonian Magazine: The First-Ever Times Square Ball Drop Was Held in 1907 (Dec 31, 2024)",
                "The first ball drop in 1907 used an iron and wood ball weighing 700 pounds, five feet in diameter and covered in 100 lightbulbs; in 1833, the Royal Observatory at Greenwich installed a time ball on its roof so ships could coordinate their times; the ball has dropped every year except 1942 and 1943, when wartime dimouts prohibited excessive light."),
              s("https://www.npr.org/2024/12/31/nx-s1-5235245/new-years-eve-ball-drop-times-square", "NPR: Why do we drop a ball on New Year's Eve? (Dec 31, 2024)",
                "The ball drop has been a fixture of New Year's Eve since 1907; the original was a 700-pound ball of iron and wood with 100 light bulbs; the Greenwich time ball drops at 1 p.m.; the ball dropped every year except 1942 and 1943, due to lighting restrictions during World War II.")],
  "primary_query": "ball drop", "hashtags": ["#DAASFacts", "#NewYearsEve", "#History", "#Shorts"],
  "tags": ["ball drop history", "Times Square ball drop", "time ball", "why does the ball drop", "New Year's Eve history"],
  "description": "Ball drop history: the Times Square New Year's Eve ball copies the time ball, a signal sailors used to check their chronometers and find longitude (Portsmouth 1829, Greenwich 1833, New York 1877). The first ball in 1907 was iron and wood, 700 pounds, with 100 light bulbs, and it has dropped every year except 1942 and 1943. Sources: South Street Seaport Museum; Smithsonian Magazine; NPR. Question for you: will you think of sailors at midnight?",
  "factors": [80, 80, 72, 74, 78, 74, 76], "rationale": "Seasonal: New Year's Eve falls inside the next 10 days; no batch covers it, and most ball-drop posts start in 1907 and skip the navigation time ball that explains why a falling ball marks a moment at all.",
  "hypothesis": "A plain statement hook with a payoff title and a loop ending tests whether a history reveal holds Facts viewers without a number."}],
"DAAS-LUXURY": [
 {"n": 3, "title": "Champagne Bottle Sizes: From 20 cl to a 30-Liter Giant",
  "title_candidates": ["Champagne Bottle Sizes: From 20 cl to a 30-Liter Giant",
                       "Champagne Bottle Sizes Explained: Magnum to Melchizedek",
                       "Champagne Bottle Names: What a Methuselah Holds",
                       "Champagne Bottle Sizes: 14 Official Formats"],
  "script": "One Champagne bottle can hold 30 liters, as much as 40 standard bottles. The standard bottle is 750ml, a size the Bordeaux wine council says was set in 1866. The Comité Champagne lists 14 sizes. The smallest is the quart at 20 centilitres, then the half bottle at 37.5. A magnum is effectively a double bottle, 1.5 liters. A Jeroboam holds 3 liters, a Rehoboam 4.5 and a Methuselah 6, the same as 8 bottles. Then come the Salmanazar at 9 liters, the Balthazar at 12 and the Nebuchadnezzar at 15. The giants include the Primat at 27 liters and, at the top, the Melchizedek, also called Midas, at 30. Next time a Methuselah reaches the table, count on 8 bottles. Follow DAAS Luxury for the rules behind celebration bottles.",
  "scenes": [sc("30 liters in one bottle", "hook number", num("30 L", "Melchizedek, about 40 bottles")),
             sc("Standard bottle: 750ml since 1866", "baseline", num("750ml", "the standard bottle")),
             sc("14 official sizes", "the list", bars("Small formats", [("Quart", 20), ("Half", 37.5), ("Bottle", 75)], "cl", 2)),
             sc("Magnum: a double bottle", "magnum", cmp("Bottle", "750ml", "Magnum", "1.5 L")),
             sc("3, 4.5 and 6 liters", "mid sizes", bars("Large formats", [("Jeroboam", 3), ("Rehoboam", 4.5), ("Methuselah", 6)], "L", 2)),
             sc("9, 12 and 15 liters", "big sizes", bars("Larger formats", [("Salmanazar", 9), ("Balthazar", 12), ("Nebuchadnezzar", 15)], "L", 2)),
             sc("Primat 27 L, Melchizedek 30 L", "payoff", ck("Primat: 27 liters", "Melchizedek (Midas): 30 liters", "Methuselah: 8 bottles"))],
  "sources": [s("https://champagne.education/sites/default/files/2024-05/Factsheet-Champagne-Bottle-Sizes-EN.pdf", "Comité Champagne: Factsheet, Champagne Bottle Sizes (2024)",
                "The 14 Champagne bottle sizes: Quart 20 cl; Demie 37,5 cl; Bouteille 75 cl; Magnum 1,5 L; Jeroboam 3 L; Rehoboam 4,5 L; Mathusalem 6 L; Salmanazar 9 L; Balthazar 12 L; Nabuchodonosor 15 L; Salomon 18 L; Souverain 26,25 L; Primat 27 L; Melchizedec ou Midas 30 L."),
              s("https://www.decanter.com/learn/wine-bottle-sizes-methuselah-vs-balthazar-440193/", "Decanter: Wine bottle sizes from 187.5ml to nine litres (updated Dec 12, 2025)",
                "A 'bottle' only refers to 750ml; the CIVB (Bordeaux wine council) says 750ml was set as the standard in 1866; a magnum is effectively a 'double bottle', holding 1.5 litres; Jeroboam 3 L; Rehoboam 4.5 L (6 bottles); Methuselah 6 L (8 bottles); Salmanazar 9 L (12); Balthazar 12 L (16); Nebuchadnezzar 15 L (20); Primat 27 L (36); Melchizedek/Midas 30 L (40 bottles).")],
  "primary_query": "champagne bottle sizes", "hashtags": ["#DAASLuxury", "#Champagne", "#NewYearsEve", "#Shorts"],
  "tags": ["champagne bottle sizes", "magnum champagne", "methuselah bottle", "jeroboam", "large format champagne", "Melchizedek bottle"],
  "description": "Champagne bottle sizes: the Comité Champagne lists 14 formats, from the 20 cl quart to the 30-liter Melchizedek (Midas), about 40 standard bottles. A magnum is 1.5 L, a Jeroboam 3 L, a Methuselah 6 L (8 bottles), a Nebuchadnezzar 15 L. Sources: Comité Champagne bottle-size factsheet; Decanter. Question for you: what's the biggest bottle you've ever opened?",
  "factors": [80, 78, 74, 74, 80, 72, 78], "rationale": "Seasonal: New Year's Eve is Champagne's biggest week; existing Champagne scripts cover sweetness and the name, not formats, and most bottle-size lists mix Bordeaux and Champagne capacities instead of the Comité's official 14.",
  "hypothesis": "A big-number hook (30 liters in one bottle) with a number title lifts stayed-to-watch on Luxury in a seasonal week."},
 {"n": 4, "title": "Kobe Beef Isn't a Breed: The Strict 499.9 kg Limit",
  "title_candidates": ["Kobe Beef Isn't a Breed: Pedigree, Place and Weight",
                       "Kobe Beef Certification: Pedigree, Place and Weight",
                       "Real Kobe Beef: The Rules Behind the Chrysanthemum Stamp",
                       "Kobe Beef Isn't a Breed. It's a Certificate"],
  "script": "Kobe beef isn't a breed; it's a certification with a hard limit of 499.9 kg. The calf must come from Tajima cattle lineage and be born at a registered breeding farm in Hyogo Prefecture. Only a heifer or a steer qualifies. Each animal gets an ear tag with a 10-digit ID number that traces its lineage, birthplace and sale. It's slaughtered at a slaughterhouse in Hyogo, then graded. The marbling index, BMS, must be No.6 or higher, meat quality 4 or above, and yield grade A or B. The gross carcass weight must be 499.9 kg or less. Only then is the beef stamped with the Japanese chrysanthemum mark. It was first exported to Macao in February, 2012. So Kobe beef is a certification: pedigree, place and weight. Follow DAAS Luxury for the grading rules behind premium food.",
  "scenes": [sc("Kobe isn't a breed", "hook contrast", cmp("Breed", "Tajima cattle", "Kobe beef", "a certification")),
             sc("Tajima lineage, born in Hyogo", "pedigree and place", ck("Tajima cattle lineage", "Registered farm in Hyogo", "Heifer or steer only")),
             sc("A 10-digit ID for every animal", "traceability", num("10 digits", "individual ID on the ear tag")),
             sc("Slaughtered in Hyogo, then graded", "process", fl("Raised in Hyogo", "Slaughtered in Hyogo", "Graded")),
             sc("BMS 6+, quality 4+, yield A or B", "grading", ck("Marbling (BMS) No.6 or higher", "Meat quality 4 or above", "Yield grade A or B")),
             sc("Carcass: 499.9 kg or less", "weight limit", num("499.9 kg", "maximum gross carcass weight")),
             sc("Then the chrysanthemum stamp", "loop payoff", fl("Pedigree", "Place", "Weight", "Chrysanthemum mark"))],
  "sources": [s("https://kobe-niku.jp/en/contents/about/criteria.html", "Kobe Beef Marketing & Distribution Promotion Association: Kobe Beef criteria",
                "Calves of Tajima cattle lineage born at breeding farms (designated producers) in Hyogo Prefecture are registered; each gets an ear tag marked with a 10-digit individual ID number; cattle is slaughtered at one of the slaughterhouses in Hyogo Prefecture; BMS (marbling index) No.6 or higher; yield A or B; gross carcass weight of 499.9 kg or less; the 'Japanese chrysanthemum' mark is stamped only on beef that has been officially certified as Kobe Beef."),
              s("https://kobe-niku.jp/en/contents/about/definition.html", "Kobe Beef Marketing & Distribution Promotion Association: Bylaws",
                "Only a heifer or a steer of Tajima Beef; the breeding farm should be in Hyogo Prefecture and registered by the Association; BMS level 6 and above; meat quality 4 or above; carcass weight up to 499.9kg."),
              s("https://kobe-niku.jp/en/contents/faq", "Kobe Beef Association FAQ",
                "By the 10-digit individual ID number you can tell a cow's lineage, where it was born and raised, the market it was sold at, and whether it is certified Kobe beef; Kobe Beef started to be exported to Macao for the first time in February, 2012; gross carcass weight is 499.9 kg or less.")],
  "primary_query": "Kobe beef", "hashtags": ["#DAASLuxury", "#KobeBeef", "#Wagyu", "#Shorts"],
  "tags": ["Kobe beef", "real Kobe beef", "Kobe beef certification", "Tajima cattle", "Kobe beef rules", "wagyu vs Kobe"],
  "description": "Kobe beef is a certification, not a breed: Tajima cattle lineage born on a registered farm in Hyogo, heifer or steer only, a 10-digit ID, slaughter in Hyogo, marbling BMS 6 or higher, meat quality 4 or above, yield A or B, and a gross carcass weight of 499.9 kg or less before the chrysanthemum stamp. Sources: Kobe Beef Association criteria, bylaws and FAQ. Question for you: have you ever checked a Kobe ID number?",
  "factors": [80, 78, 72, 76, 78, 72, 80], "rationale": "Holiday dining season; the A5 Wagyu script covers grading only, and most Kobe explainers stop at 'from Kobe' without the weight cap, the 10-digit ID or the heifer-or-steer rule.",
  "hypothesis": "A myth-busting contrast hook with a payoff title and a loop ending lifts stayed-to-watch on Luxury food Shorts."}],
"DAAS-TECH": [
 {"n": 3, "title": "Unpaid Toll Text? The FBI Says It's a Smishing Scam",
  "title_candidates": ["Unpaid Toll Text? The FBI Says It's a Smishing Scam",
                       "Unpaid Toll Text Scam: What the FBI Says to Do",
                       "Toll Text Scam: What the FBI Says to Check",
                       "Unpaid Toll Text Scam: Don't Tap the Link"],
  "script": "That text saying you owe a $12.51 toll is a scam the FBI has warned about. In April 2024, the FBI's Internet Crime Complaint Center reported over 2,000 complaints from at least three states about texts claiming an unpaid toll. The sample message demanded $12.51 to avoid a $50.00 late fee, with a link pretending to be the state's toll service. Palo Alto Networks later said one group registered over 10,000 scam domains. Some texts ask you to reply Y so the link opens. Don't tap it. Check your account on the toll service's legitimate website or call its customer service number. Delete the text. If you clicked or paid, secure your accounts and dispute unfamiliar charges. Report the phone number and website to IC3. Follow DAAS Tech for the text scams to block before you tap.",
  "scenes": [sc("$12.51 toll text: a scam", "hook stakes", num("$12.51", "the fake unpaid toll")),
             sc("2,000+ complaints, 3+ states", "FBI warning", bars("IC3 PSA, April 2024", [("Complaints", 2000), ("States", 3)], "", 0)),
             sc("$12.51 now, or a $50.00 fee", "the pressure", cmp("Fake toll", "$12.51", "Fake late fee", "$50.00")),
             sc("10,000+ scam domains", "scale", num("10,000+", "domains registered for the scams")),
             sc("Reply Y? Don't", "the trick", fl("Text asks you to reply Y", "Link becomes clickable", "Don't tap")),
             sc("Check the real toll website", "what to do", ck("Use the legitimate website", "Call customer service", "Delete the text")),
             sc("Report it to IC3", "payoff", fl("Note the phone number", "Note the website", "File at ic3.gov"))],
  "sources": [s("https://ic3.gov/PSA/2024/PSA240412", "FBI IC3 PSA I-041224-PSA (April 12, 2024): Smishing Scam Regarding Debt for Road Toll Services",
                "Over 2,000 complaints reported to IC3 since early-March 2024, from at least three states; sample text: We've noticed an outstanding toll amount of $12.51 on your record, to avoid a late fee of $50.00; the link impersonates the state's toll service; file a complaint with IC3 including the phone number from where the text originated and the website listed within the text; check your account using the toll service's legitimate website; contact the toll service's customer service phone number; delete any smishing texts received; if you clicked or provided information, secure your personal and financial accounts and dispute any unfamiliar charges."),
              s("https://abcnews.go.com/amp/Technology/wireStory/click-road-toll-texts-fbi-issues-fresh-warning-119752721", "AP via ABC News: Don't click on those road toll texts. FBI issues fresh warning about the smishing scam",
                "Palo Alto Networks said a threat actor has registered over 10,000 domains for the scams, impersonating toll and package-delivery services in at least 10 U.S. states; the texts ask recipients to reply Y to reopen the link; file a complaint with IC3 at www.ic3.gov and delete the texts."),
              s("https://www.infosecurity-magazine.com/news/fbi-toll-services-smishing-scam/", "Infosecurity Magazine: FBI Warns of Massive Toll Services Smishing Scam",
                "Campaign ongoing since March 2024 in at least three states; sample text cites $12.51 and a late fee of $50.00; check the account on the legitimate toll website or by calling customer service; delete the text; if you clicked, secure your personal information and financial accounts.")],
  "primary_query": "unpaid toll text", "hashtags": ["#DAASTech", "#ScamAlert", "#Smishing", "#Shorts"],
  "tags": ["unpaid toll text", "toll text scam", "smishing", "FBI IC3 toll scam", "fake toll text", "text message scam"],
  "description": "Unpaid toll text scam: the FBI's IC3 logged over 2,000 complaints about texts demanding a $12.51 toll to avoid a $50.00 late fee, and one group registered over 10,000 scam domains. Don't tap or reply Y: check your account on the toll service's real website, delete the text, and report the number and link to IC3. Sources: FBI IC3 PSA; AP via ABC News; Infosecurity Magazine. Question for you: have you received one of these texts?",
  "factors": [82, 76, 74, 80, 82, 74, 78], "rationale": "Holiday travel week brings toll-road use; existing scam scripts cover packages, jobs and gift cards, not toll texts, and most posts miss the reply-Y trick and the exact FBI steps.",
  "hypothesis": "A stakes hook with the exact scam amount and a question title lifts stayed-to-watch on Tech scam Shorts."},
 {"n": 4, "title": "Tech Support Pop-Up Scam: Never Call the Number",
  "title_candidates": ["Tech Support Pop-Ups Never Ask You to Call a Number",
                       "Tech Support Pop-Up Scam: Never Call the Number",
                       "Tech Support Pop-Up Scams: The FTC's One Rule",
                       "Fake Virus Pop-Up? What the FTC Says to Do"],
  "script": "A pop-up telling you to call a phone number is never a real security warning. The FTC says real security pop-up warnings from tech companies will never ask you to call a phone number. Real tech companies also won't phone, email or text you about computer problems. If you call, the scammers say your device is infected, ask for remote access and pretend to scan it. Then they demand gift cards, wire transfers, cryptocurrency or a payment app, which are tough to reverse. In one FTC case, companies charged $27-$58 to repair fake threats, upsold service costing $199 to $499 more, and agreed to pay $26 million in refunds. So slow down instead of clicking or calling. A pop-up with a phone number is never a real warning. Follow DAAS Tech for the tricks behind tech scams.",
  "scenes": [sc("Pop-up says call? Scam", "hook contrast", cmp("Real security warning", "never asks you to call", "Scam pop-up", "call this number")),
             sc("Real pop-ups never ask you to call", "FTC rule", num("0", "real pop-ups that ask you to call")),
             sc("They won't call, email or text", "contact rule", ck("No calls", "No emails", "No texts")),
             sc("Remote access, fake scan", "the script", fl("You call", "They ask for remote access", "They fake a virus scan")),
             sc("Gift cards, wires, crypto", "payment red flags", ck("Gift cards", "Wire transfer", "Cryptocurrency", "Payment app")),
             sc("$27-$58, then $199-$499 more", "FTC case", bars("FTC case", [("Fake repair (max)", 58), ("Upsell (max)", 499)], "$", 1)),
             sc("Slow down: don't click or call", "loop takeaway", fl("Close the pop-up", "Update security software", "Run a scan"))],
  "sources": [S_FTC_TS,
              s("https://consumer.ftc.gov/consumer-alerts/2025/04/seemingly-urgent-security-messages-could-lead-tech-support-scams", "FTC Consumer Alert (Apr 14, 2025): Seemingly urgent security messages could lead to tech support scams",
                "Security pop-up warnings from real tech companies will never ask you to call a phone number; if you click on the link or call a phone number in a pop-up warning, they might say your device is infected (which is a lie); if you're worried about missing a real security threat, slow down instead of clicking or calling; update your computer's security software and run a scan."),
              s("https://consumer.ftc.gov/consumer-alerts/2024/03/what-know-you-click-free-computer-security-scan", "FTC Consumer Alert (Mar 14, 2024): What to know before you click on that free computer security scan",
                "The FTC says the companies charged people $27-$58 to repair the fake computer threats and warnings; a technician service that cost $199 to $499 more; the company agreed to pay $26 million in refunds; legitimate tech companies won't contact you by phone, email, or text message to tell you there's a problem with your computer; never click a link or call a number in a pop-up warning.")],
  "primary_query": "tech support pop-up", "hashtags": ["#DAASTech", "#ScamAlert", "#CyberSecurity", "#Shorts"],
  "tags": ["tech support pop-up scam", "fake virus warning", "tech support scam", "FTC pop-up warning", "remote access scam"],
  "description": "Tech support pop-up scams: the FTC says real security pop-ups never ask you to call a phone number, and real tech companies won't call, email or text about a problem with your computer. Callers fake a virus scan, ask for remote access and want gift cards, wires or crypto; in one FTC case people paid $27-$58 plus $199-$499 upsells, and $26 million went back in refunds. Sources: FTC tech support scams page; FTC consumer alerts (2025, 2024). Question for you: has a pop-up ever told you to call?",
  "factors": [80, 76, 72, 78, 80, 72, 78], "rationale": "New holiday devices bring first-time users; no Tech script covers tech-support pop-ups, and most posts skip the FTC's simple rule (real pop-ups never ask you to call) and the refund case figures.",
  "hypothesis": "A one-rule contrast hook with a descriptive title and a loop ending holds viewers on Tech scam Shorts."}],
"DAAS-FINANCE": [
 {"n": 3, "title": "Roth Catch-Up Rule 2027: Earn Over $155,000?",
  "title_candidates": ["Roth Catch-Up Rule 2027: Earn Over $155,000?",
                       "Roth Catch-Up Rule: The $155,000 Wage Test for 2027",
                       "401(k) Catch-Up Must Be Roth in 2027 for High Earners",
                       "Roth Catch-Up 2027: Who Must Switch and Why"],
  "script": "Earn over $155,000 from your employer in 2026, and your 2027 catch-up contributions must be Roth. Final IRS rules make the Roth catch-up requirement generally apply to tax years beginning after Dec. 31, 2026. The test uses your 2026 wages from the employer sponsoring your plan. IRS Notice 2026-66 raised that threshold from $150,000 to $155,000. The rule changes the type of catch-up, not the amount. In 2027, the regular 401(k) limit is $25,500, and the age 50 catch-up rises to $8,500, so you can contribute up to $34,000. Ages 60 to 63 get a higher catch-up of $11,750. Under the threshold, the rule doesn't require Roth. Check your 2026 W-2 wages and whether your plan offers Roth. This is education, not advice. Follow DAAS Finance for retirement rules before they hit your paycheck.",
  "scenes": [sc("Over $155,000? Catch-ups go Roth", "hook number", num("$155,000", "2026 wages from your employer")),
             sc("Applies from 2027", "final rules", tl(("Dec. 31, 2026", "last year before the rule"), ("2027", "Roth catch-up requirement applies"))),
             sc("Test: 2026 wages, same employer", "the test", fl("2026 wages", "From the plan's employer", "Over $155,000?")),
             sc("$150,000 to $155,000", "indexed", bars("Roth catch-up wage threshold", [("2026", 150000), ("2027", 155000)], "$", 1)),
             sc("$25,500 + $8,500 = $34,000", "the amounts", bars("2027 401(k)", [("Regular limit", 25500), ("Age 50 catch-up", 8500), ("Total", 34000)], "$", 2)),
             sc("Ages 60-63: $11,750", "higher catch-up", num("$11,750", "catch-up at ages 60 to 63")),
             sc("Check your W-2 and plan", "takeaway", ck("2026 W-2 wages", "Plan offers Roth?", "Education, not advice"))],
  "sources": [s("https://www.irs.gov/pub/irs-drop/n-26-66.pdf", "IRS Notice 2026-66: 2027 limitations adjusted as provided in section 415(d), etc.",
                "The Roth catch-up wage threshold for 2026, used to determine whether an individual's catch-up contributions for 2027 must be designated Roth contributions, is increased from $150,000 to $155,000; the age 50 catch-up limit is increased from $8,000 to $8,500; the age 60 to 63 catch-up increases from $11,250 to $11,750; the section 402(g)(1) elective deferral limit is increased from $24,500 to $25,500."),
              s("https://irs.gov/newsroom/401k-limit-increases-to-25500-for-2027-ira-limit-remains-7500", "IRS IR-2026-136 (Nov. 12, 2026): 401(k) limit increases to $25,500 for 2027, IRA limit remains $7,500",
                "The 401(k) limit is increased to $25,500, up from $24,500 for 2026; the catch-up contribution limit for employees aged 50 and over is increased to $8,500; participants can contribute up to $34,000 each year, starting in 2027; for 2027, the higher catch-up contribution limit for employees aged 60, 61, 62 and 63 is $11,750."),
              s("https://www.irs.gov/node/151046", "IRS IR-2025-91 (Sept. 15, 2025): Treasury, IRS issue final regulations on new Roth catch-up rule",
                "The provisions in the final regulations relating to the Roth catch-up requirement generally apply to contributions in taxable years beginning after Dec. 31, 2026; a later applicability date for certain governmental and collectively bargained plans."),
              s("https://www.currentfederaltaxdevelopments.com/blog/2026/11/12/technical-analysis-of-irs-notice-2026-66-statutory-mechanics-and-practice-implications-of-the-2027-cost-of-living-adjustments-for-qualified-plans-and-iras",
                "Current Federal Tax Developments (Nov. 12, 2026): Technical analysis of IRS Notice 2026-66",
                "The wage threshold evaluated from the 2026 calendar year is increased from $150,000 to $155,000; the Roth mandate applies to wages from the employer sponsoring the plan that exceeded the threshold in the preceding calendar year; plan administrators must evaluate 2026 Form W-2 wages against the $155,000 threshold; age 50 catch-up $8,500; ages 60-63 $11,750.")],
  "primary_query": "Roth catch-up", "hashtags": ["#DAASFinance", "#401k", "#RetirementPlanning", "#Shorts"],
  "tags": ["Roth catch-up", "Roth catch-up rule 2027", "mandatory Roth catch-up", "401k catch-up 2027", "SECURE 2.0 Roth catch-up", "$155,000 threshold"],
  "description": "Roth catch-up rule 2027: if your 2026 wages from the employer sponsoring your plan top $155,000 (up from $150,000, IRS Notice 2026-66), your 2027 catch-up contributions must be Roth. Amounts don't change: $25,500 plus an $8,500 age-50 catch-up ($34,000), or $11,750 at ages 60-63. Education only, not advice. Sources: IRS Notice 2026-66; IRS IR-2026-136; IRS IR-2025-91; Current Federal Tax Developments. Question for you: does your plan offer a Roth option?",
  "factors": [84, 76, 72, 82, 84, 72, 82], "rationale": "Finance T21 priority 4 (GROWTH_MODE section 7): the mandatory Roth catch-up starts in 2027; existing Finance scripts cover the 401(k) and IRA limits but not this rule, and most posts state the old $145,000 figure or skip that the test uses prior-year wages from the plan's employer.",
  "hypothesis": "A number hook with a question title tests whether a high-earner rule holds Finance viewers in the new-year window."}],
"DAAS-BUSINESS": [
 {"n": 3, "title": "Social Security Wage Base 2027: Tax Stops at $192,300",
  "title_candidates": ["Social Security Wage Base 2027: Tax Stops at $192,300",
                       "Social Security Tax Limit 2027 for Employers",
                       "Social Security Tax Cap 2027: What Employers Must Update",
                       "2027 Social Security Wage Base: $11,922.60 Max Tax"],
  "script": "Social Security tax stops on wages above $192,300 in 2027, up from $184,500 in 2026. That's the contribution and benefit base the Social Security Administration set for earnings in 2027. Employees and employers each pay 6.2 percent on wages up to that cap, so the most either one pays is $11,922.60, an increase of $483.60 from 2026. Self-employed people pay 12.4 percent on earnings up to the same base. Medicare works differently: the 1.45% each side pays has no wage limit. And wages paid in excess of $200,000 in 2027 are subject to an extra 0.9% Medicare tax, withheld from the employee's wages only. So Medicare withholding keeps going after Social Security stops. Update your payroll system to the new $192,300 base before the first 2027 paycheck. Follow DAAS Business for payroll changes that keep you compliant.",
  "scenes": [sc("Wage base 2027: $192,300", "hook number", bars("Social Security wage base", [("2026", 184500), ("2027", 192300)], "$", 1)),
             sc("Set by the SSA for 2027", "the source", num("$192,300", "contribution and benefit base")),
             sc("6.2% each, max $11,922.60", "the math", cmp("Employee", "6.2%, max $11,922.60", "Employer", "6.2%, max $11,922.60")),
             sc("Self-employed: 12.4%", "self-employment", num("12.4%", "up to $192,300")),
             sc("Medicare 1.45%: no cap", "Medicare", cmp("Social Security", "stops at $192,300", "Medicare", "no wage limit")),
             sc("Over $200,000: extra 0.9%", "additional Medicare", fl("Wages pass $200,000", "Withhold extra 0.9%", "Employee pays it")),
             sc("Update payroll to $192,300", "takeaway", ck("New wage base", "Max $11,922.60 each", "Additional Medicare over $200,000"))],
  "sources": [s("https://www.ssa.gov/oact/cola/cbb.html", "SSA Office of the Chief Actuary: Contribution and Benefit Base",
                "For earnings in 2027, this base is $192,300; 2026: $184,500; the OASDI tax rate for wages paid in 2027 is set by statute at 6.2 percent for employees and employers, each; an employee with earnings equal to or larger than the base would contribute $11,922.60 to the OASDI program in 2027; the OASDI tax rate for self-employment income in 2027 is 12.4 percent; HI tax rates are 1.45 percent for employees and employers, each, with no limitation on HI-taxable earnings."),
              s("https://www.payroll.org/news-resources/news/news-detail/2026/10/14/social-security-wage-base-increases-to-$192-300-for-2027", "PayrollOrg (Oct. 14, 2026): Social Security Wage Base Increases to $192,300 for 2027",
                "The 2027 social security wage base will be $192,300, an increase of $7,800 from $184,500 in 2026; the maximum social security tax employees and employers will each pay in 2027 is $11,922.60, an increase of $483.60 from $11,439 in 2026; there is no limit to the wages subject to the Medicare tax; wages paid in excess of $200,000 in 2027 will be subject to an extra 0.9% Medicare tax, withheld from employees' wages only."),
              s("https://www.thetaxadviser.com/news/2026/oct/social-security-wage-base-and-cola-announced-for-2027/", "The Tax Adviser / Journal of Accountancy (Oct. 14, 2026): Social Security wage base and COLA announced for 2027",
                "Individual taxable earnings of up to $192,300 annually will be subject to Social Security tax in 2027, an increase from $184,500 in 2026; the employee and employer each will pay $11,922.60 in OASDI tax in 2027; the Medicare hospital insurance tax of 1.45% each for employees and employers remains unchanged and has no wage limit; additional 0.9% Medicare tax for individuals with earned income exceeding $200,000.")],
  "primary_query": "Social Security wage base", "hashtags": ["#DAASBusiness", "#Payroll", "#SmallBusiness", "#Shorts"],
  "tags": ["Social Security wage base 2027", "Social Security tax limit 2027", "payroll tax 2027", "OASDI wage base", "additional Medicare tax"],
  "description": "Social Security wage base 2027: Social Security tax stops at $192,300 of wages (up from $184,500), so employees and employers each pay at most $11,922.60 at 6.2%; the self-employed pay 12.4%. Medicare's 1.45% has no cap, and wages over $200,000 get an extra 0.9% Medicare tax withheld from the employee only. Sources: SSA Office of the Chief Actuary; PayrollOrg; The Tax Adviser. Question for you: is your payroll system set to $192,300 yet?",
  "factors": [82, 74, 72, 80, 84, 72, 80], "rationale": "Business seasonal priority: payroll systems switch to 2027 figures before the first January paycheck; no Business script covers the wage base, and most posts give the cap without the max-tax figure, the self-employed rate or the uncapped Medicare side.",
  "hypothesis": "A number hook with an old-vs-new figure and a number title lifts saves on Business payroll Shorts."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
