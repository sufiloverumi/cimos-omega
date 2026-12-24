"""Week 2026-W53 (Mon Dec 28 - Sun Jan 3) Community packs for the four active channels.

DAAS-BUSINESS and MONEY-SYSTEMS are paused (omega-one/GROWTH_MODE.md section 0), so they get no pack this week.
Every figure was checked against the cited page, read on 2026-12-24 for this pack (supports = what the page states).
The day-4 promo on every channel is the planner's auto_promo from PLAN.json, merged unchanged.
Run from the repo root: PYTHONPATH=src python3 omega-one/community/2026-W53/make_packs.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEK = "2026-W53"
FETCHED = "2026-12-24"
PLAN = json.loads((HERE / "PLAN.json").read_text(encoding="utf-8"))


def S(url, title, supports):
    return {"url": url, "title": title, "supports": supports, "fetched": FETCHED}


COSC = S("https://www.cosc.swiss/cosc-certifications", "COSC: Certifications",
         "Chronometer Certified: based on ISO 3159; precision (-4) to (+6) seconds per day; tested in 5 positions; tested at 3 temperatures: 8 C, 23 C and 38 C. Excellence Chronometer: (-2) to (+4) seconds per day, tested on the finished watch.")
RUBY = S("https://www.gia.edu/gia-website/ruby", "GIA: Ruby",
         "Ruby is the most valuable variety of the corundum mineral species, which also includes sapphire; chromium causes ruby's red; in its purest form corundum is colorless; Mohs hardness 9.")
SAPPHIRE = S("https://www.gia.edu/sapphire/gem-overview", "GIA: Sapphire",
             "Sapphire can apply to any corundum that's not ruby red; mineral corundum, Al2O3; color: every color but red; Mohs hardness 9.")
MOHS = S("https://4cs.gia.edu/en-us/blog/more-than-mohs-scale-gem-durability/", "GIA 4Cs: More than the Mohs scale",
         "Scale from 1 (talc) to 10 (diamond); diamond is the hardest gemstone, but not necessarily the toughest; ranked 9, ruby and sapphire are the second hardest gems; topaz 8, quartz 7; the scale is not linear.")
LUX = {
    1: {"type": "image",
        "text": "A certified chronometer may drift no more than 6 seconds fast or 4 seconds slow a day.\n\nThat's the COSC test: each movement is checked in 5 positions and at 3 temperatures, 8, 23 and 38°C. The newer Excellence Chronometer tightens it to -2 to +4 seconds, on the finished watch.\n\nSource: COSC.",
        "image": {"headline": "What 'chronometer' guarantees",
                  "visual": {"kind": "compare", "left": {"title": "Chronometer", "points": ["-4 to +6 s a day", "tested as a movement"]}, "right": {"title": "Excellence", "points": ["-2 to +4 s a day", "tested as a watch"]}}},
        "hashtags": ["#DAASLuxury", "#Watches", "#Chronometer"], "sources": [COSC]},
    2: {"type": "poll", "text": "Which luxury measurement should our next Short decode?",
        "poll": {"options": ["Watch water-resistance ratings", "Pearl size and luster", "Leather grades", "Perfume concentration"]},
        "hashtags": ["#DAASLuxury", "#Craftsmanship"], "sources": []},
    3: {"type": "quiz", "text": "A ruby and a blue sapphire. What's the real difference between them?",
        "quiz": {"options": ["Different minerals entirely", "Only the color, both are corundum", "Ruby is softer", "Sapphire is a lab gem"], "correct": 1,
                 "explanation": "Both are the mineral corundum, and both rate 9 on the Mohs scale. Pure corundum is colorless; a trace of chromium turns it red, and only red corundum is called ruby (GIA)."},
        "hashtags": ["#DAASLuxury", "#Gemstones"], "sources": [RUBY, SAPPHIRE]},
    5: {"type": "image",
        "text": "The bottle you opened last night held 5 to 6 bar of pressure.\n\nThat's roughly 5 to 6 times the air pressure at sea level, and about twice a fizzy soft drink, which sits at 2 to 3 bar. It's why the cork comes with a wire cage.\n\nSource: champagner.com.",
        "image": {"headline": "Pressure inside the bottle",
                  "visual": {"kind": "bars", "title": "Typical pressure, bar", "items": [["Sea-level air", 1], ["Soft drink", 3], ["Champagne", 6]], "highlight": 2}},
        "hashtags": ["#DAASLuxury", "#Champagne", "#NewYear"],
        "sources": [S("https://champagner.com/en/glossary/bottle-pressure/", "champagner.com: Bottle pressure",
                      "In champagne it typically lies between 5 and 6 bar; an ordinary fizzy soft drink sits at around 2 to 3 bar; one bar corresponds roughly to atmospheric pressure at sea level (1 bar).")]},
    6: {"type": "text",
        "text": "\"Swiss Made\" on a watch dial is a legal promise with a number behind it.\n\nAt least 60% of the cost of making the whole watch must arise in Switzerland. The movement needs 60% of its manufacturing cost there too, and at least half its value in Swiss-made parts. Technical development must also happen in Switzerland.\n\nSource: Swiss Federal Institute of Intellectual Property.\n\nWe decode one luxury label per Short; subscribe if you want the next one.",
        "hashtags": ["#DAASLuxury", "#SwissMade"],
        "sources": [S("https://www.ige.ch/en/law-and-policy/national-ip-law/indications-of-source/swiss-indications-of-source/industry-ordinances/revision-of-the-ordinance-on-the-use-of-swiss-for-watches",
                      "IPI: Revision of the ordinance on the use of 'Swiss' for watches",
                      "At least 60 per cent of the costs of manufacturing a complete watch must be generated in Switzerland; for the movement, at least half of its value must consist of components made in Switzerland, and at least 60 per cent of the costs to manufacture it must be generated in Switzerland; technical development must also take place in Switzerland; in force since 1 January 2017.")]},
    7: {"type": "quiz", "text": "On the Mohs scale, how far behind diamond are ruby and sapphire?",
        "quiz": {"options": ["They're tied with diamond", "One step: 9 against 10", "Five steps behind", "They're harder than diamond"], "correct": 1,
                 "explanation": "Diamond is 10, ruby and sapphire are 9, the second hardest gems. But the scale isn't linear: that one step hides a big gap, and diamond is many times harder (GIA)."},
        "hashtags": ["#DAASLuxury", "#Diamonds"], "sources": [MOHS]},
}

APPLE = S("https://www.apple.com/batteries/service-and-recycling/", "Apple: Battery Service and Recycling",
          "Batteries of iPhone 14 models and earlier are designed to retain 80% of their original capacity at 500 complete charge cycles under ideal conditions; iPhone 15 models: 80% at 1000 complete charge cycles; Apple Watch, iPad and MacBook: 80% at 1000 cycles; iPod: 400 cycles; actual performance depends on how iPhone is used and charged.")
FTC_TS = S("https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams", "FTC: How To Spot, Avoid, and Report Tech Support Scams",
           "Legitimate tech companies won't contact you by phone, email, or text message to tell you there's a problem with your computer; real security pop-up warnings will never ask you to call a phone number; scammers insist on gift cards, a wire transfer, a bank transfer, cryptocurrency, or a payment app; scammers often ask for remote access to your computer; report at ReportFraud.ftc.gov.")
FTC_POP = S("https://consumer.ftc.gov/consumer-alerts/2025/04/seemingly-urgent-security-messages-could-lead-tech-support-scams", "FTC: Seemingly urgent security messages could lead to tech support scams",
            "Security pop-up warnings from real tech companies will never ask you to call a phone number; if you need help, go to a company you know and trust, using contact information on its official website; slow down instead of clicking or calling.")
TEC = {
    1: {"type": "image",
        "text": "An iPhone 15 battery is built to keep 80% of its capacity after 1,000 full charge cycles.\n\nFor iPhone 14 and earlier, Apple's figure is 500 cycles. A cycle means using a full battery's worth of charge, not one plug-in. Real-world results depend on how the phone is used and charged.\n\nSource: Apple.",
        "image": {"headline": "Cycles to 80% battery capacity",
                  "visual": {"kind": "bars", "title": "Complete charge cycles, Apple design figure", "items": [["iPhone 14 and earlier", 500], ["iPhone 15", 1000]], "highlight": 1}},
        "hashtags": ["#DAASTech", "#iPhone", "#Battery"], "sources": [APPLE]},
    2: {"type": "poll", "text": "Which number on your phone do you most want explained?",
        "poll": {"options": ["Battery health percentage", "Storage that never adds up", "Charger watts", "Signal bars"]},
        "hashtags": ["#DAASTech", "#Smartphones"], "sources": []},
    3: {"type": "quiz", "text": "A security pop-up says your computer is infected and shows a number to call. What's true?",
        "quiz": {"options": ["Call fast before data is lost", "Real security warnings never ask you to call", "Only Windows pop-ups are fake", "Call, but don't give a password"], "correct": 1,
                 "explanation": "The FTC says security pop-ups from real tech companies will never ask you to call a phone number. Close it and, if you want help, contact a company you trust through its official website (FTC)."},
        "hashtags": ["#DAASTech", "#Scams"], "sources": [FTC_POP]},
    5: {"type": "image",
        "text": "New year, same scam: a \"support agent\" who wants paying in gift cards.\n\nThe FTC lists the payment methods tech support scammers insist on: gift cards, wire or bank transfers, cryptocurrency and payment apps. Once you pay that way, it's hard to get your money back. Many also ask for remote access to your computer.\n\nSource: FTC.",
        "image": {"headline": "Tech 'support' that wants these? Stop",
                  "visual": {"kind": "checklist", "items": ["Gift cards", "Wire or bank transfer", "Cryptocurrency", "Remote access to your PC"]}},
        "hashtags": ["#DAASTech", "#ScamAlert"], "sources": [FTC_TS]},
    6: {"type": "text",
        "text": "Microsoft won't phone you about a virus on your computer, and neither will any real tech company.\n\nThe FTC is blunt: legitimate tech companies won't contact you by phone, email or text to say your computer has a problem. Got a call like that? Hang up, and report it at ReportFraud.ftc.gov.\n\nSource: FTC.\n\nWe explain one everyday tech risk per Short; subscribe if you want the next one.",
        "hashtags": ["#DAASTech", "#CyberSecurity"], "sources": [FTC_TS]},
    7: {"type": "quiz", "text": "Which Apple device battery is designed for the fewest charge cycles before dropping to 80%?",
        "quiz": {"options": ["iPad", "MacBook", "iPhone 14", "Apple Watch"], "correct": 2,
                 "explanation": "Apple rates iPhone 14 and earlier at 500 complete cycles. iPad, MacBook, Apple Watch and iPhone 15 models are rated at 1,000 (Apple)."},
        "hashtags": ["#DAASTech", "#Apple"], "sources": [APPLE]},
}

SSA = S("https://www.ssa.gov/news/en/cola/factsheets/2027.html", "SSA: 2027 Social Security changes (COLA fact sheet)",
        "3.6 percent COLA for 2027; maximum taxable earnings $184,500 (2026), $192,300 (2027); quarter of coverage $1,890 (2026), $1,970 (2027); retirement earnings test under full retirement age $24,480/yr ($2,040/mo) in 2026, $25,560/yr ($2,130/mo) in 2027; maximum benefit at full retirement age $4,152/mo (2026), $4,188/mo (2027); average retired worker $2,095 before and $2,170 after the 3.6% COLA (estimated January 2027).")
FIN = {
    1: {"type": "image",
        "text": "Social Security checks rise 3.6% in 2027.\n\nSSA estimates the average retired worker's monthly benefit goes from $2,095 to $2,170 in January. That's the yearly cost-of-living adjustment, and it applies automatically.\n\nEducation only, not advice. Source: SSA.",
        "image": {"headline": "Average retirement benefit",
                  "visual": {"kind": "bars", "title": "Dollars a month, SSA estimate", "items": [["Before COLA", 2095], ["After 3.6% COLA", 2170]], "highlight": 1}},
        "hashtags": ["#DAASFinance", "#SocialSecurity"], "computed": [{"expr": "2170-2095", "states": 75}], "sources": [SSA]},
    2: {"type": "poll", "text": "Which 2027 number should our next Short break down? Education only.",
        "poll": {"options": ["The 3.6% Social Security raise", "New HSA limits", "The Social Security wage cap", "The earnings test for early retirees"]},
        "hashtags": ["#DAASFinance", "#NewYear"], "sources": []},
    3: {"type": "quiz", "text": "With family HSA coverage in 2027, how much can go into the account?",
        "quiz": {"options": ["$4,500", "$8,550", "$9,000", "No limit"], "correct": 2,
                 "explanation": "The 2027 limit is $9,000 for family coverage and $4,500 for self-only. The plan must be an HDHP with a deductible of at least $3,500 for a family. Education only (IRS Rev. Proc. 2026-24)."},
        "hashtags": ["#DAASFinance", "#HSA"],
        "sources": [S("https://www.irs.gov/pub/irs-drop/rp-26-24.pdf", "IRS: Revenue Procedure 2026-24 (2027 HSA amounts)",
                      "2027 HSA contribution limits: $4,500 self-only, $9,000 family; HDHP minimum annual deductible $1,750 self-only or $3,500 family; out-of-pocket maximum $8,700 self-only or $17,400 family.")]},
    5: {"type": "image",
        "text": "Earn a high salary? Social Security tax stops after the first $192,300 of wages in 2027.\n\nThat cap was $184,500 in 2026. Earnings above it aren't taxed for Social Security, while Medicare tax has no limit.\n\nEducation only, not advice. Source: SSA.",
        "image": {"headline": "Social Security wage cap",
                  "visual": {"kind": "bars", "title": "Maximum taxable earnings, dollars", "items": [["2026", 184500], ["2027", 192300]], "highlight": 1}},
        "hashtags": ["#DAASFinance", "#Payroll"], "computed": [{"expr": "192300-184500", "states": 7800}], "sources": [SSA]},
    6: {"type": "text",
        "text": "2026 is over, but your 2026 IRA contribution window isn't.\n\nYou can still contribute for tax year 2026 until April 15, 2027, and a tax filing extension doesn't move that date. When you contribute in early 2027, tell the provider which year it's for.\n\nEducation only, not advice. Source: Vanguard.\n\nWe cover one money deadline at a time; subscribe if you want the next one early.",
        "hashtags": ["#DAASFinance", "#IRA"],
        "sources": [S("https://investor.vanguard.com/investor-resources-education/article/ira-contribution-deadlines", "Vanguard: IRA contribution deadlines",
                      "If you choose to wait to contribute, the deadline is April 15, 2027 (for 2026 contributions); a filing extension does not extend the IRA contribution deadline.")]},
    7: {"type": "quiz", "text": "Claiming Social Security before full retirement age and still working in 2027. When does the earnings test start withholding?",
        "quiz": {"options": ["Above $19,000 a year", "Above $25,560 a year", "Above $67,920 a year", "It never applies"], "correct": 1,
                 "explanation": "In 2027 the limit is $25,560 a year ($2,130 a month) for people under full retirement age all year, up from $24,480. A higher limit applies in the year you reach full retirement age. Education only (SSA)."},
        "hashtags": ["#DAASFinance", "#Retirement"],
        "sources": [dict(SSA, supports=SSA["supports"] + " Year reaching full retirement age: $67,920/yr in 2027.")]},
}

PERI = S("https://earthsky.org/tonight/earth-comes-closest-to-sun-every-year-in-early-january/", "EarthSky: Earth comes closest to the sun every year in early January",
         "Perihelion 2027 at 3 UTC on January 3 (8 p.m. CST on January 2); distance 91,406,556 miles (147,104,592 km); average distance about 93 million miles (150 million km); Earth's distance from the sun isn't the cause of the seasons; the tilt of our world's axis causes seasons.")
QUAD = S("https://earthsky.org/astronomy-essentials/everything-you-need-to-know-quadrantid-meteor-shower/", "EarthSky: 2027 Quadrantid meteor shower",
         "Peak 3:30 UTC on January 4, the evening hours on January 3 for North America; some 100 meteors per hour under ideal conditions; peak lasts about 4-6 hours; named for the obsolete constellation Quadrans Muralis, radiant in Bootes; parent body an asteroid named 2003 EH1; moon a waning crescent, new moon January 7, 2027.")
FAC = {
    1: {"type": "image",
        "text": "This Saturday evening, Earth reaches its closest point to the Sun all year.\n\nIt's called perihelion: 147,104,592 km, or 91,406,556 miles, away. Yes, in the middle of northern winter. Distance doesn't make the seasons; Earth's tilt does.\n\nSource: EarthSky.",
        "image": {"headline": "Closest to the Sun, in winter",
                  "visual": {"kind": "number", "value": "147.1 million km", "label": "Earth-Sun distance at perihelion, Jan 2-3"}},
        "hashtags": ["#DAASFacts", "#Space", "#Perihelion"],
        "computed": [{"expr": "147104592/1000000", "states": 147.1}], "sources": [PERI]},
    2: {"type": "poll", "text": "Which sky question should our next Short answer?",
        "poll": {"options": ["Why meteors burn up", "Why the Moon looks bigger low", "Why stars twinkle", "Why winter nights look clearer"]},
        "hashtags": ["#DAASFacts", "#Astronomy"], "sources": []},
    3: {"type": "quiz", "text": "Most meteor showers come from comets. What is the Quadrantids' main source?",
        "quiz": {"options": ["Halley's Comet", "An asteroid called 2003 EH1", "Debris from the Moon", "Old satellites"], "correct": 1,
                 "explanation": "The Quadrantids trace mainly to an asteroid named 2003 EH1, which is unusual for a meteor shower. Their peak this year falls on the evening of January 3 for North America (EarthSky)."},
        "hashtags": ["#DAASFacts", "#MeteorShower"], "sources": [QUAD]},
    5: {"type": "image",
        "text": "The ball that dropped in Times Square last night weighs 11,875 pounds.\n\nIt carries more than 32,000 LEDs. The first ball drop was in December 1907, with a 700-pound ball and 100 light bulbs.\n\nSource: NYC Tourism + Conventions.",
        "image": {"headline": "The Times Square ball, then and now",
                  "visual": {"kind": "bars", "title": "Ball weight, pounds", "items": [["1907 ball", 700], ["Today's ball", 11875]], "highlight": 1}},
        "hashtags": ["#DAASFacts", "#NewYear", "#TimesSquare"],
        "sources": [S("https://www.nycgo.com/articles/things-you-might-not-know-about-times-square-new-years-eve-ball-drop/", "NYC Tourism + Conventions: Things you might not know about the Times Square ball drop",
                      "The current ball weighs in at 11,875 pounds; more than 32,000 LEDs; the tradition goes back to December of 1907; the original ball had 100 lightbulbs and weighed 700 pounds.")]},
    6: {"type": "text",
        "text": "The year's first big meteor shower peaks tomorrow evening, January 3, for North America.\n\nThe Quadrantids can reach about 100 meteors an hour in ideal dark skies, but the peak is short, only about 4 to 6 hours. The Moon is a thin waning crescent, so it won't wash out much. Look north-east after dark, away from city lights.\n\nSource: EarthSky.\n\nWe cover one sky event a week; subscribe if you want the next one in time.",
        "hashtags": ["#DAASFacts", "#Quadrantids"], "sources": [QUAD]},
    7: {"type": "quiz", "text": "The Quadrantids are named after a constellation. Where can you find it today?",
        "quiz": {"options": ["Near the Big Dipper", "Only in the Southern sky", "Nowhere, it no longer exists", "Inside Orion"], "correct": 2,
                 "explanation": "The name comes from Quadrans Muralis, an obsolete constellation no longer on official star maps. The meteors now appear to come from the area of Bootes (EarthSky)."},
        "hashtags": ["#DAASFacts", "#Stargazing"], "sources": [QUAD]},
}

CHANNELS = [("DAAS-LUXURY", "LUX", LUX), ("DAAS-TECH", "TEC", TEC), ("DAAS-FINANCE", "FIN", FIN), ("DAAS-FACTS", "FAC", FAC)]


def pack(channel, prefix, posts):
    plan = PLAN["channels"][channel]
    promos = {p["post_id"]: p for p in plan["auto_promos"]}
    out = {"schema": 1, "channel_key": channel, "week": WEEK, "status": "PREPARED_NOT_SCHEDULED", "posts": []}
    for i, slot in enumerate(plan["slots"], 1):
        pid = slot["post_id"]
        assert pid == f"{prefix}-P-2026W53-{i:02d}", pid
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
print("4 packs written")
