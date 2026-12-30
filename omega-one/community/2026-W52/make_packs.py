"""Week 2026-W52 (Mon Dec 21 - Sun Dec 27) Community packs for all six channels.

Every figure was checked against the cited page, read on 2026-12-20 for this pack (supports = what the page states).
The day-4 promo on every channel is the planner's auto_promo from PLAN.json, merged unchanged.
Run from the repo root: PYTHONPATH=src python3 omega-one/community/2026-W52/make_packs.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEK = "2026-W52"
FETCHED = "2026-12-20"
PLAN = json.loads((HERE / "PLAN.json").read_text(encoding="utf-8"))


def S(url, title, supports):
    return {"url": url, "title": title, "supports": supports, "fetched": FETCHED}


TAITTINGER = S("https://www.taittinger.com/en/webzine/how-to-age-champagne", "Champagne Taittinger: How to age Champagne",
               "French law: minimum maturation of 15 months from bottling to shipment, including 12 months on lees; vintage Champagnes must be aged a minimum of three years (3 years).")
LUX = {
    1: {"type": "image",
        "text": "14K gold is only 58.3% gold.\n\nThe rest is other metals. By the same scale, 10K is 41.7% gold, 18K is 75% and 24K is 99.99%. Unwrapping jewelry this week? Look for the stamp: 417, 585, 750 or 999.\n\nSource: Jewelers of America.",
        "image": {"headline": "How much gold is in the ring?",
                  "visual": {"kind": "bars", "title": "Pure gold by karat, percent", "items": [["10K", 41.7], ["14K", 58.3], ["18K", 75], ["24K", 99.99]], "unit": "%", "highlight": 1}},
        "hashtags": ["#DAASLuxury", "#Gold", "#Jewelry"],
        "sources": [S("https://www.jewelers.org/education/jewelry-metals/gold-jewelry-guide", "Jewelers of America: Gold Jewelry Guide",
                      "Percent pure gold: 10K 41.7%, 14K 58.3%, 18K 75.0%, 24K 99.99%; quality marks 10K (417), 14K (585), 18K (750), 24K (999).")]},
    2: {"type": "poll", "text": "You pick our next craftsmanship Short. What should we take apart?",
        "poll": {"options": ["Why cashmere pills", "How crystal glass is cut", "What makes a watch automatic", "Why saffron costs so much"]},
        "hashtags": ["#DAASLuxury", "#Craftsmanship"], "sources": []},
    3: {"type": "quiz", "text": "How much does a one-carat diamond weigh?",
        "quiz": {"options": ["2 milligrams", "20 milligrams", "200 milligrams", "2,000 milligrams"], "correct": 2,
                 "explanation": "A metric carat is defined as 200 milligrams, and each carat is divided into 100 points. So a 50-point diamond is half a carat. Carat measures weight, not size across the top (GIA)."},
        "hashtags": ["#DAASLuxury", "#Diamonds"],
        "computed": [{"expr": "100/2", "states": 50}],
        "sources": [S("https://4cs.gia.edu/en-us/diamond-carat-weight/", "GIA 4Cs: Diamond Carat Weight",
                      "A metric carat is defined as 200 milligrams; each carat is subdivided into 100 points.")]},
    5: {"type": "image",
        "text": "A Nebuchadnezzar of Champagne holds 20 regular bottles.\n\nThat's 15 litres. A magnum holds 2 bottles, a jeroboam 4 and a methuselah 8, so the big names on the shelf are really a counting system.\n\nSource: Champagne Club bottle guide.",
        "image": {"headline": "Champagne sizes, in bottles",
                  "visual": {"kind": "bars", "title": "Standard 750 ml bottles inside", "items": [["Magnum", 2], ["Jeroboam", 4], ["Methuselah", 8], ["Nebuchadnezzar", 20]], "highlight": 3}},
        "hashtags": ["#DAASLuxury", "#Champagne", "#NewYear"],
        "sources": [S("https://www.champagneclub.com/champagne-bottle-a-full-guide/", "Champagne Club: Champagne Bottle Guide",
                      "Magnum 1.5 L = 2 standard 750 ml bottles; Jeroboam 3 L = 4; Methuselah 6 L = 8; Nebuchadnezzar 15 L = 20.")]},
    6: {"type": "text",
        "text": "Got a cashmere sweater this week? In the US, that word has a legal limit measured in microns.\n\nThe fiber has to come from the fine undercoat of a cashmere goat and average no more than 19 microns across. No more than 3% of it, by weight, may be thicker than 30 microns.\n\nSource: 16 CFR 300.19.\n\nWe decode one premium label per Short; subscribe if you want the next one.",
        "hashtags": ["#DAASLuxury", "#Cashmere"],
        "sources": [S("https://www.law.cornell.edu/cfr/text/16/300.19", "16 CFR 300.19 (Cornell LII): Use of terms mohair and cashmere",
                      "Cashmere: fine (dehaired) undercoat fibers produced by a cashmere goat; average diameter does not exceed 19 microns; no more than 3 percent by weight of fibers with average diameters that exceed 30 microns.")]},
    7: {"type": "quiz", "text": "Which Champagne has to age longest before it ships?",
        "quiz": {"options": ["Non-vintage", "Vintage", "Both age the same time", "Neither has a minimum"], "correct": 1,
                 "explanation": "Vintage Champagne must age at least 3 years. Non-vintage needs at least 15 months from bottling to shipment, including 12 months on its lees, the spent yeast (Champagne Taittinger, citing French law)."},
        "hashtags": ["#DAASLuxury", "#Champagne"], "sources": [TAITTINGER]},
}

APPLE = "https://www.apple.com/ng/batteries/maximizing-performance/"
TEC = {
    1: {"type": "image",
        "text": "Trading in your old phone? A factory reset is the last step, not the first.\n\nThe FTC's order: back it up, take out the SIM and any SD card, then erase everything with a reset. If you use an authenticator app, set it up again on the new phone.\n\nSource: FTC Consumer Advice.",
        "image": {"headline": "Before you hand over a phone",
                  "visual": {"kind": "checklist", "items": ["Back up your data", "Remove SIM and SD card", "Move your authenticator app", "Erase and reset the phone"]}},
        "hashtags": ["#DAASTech", "#NewPhone", "#Privacy"],
        "sources": [S("https://consumer.ftc.gov/articles/how-remove-your-personal-information-you-get-rid-your-phone", "FTC: How To Remove Your Personal Information Before You Get Rid of Your Phone",
                      "Back up the phone first; remove the SIM card and any SD card; erase the data by restoring or resetting the phone; reactivate any authenticator app you use on the new phone; recycle it if you are not trading in, selling or giving it away.")]},
    2: {"type": "poll", "text": "Your new device is out of the box. What do you set up first?",
        "poll": {"options": ["Passkeys and passwords", "Automatic updates", "Privacy permissions", "Backups"]},
        "hashtags": ["#DAASTech", "#Gadgets"], "sources": []},
    3: {"type": "quiz", "text": "Storing an old iPhone or iPad in a drawer for months? What charge should you leave it at?",
        "quiz": {"options": ["Fully drained", "About 10%", "About 50%", "100%"], "correct": 2,
                 "explanation": "Apple says to charge it to around 50%, power it down and keep it in a cool, dry place below 90°F (32°C). Storing it longer than six months? Top it back up to 50% every six months (Apple)."},
        "hashtags": ["#DAASTech", "#Battery"],
        "sources": [S(APPLE, "Apple: Batteries, Maximizing Performance",
                      "For long-term storage, charge the device to around 50%; power it down; keep it in a cool, moisture-free environment below 32 C (90 F); if storing longer than six months (6 months), charge it to 50% every six months.")]},
    5: {"type": "image",
        "text": "Heat is hard on a phone battery, and 95°F is where Apple draws the line.\n\nApple's ideal range is 62° to 72°F, and it says to avoid ambient temperatures above 95°F (35°C). If a phone gets hot while charging, take it out of its case first.\n\nSource: Apple.",
        "image": {"headline": "Your phone's comfort zone",
                  "visual": {"kind": "compare", "left": {"title": "Ideal", "points": ["62° to 72°F", "16° to 22°C"]}, "right": {"title": "Avoid", "points": ["above 95°F", "above 35°C"]}}},
        "hashtags": ["#DAASTech", "#PhoneTips"],
        "sources": [S(APPLE, "Apple: Batteries, Maximizing Performance",
                      "Ideal comfort zone 16 to 22 C (62 to 72 F); avoid ambient temperatures higher than 35 C (95 F); remove certain cases during charging, and take the device out of its case first if it gets hot while charging.")]},
    6: {"type": "text",
        "text": "A package you didn't order, with a QR code inside, is a warning sign.\n\nThe FTC says the code can lead to a phishing site or malware. You can keep the item, but don't scan the code to find out who sent it. Already typed in a password? Change it right away and turn on two-factor authentication.\n\nSource: FTC Consumer Alert.\n\nWe explain one everyday tech risk at a time; subscribe if you want the next one.",
        "hashtags": ["#DAASTech", "#Scams"],
        "sources": [S("https://consumer.ftc.gov/consumer-alerts/2025/01/scam-alert-qr-code-unexpected-package", "FTC: Scam alert: QR code on an unexpected package",
                      "Scanning the QR code could lead to a phishing website or malware; by law you can keep an unordered package as a gift; if you entered credentials, change the password and turn on two-factor authentication.")]},
    7: {"type": "quiz", "text": "Why can't a fake login page use your passkey?",
        "quiz": {"options": ["Passkeys expire every hour", "It only works on the site it was made for", "The page can't show a keyboard", "Your bank approves each one"], "correct": 1,
                 "explanation": "A passkey is a pair of keys: a public one on the website's server and a private one kept with your device. It only works for the site it was created for, so a look-alike page gets nothing useful (TechTarget)."},
        "hashtags": ["#DAASTech", "#Passkeys"],
        "sources": [S("https://www.techtarget.com/whatis/definition/passkey", "TechTarget: What is a passkey?",
                      "Two keys: one public, on the website's server, the other private and stored on the user's device; passkeys work only for the website they were created for, so a phishing site cannot use them.")]},
}

IRS401K = S("https://www.irs.gov/newsroom/401k-limit-increases-to-25500-for-2027-ira-limit-remains-7500", "IRS: 401(k) limit increases to $25,500 for 2027, IRA limit remains $7,500",
            "2027: 401(k), 403(b), governmental 457 and TSP limit $25,500, up from $24,500 for 2026; catch-up at age 50 or older $8,500, up from $8,000; ages 60 to 63 higher catch-up $11,750 instead of $8,500; IRA limit remains $7,500; IRA catch-up remains $1,100.")
IRS2027 = S("https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts",
            "IRS: Tax inflation adjustments for tax year 2027",
            "2027 standard deduction: married filing jointly $33,200, up $1,000 from 2026; single and married filing separately $16,600; head of household $24,925; annual gift exclusion $20,000, up from $19,000 for 2026; these amounts generally apply to returns filed in 2028.")
FIN = {
    1: {"type": "image",
        "text": "The 401(k) limit rises by $1,000 in 2027, to $25,500.\n\nAt 50 or older, the regular catch-up adds $8,500. The IRA limit doesn't move: it stays at $7,500. Contributing through payroll? Check your election in January.\n\nEducation only, not advice. Source: IRS.",
        "image": {"headline": "401(k) limit: 2026 vs 2027",
                  "visual": {"kind": "bars", "title": "Employee limit, dollars", "items": [["2026", 24500], ["2027", 25500]], "highlight": 1}},
        "hashtags": ["#DAASFinance", "#401k"], "computed": [{"expr": "25500-24500", "states": 1000}], "sources": [IRS401K]},
    2: {"type": "poll", "text": "Which 2027 money change should we explain in the next Short? Education only.",
        "poll": {"options": ["New 401(k) and IRA limits", "The new standard deduction", "The higher gift exclusion", "Catch-up rules at ages 60 to 63"]},
        "hashtags": ["#DAASFinance", "#NewYear"], "sources": []},
    3: {"type": "quiz", "text": "You turn 73 this year. What's the latest you can take your first required IRA withdrawal?",
        "quiz": {"options": ["December 31 this year", "April 1 next year", "April 15 next year", "Whenever you like"], "correct": 1,
                 "explanation": "The first required withdrawal can wait until April 1 of the next year. But the second is due by December 31 of that same year, so waiting can put two in one tax year. Education only (IRS)."},
        "hashtags": ["#DAASFinance", "#RMD"],
        "sources": [S("https://www.irs.gov/retirement-plans/retirement-plan-and-ira-required-minimum-distributions-faqs", "IRS: Retirement plan and IRA required minimum distributions FAQs",
                      "You generally must start taking withdrawals when you reach age 73; you can delay the first RMD until April 1 of the following year; example: the second RMD is due by December 31 of that year; a missed RMD carries a 25% excise tax, 10% if corrected within two years; Roth IRAs have no RMDs while the owner is alive.")]},
    5: {"type": "image",
        "text": "In 2027, a married couple's first $33,200 of income can be deducted without listing a single expense.\n\nThat's the standard deduction for joint filers, up $1,000 from 2026. Single filers get $16,600 and heads of household $24,925. These amounts are for returns generally filed in 2028.\n\nEducation only, not advice. Source: IRS.",
        "image": {"headline": "2027 standard deduction",
                  "visual": {"kind": "bars", "title": "Deduction, dollars", "items": [["Single", 16600], ["Head of household", 24925], ["Joint", 33200]], "highlight": 2}},
        "hashtags": ["#DAASFinance", "#Taxes"], "sources": [IRS2027]},
    6: {"type": "text",
        "text": "Giving money to family? The yearly gift exclusion goes from $19,000 to $20,000 in 2027.\n\nThat's the annual exclusion for gifts, and 2026 gifts still fall under the $19,000 figure.\n\nEducation only, not advice. Source: IRS.\n\nWe cover one 2027 change at a time; subscribe if you want them before January.",
        "hashtags": ["#DAASFinance", "#GiftTax"], "sources": [IRS2027]},
    7: {"type": "quiz", "text": "In 2027, which age group gets the biggest 401(k) catch-up?",
        "quiz": {"options": ["50 to 59", "60 to 63", "64 to 70", "Everyone over 50 gets the same"], "correct": 1,
                 "explanation": "Ages 60 to 63 can add up to $11,750 in most plans, instead of the regular $8,500 catch-up, on top of the $25,500 limit. The extra amount came with SECURE 2.0. Education only (IRS)."},
        "hashtags": ["#DAASFinance", "#Retirement"], "sources": [dict(IRS401K, supports=IRS401K["supports"] + " The higher catch-up comes from SECURE 2.0.")]},
}

RECORDS = S("https://www.irs.gov/businesses/small-businesses-self-employed/how-long-should-i-keep-records", "IRS: How long should I keep records?",
            "Keep records 3 years in the default case; 6 years if you don't report income you should and it is more than 25% of the gross income shown; 7 years for a claim for a loss from worthless securities or a bad debt deduction; indefinitely if you file no return or a fraudulent return; employment tax records at least 4 years after the tax is due or paid, whichever is later.")
NEC = S("https://www.irs.gov/businesses/small-businesses-self-employed/am-i-required-to-file-a-form-1099-or-other-information-return", "IRS: Am I required to file a Form 1099?",
        "Form 1099-NEC: for payments made before 2026 the reporting threshold is $600; for payments made in 2026 it is $2,000; if you have 10 or more information returns, you must file them electronically.")
BIZ = {
    1: {"type": "image",
        "text": "Before you shred old files: some business tax records need to last 7 years.\n\nThe IRS baseline is 3 years. Payroll tax records: at least 4. If you left out more than 25% of gross income: 6. For a bad debt or worthless securities claim: 7. Never filed a return? Keep those records indefinitely.\n\nSource: IRS.",
        "image": {"headline": "How long to keep tax records",
                  "visual": {"kind": "bars", "title": "Years to keep", "items": [["Most records", 3], ["Payroll taxes", 4], ["Income left out", 6], ["Bad debt claim", 7]], "highlight": 3}},
        "hashtags": ["#DAASBusiness", "#SmallBusiness"], "sources": [RECORDS]},
    2: {"type": "poll", "text": "January is close. What does your business need most in the first quarter?",
        "poll": {"options": ["More clients", "Cleaner bookkeeping", "Better cash flow", "Time back from admin"]},
        "hashtags": ["#DAASBusiness", "#Planning"], "sources": []},
    3: {"type": "quiz", "text": "You paid a freelancer $1,500 in 2026. Does the IRS require a Form 1099-NEC?",
        "quiz": {"options": ["Yes, the threshold is $600", "No, the 2026 threshold is $2,000", "Yes, every payment counts", "Only if they ask for one"], "correct": 1,
                 "explanation": "For payments made in 2026 the reporting threshold is $2,000. It was $600 for payments made before 2026. (IRS)."},
        "hashtags": ["#DAASBusiness", "#Freelance"],
        "computed": [{"expr": "2000-1500", "states": 500, "note": "$1,500 is the example payment, $500 under the threshold"}], "sources": [NEC]},
    5: {"type": "image",
        "text": "Drove for work in 2026? One mileage rate won't cover the whole year.\n\nThe IRS revised its optional standard mileage rates starting July 1, 2026. Split your log at that date: trips through June 30 use the earlier rate, and trips from July 1 use the revised one.\n\nSource: IRS Internal Revenue Bulletin 2026-29.",
        "image": {"headline": "Split your 2026 mileage log",
                  "visual": {"kind": "compare", "left": {"title": "To June 30", "points": ["earlier 2026 rate"]}, "right": {"title": "From July 1", "points": ["revised rate"]}}},
        "hashtags": ["#DAASBusiness", "#Mileage", "#Taxes"],
        "sources": [S("https://www.irs.gov/pub/irs-irbs/irb26-29.pdf", "IRS: Internal Revenue Bulletin 2026-29 (Announcement 2026-11)",
                      "Revises the optional standard mileage rates for business, medical or moving use of an automobile; the revised rates are effective beginning July 1, 2026 and modify Notice 2026-10, whose rates apply to expenses through June 30.")]},
    6: {"type": "text",
        "text": "Paying contractors? Your 1099-NEC deadline for 2026 lands on Monday, February 1.\n\nThe usual date is January 31, for both the IRS and the contractor. In 2027 that's a Sunday, and the IRS moves weekend due dates to the next business day. If you have 10 or more information returns in total, you must file them electronically.\n\nSource: IRS.\n\nWe turn one small-business rule at a time into a Short; subscribe if you want the next deadline early.",
        "hashtags": ["#DAASBusiness", "#1099NEC"],
        "sources": [S("https://www.irs.gov/businesses/small-businesses-self-employed/a-guide-to-information-returns", "IRS: A guide to information returns",
                      "Form 1099-NEC: due to IRS January 31, due to recipient January 31; if the due date falls on a weekend or holiday, the due date is the next business day."), NEC]},
    7: {"type": "quiz", "text": "Closing a partnership or corporation this year. What do you mark on its last tax return?",
        "quiz": {"options": ["Nothing, just stop filing", "The \"final return\" box", "The \"amended return\" box", "A zero in every field"], "correct": 1,
                 "explanation": "Check the \"final return\" box near the top of the front page. The IRS closing list also covers employees, contractor payments and taxes owed, and says to keep employment tax records at least 4 years (IRS)."},
        "hashtags": ["#DAASBusiness", "#Entrepreneur"],
        "sources": [S("https://www.irs.gov/businesses/small-businesses-self-employed/closing-a-business", "IRS: Closing a business",
                      "File a final return and related forms; partnerships and corporations check the final return box near the top of the front page of the return; take care of employees; pay the tax you owe; report payments to contract workers; keep all records of employment taxes for at least four years (4 years).")]},
}

GIFT = S("https://www.consumerfinance.gov/about-us/blog/giving-or-receiving-gift-cards-know-the-terms-and-avoid-surprises/", "CFPB: Giving or receiving gift cards? Know the terms",
         "A gift card cannot be sold that will expire in less than five years (5 years); gift cards cannot charge inactivity or service charges for 12 months; after that fees could reduce the card's value; your state may provide additional protections; reloadable prepaid cards not sold as gift cards are not covered.")
DEBIT = S("https://www.consumerfinance.gov/ask-cfpb/how-do-i-get-my-money-back-after-i-discover-an-unauthorized-transaction-or-money-missing-from-my-bank-account-en-1017/",
          "CFPB: How do I get my money back after an unauthorized transaction?",
          "Report a lost or stolen debit card within two business days (2): liability is the lesser of the unauthorized amount or $50; after two business days: up to $500; report within 60 days after the statement showing the transaction is sent; the bank generally has ten business days (10) to investigate, 20 if the account has been open less than 30 days.")
PREPAID = S("https://www.consumerfinance.gov/ask-cfpb/if-my-prepaid-card-expires-do-i-lose-my-money-en-423/", "CFPB: If my prepaid card expires, do I lose my money?", "You might have to pay a fee so you do not lose your money; you may be able to request a replacement card or ask for the balance by check; check the cardholder agreement; gift card funds must be good for at least five years (5 years) under federal law; inactivity fees only after 12 months of inactivity.")
MON = {
    1: {"type": "image",
        "text": "A gift card's money has to stay good for at least 5 years.\n\nThat's federal law, and no inactivity fee is allowed in the first 12 months. After that, fees can start eating the balance, so spend it early. Your state may protect you further.\n\nEducation only. Source: CFPB.",
        "image": {"headline": "Gift card rules to know",
                  "visual": {"kind": "checklist", "items": ["Funds good for at least 5 years", "No inactivity fee for 12 months", "Fees possible after that"]}},
        "hashtags": ["#TheMoneySystems", "#GiftCards"], "sources": [GIFT, PREPAID]},
    2: {"type": "poll", "text": "Which money system do you want to fix first in the new year? Education only.",
        "poll": {"options": ["Automatic savings", "Paying down cards", "A monthly cash-flow plan", "One place for all bills"]},
        "hashtags": ["#TheMoneySystems", "#Budgeting"], "sources": []},
    3: {"type": "quiz", "text": "Your debit card is stolen and you tell the bank within two business days. What's the most you can lose?",
        "quiz": {"options": ["$0", "$50", "$500", "Everything taken"], "correct": 1,
                 "explanation": "Your liability is capped at $50, or the amount taken if it's less. Wait longer than two business days and it can reach $500. Education only (CFPB)."},
        "hashtags": ["#TheMoneySystems", "#Banking"], "sources": [DEBIT]},
    5: {"type": "image",
        "text": "\"Grandpa, I need your help!\" can now come in a cloned voice.\n\nThe FTC says scammers can fake a loved one's voice or video, then push for fast, secret payment. Hang up, call the person back on a number you know, and check with another relative. Anyone who insists on a wire transfer, crypto, a payment app or a gift card is a red flag.\n\nEducation only. Source: FTC.",
        "image": {"headline": "Family emergency call? Check first",
                  "visual": {"kind": "checklist", "items": ["Hang up", "Call them back yourself", "Ask another relative", "Don't pay in a rush"]}},
        "hashtags": ["#TheMoneySystems", "#ScamAlert"],
        "sources": [S("https://consumer.ftc.gov/consumer-alerts/2026/11/grandpa-i-need-your-help-how-spot-and-avoid-grandkid-scams", "FTC: How to spot and avoid grandkid scams",
                      "Scammers may use digital tools to create fake videos or clone your loved one's voice; they pressure you to pay right away and keep it secret; hang up or say you'll call right back; call another family member or friend; never send money to anyone who insists you can only pay with a wire transfer, cryptocurrency, a payment app or a gift card.")]},
    6: {"type": "text",
        "text": "Money vanishes from your account and you report it. Then a clock starts for the bank.\n\nIt generally has 10 business days to investigate, or 20 if your account is less than 30 days old. Your own clock matters too: report it within 60 days of the statement that shows the charge being sent.\n\nEducation only. Source: CFPB.\n\nWe explain one everyday banking rule per Short; subscribe if you want the next one.",
        "hashtags": ["#TheMoneySystems", "#Banking"], "sources": [DEBIT]},
    7: {"type": "quiz", "text": "Your reloadable prepaid card expires with money still on it. What usually happens to the balance?",
        "quiz": {"options": ["The bank keeps it", "It goes to the store", "You can ask for it, maybe for a fee", "It doubles on renewal"], "correct": 2,
                 "explanation": "You may be able to get a replacement card or ask for the balance by check, and the provider might charge a fee. The cardholder agreement spells it out. Education only (CFPB)."},
        "hashtags": ["#TheMoneySystems", "#PrepaidCard"],
        "sources": [PREPAID]},
}

SOLSTICE = S("https://earthsky.org/astronomy-essentials/everything-you-need-to-know-december-solstice/", "EarthSky: 2026 December solstice",
             "The solstice arrives at 20:50 UTC (2:50 p.m. CST) on December 21, 2026; Earth is tilted on its axis by 23.5 degrees; it is the shortest day and longest night of the year in the Northern Hemisphere; the earliest sunset happens before the December solstice and its date depends on your latitude.")
FAC = {
    1: {"type": "image",
        "text": "Winter starts today at 12:50 p.m. Pacific, and a 23.5° tilt is the reason.\n\nAt the solstice, the northern half of Earth leans farthest from the Sun, giving it the shortest day and longest night of the year. Oddly, the earliest sunset has already passed: it comes before the solstice, on a date that depends on your latitude.\n\nSource: EarthSky.",
        "image": {"headline": "Winter solstice: December 21",
                  "visual": {"kind": "number", "value": "23.5°", "label": "Earth's tilt, the reason for the shortest day"}},
        "hashtags": ["#DAASFacts", "#WinterSolstice"],
        "computed": [{"expr": "20-8", "states": 12, "note": "20:50 UTC is 12:50 p.m. PST (UTC-8)"}], "sources": [SOLSTICE]},
    2: {"type": "poll", "text": "You pick the next winter Short. Which question should we answer?",
        "poll": {"options": ["Why snow muffles sound", "Why ice is slippery", "How birds stay warm at night", "Why breath turns to fog"]},
        "hashtags": ["#DAASFacts", "#Winter"], "sources": []},
    3: {"type": "quiz", "text": "Why do snowflakes have six sides?",
        "quiz": {"options": ["Wind shapes them", "Ice crystals are built in a six-sided pattern", "They spin as they fall", "They split off from hail"], "correct": 1,
                 "explanation": "Water molecules freeze into a six-sided crystal structure, and the growing flake mirrors it. Branches start where a small bump catches more water vapor than the surface around it (NOAA)."},
        "hashtags": ["#DAASFacts", "#Snow"],
        "sources": [S("https://www.nesdis.noaa.gov/about/k-12-education/ice-snow/how-do-snowflakes-form", "NOAA NESDIS: How Do Snowflakes Form?",
                      "The crystal structure of frozen ice is a six-sided shape (6); snowflakes show six-fold radial symmetry; facets mirror that structure; branches form when a small bump on the surface catches water vapor.")]},
    5: {"type": "image",
        "text": "Reindeer eyes change color with the seasons: gold in summer, deep blue in winter.\n\nThe color comes from a mirror-like layer behind the retina. In the dark months the spacing of its fibers changes, and the image gets brighter but slightly fuzzier. That's a fair trade when twilight can fill more than a third of the day.\n\nSource: Dr Robert Fosbury, UCL.",
        "image": {"headline": "Reindeer eyes change color",
                  "visual": {"kind": "compare", "left": {"title": "Summer", "points": ["gold-turquoise shine"]}, "right": {"title": "Winter", "points": ["deep blue shine", "brighter, a bit fuzzier"]}}},
        "hashtags": ["#DAASFacts", "#Reindeer", "#Christmas"],
        "sources": [S("https://www.ucl.ac.uk/news/2022/jul/opinion-how-reindeer-eyes-transform-winter-give-them-twilight-vision", "UCL: How reindeer eyes transform in winter (Dr Robert Fosbury)",
                      "The tapetum reflects gold-turquoise light in summer and deep blue in winter; structural color from collagen fibers whose spacing changes; the winter image is brighter but slightly fuzzier; twilight can last more than a third of the day in polar habitats.")]},
    6: {"type": "text",
        "text": "The red part of a poinsettia isn't a flower.\n\nThose are bracts, which are modified leaves. The real flowers are the small yellow beads in the middle. The color change is set off by long, uninterrupted nights over several weeks. And the poison story? Extensive tests found it false, though eating one can still upset a stomach.\n\nSource: University of Wisconsin-Madison Extension.\n\nWe answer one everyday mystery per Short; subscribe if you want the next one.",
        "hashtags": ["#DAASFacts", "#Poinsettia"],
        "sources": [S("https://hort.extension.wisc.edu/2024/12/16/poinsettia-trivia-care/", "UW-Madison Extension: Poinsettia Trivia & Care",
                      "The showy red, white or pink parts are not flowers but modified leaves called bracts; the true flowers are the yellow beadlike structures in the center; color is triggered by lengthening uninterrupted darkness over several weeks; extensive tests have proven the idea that poinsettias are poisonous to be false, though eating one could still lead to stomach distress.")]},
    7: {"type": "quiz", "text": "On the day of the December solstice, how much daylight does the South Pole get?",
        "quiz": {"options": ["None", "About 6 hours", "About 12 hours", "24 hours"], "correct": 3,
                 "explanation": "The South Pole has 24-hour daylight while the North Pole sits in 24-hour darkness. The Sun is directly over the Tropic of Capricorn, 23.5 degrees south of the equator (NOAA SciJinks)."},
        "hashtags": ["#DAASFacts", "#Space"],
        "sources": [S("https://scijinks.gov/news/noaa-satellites-watch-the-winter-solstice-approach", "NOAA SciJinks: NOAA Satellites Watch the Winter Solstice Approach",
                      "At the solstice the sun appears directly over the Tropic of Capricorn, 23.5 degrees south of the equator; the North Pole is in 24-hour darkness while the South Pole experiences 24-hour daylight.")]},
}

CHANNELS = [("DAAS-LUXURY", "LUX", LUX), ("DAAS-TECH", "TEC", TEC), ("DAAS-FINANCE", "FIN", FIN),
            ("DAAS-BUSINESS", "BIZ", BIZ), ("MONEY-SYSTEMS", "MON", MON), ("DAAS-FACTS", "FAC", FAC)]


def pack(channel, prefix, posts):
    plan = PLAN["channels"][channel]
    promos = {p["post_id"]: p for p in plan["auto_promos"]}
    out = {"schema": 1, "channel_key": channel, "week": WEEK, "status": "PREPARED_NOT_SCHEDULED", "posts": []}
    for i, slot in enumerate(plan["slots"], 1):
        pid = slot["post_id"]
        assert pid == f"{prefix}-P-2026W52-{i:02d}", pid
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
