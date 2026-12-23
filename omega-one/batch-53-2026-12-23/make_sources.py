"""Batch 53 (2026-12-23) sources: next_script_batch from the render_request plan (TEC 2, MON 1;
3 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 21/24. Every source was fetched in this run
(2026-12-23 UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched
page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched. Content IDs continue after batch 52: TEC -002/-003, MON -001 for 20261223.
E7: one TEC script (-003) ends with a loop callback; the other TEC script and the MON script end with a payoff.
Run: python3 omega-one/batch-53-2026-12-23/make_sources.py  (writes source/<CHANNEL>.json)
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
 {"n": 2, "title": "Klarna Buyer Protection: The $16 Million FTC Settlement",
  "title_candidates": ["Klarna Buyer Protection: The $16 Million FTC Settlement",
                       "Klarna Buyer Protection Wasn't Always Included, FTC Says",
                       "Buy Now Pay Later Buyer Protection: What Klarna Left Out",
                       "Klarna FTC Case: Concert Tickets and Flights Excluded"],
  "script": "Klarna will pay $16 million over buyer protection it advertised as always included. That's the FTC's December settlement with the buy now, pay later company. The FTC alleges Klarna promised protection on every purchase, with full reimbursement when merchants fail to deliver or misrepresent products. But according to the FTC, services and event purchases were excluded, like concert tickets, flights and accommodations. So were purchases made with Klarna's One-Time Card. Exclusions were allegedly buried in long, nested menus, or not disclosed at all. Thousands of customers couldn't get refunds through Klarna, and many lost hundreds or thousands of dollars, the FTC says. The order bars misleading claims about refunds and dispute rights. Before you pay later for tickets or travel, find the exclusions list. Follow DAAS Tech for the fine print behind payment app promises.",
  "scenes": [sc("Klarna pays $16 million", "hook stake", num("$16M", "Klarna settlement over buyer protection claims")),
             sc("FTC settlement, December 2026", "the case", tl(("Dec 15", "FTC proposed order"), ("Dec 16", "FTC consumer alert"))),
             sc("The promise: every purchase", "alleged claim", ck("Always included", "Every purchase", "Full reimbursement")),
             sc("Excluded, the FTC says", "exclusions", ck("Concert tickets", "Flights", "Accommodations")),
             sc("One-Time Card purchases too", "another gap", cmp("Advertised", "Every purchase", "Alleged reality", "Big categories excluded")),
             sc("Buried in nested menus", "how it was hidden", fl("Checkout badge", "Hyperlink", "Long nested menus")),
             sc("Find the exclusions list first", "takeaway", fl("Tickets or travel?", "Read the exclusions", "Report at ReportFraud.ftc.gov"))],
  "sources": [s("https://www.ftc.gov/news-events/news/press-releases/2026/12/ftc-secures-16-million-order-against-buy-now-pay-later-fintech-klarna-falsely-promising-buyer", "FTC press release (Dec. 15, 2026): FTC Secures $16 Million Order Against Buy Now, Pay Later Fintech Klarna for Falsely Promising Buyer Protection",
                "Klarna will pay $16 million to settle Federal Trade Commission allegations; the FTC alleges Klarna claimed buyer protection is always included, protection on every purchase, full reimbursement when merchants fail to deliver or misrepresent products; thousands of consumers could not get refunds through Klarna and many lost hundreds or thousands of dollars; services and event purchases such as concert tickets, flights and accommodations were excluded, as were purchases made with Klarna's One-Time Card; exclusions were buried behind hyperlinks and in long, nested menus, and not all exclusions were disclosed; the proposed order prohibits misleading claims about refunds, returns, dispute rights and other protections; report at ReportFraud.ftc.gov."),
              s("https://consumer.ftc.gov/consumer-alerts/2026/12/ftc-alleges-klarna-made-misleading-claims-about-buyer-protection", "FTC Consumer Alert (Dec. 16, 2026): FTC alleges Klarna made misleading claims about buyer protection",
                "In ads and at checkout, Klarna claimed buyer protection is always included; the FTC alleges several large categories of purchases (for example, concert tickets, flights, accommodations, and more) were excluded, buried on the website or not disclosed at all; thousands of customers couldn't get refunds through Klarna and many lost hundreds or thousands of dollars; Klarna will pay $16 million and is prohibited from making misleading claims in the future; tell the FTC at ReportFraud.ftc.gov.")],
  "primary_query": "Klarna buyer protection", "hashtags": ["#DAASTech", "#BuyNowPayLater", "#ConsumerTech", "#Shorts"],
  "tags": ["Klarna buyer protection", "Klarna FTC settlement", "buy now pay later buyer protection", "Klarna One-Time Card", "BNPL refunds", "FTC Klarna"],
  "description": "Klarna buyer protection: Klarna will pay $16 million to settle FTC allegations that it advertised buyer protection as always included while excluding services and event purchases such as concert tickets, flights and accommodations, plus One-Time Card purchases. The FTC says exclusions were buried behind hyperlinks and nested menus; these are FTC allegations, and the order bars misleading claims about refunds and dispute rights. Sources: FTC press release (Dec. 15, 2026); FTC consumer alert (Dec. 16, 2026). Question for you: do you check a pay-later app's exclusions before buying tickets?",
  "factors": [80, 76, 70, 80, 82, 72, 78], "rationale": "Tech 2026-12-22 research queue (GROWTH_MODE section 7): the FTC's Dec. 15-16 Klarna order is new and lands in holiday ticket and travel season; Tech covers scams but no pay-later app, and most coverage reports the $16 million without naming which purchases the FTC says were excluded.",
  "hypothesis": "A number-first stake hook with a keyword-first settlement title lifts stayed-to-watch on Tech."},
 {"n": 3, "title": "iPhone Trade-In: Why You Shouldn't Delete Photos by Hand",
  "title_candidates": ["iPhone Trade-In: Why You Shouldn't Delete Photos by Hand",
                       "iPhone Trade-In Checklist: Sign Out, Then Erase",
                       "Trading In Your iPhone? Do These Steps in Order",
                       "iPhone Trade-In Mistake That Wipes Your iCloud Photos"],
  "script": "Hand-deleting photos on your old iPhone wipes them from iCloud while you're signed in. Apple says manually deleting items then removes them from its servers and every connected device. Trading in after the holidays? Follow Apple's order. First, back up. Unpair your Apple Watch, and cancel or transfer AppleCare. Then sign out of your Apple Account, and choose Erase All Content and Settings. With an eSIM, pick the option that erases the eSIM profile too. Erasing turns off Find My and Activation Lock. The FTC adds two steps: remove your SIM and any SD card, and remove the phone from trusted devices for multi-factor accounts. Leaving Android? Apple says not signing out affects trade-in eligibility. So never hand-delete anything; sign out, then erase the whole phone. Follow DAAS Tech for setting up your new phone safely.",
  "scenes": [sc("Hand-deleting wipes iCloud photos", "hook stake", cmp("Hand-delete while signed in", "Gone from iCloud", "Sign out, then erase", "iCloud copy kept")),
             sc("Gone from every connected device", "why", fl("Delete on old phone", "Removed from iCloud", "Removed everywhere")),
             sc("Step one: back up", "start", ck("Back up", "Unpair Apple Watch", "Cancel or transfer AppleCare")),
             sc("Sign out, then erase", "core order", fl("Sign out of Apple Account", "Erase All Content and Settings", "Erase eSIM profile")),
             sc("Find My and Activation Lock off", "what erase does", ck("Find My off", "Activation Lock off", "Content removed")),
             sc("The FTC's two extra steps", "FTC steps", ck("Remove SIM and SD card", "Remove from trusted devices")),
             sc("Never hand-delete. Sign out, erase", "loop takeaway", fl("Back up", "Sign out", "Erase the whole phone"))],
  "sources": [s("https://support.apple.com/en-us/HT201351", "Apple Support: What to do before you sell, give away, or trade in your iPhone or iPad",
                "Create a backup; to remove personal information: if you paired an Apple Watch, unpair your Apple Watch; cancel or transfer any AppleCare plan; sign out of iCloud and the App Store (Apple Account); go to Settings > General > Transfer or Reset > Erase All Content and Settings; when you're signed in to iCloud with your Apple Account, manually deleting items permanently removes them from iCloud servers and all your devices signed in to iCloud; if your device uses an eSIM, choose the option to erase the device and the eSIM profile; erasing turns off Find My and Activation Lock; trading in an Android device: back up your data, sign out of your account, erase the device, remove any SIM cards and memory cards; failing to sign out of your Android account will impact the trade-in eligibility of your device."),
              s("https://consumer.ftc.gov/consumer-alerts/2025/01/what-know-you-upgrade-your-phone-how-protect-your-new-one", "FTC Consumer Alert (Jan. 2025): What to know before you upgrade your phone. And how to protect your new one",
                "Four steps: save your information (back up); remove SIM and SD cards, since the SIM may have your personal information on it; unlink accounts connected to the device by removing the phone from trusted devices for any multi-factor authentication accounts; erase your personal information by restoring your phone to the factory settings."),
              s("https://consumer.ftc.gov/articles/how-remove-your-personal-information-you-get-rid-your-phone", "FTC Consumer Advice: How To Remove Your Personal Information Before You Get Rid of Your Phone",
                "Back up your phone; remove the SIM card, which may store your personal information, and any SD memory card; erase your personal information by restoring or resetting the phone, linking to Apple's trade-in guide and Android's factory reset guide.")],
  "primary_query": "iPhone trade-in", "hashtags": ["#DAASTech", "#iPhoneTips", "#TechTips", "#Shorts"],
  "tags": ["iPhone trade-in", "how to prepare iPhone for trade-in", "erase iPhone before selling", "Activation Lock", "sign out Apple Account", "sell old phone safely"],
  "description": "iPhone trade-in prep: Apple warns that manually deleting items while signed in to iCloud removes them from iCloud and all your devices. Back up, unpair your Apple Watch, sign out of your Apple Account, then Erase All Content and Settings (and the eSIM profile); erasing turns off Find My and Activation Lock. The FTC adds: remove SIM and SD cards and remove the phone from trusted devices for multi-factor accounts. Sources: Apple Support trade-in guide; FTC consumer alert (Jan. 2025); FTC phone data guide. Question for you: are you trading in or handing down your old phone?",
  "factors": [82, 74, 72, 78, 84, 70, 80], "rationale": "Seasonal (post-holiday phone upgrades, next 7 days): Tech covers passkeys, batteries and scams but no device hand-off; most trade-in videos say 'just factory reset' and skip Apple's warning that hand-deleting while signed in removes items from iCloud, and the FTC's trusted-device step.",
  "hypothesis": "A mistake-warning hook with a keyword-first 'why' title and a loop ending lifts stayed-to-watch on Tech in upgrade season."}],
"MONEY-SYSTEMS": [
 {"n": 1, "title": "Mortgage Rate Lock Explained: 30, 45 or 60 Days",
  "title_candidates": ["Mortgage Rate Lock: What Happens if It Expires",
                       "Mortgage Rate Lock Explained: 30, 45 or 60 Days",
                       "Rate Lock on Your Loan Estimate: Where to Check",
                       "Mortgage Rate Lock: When a Locked Rate Can Still Change"],
  "script": "Mortgage rate locks typically last 30, 45 or 60 days, and extending one can be expensive. A rate lock means your rate won't change between the offer and closing, if you close in time and your application doesn't change. The CFPB says check the top of page one of your Loan Estimate to see whether your rate is locked, and for how long. It won't show extension costs, so ask. A locked rate can still change if your loan amount, credit score or verified income changes, or the appraisal comes in higher or lower than expected. The Federal Reserve says if you don't close in time, you might lose the rate and points. It advises written lock agreements. This is education, not advice. Follow The Money Systems for plain-English mortgage terms.",
  "scenes": [sc("Rate locks: 30, 45 or 60 days", "hook numbers", bars("Typical rate lock periods", [("Short", 30), ("Mid", 45), ("Long", 60)], "days", 0)),
             sc("Locked from offer to closing", "definition", fl("Rate offer", "Lock period", "Close in time")),
             sc("Check page 1 of your Loan Estimate", "where to look", ck("Locked: yes or no", "Until what date", "Top of page 1")),
             sc("Extension cost isn't listed", "the gap", cmp("Loan Estimate shows", "Lock and its length", "Not shown", "Extension cost")),
             sc("A locked rate can still change", "exceptions", ck("Loan amount or credit score", "Verified income", "Appraisal higher or lower")),
             sc("Miss it: lose rate and points", "expiry risk", tl(("Lock ends", "not closed"), ("Result", "rate and points may be lost"))),
             sc("Get the lock in writing", "takeaway", fl("Ask about extension cost", "Get the lock in writing", "Close before it expires"))],
  "sources": [s("https://www.consumerfinance.gov/ask-cfpb/whats-a-rate-lock-en-143/", "CFPB, Ask CFPB: What's a lock-in or a rate lock on a mortgage?",
                "A rate lock means your rate won't change between the offer and closing, as long as you close within the specified time frame and there are no changes to your application; rate locks are typically available for 30, 45, or 60 days, and sometimes longer; it may be expensive to extend if your transaction needs more time; look at the top of page 1 of your Loan Estimate to see whether your rate is locked and for how long; the Loan Estimate does not tell you what an extension costs, so ask; the rate can still change if there are changes in your application, including loan amount, credit score or verified income, or an appraisal higher or lower than expected."),
              s("https://www.federalreserve.gov/pubs/lockins/default.htm", "Federal Reserve Board: A Consumer's Guide to Mortgage Lock-Ins",
                "A lock-in (rate-lock) is a lender's promise to hold a certain interest rate and a certain number of points for a specified period; lock-ins of 30 to 60 days are common; if you do not settle within the lock-in period, you might lose the interest rate and the number of points; it is wise to obtain written, rather than verbal, lock-in agreements.")],
  "primary_query": "mortgage rate lock", "hashtags": ["#TheMoneySystems", "#Mortgage", "#HomeBuying", "#Shorts"],
  "tags": ["mortgage rate lock", "rate lock expiration", "rate lock extension", "Loan Estimate rate lock", "locked mortgage rate", "home buying basics"],
  "description": "Mortgage rate lock explained: the CFPB says locks are typically 30, 45 or 60 days, and extending one may be expensive. Check the top of page 1 of your Loan Estimate for whether your rate is locked and until when; the extension cost isn't shown, so ask. A locked rate can still change if your loan amount, credit score, verified income or appraisal changes, and the Federal Reserve suggests a written lock agreement. Education only, not financial advice. Sources: CFPB Ask CFPB (rate lock); Federal Reserve consumer guide to mortgage lock-ins. Question for you: how long was the rate lock on your last mortgage?",
  "factors": [78, 74, 70, 78, 82, 70, 78], "rationale": "Money Systems real-estate track (GROWTH_MODE section 7 override line: real-estate and cash-flow topics): MON covers points, PMI, escrow, DTI, ARM caps and Loan Estimate timing but not rate locks; most rate-lock videos skip the CFPB's list of changes that can move a locked rate and where the lock appears on the Loan Estimate.",
  "hypothesis": "A three-number hook with a keyword-first title lifts stayed-to-watch on Money Systems."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
