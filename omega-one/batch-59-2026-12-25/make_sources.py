"""Batch 59 (2026-12-25) sources: next_script_batch from the render_request plan (FAC 1, LUX 1, TEC 1; 3 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 20/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-25 UTC) and its `supports` note quotes or paraphrases that page. Every figure in a
script is copied from a fetched page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content IDs: FAC-20261225-001, LUX-20261225-001, TEC-20261225-001.
Run: python3 omega-one/batch-59-2026-12-25/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-25"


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
"DAAS-FACTS": [
 {"n": 1, "title": "New Year Takes 25 Hours: Kiritimati Celebrates First",
  "title_candidates": ["New Year Takes 25 Hours: Kiritimati Celebrates First",
                       "New Year Starts in Kiritimati, a Day Before Hawaii",
                       "Why Kiribati Skipped a Whole Day to Ring In New Year",
                       "First Place to See New Year: The Island at UTC Plus 14"],
  "script": "New Year doesn't arrive all at once: it takes 25 hours to reach every inhabited place on Earth. "
            "The first land to see it is Kiritimati, in Kiribati's Line Islands, on UTC plus 14. "
            "It sits almost directly south of Hawaii, yet celebrates New Year a full day earlier. "
            "It wasn't always first. "
            "The international date line once cut through Kiribati, so its western islands were about a day ahead of its eastern ones. "
            "At the turn of 1995, the eastern islands skipped a whole day to catch up. "
            "The bonus: Kiribati became the first country to enter the third millennium. "
            "The last inhabited places to celebrate are Niue and American Samoa. "
            "So New Year needs 25 hours to reach everyone, and it starts in Kiritimati. "
            "Follow DAAS Facts for the strange history of time zones and calendars.",
  "scenes": [sc("New Year takes 25 hours", "hook number", num("25 hours", "for New Year to reach every inhabited place on Earth")),
             sc("First: Kiritimati, UTC+14", "where it starts", ck("Kiritimati", "Line Islands, Kiribati", "UTC+14: first land to see New Year")),
             sc("A full day before Hawaii", "the contrast", cmp("Kiritimati", "almost directly south of Hawaii", "Hawaii", "celebrates a full day later")),
             sc("A date line through one country", "the problem", cmp("Western islands", "about a day ahead", "Eastern islands", "a day behind")),
             sc("1995: a whole day skipped", "the fix", tl(("Before", "date line cuts through Kiribati"), ("Turn of 1995", "eastern islands skip a day"), ("Today", "whole country on one date"))),
             sc("First into the third millennium", "the bonus", num("No. 1", "Kiribati: first country to enter the third millennium")),
             sc("Last: Niue and American Samoa", "loop", fl("Kiritimati first", "25 hours", "Niue and American Samoa last"))],
  "sources": [s("https://www.nationalgeographic.com/culture/article/new-year-map-first-last-countries-international-date-line",
                "National Geographic: Where New Year arrives first and last (international date line)",
                "The first land masses to greet the new year are Kiritimati Island, located almost directly south of Hawaii, which celebrates New Year a full day earlier. The international date line once cut through Kiribati; in 1995, Kiribati moved the date line so that all of its islands would observe the same day at the same time. The last inhabited places to celebrate are the islands of Niue and American Samoa. It would take 25 hours for all the inhabited places on Earth to get through a day (Paul Eggert)."),
              s("https://timeanddate.com/time/zone/kiribati", "timeanddate.com: Time zones in Kiribati",
                "Skipping January 1, 1995 in the country's two eastern island groups, resulting before that in a 23-hour difference between them and the western Gilbert Islands. Kiribati became the first country to enter the third millennium and has ever since been the first country to enter the New Year."),
              s("https://www.timeanddate.com/time/dateline.html", "timeanddate.com: The International Date Line",
                "Example time: 00:30 on May 3 in Kiritimati (UTC+14) while it is 23:30 on May 1 in American Samoa (UTC-11). Kiribati moved the date line, skipping January 1, 1995 in the country's portion east of the date line."),
              s("https://webspace.science.uu.nl/~gent0113/idl/idl_recent.htm", "R. H. van Gent (Utrecht University): Recent adjustments to the International Date Line",
                "The western part of the republic was always 24 hours ahead of its eastern part. Friday, 30 December 1994 would be followed by Sunday, 1 January 1995.")],
  "primary_query": "New Year first country", "hashtags": ["#DAASFacts", "#NewYear", "#Kiribati", "#Shorts"],
  "tags": ["New Year first country", "first place to celebrate New Year", "Kiritimati New Year", "UTC+14", "international date line", "last place to celebrate New Year", "time zones explained"],
  "description": "New Year takes 25 hours to reach every inhabited place on Earth, and Kiritimati in Kiribati's Line Islands (UTC+14) sees it first, a full day before Hawaii to its north. The date line once cut through Kiribati, leaving its western islands about a day ahead of the eastern ones; at the turn of 1995 the eastern islands skipped a whole day (sources differ on whether 31 December 1994 or 1 January 1995). Kiribati then became the first country to enter the third millennium. Niue and American Samoa celebrate last among inhabited places. Sources: National Geographic; timeanddate.com; R. H. van Gent, Utrecht University. Question for you: what time zone will you ring in New Year from?",
  "factors": F, "rationale": "Facts pattern (an everyday question, a surprising mechanism; New Year's Eve is in 6 days): Facts covered why New Year is January 1 and the Times Square ball, never which place celebrates first. Gap: most first-New-Year videos list countries; few explain the date-line move that put Kiritimati first.",
  "hypothesis": "A number hook (25 hours) on a seasonal question holds Facts viewers through the date-line twist."}],
"DAAS-LUXURY": [
 {"n": 1, "title": "Prosecco vs Glera: The 2009 Grape Name Switch",
  "title_candidates": ["Prosecco vs Glera: The 2009 Grape Name Switch",
                       "Prosecco Isn't a Grape Since 2009: It's a Place Name",
                       "Prosecco DOC vs DOCG: What the Label Tells You",
                       "Prosecco Spumante Must Get Its Bubbles in a Tank"],
  "script": "Since 2009, Prosecco is no longer the name of a grape. "
                        "An Italian decree renamed the grape Glera, and from 1 August 2009, Europe applied the change. "
            "The name points to a place: the wine originated in the Prosecco area on the Trieste karst, with records from the late 1600s. "
            "That same year Prosecco became a DOC, and producers outside the zone had to put Glera on labels instead. "
            "Today the DOC covers nine provinces across Veneto and Friuli-Venezia Giulia. "
            "The wine must come from Glera vineyards, with other varieties capped at 15 percent. "
            "Sparkling Prosecco must get its bubbles in pressurized tanks, called autoclaves. "
            "The Conegliano Valdobbiadene hills earned the higher DOCG tier. "
            "So before you toast, look for DOC or DOCG on the label. "
            "Follow DAAS Luxury for the label rules behind premium wine and food.",
  "scenes": [sc("Prosecco: a place, not grape", "hook stake", cmp("Before 2009", "Prosecco = grape", "Since 2009", "Prosecco = protected place name")),
             sc("The grape is now Glera", "the rename", tl(("17 July 2009", "Italian decree"), ("1 August 2009", "EU applies the rename"))),
             sc("Named for the Prosecco area", "the origin", ck("Prosecco area, Trieste karst", "Records from the late 1600s")),
             sc("Outside the zone: say Glera", "why", fl("Grape name 'Prosecco'", "Renamed Glera", "Outside producers label Glera")),
             sc("DOC: nine provinces", "the map", ck("Prosecco DOC: 9 provinces", "Veneto", "Friuli-Venezia Giulia")),
             sc("Glera first, 15% max others", "the rules", cmp("Glera", "the base of every Prosecco", "Other varieties", "up to 15% at most")),
             sc("Check DOC or DOCG", "payoff", cmp("DOC", "nine provinces, tank bubbles", "DOCG", "Conegliano Valdobbiadene hills"))],
  "sources": [s("https://legislation.gov.uk/eur/2009/1166/pdfs/eur_20091166_adopted_en.pdf", "Commission Regulation (EC) No 1166/2009",
                "In that Decree, the vine variety 'Prosecco' is now renamed 'Glera'. The Decree was published in the Gazzetta Ufficiale No 173 of 28 July 2009. It shall apply from 1 August 2009."),
              s("https://www.decanter.com/wine-news/prosecco-to-become-prosecco-docg-68421", "Decanter (10 July 2009): Prosecco to become Prosecco DOCG",
                "From 1st August 2009 all Prosecco will be protected both within and outside Europe; producers outside the DOC/DOCG will have to use the new grape name Glera instead of Prosecco. The current Prosecco di Conegliano e Valdobbiadene DOC zone will become Prosecco DOCG from 1 August."),
              s("https://assets.publishing.service.gov.uk/media/665738110c8f88e868d33332/Product_specification_Prosecco_PDO.pdf", "Product specification, Prosecco PDO (English translation, UK GI register)",
                "Must be obtained from grapes coming from vineyards made up of the Glera vine species; other varieties up to a maximum of 15%. The area includes the provinces of Belluno, Gorizia, Padua, Pordenone, Treviso, Trieste, Udine, Venice and Vicenza (Veneto and Friuli-Venezia Giulia). Spumante must be obtained exclusively through natural autoclave fermentation. First documents date back to the late 1600s; the wine originated on the Trieste karst and in particular in the Prosecco area. Prosecco Controlled Designation of Origin recognised by Italian Ministerial Decree of 17th July 2009."),
              s("https://www.prosecco.wine/en/?p=7058", "Consorzio di Tutela della DOC Prosecco: A young DOC for a historic wine",
                "Denomination of Controlled Origin since 2009; the DOC area covers nine provinces in Veneto and Friuli Venezia Giulia.")],
  "primary_query": "Prosecco grape", "hashtags": ["#DAASLuxury", "#Prosecco", "#NewYearsEve", "#Shorts"],
  "tags": ["Prosecco grape", "what grape is Prosecco", "Glera grape", "Prosecco DOC vs DOCG", "Prosecco wine rules", "Prosecco autoclave method", "wine labels explained"],
  "description": "Prosecco grape? Since 2009 there isn't one: an Italian decree renamed the grape Glera, applied in the EU from 1 August 2009, and Prosecco became a protected place name for wine from the Prosecco area of the Trieste karst. Producers outside the zone had to label Glera instead. The DOC covers nine provinces in Veneto and Friuli-Venezia Giulia; the wine comes from Glera vineyards with other varieties capped at 15%, and sparkling Prosecco gets its bubbles in pressurized tanks (autoclaves). Conegliano Valdobbiadene is the DOCG tier. Sources: Commission Regulation (EC) No 1166/2009; Prosecco PDO product specification; Consorzio Prosecco DOC; Decanter. Question for you: DOC or DOCG in your glass this New Year's Eve?",
  "factors": F, "rationale": "Luxury pattern (one object, the rule behind its label; New Year's Eve sparkling-wine week): Luxury covered Champagne several times but never Prosecco. Gap: most Prosecco videos are Prosecco-vs-Champagne taste tests that skip the 2009 Glera rename and the place behind the name.",
  "hypothesis": "A flipped-belief hook (Prosecco isn't a grape) in New Year's Eve week holds Luxury viewers through the label rules."}],
"DAAS-TECH": [
 {"n": 1, "title": "Robot Toy App Penalty: Kids' Location Shared, FTC Says",
  "title_candidates": ["Robot Toy App Penalty: Kids' Location Shared, FTC Says",
                       "Kids' Robot Toy App Shared Location, FTC Alleges",
                       "Robot Toy App Wanted Location: The COPPA Penalty",
                       "COPPA and Smart Toys: Parents Must Consent First"],
  "script": "A robot toy's app sent children's precise locations to a third party, the FTC alleges. "
            "Apitor sells programmable robot toys for kids ages 6 to 14. "
            "The FTC says Android users had to turn on location sharing to connect the toy. "
            "The app included a third-party software kit called JPush, letting its developer use that location data for any purpose, including ads. "
            "Parents were not notified or asked for consent, the FTC alleges. "
            "COPPA requires both before collecting data from children under 13. "
            "The court order carries a $500,000 penalty, suspended because of the company's inability to pay. "
            "Apitor must delete the data unless parents consent. "
            "Apitor did not admit or deny the allegations. "
            "Before a robot toy's app gets your child's precise location, ask why. "
            "Follow DAAS Tech for the privacy rules behind kids' smart toys.",
  "scenes": [sc("Alleged: toy app shared location", "hook stake", fl("Robot toy app", "Precise location", "Third-party SDK")),
             sc("Robot toys, ages 6-14", "the product", ck("Programmable robot toys", "Ages 6-14", "Free companion app")),
             sc("Location on, or no toy", "the catch", fl("Android user", "Must enable location sharing", "Then the toy connects")),
             sc("JPush: any purpose", "the SDK", cmp("Parents expected", "a toy app", "FTC alleges", "location data for any purpose, incl. ads")),
             sc("COPPA: parents first, under 13", "the law", ck("Notify parents", "Verifiable parental consent", "Children under 13")),
             sc("$500,000, suspended", "the order", ck("$500,000 penalty, suspended (inability to pay)", "Delete data unless parents consent", "Allegations not admitted or denied")),
             sc("Ask why it needs location", "loop", fl("New toy app", "Location request", "Ask why first"))],
  "sources": [s("https://www.ftc.gov/news-events/news/press-releases/2025/09/ftc-takes-action-against-robot-toy-maker-allowing-collection-childrens-data-without-parental-consent",
                "FTC (3 September 2025): FTC takes action against robot toy maker for allowing collection of children's data without parental consent",
                "China-based Apitor sells robot toys targeted to children ages 6-14 and includes a free companion mobile app. Users with Android devices are required to enable location sharing to use the Apitor app and connect their toy. A third-party software development kit called JPush allowed JPush's developer to collect location data and use it for any purpose, including advertising. Apitor failed to notify parents and obtain parents' consent before collecting this data from children under the age of 13, as required by COPPA. A $500,000 penalty, which will be suspended because of the company's inability to pay. Delete data collected in violation of COPPA unless it notifies parents and obtains their consent."),
              s("https://www.justice.gov/opa/pr/stipulated-court-order-resolves-allegations-chinese-toy-maker-apitor-technology-co-violated",
                "U.S. Department of Justice (30 September 2025): Stipulated court order resolves allegations that Apitor violated COPPA",
                "COPPA prohibits knowingly collecting personal information from children under the age of 13 unless operators provide notice to and obtain consent from parents. Apitor collected geolocation data from children who used its app to control its robotic toys, without notifying parents or obtaining parental consent (allegation). The order requires Apitor to delete children's personal information previously collected without parental consent and imposes a $500,000 civil penalty, which is suspended due to Apitor's inability to pay."),
              s("https://cyberscoop.com/ftc-settlement-apitor-childrens-privacy-violation/", "CyberScoop: FTC settlement with Apitor over children's privacy",
                "Programmable robot toys marketed to children between the ages of 6-14; a third-party software development kit called JPush; Apitor did not admit or deny the allegations.")],
  "primary_query": "robot toy app", "hashtags": ["#DAASTech", "#KidsPrivacy", "#SmartToys", "#Shorts"],
  "tags": ["robot toy app", "smart toy privacy", "Apitor FTC", "COPPA explained", "kids app location tracking", "JPush SDK", "smart toys for kids safety"],
  "description": "Robot toy app tracked kids' location, the FTC alleges: Apitor's app for its programmable robot toys (ages 6-14) required Android users to enable location sharing, and a third-party kit called JPush could collect that location data and use it for any purpose, including advertising, without notifying parents or getting consent as COPPA requires for children under 13. The court order carries a $500,000 penalty, suspended for inability to pay, and requires deleting the data unless parents consent. Apitor did not admit or deny the allegations. Sources: FTC (Sept. 3, 2025); U.S. Department of Justice (Sept. 30, 2025); CyberScoop. Question for you: do you check what a kid's toy app asks permission for?",
  "factors": F, "rationale": "Tech pattern (one mechanism, a warning; connected toys unwrapped this week): Tech covered scams, smart-TV tracking and AirTags but never kids' smart toys or COPPA. Gap: toy reviews cover features and price, rarely the companion app's permissions or the SDKs inside it.",
  "hypothesis": "A stakes hook on a toy just unwrapped (kids' location) holds Tech viewers as well as the scam-warning hooks."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
