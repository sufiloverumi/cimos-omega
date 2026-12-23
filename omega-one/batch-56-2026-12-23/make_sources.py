"""Batch 56 (2026-12-23) sources: next_script_batch from the render_request plan (FIN 2, TEC 1; 3 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 20/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-23 UTC) and its `supports` note quotes or paraphrases that page. Every figure in a
script is copied from a fetched page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content IDs: FIN -003/-004 and TEC -004 for 20261223 (FIN -001/-002 and TEC -001..-003 already exist for that date).
E7: TEC-004 ends with a content-true loop callback; the two FIN scripts end on a payoff, because the two most recent FIN scripts
(FIN-20261223-001/-002) already loop and a third loop would make the upload window a loop monoculture (FIN stays 2 of 4 loops).
Run: python3 omega-one/batch-56-2026-12-23/make_sources.py  (writes source/<CHANNEL>.json)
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


F = [80, 74, 72, 78, 82, 70, 78]
ITEMS = {
"DAAS-FINANCE": [
 {"n": 3, "title": "First RMD: Why April 1 Can Mean Two RMDs in One Year",
  "title_candidates": ["First RMD at 73: Delay It and Take Two Next Year",
                       "First RMD: Why April 1 Can Mean Two RMDs in One Year",
                       "Required Minimum Distribution at 73: The April 1 Rule",
                       "First RMD: Delay It and You Take Two in One Year"],
  "script": "Reach 73 this year, and you could take two required minimum distributions next year. "
            "Your first RMD is for the year you reach 73. "
            "You can delay it until April 1 of the following year. "
            "Every later RMD is due by December 31. "
            "Delay this year's, and two RMDs land next year. "
            "In an IRS example, both counted as taxable income that year. "
            "Roth IRA owners have no RMDs while alive. "
            "Still working? Many workplace plans let you wait until you retire, unless you own 5% of the business. "
            "Skip one and the excise tax can be 25%, or 10% if corrected within two years. "
            "This is education, not advice. "
            "So before you delay, check whether two RMDs in one tax year fits your plan. "
            "Follow DAAS Finance for IRS retirement rules, checked against the source.",
  "scenes": [sc("Reach 73: two RMDs next year?", "hook number", tl(("Year you reach 73", "first RMD year"), ("Next year, by April 1", "first RMD, delayed"), ("Next year, by Dec 31", "second RMD"))),
             sc("First RMD: the year you reach 73", "the rule", num("73", "age your first RMD is for")),
             sc("Delay allowed to April 1", "the delay", cmp("First RMD", "by April 1 of the next year", "Every later RMD", "by December 31")),
             sc("Two in one tax year", "the catch", fl("Delayed first RMD", "Regular RMD same year", "Both taxable that year")),
             sc("Roth IRA owners: no RMDs", "exception", cmp("Traditional IRA", "RMDs from 73", "Roth IRA, owner alive", "No RMDs")),
             sc("Miss one: up to 25%", "excise tax", bars("Excise tax on a missed RMD", [("Not corrected", 25), ("Corrected within two years", 10)], "%", 0)),
             sc("Check before you delay", "takeaway", ck("Your first RMD year", "April 1 or December 31", "Two RMDs, one tax year"))],
  "sources": [s("https://www.irs.gov/retirement-plans/retirement-plan-and-ira-required-minimum-distributions-faqs", "IRS: Retirement plan and IRA required minimum distributions FAQs (last reviewed 29-Jan-2026)",
                "You must take your first required minimum distribution for the year in which you reach age 73. However, you can delay taking the first RMD until April 1 of the following year. If you reach age 73 in 2024, you must take your first RMD by April 1, 2025, and the second RMD by Dec. 31, 2025. The RMD rules do not apply to Roth IRAs or Designated Roth accounts while the owner is alive. Participants in a workplace retirement plan can delay taking their RMDs until the year they retire, unless they're a 5% owner of the business sponsoring the plan. A missed RMD may be subject to an excise tax of 25%, 10% if the RMD is timely corrected within two years."),
              s("https://www.irs.gov/publications/p590b", "IRS Publication 590-B (2025), Distributions from Individual Retirement Arrangements (IRAs)",
                "Age 73 for tax years 2023 and later. You must begin receiving required minimum distributions by April 1 of the year following the year you reach age 73. The required minimum distribution for any year after the year you reach age 73 must be made by December 31 of that later year. If you are the original owner of a Roth IRA, you don't have to take distributions regardless of your age. Example: You turn 75 years old in 2026."),
              s("https://www.irs.gov/newsroom/irs-reminder-to-many-retirees-last-day-to-start-taking-money-out-of-iras-and-401ks-is-april-1", "IRS news release IR-2023-43 (March 9, 2023): last day to start taking money out of IRAs and 401(k)s is April 1",
                "For all later years, the RMD must be made by Dec. 31. Even though the first distribution is actually the required 2022 distribution, it's taxable in 2023 and reported on the 2023 tax return, along with the regular 2023 distribution. Most participants who are still working for that employer can wait until April 1 of the year after they retire. This RMD exception does not apply to 5% owners of the business sponsoring the retirement plan or to participants in SEP and SIMPLE IRA plans.")],
  "primary_query": "first RMD", "hashtags": ["#DAASFinance", "#RMD", "#Retirement", "#Shorts"],
  "tags": ["first RMD", "required minimum distribution", "RMD at 73", "RMD April 1 deadline", "two RMDs in one year", "RMD 2027", "IRA withdrawals"],
  "description": "First RMD at 73: your first required minimum distribution is for the year you reach 73, and you can delay it until April 1 of the following year. Every later RMD is due by December 31, so delaying the first means two RMDs in one year. In an IRS example the delayed first distribution was taxable in the year it was taken, along with the regular one. Roth IRA owners have no RMDs while alive; many workplace plan participants who still work can wait, unless they own 5% of the business. Missed RMD excise tax: 25%, or 10% if corrected within two years. Education only, not advice. Sources: IRS RMD FAQs; IRS Publication 590-B (2025); IRS IR-2023-43. Question for you: would you take your first RMD in the year you turn 73, or wait until April 1?",
  "factors": F, "rationale": "Finance T21 priority item 5 (GROWTH_MODE section 7; seasonal: people reaching 73 in 2026 decide by December 31 whether to take the first RMD now or by April 1, 2027): the earlier RMD video covers the 25% penalty, not the April 1 choice; most first-RMD videos say 'you have until April 1' without the second December 31 RMD in the same year.",
  "hypothesis": "A number hook (two RMDs in one year) with a number title and a payoff ending holds viewers on Finance as well as stakes hooks do."},
 {"n": 4, "title": "W-4 Exempt From Withholding in 2027? Check 2 Conditions",
  "title_candidates": ["W-4 Exempt From Withholding in 2027? Check 2 Conditions",
                       "W-4 Exempt Status: Why It Lasts Only One Year",
                       "Claiming Exempt on Your W-4: The 2027 Rules",
                       "W-4 Exemption From Withholding Explained for 2027"],
  "script": "An exemption from federal tax withholding isn't permanent: the IRS says it's good for only 1 year. "
            "The 2027 Form W-4 lets you claim exempt only if you meet two conditions. "
            "You had no federal income tax liability in 2026. "
            "And you expect none in 2027. "
            "No liability means the total tax on line 24a of your 2026 Form 1040 is zero. "
            "To claim it, check the Exempt box, then complete only steps 1a, 1b and 5. "
            "For 2028, you'll need a new Form W-4 by February 15, 2028. "
            "Without a properly completed form, you're treated as single with no other entries. "
            "This is education, not advice. "
            "So if your 2026 tax comes out above zero, the exempt box isn't for you. "
            "Follow DAAS Finance for payroll and tax rules, checked against IRS forms.",
  "scenes": [sc("Exempt status lasts 1 year", "hook contrast", num("1 year", "how long a withholding exemption is good for")),
             sc("Two conditions on the 2027 W-4", "the rule", ck("No federal income tax liability in 2026", "Expect none in 2027")),
             sc("Line 24a must be zero", "the test", cmp("2026 Form 1040, line 24a", "zero: condition met", "Line 24a", "above zero: not exempt")),
             sc("Check the Exempt box", "how to claim", fl("Check the Exempt box", "Complete steps 1a, 1b and 5", "No other steps")),
             sc("New W-4 by Feb 15, 2028", "renewal", tl(("2027", "exemption covers this year"), ("Feb 15, 2028", "new Form W-4 to keep it"))),
             sc("No proper form: single", "the default", cmp("Properly completed W-4", "your entries", "No proper form", "single, no other entries")),
             sc("Tax above zero? Not exempt", "takeaway", ck("Check 2026 line 24a", "Zero: may claim exempt", "Above zero: withholding applies"))],
  "sources": [s("https://www.irs.gov/pub/irs-pdf/fw4.pdf", "IRS Form W-4 (2027), Employee's Withholding Certificate (created 12/17/26)",
                "Exemption from withholding: you may claim exemption from withholding for 2027 if you had no federal income tax liability in 2026 and you expect to have no federal income tax liability in 2027. You had no federal income tax liability in 2026 if your total tax on line 24a on your 2026 Form 1040 or 1040-SR is zero. To claim exemption from withholding, certify that you meet both of the conditions by checking the box in the Exempt from withholding section. Then, complete Steps 1(a), 1(b), and 5. Do not complete any other steps. You will need to submit a new Form W-4 by February 15, 2028. Failure to provide a properly completed form will result in your being treated as a single person with no other entries on the form."),
              s("https://www.irs.gov/publications/p505", "IRS Publication 505 (2026), Tax Withholding and Estimated Tax",
                "Exemption From Withholding. An exemption is good for only 1 year. You can claim exemption from withholding only if your total expected tax liability is zero.")],
  "primary_query": "W-4 exempt", "hashtags": ["#DAASFinance", "#Taxes", "#Payroll", "#Shorts"],
  "tags": ["W-4 exempt", "exempt from withholding", "Form W-4 2027", "claim exempt W-4", "W-4 exemption rules", "federal tax withholding", "line 24a Form 1040"],
  "description": "W-4 exempt from withholding in 2027: the 2027 Form W-4 lets you claim exemption only if you had no federal income tax liability in 2026 (total tax on line 24a of your 2026 Form 1040 is zero) and expect none in 2027. Check the box in the Exempt from withholding section and complete only Steps 1(a), 1(b) and 5. An exemption is good for only 1 year; for 2028 you'll need a new Form W-4 by February 15, 2028. Education only, not advice. Sources: IRS Form W-4 (2027); IRS Publication 505 (2026). Question for you: did you check line 24a on last year's return before filling in your W-4?",
  "factors": F, "rationale": "Finance T21 priority item 7 (GROWTH_MODE section 7; seasonal: the 2027 Form W-4, created December 17, 2026, is what employees file for the new year): Finance has no withholding video; most 'claim exempt' videos skip the two-condition test, the line 24a check and the one-year limit. The backlog's Feb 16, 2027 date was not stated on any fetched page, so the script uses the 2027 form's own February 15, 2028 renewal date.",
  "hypothesis": "A contrast hook (isn't permanent) with a question title tests whether a myth-correction opener beats stakes hooks on Finance."}],
"DAAS-TECH": [
 {"n": 4, "title": "eSIM Explained: Why the US iPhone 14 Has No SIM Tray",
  "title_candidates": ["eSIM Explained: Why the US iPhone 14 Has No SIM Tray",
                       "eSIM vs SIM Card: What Changed With the iPhone 14",
                       "What Is an eSIM? The SIM Chip Inside Your Phone",
                       "eSIM: How a Carrier Plan Downloads to Your Phone"],
  "script": "Every iPhone 14 sold in the US has no SIM card tray. "
            "Apple announced it on September 7, 2022; outside the US, iPhone 14 models kept the tray, for now. "
            "Instead, they use an eSIM. "
            "A SIM is what authenticates your device on a carrier's network. "
            "Unlike a traditional SIM card, an eSIM, also called eUICC, is soldered directly into the device. "
            "Your carrier's profile arrives over the air, through remote SIM provisioning, defined by the GSMA. "
            "To add a plan, scan your carrier's QR code, and the profile downloads. "
            "The GSMA calls eSIM the only globally backed remote SIM specification for consumer devices. "
            "So with no tray on a US iPhone 14, the SIM card is now a chip inside the phone. "
            "Follow DAAS Tech for how everyday tech actually works, one mechanism at a time.",
  "scenes": [sc("No SIM tray in US", "hook stake", cmp("US iPhone 14", "no SIM card tray", "Outside the US", "tray kept, for now")),
             sc("Announced Sept 7, 2022", "the date", tl(("Sept 7, 2022", "Apple announces"), ("iPhone 14 (US)", "eSIM only"))),
             sc("A SIM authenticates you", "what a SIM does", fl("Your device", "SIM identity", "Carrier network")),
             sc("Soldered in: the eUICC", "the hardware", cmp("SIM card", "removable", "eSIM (eUICC)", "soldered into the device")),
             sc("Profile arrives over the air", "the mechanism", fl("Carrier", "Remote SIM provisioning (GSMA)", "eSIM profile")),
             sc("Scan a QR code", "how to add", fl("Carrier QR code", "Scan", "Profile downloads")),
             sc("The SIM is now a chip", "loop takeaway", ck("No tray on a US iPhone 14", "SIM is a chip inside", "Your plan downloads"))],
  "sources": [s("https://www.macrumors.com/2022/09/07/iphone-14-models-no-sim-card-tray-us/", "MacRumors (September 7, 2022): iPhone 14 models sold in the U.S. have no SIM card tray",
                "Apple today announced that all iPhone 14 models sold in the U.S. do not have a built-in SIM card tray (iPhone 14, iPhone 14 Plus, iPhone 14 Pro, iPhone 14 Pro Max). An eSIM is a digital SIM that allows users to activate a cellular plan without having to use a physical nano-SIM card. iPhone 14 models will remain available with a SIM card tray outside of the U.S. for now."),
              s("https://www.st.com/content/st_com/en/ecosystems/st4sim-cellular-connectivity/back-to-basics.html", "STMicroelectronics ST4SIM: What is an eSIM?",
                "A SIM (subscriber identity module) is essential to authenticate a device within a telecom operator's network. Unlike traditional SIMs, eSIMs are soldered directly into the device. This led to the development of the embedded SIM (eSIM), also known as eUICC. Remote SIM provisioning (RSP) is an over-the-air protocol defined by GSMA. To download a new eSIM profile from their mobile network operator (MNO), users only need to scan the QR code."),
              s("https://www.gsma.com/esim/about/", "GSMA: About eSIM",
                "eSIM is the only globally-backed remote SIM specification for consumer devices. Remote provisioning means much smaller devices can be supported.")],
  "primary_query": "eSIM", "hashtags": ["#DAASTech", "#eSIM", "#iPhone", "#Shorts"],
  "tags": ["eSIM", "eSIM explained", "what is an eSIM", "iPhone 14 no SIM tray", "eUICC", "remote SIM provisioning", "eSIM QR code"],
  "description": "eSIM explained: every iPhone 14 sold in the US has no SIM card tray (announced September 7, 2022). An eSIM is soldered into the device (eUICC), and your carrier's profile arrives over the air through GSMA remote SIM provisioning; you can add a plan by scanning your carrier's QR code. Unwrapping a new phone this week? Sources: MacRumors (2022); STMicroelectronics ST4SIM; GSMA. Question for you: have you switched to an eSIM yet, or do you still use a SIM card?",
  "factors": F, "rationale": "Tech backlog item eSIM (GROWTH_MODE section 7; seasonal: new phones unwrapped Dec 25): Tech has covered SIM-swap scams but never what an eSIM physically is; most eSIM videos are setup walk-throughs that skip the soldered eUICC chip and the over-the-air provisioning mechanism (Tech pattern: one mechanism).",
  "hypothesis": "A one-mechanism Tech explainer with a number-and-payoff title and a loop ending lifts stayed-to-watch versus scam alerts."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
