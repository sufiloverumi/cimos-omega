"""Batch 47 (2026-12-14) sources: next_script_batch from the render_request plan (FAC 1, MON 1; 2 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24. Every source was fetched on 2026-12-14
(UTC) and its `supports` note quotes or paraphrases that page; every figure in a script is copied from a fetched page, and
no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: the Facts script ends with a loop callback; the Money Systems script ends on a payoff.
Run: python3 omega-one/batch-47-2026-12-14/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-14"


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
"DAAS-FACTS": [
 {"n": 1, "title": "Frost at 36 Degrees? Why Your Windshield Freezes First",
  "title_candidates": ["Frost at 36 Degrees? Why Your Windshield Freezes First",
                       "Frost Above Freezing: Why Your Car Ices Over at 36",
                       "Why Frost Forms When the Thermometer Reads 36",
                       "Frost Isn't Frozen Dew: How Windshields Ice Over"],
  "script": "Frost can coat your windshield on a night when the thermometer reads 36 degrees. The secret is where that reading comes from. Official air temperature is measured four to five feet above the ground. On clear, calm nights, your car's glass radiates heat to the sky, losing more energy than it gets back. Air touching it can run up to ten degrees colder. So it can be 36 degrees at thermometer height and 30 on the glass. Once the surface drops to 32, water vapor turns directly into ice crystals, which is why frost isn't frozen dew. Clouds send heat back down, and wind mixes in warmer air, so cloudy or breezy nights frost less. Next time the thermometer reads 36 degrees, check your windshield for frost. Follow DAAS Facts for the science behind winter weather.",
  "scenes": [sc("Frost at 36 degrees?", "hook number", num("36°F", "thermometer reading on a frosty night")),
             sc("Measured 4 to 5 feet up", "where the reading comes from", cmp("Thermometer", "4 to 5 feet above the ground", "Windshield", "right at the surface")),
             sc("Clear, calm night: heat escapes", "radiational cooling", fl("Glass radiates heat to the sky", "Loses more than it gets back", "Surface cools")),
             sc("Up to 10 degrees colder at the surface", "the gap", bars("Same night, two heights", [("Thermometer height", 36), ("On the glass", 30)], "°F", 1)),
             sc("Vapor to ice: not frozen dew", "deposition", fl("Surface reaches 32°F", "Water vapor", "Ice crystals directly")),
             sc("Clouds and wind stop it", "what prevents frost", ck("Clouds send heat back down", "Wind mixes warmer air in", "Clear and calm = frost")),
             sc("36 degrees? Check the glass", "loop takeaway", num("36°F", "check your windshield for frost"))],
  "sources": [s("https://www.weather.gov/source/zhu/ZHU_Training_Page/fog_stuff/Dew_Frost/Dew_Frost.htm", "National Weather Service training page: Dew and Frost",
                "Frost can form even when the official temperature is above freezing, even when a thermometer gives a reading in the upper 30s; temperature is measured four to five feet above the ground; during clear and calm nights the ground or a surface near it becomes much cooler; the roof of your car loses more energy than it gets, and it cools off; the ground, or any surface, must be at or below 32 for frost to form; when frost forms the water vapor goes directly to the solid state, so frost is not frozen dew; cloudy skies re-emit longwave radiation back to the surface; wind actually reduces the formation of frost by displacing the cool air just above the car."),
              s("https://www.weather.gov/arx/why_frost", "National Weather Service La Crosse: What Causes Frost?",
                "Air temperatures could be 36 F, but the air in contact with the surface could be 30 degrees or colder; the air at the surface can be up to 10 degrees cooler than 4-5 feet above the surface, where observations are typically taken; clear skies lead to radiational cooling; calm to light winds allow a thin layer of super-cooled temperatures to develop at the surface."),
              s("https://www.weather.gov/lmk/Whyfrostformsattempsabovefreezing", "National Weather Service Louisville: Why Frost Forms at Temperatures Above Freezing",
                "Frost can form on nights when temperatures only fall to 36 or 37 degrees; official temperature is taken in an instrument shelter 2 meters above ground; on a clear and calm night the temperature close to the ground easily can be 5 or more degrees cooler."),
              s("https://www.bom.gov.au/news-and-media/what-is-frost", "Australian Bureau of Meteorology: What is frost?",
                "Air temperature is measured slightly above ground, which is typically warmer than ground level; frost needs 0 °C or less at ground level; frost is most likely under a clear sky with little or no wind; clouds act as a blanket; wind mixes the cooler air near the ground with warmer air just above it.")],
  "primary_query": "frost above freezing", "hashtags": ["#DAASFacts", "#Frost", "#WinterScience", "#Shorts"],
  "tags": ["frost above freezing", "why does frost form", "windshield frost", "frost at 36 degrees", "radiational cooling"],
  "description": "Frost above freezing is real: your windshield can ice over when the thermometer reads 36 degrees, because official temperature is measured four to five feet up, and on clear, calm nights the air touching the glass can be up to ten degrees colder. At 32 on the surface, water vapor turns straight into ice, so frost isn't frozen dew. Sources: National Weather Service (training page, La Crosse, Louisville); Australian Bureau of Meteorology. Question for you: what's the warmest reading you've ever seen frost at?",
  "factors": [82, 78, 74, 80, 84, 72, 86], "rationale": "Mid-December mornings bring frosted windshields on nights forecast above freezing; most frost Shorts show time-lapses of crystals and skip why the 36-degree reading misleads (thermometer height and radiational cooling) and that frost is deposition, not frozen dew.",
  "hypothesis": "A number hook with a question title and a loop ending tests stayed-to-watch on Facts."}],
"MONEY-SYSTEMS": [
 {"n": 1, "title": "International Money Transfer Sent? You Can Still Cancel",
  "title_candidates": ["Cancel an International Money Transfer: The Half-Hour Rule",
                       "International Money Transfer Sent? You Can Still Cancel",
                       "Sending Money Abroad: The Half-Hour Cancel Window",
                       "Remittance Transfer Rights: Cancel, Refund, Report"],
  "script": "You get 30 minutes after paying to cancel an international money transfer for a full refund. That's a federal right for remittance transfers, electronic transfers of more than $15 from the U.S. to another country. The window applies regardless of the company's business hours. The catch: the money can't already be picked up or deposited. Cancel in time, and the provider must refund everything you paid, fees included, within three business days. Before you pay, the company must show the exchange rate, fees and taxes, the amount to be delivered, and when it will be available. Spot a wrong amount? Cancel. If the money never arrives, you have 180 days to report it, and providers generally get 90 days to investigate. Follow The Money Systems for the rules behind sending money.",
  "scenes": [sc("30 minutes to cancel, full refund", "hook number", num("30 min", "to cancel after paying")),
             sc("Remittance: over $15, U.S. to abroad", "what's covered", cmp("Covered", "electronic transfers over $15", "Direction", "from the U.S. to another country")),
             sc("Applies regardless of business hours", "window", num("30 min", "regardless of business hours")),
             sc("Unless picked up or deposited", "the catch", ck("Not yet picked up", "Not yet deposited", "Then you can cancel")),
             sc("Refund in 3 business days, fees included", "refund", fl("Cancel within 30 minutes", "Everything you paid, fees included", "Refund within 3 business days")),
             sc("Check before you pay", "disclosures", ck("Exchange rate", "Fees and taxes", "Amount delivered", "When it's available")),
             sc("Never arrived? 180 days to report", "error rights", tl(("Day 0", "funds due to be available"), ("Up to day 180", "report the error"), ("90 days", "provider generally investigates")))],
  "sources": [s("https://www.consumerfinance.gov/ask-cfpb/what-is-a-remittance-transfer-and-what-are-my-rights-en-1161/", "CFPB: What is a remittance transfer and what are my rights?",
                "Federal law defines remittance transfers as electronic transfers of more than $15 sent from the United States to another country; after paying, you have up to 30 minutes to cancel the remittance transfer at no charge, unless the transfer has already been picked up or deposited into the recipient's account; providers must give the exchange rate, fees and taxes, the amount of money expected to be delivered, and when the money will be available; you have 180 days to notify the provider of a mistake; providers generally have 90 days to investigate; if the money never arrives you may be able to get a refund or have the transfer resent."),
              s("https://www.consumerfinance.gov/rules-policy/regulations/1005/2023-04-19/34/", "12 CFR 1005.34 (Regulation E): Procedures for cancellation and refund of remittance transfers",
                "A cancellation request must be received no later than 30 minutes after the sender makes payment, and the transferred funds must not have been picked up or deposited into the recipient's account; the provider shall refund, at no additional cost to the sender, the total amount of funds provided by the sender within three business days of receiving the request to cancel, including any fees and, to the extent not prohibited by law, taxes; a provider must provide the 30-minute cancellation right regardless of its normal business hours."),
              s("https://www.consumerfinance.gov/consumer-tools/sending-money/", "CFPB: Sending money abroad",
                "Generally you can cancel an international money transfer within 30 minutes after it is sent, unless the person receiving the money has already picked it up, and you don't pay a fee for cancellation; the receipt shows when the money will be available, the total amount expected to be delivered, the exchange rate and what to do in case of an error; you can report a problem up to 180 days from the date the funds are available, and the company has to look into it within 90 days.")],
  "primary_query": "international money transfer", "hashtags": ["#TheMoneySystems", "#SendingMoney", "#ConsumerRights", "#Shorts"],
  "tags": ["international money transfer", "cancel money transfer", "remittance transfer rule", "sending money abroad", "cfpb remittance"],
  "description": "International money transfer sent? Under the federal remittance transfer rule, you have 30 minutes after paying to cancel for a full refund, fees included, unless the money was already picked up or deposited; the refund is due within three business days. Before you pay, you must see the exchange rate, fees, the amount delivered and when it's available. If money never arrives, you have 180 days to report it. Sources: CFPB; 12 CFR 1005.34. Question for you: did you know a sent transfer could be cancelled? Education only.",
  "factors": [80, 74, 72, 76, 82, 70, 86], "rationale": "Holiday weeks are peak season for sending money to family abroad; most Shorts compare app fees and exchange rates and skip the federal 30-minute cancellation right, the three-business-day refund and the 180-day error window.",
  "hypothesis": "A number hook with a payoff title and a payoff ending tests stayed-to-watch on Money Systems."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
