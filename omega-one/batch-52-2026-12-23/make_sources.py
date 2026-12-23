"""Batch 52 (2026-12-23) sources: next_script_batch from the render_request plan (TEC 1, BIZ 1;
2 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24. Every source was fetched in this run
(2026-12-23 UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched
page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched. Content IDs start at -001 for 20261223.
E7: the BIZ script ends with a loop callback; the TEC script ends with a payoff.
Run: python3 omega-one/batch-52-2026-12-23/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-23"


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



ITEMS = {
"DAAS-TECH": [
 {"n": 1, "title": "FTC Chairman Scam: He Will Never Ask for Your Money",
  "title_candidates": ["FTC Chairman Scam: Told to Mail Money in a Shoebox?",
                       "FTC Chairman Scam: He Will Never Ask for Your Money",
                       "FTC Chairman Impersonation Scam: The Shoebox Trick",
                       "FTC Impostor Calls: Hang Up and Check the .gov Site"],
  "script": "FTC Chairman Andrew Ferguson will never tell you to mail your money in a shoebox. Yet the FTC warned on December 17 that impostors now ask for exactly that. It starts with an unexpected call or text about a fraudulent charge, or a computer pop-up with a number to call. Then someone claiming to be Ferguson says you're in trouble, but he can clear your name and secure your money. Just mail your money in a shoebox. The FTC says no one there will ever tell you to withdraw your money, mail it, or give it to a courier, or threaten to arrest you. Impostor scams have been the top reported fraud category for years. Hang up, and find contact details on the official .gov website. Follow DAAS Tech for the warning signs behind government impostor calls.",
  "scenes": [sc("FTC Chairman never wants your money", "hook stake", num("$0", "money the FTC will ever ask you to mail")),
             sc("New twist: a shoebox of cash", "the alert", tl(("Dec 17", "FTC consumer alert"), ("Ask", "mail money in a shoebox"))),
             sc("Call, text or pop-up first", "how it starts", ck("Unexpected call or text", "Fake fraudulent charge", "Pop-up with a number")),
             sc("'This is Chairman Ferguson'", "the pitch", fl("You're in trouble", "Clear your name", "Secure your money")),
             sc("The FTC never asks for this", "red flags", ck("Withdraw your money", "Mail it", "Hand it to a courier")),
             sc("No arrests, no fix-it fees", "threats", cmp("Scammer", "Threatens arrest", "Real FTC", "Never demands money")),
             sc("Hang up. Check the .gov site", "takeaway", fl("Hang up", "Find the official .gov site", "Report it to the FTC"))],
  "sources": [s("https://consumer.ftc.gov/consumer-alerts/2026/12/scammers-are-still-pretending-be-chairman-andrew-ferguson", "FTC Consumer Alert (Dec. 17, 2026): Scammers are still pretending to be Chairman Andrew Ferguson",
                "Scammers pretending to be FTC Chairman Andrew Ferguson now ask you to put your money in a shoebox and mail it to him to protect it; you get an unexpected call or text about a supposed fraudulent charge on one of your accounts, or a warning pops up on your computer giving you a number to call; someone who says they're FTC Chairman Andrew Ferguson says you're in trouble and can help clear your name and secure your money if you put all your money in a shoebox and send it; FTC Chairman Ferguson will never tell you to do that; no one from the FTC will ever tell you to withdraw your money, mail it, or give it to a courier; no one from the FTC will ever threaten to arrest you, fine you, or demand money to fix a problem; hang up and check the official (.gov) website for contact information; report at ReportFraud.ftc.gov."),
              s("https://www.ftc.gov/news-events/news/press-releases/2026/10/ftc-highlights-efforts-combat-imposter-scams-protect-consumers", "FTC press release (Oct. 29, 2026): FTC Highlights Efforts to Combat Imposter Scams and Protect Consumers",
                "Christopher Mufarrige, Director of the Bureau of Consumer Protection: imposter scams have been the top reported fraud category over the past several years with consumers reporting billions in losses; the FTC will never demand money, make threats, tell you to transfer money, or promise you a prize; report at ReportFraud.ftc.gov."),
              s("https://consumer.ftc.gov/ftc-impersonators", "FTC Consumer Advice: FTC Impersonators (alert listing)",
                "Listing of FTC consumer alerts about FTC impersonators, including the Dec. 17, 2026 Chairman Ferguson alert, 'The FTC is not calling to deactivate your phone number' (Oct. 22, 2026) and 'No, that's not an FTC commissioner on the phone' (Sept. 19, 2025): nobody who works at the FTC will ever tell you to move your money to protect it.")],
  "primary_query": "FTC Chairman scam", "hashtags": ["#DAASTech", "#ScamAlert", "#CyberSafety", "#Shorts"],
  "tags": ["FTC Chairman scam", "Andrew Ferguson scam", "FTC impersonation scam", "government impostor scam", "shoebox cash scam", "tech support pop-up scam"],
  "description": "FTC Chairman scam: callers posing as FTC Chairman Andrew Ferguson now tell people to put their money in a shoebox and mail it to 'protect' it. The FTC's Dec. 17 alert says no one there will ever tell you to withdraw money, mail it or give it to a courier, threaten arrest, or demand money to fix a problem. Hang up and find contact details on the official .gov site; report at ReportFraud.ftc.gov. Sources: FTC consumer alert (Dec. 17, 2026); FTC press release (Oct. 29, 2026); FTC Impersonators alert listing. Question for you: has anyone called you claiming to be from a government agency?",
  "factors": [82, 78, 70, 80, 82, 72, 80], "rationale": "Tech 2026-12-22 research queue (GROWTH_MODE section 7): the FTC's Dec. 17 Chairman-impersonation alert is new and seasonal; Tech covers delivery, toll, voice-clone and pop-up scams but no government-impostor call, and most coverage repeats the warning without the FTC's three 'never' rules (withdraw, mail, courier).",
  "hypothesis": "A contrast hook naming a real official and an absurd ask (a shoebox of cash) with a question title lifts stayed-to-watch on Tech."}],
"DAAS-BUSINESS": [
 {"n": 1, "title": "Form 941 Due February 1, 2027: Or February 10?",
  "title_candidates": ["Form 941 Deadline: February 10 Only If You Deposited on Time",
                       "Form 941 Due February 1, 2027: Or February 10?",
                       "Form 941 for Q4 2026: The February 10 Rule",
                       "Form 941 Explained: What the Quarterly Payroll Return Reports"],
  "script": "Your fourth-quarter Form 941 is due February 1, but employers who deposited on time get until February 10. Form 941 is the quarterly payroll return. It reports wages paid, tips employees reported, federal income tax withheld, and both the employer and employee shares of Social Security and Medicare. For the fourth quarter of 2026, the IRS 2027 tax calendar lists February 1. You may file by February 10 instead, but only if you deposited the quarter's taxes timely, properly, and in full. Depositing alone does not report the taxes or replace the return. If your tax liability is less than $2,500, you can pay it in full with a timely filed return. So deposit on time, and February 10 becomes your Form 941 date. Follow DAAS Business for the payroll filings every employer owes.",
  "scenes": [sc("Form 941: Feb 1, or Feb 10", "hook two dates", cmp("Due date", "February 1", "Deposited on time", "February 10")),
             sc("The quarterly payroll return", "what it is", fl("Pay wages", "Deposit taxes", "File Form 941 each quarter")),
             sc("What Form 941 reports", "contents", ck("Wages and reported tips", "Federal income tax withheld", "Both shares of Social Security and Medicare")),
             sc("Q4 2026 return: February 1", "base date", tl(("Dec 31", "quarter ends"), ("Feb 1", "IRS 2027 calendar date"))),
             sc("Feb 10: timely, proper, in full", "the extension", ck("Deposited timely", "Deposited properly", "Deposited in full")),
             sc("Depositing is not filing", "the trap", cmp("Deposit", "Pays the tax", "Form 941", "Reports the tax")),
             sc("Deposit on time, file by Feb 10", "loop takeaway", bars("Form 941 dates, Q4 2026 (February)", [("Due date", 1), ("Deposited on time", 10)], "day", 1))],
  "sources": [s("https://www.irs.gov/pub/irs-pdf/p509.pdf", "IRS Publication 509 (2027), Tax Calendars",
                "Employer's calendar, February 1: File Form 941 for the fourth quarter of 2026; if your tax liability is less than $2,500, you can pay it in full with a timely filed return; if you deposited the tax for the quarter timely, properly, and in full, you have until February 10 to file the return. February 10: File Form 941 for the fourth quarter of 2026; this due date applies only if you deposited the tax for the quarter timely, properly, and in full. If a due date falls on a Saturday, Sunday, or legal holiday, the act is timely if performed no later than the next day that isn't a Saturday, Sunday, or legal holiday."),
              s("https://www.irs.gov/pub/irs-pdf/i941.pdf", "IRS Instructions for Form 941 (Rev. March 2026)",
                "If you pay wages subject to federal income tax withholding or social security and Medicare taxes, you must file Form 941 quarterly to report wages you've paid, tips your employees reported to you, federal income tax you withheld, and both the employer and the employee share of social security and Medicare taxes; your Form 941 is due by the last day of the month that follows the end of the quarter (Oct.-Dec. quarter due Jan. 31); if you made timely deposits in full payment of your taxes for the quarter, you may file by the 10th day of the 2nd month that follows the end of the quarter."),
              s("https://www.irs.gov/taxtopics/tc758", "IRS Topic no. 758, Form 941 and Form 944",
                "Form 941 is generally due by the last day of the month following the end of the quarter; generally, employers are required to deposit their employment taxes rather than pay the taxes when the Form 941 or Form 944 is filed."),
              s("https://www.irs.gov/businesses/small-businesses-self-employed/employment-tax-due-dates", "IRS: Employment tax due dates",
                "Depositing the taxes alone does not report the taxes or relieve you of the requirement to file a return; monthly depositors deposit employment taxes on payments made during a month by the 15th day of the following month.")],
  "primary_query": "Form 941", "hashtags": ["#DAASBusiness", "#PayrollTax", "#SmallBusiness", "#Shorts"],
  "tags": ["Form 941", "Form 941 due date 2027", "Form 941 fourth quarter 2026", "quarterly payroll tax return", "February 10 Form 941", "employer payroll taxes"],
  "description": "Form 941 for the fourth quarter of 2026 is due February 1, 2027, or February 10 if you deposited the quarter's taxes timely, properly and in full (IRS Publication 509). The return reports wages, reported tips, federal income tax withheld and both shares of Social Security and Medicare; depositing alone does not replace it, and a liability under $2,500 can be paid with a timely filed return. Sources: IRS Publication 509 (2027); Instructions for Form 941; IRS Topic 758; IRS employment tax due dates. Question for you: are your payroll deposits monthly or semiweekly?",
  "factors": [80, 74, 70, 80, 82, 70, 80], "rationale": "Business 2026-12-22 research queue (Feb 1 employer filings, verify on Pub. 509): Business covers W-2, 1099-NEC, FUTA and IRIS but not Form 941, and most deadline lists give only one date without the February 10 timely-deposit rule or the deposit-is-not-filing point.",
  "hypothesis": "A two-date contrast hook with a keyword-first number title and a loop ending lifts stayed-to-watch on Business in the payroll-filing window."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
