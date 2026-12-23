"""Batch 55 (2026-12-23) sources: next_script_batch from the render_request plan (FAC 2, LUX 2, FIN 1;
5 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 18/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-23 UTC) and its `supports` note quotes or paraphrases that page; every figure in a
script is copied from a fetched page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content IDs: FAC -001/-002, LUX -001/-002, FIN -002 for 20261223.
E7: FAC-001, LUX-001 and FIN-002 end with a content-true loop callback; FAC-002 and LUX-002 end with a payoff.
Run: python3 omega-one/batch-55-2026-12-23/make_sources.py  (writes source/<CHANNEL>.json)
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
"DAAS-FACTS": [
 {"n": 1, "title": "Why Is Ice Slippery? It's Not Pressure, Even at -30°C",
  "title_candidates": ["Why Is Ice Slippery? It's Not Pressure, Even at -30°C",
                       "Why Is Ice Slippery? The Hidden Liquid Layer",
                       "Why Ice Is Slippery: The Pressure Myth Explained",
                       "Ice Is Slippery Even When You Stand Still. Here's Why"],
  "script": "Skaters glide on ice as cold as minus 30 degrees Celsius, far too cold for pressure to melt it. "
            "The textbook answer: a blade's weight melts a film of water. "
            "In 1886, John Joly calculated 466 atmospheres, lowering the melting point to only minus 3.5 degrees. "
            "And no amount of pressure pushes it below minus 22. "
            "Friction heating, proposed in 1939, helps a moving skate, but ice is slippery even when you stand still. "
            "The leading answer is a liquid-like layer on the surface of ice, even well below freezing. "
            "It's been measured at most 70 nanometers thick near melting, and 12 at minus 24. "
            "Scientists still debate why it forms. "
            "So at minus 30, it isn't pressure that lets skaters glide; it's that layer. "
            "Follow DAAS Facts for everyday science with surprising mechanisms.",
  "scenes": [sc("Skaters glide at -30°C", "hook number", num("-30°C", "skating still possible")),
             sc("The textbook answer: pressure", "old theory", fl("Blade weight", "Pressure melts ice", "Film of water")),
             sc("1886: only -3.5°C", "the numbers", cmp("Joly 1886", "466 atmospheres", "Melting point", "only -3.5°C")),
             sc("Never below -22°C", "pressure limit", bars("Lowest melting point under pressure vs skating", [("Pressure limit", 22), ("Skating", 30)], "degrees below 0 °C", 1)),
             sc("Friction? Not when standing still", "second theory", cmp("Moving skate", "Friction heats", "Standing still", "Still slippery")),
             sc("A liquid-like surface layer", "the answer", bars("Layer thickness, upper limit", [("-24°C", 12), ("-0.7°C", 70)], "nm", 1)),
             sc("It's that layer", "loop takeaway", fl("Ice surface", "Liquid-like layer", "Skaters glide"))],
  "sources": [s("https://physicstoday.aip.org/features/why-is-ice-slippery", "Physics Today (2005), Robert Rosenberg: Why is ice slippery?",
                "Asking why ice is slippery is thus roughly equivalent to asking how a liquid or liquid-like layer can occur on the ice surface. Joly (1886) calculated a pressure of 466 atmospheres and a corresponding melting point of -3.5 C. Skating is possible in climates as cold as -30 C. Bowden and Hughes, in a 1939 article, proposed frictional heating. In 1859 Michael Faraday postulated that a thin film of liquid covers the surface of ice (lecture 7 June 1850). Doppenschmidt and Butt (1998): the upper limit in thickness of the liquid-like layer varied from 12 nm at -24 C to 70 nm at -0.7 C."),
              s("https://wtamu.edu/~cbaird/sq/2013/12/10/why-is-ice-slippery/", "Christopher S. Baird, West Texas A&M University: Why is ice slippery? (2013)",
                "A thin layer of liquid water is what makes ice slippery and not directly the ice itself. No matter how much pressure you apply, you can't lower the melting point of water below -22 degrees Celsius. Pressure melting was proposed by John Joly in 1886; while pressure can play a role, it is not the dominant effect. Frictional heating (Bowden and Hughes, 1939) cannot explain why a slippery layer forms even if the object is perfectly motionless. Ice has been found to always have a thin liquid layer on its surface, even at temperature well below freezing."),
              s("https://www.sciencenews.org/article/ice-slippery-molecules-water", "Science News (2024-05-22): Here's how ice may get so slippery",
                "Frozen water's slipperiness comes from a liquidlike layer on its surface; the idea of a liquidlike coating was first pondered by British scientist Michael Faraday in the 1850s."),
              s("https://www.quantamagazine.org/why-is-ice-slippery-a-new-hypothesis-slides-into-the-chat-20251208/", "Quanta Magazine (2025-12-08): Why is ice slippery? A new hypothesis",
                "Scientists generally agree that this lubricating, liquidlike layer is what makes ice slippery. They disagree, though, about why the layer forms. Bowden and Hughes calculated that for pressure melting the skier would have to weigh thousands of kilograms.")],
  "primary_query": "why is ice slippery", "hashtags": ["#DAASFacts", "#Science", "#Physics", "#Shorts"],
  "tags": ["why is ice slippery", "ice slippery science", "pressure melting myth", "liquid-like layer ice", "premelting", "ice skating physics"],
  "description": "Why is ice slippery? Not because your weight melts it: skating works at -30°C, and pressure can't lower water's melting point below -22°C. John Joly's 1886 calculation gave 466 atmospheres and only -3.5°C. Friction heating (1939) helps a moving skate but not someone standing still. The leading answer is a liquid-like layer on the ice surface, measured at most 12 nm thick at -24°C and 70 nm near melting; scientists still debate why it forms. Sources: Physics Today (2005); West Texas A&M (2013); Science News (2024); Quanta Magazine (2025). Question for you: did you learn the pressure explanation in school?",
  "factors": F, "rationale": "Facts winter-science track (seasonal: icy sidewalks, skating and holiday rinks in the next 7 days): Facts covers frozen pipes, road salt, frost and tongue-on-pole but not why ice is slippery; most videos still teach pressure melting, or stop at 'a water layer' without the -22°C pressure limit, the 466-atmosphere figure, or that the cause is still debated.",
  "hypothesis": "A number hook (-30°C) with a question-keyword title and a loop ending lifts stayed-to-watch on Facts."},
 {"n": 2, "title": "Venus Morning Star: Widest From the Sun on January 3",
  "title_candidates": ["Venus Morning Star: Widest From the Sun on January 3",
                       "Venus Morning Star January 2027: Look East Before Dawn",
                       "That Bright Star Before Dawn Is Venus. Here's Why",
                       "Venus Greatest Elongation 2027: 47 Degrees From the Sun"],
  "script": "The brilliant morning star before dawn this January isn't a star at all. It's the planet Venus. "
            "You'll only ever see it in the east before sunrise, or the west after sunset, never overhead at midnight. "
            "On January 3, 2027, it reaches greatest western elongation, its widest angle from the Sun, about 47 degrees. "
            "It never gets much farther. "
            "Western means it sits west of the Sun, so it shows up in the morning sky as the morning star. "
            "At about magnitude minus 4.5, it's the brightest planet visible from Earth. "
            "This cycle repeats about every 584 days. "
            "And Venus stays in the eastern predawn sky until late June or early July 2027. "
            "So look low in the east around sunrise, and catch it. "
            "Follow DAAS Facts for night-sky events with the science behind them.",
  "scenes": [sc("That morning star? It's Venus", "hook reveal", cmp("Looks like", "A bright star", "Actually", "The planet Venus")),
             sc("East at dawn, west at dusk", "where to look", cmp("Before sunrise", "East", "After sunset", "West")),
             sc("January 3: 47° from the Sun", "the event", num("47°", "greatest western elongation, Jan 3, 2027")),
             sc("West of the Sun = morning star", "the geometry", fl("Venus west of the Sun", "Rises before the Sun", "Morning star")),
             sc("Brightest planet: about -4.5", "brightness", num("-4.5", "approximate magnitude")),
             sc("Every 584 days", "the cycle", tl(("Jan 3, 2027", "greatest western elongation"), ("Late June to early July 2027", "leaves the predawn sky"))),
             sc("Look low in the east", "payoff", ck("Before sunrise", "Low in the east", "Brightest point of light"))],
  "sources": [s("https://earthsky.org/astronomy-essentials/venus-before-sunrise-greatest-elongation/", "EarthSky: Venus greatest elongation before sunrise (January 3, 2027)",
                "Venus's greatest elongation will fall on January 3, 2027; greatest elongation distance for Venus will be 47 degrees; it's now the glorious 'morning star' for all of Earth; it's always east before sunrise, or west after sunset (never overhead at midnight); Venus is the brightest planet visible from Earth; it'll remain in the eastern predawn sky until late June or early July 2027."),
              s("https://starwalk.space/en/news/what-is-elongation", "Star Walk: Greatest elongations of Mercury and Venus in 2027",
                "On January 3, at 17:58 GMT, Venus reaches greatest western elongation, appearing 46 degrees 57 minutes from the Sun, a brilliant 'Morning Star' (mag -4.5); at greatest western elongation, they are visible as morning objects; the cycle repeats about 584 days (19 months)."),
              s("https://www.timeanddate.com/astronomy/what-is-greatest-elongation.html", "timeanddate: What is greatest elongation?",
                "Venus shines as the Morning Star at greatest western elongation and as the Evening Star at greatest eastern elongation; Venus ranges from 45 to 47 degrees removed from the Sun at these events; the cycle is about 584 days."),
              s("https://hemel.waarnemen.com/venus/elongaties/venuselongatie_20270103.html", "hemel.waarnemen.com: Venus elongation 3 January 2027 (Dutch)",
                "On Sunday 3 January 2027 Venus is at a distance of 47.0 degrees west of the Sun, magnitude -4.6; Venus is therefore currently the morning star, rising before the Sun in the east.")],
  "primary_query": "Venus morning star", "hashtags": ["#DAASFacts", "#Astronomy", "#Venus", "#Shorts"],
  "tags": ["Venus morning star", "Venus greatest elongation 2027", "Venus January 2027", "morning star", "bright star before dawn", "night sky January 2027"],
  "description": "Venus morning star: the brilliant 'star' in the east before dawn this January is the planet Venus. On January 3, 2027 it reaches greatest western elongation, about 47 degrees from the Sun, its widest. West of the Sun means it rises first and shines as the morning star, at about magnitude -4.5, the brightest planet visible from Earth. The cycle repeats about every 584 days, and Venus stays in the predawn sky until late June or early July 2027. Sources: EarthSky; Star Walk; timeanddate; hemel.waarnemen.com. Question for you: have you ever mistaken Venus for a star or a plane?",
  "factors": F, "rationale": "Facts night-sky track (seasonal: Venus greatest western elongation on January 3, inside the next 7-14 days, listed in research LATEST.md): Facts covers meteor showers, supermoons and twinkling but not Venus; most 'morning star' videos give no reason it is only seen near dawn or dusk, or what 'western elongation' means.",
  "hypothesis": "A contrast reveal hook (it isn't a star) with a keyword-first date title and a practical payoff ending lifts stayed-to-watch on Facts."}],
"DAAS-LUXURY": [
 {"n": 1, "title": "What Makes Harris Tweed Real? The 3-Part Legal Test",
  "title_candidates": ["Harris Tweed Act 1993: Handwoven at Home, by Law",
                       "Harris Tweed Rules: Why It Must Be Woven at Home",
                       "What Makes Harris Tweed Real? The 3-Part Legal Test",
                       "Harris Tweed Orb Label: What the Law Requires"],
  "script": "By law, Harris Tweed must be handwoven by islanders in their own homes. "
            "Not in a factory. "
            "That's the Harris Tweed Act 1993, an Act of Parliament dated July 20, 1993. "
            "Its definition has three parts. "
            "Handwoven by the islanders at their homes in the Outer Hebrides. "
            "Finished in the Outer Hebrides. "
            "And made from pure virgin wool, dyed and spun in the Outer Hebrides. "
            "All three, on the islands. "
            "Cloth that misses one isn't Harris Tweed under the Act. "
            "The Act also created the Harris Tweed Authority, successor to an association formed in 1909. "
            "That same year, it registered the trademark: an orb topped by a Maltese cross. "
            "So every genuine length starts the same way: handwoven by islanders in their own homes. "
            "Follow DAAS Luxury for the laws behind luxury labels.",
  "scenes": [sc("By law: woven at home", "hook stake", cmp("Harris Tweed", "Handwoven at home", "Factory loom cloth", "Not Harris Tweed")),
             sc("Harris Tweed Act 1993", "the law", num("1993", "Act of Parliament defines Harris Tweed")),
             sc("Three-part legal test", "definition", ck("Handwoven at islanders' homes", "Finished in the Outer Hebrides", "Virgin wool dyed and spun there")),
             sc("Miss one: not Harris Tweed", "consequence", fl("Fails one part", "Outside the definition", "Can't be Harris Tweed under the Act")),
             sc("The orb, since 1909", "the trademark", tl(("1909", "association formed, orb trademark registered"), ("1993", "Harris Tweed Authority created"))),
             sc("Orb and Maltese cross", "the mark", ck("Orb", "Topped by a Maltese cross", "Registered in 1909")),
             sc("Handwoven at home", "loop takeaway", fl("Island wool", "Woven at home", "Finished on the islands"))],
  "sources": [s("https://legislation.gov.uk/ukla/1993/11/section/7/enacted/data.html", "Harris Tweed Act 1993, section 7: Definition of Harris Tweed (legislation.gov.uk)",
                "In this Act 'Harris Tweed' means a tweed which has been handwoven by the islanders at their homes in the Outer Hebrides, finished in the Outer Hebrides, and made from pure virgin wool dyed and spun in the Outer Hebrides."),
              s("https://www.legislation.gov.uk/ukla/1993/11/introduction/enacted", "Harris Tweed Act 1993, introduction and recitals (legislation.gov.uk)",
                "Harris Tweed Act 1993, 1993 chapter xi, 20th July 1993; provides for the establishment of a Harris Tweed Authority and for the Authority to become the successor to The Harris Tweed Association Limited; in 1909 The Harris Tweed Association Limited was formed; in the same year the Company registered the trade mark incorporating an orb surmounted by a Maltese cross.")],
  "primary_query": "Harris Tweed", "hashtags": ["#DAASLuxury", "#HarrisTweed", "#Craftsmanship", "#Shorts"],
  "tags": ["Harris Tweed", "Harris Tweed Act 1993", "Harris Tweed orb", "what is Harris Tweed", "handwoven tweed", "Outer Hebrides tweed"],
  "description": "Harris Tweed is defined by law: the Harris Tweed Act 1993 says it must be handwoven by the islanders at their homes in the Outer Hebrides, finished there, and made from pure virgin wool dyed and spun there. The Act created the Harris Tweed Authority, successor to the association formed in 1909, which registered the orb trademark that year. Sources: Harris Tweed Act 1993 (legislation.gov.uk), section 7 and the Act's introduction and recitals. Question for you: do you own anything with the orb label?",
  "factors": F, "rationale": "Luxury legal-definition track (seasonal: winter tweed jackets and holiday gifting in the next 7 days): Luxury covers cashmere, couture, hallmarks and spirits labels but no fabric made by statute; most Harris Tweed videos show the looms but skip the Act's three-part definition and the 1909 orb trademark.",
  "hypothesis": "A legal-stake statement hook with a keyword-first number title and a loop ending lifts stayed-to-watch on Luxury."},
 {"n": 2, "title": "Stilton Cheese Rules: Three Counties, Never Pressed",
  "title_candidates": ["Stilton Cheese: Why It Can't Be Made in Stilton",
                       "Why Can't Stilton Village Make Stilton Cheese?",
                       "Stilton Cheese Rules: Three Counties, Never Pressed",
                       "Blue Stilton PDO: Six Dairies, Three Counties"],
  "script": "Stilton cheese can never be made in Stilton, the village it's named after. "
            "The village is in Cambridgeshire. "
            "The protected name allows only three counties: Derbyshire, Leicestershire and Nottinghamshire. "
            "Stilton has held protected designation of origin status since 1996. "
            "And the rules go further. "
            "Pasteurized cow's milk only. "
            "A cylinder, never pressed, forming its own crust. "
            "Blue mould, Penicillium roqueforti, added to the milk or sprayed onto the curds. "
            "And at least 48 percent milk fat in the dry matter. "
            "In October 2013, Defra rejected an application to add the village. "
            "A local pub landlord called it ridiculous. "
            "Six major dairies make over a million of these cheeses a year. "
            "So a world-famous name comes from a place the law leaves out. "
            "Follow DAAS Luxury for the origin rules behind famous foods.",
  "scenes": [sc("Never made in Stilton", "hook stake", cmp("Stilton village", "Cambridgeshire", "Stilton cheese", "Three other counties")),
             sc("Three counties only", "the area", ck("Derbyshire", "Leicestershire", "Nottinghamshire")),
             sc("Protected origin since 1996", "the protection", tl(("1996", "protected designation of origin"), ("Oct 2013", "Defra rejects adding the village"))),
             sc("Pasteurized, never pressed", "the method", ck("Pasteurized cow's milk", "Cylinder, never pressed", "Forms its own crust")),
             sc("Penicillium roqueforti", "the blue", fl("Mould added to milk or curds", "Cheese pierced", "Blue veins")),
             sc("At least 48% fat in dry matter", "the spec", num("48%", "minimum milk fat in the dry matter")),
             sc("Six major dairies", "payoff", num("1,000,000+", "cheeses a year from six major dairies"))],
  "sources": [s("https://assets.publishing.service.gov.uk/media/5fd3677c8fa8f54d564af06b/pfn-stilton-cheese.pdf", "UK protected food name specification: Stilton cheese (Blue Stilton / White Stilton), PDO (gov.uk)",
                "Geographical area: the Counties of Leicestershire, Derbyshire and Nottinghamshire; each variety can be made only from pasteurised cow's milk; made in cylindrical form, with no applied pressure and forming its own crust or coat; a blue mould, penicillium roqueforti, is added to the milk and/or sprayed onto the curds; fat: minimum 48 % milk fat in the dry matter; Stilton cheeses have been made in the defined area for more than 250 years; applicant group: Stilton Cheese Makers Association."),
              s("https://www.dairyreporter.com/Article/2013/10/24/Make-Stilton-in-Stilton-No%21-Defra-rejects-Stilton-PDO-amendment/", "DairyReporter (24-Oct-2013): Make Stilton in Stilton? No! Defra rejects Stilton PDO amendment",
                "Defra rejected The Original Cheese Company's application (October 2013); the village of Stilton in neighbouring Cambridgeshire; cheese can only be sold under the name 'Stilton' if it is made in Leicestershire, Derbyshire, or Nottinghamshire."),
              s("https://itv.com/news/central/2013-10-22/stiltons-bid-to-make-stilton-fails", "ITV News Central (22 October 2013): Stilton's bid to make Stilton fails",
                "Defra rejected the application to amend the Protected Designation of Origin (PDO) to include Stilton; The Bell Inn in Stilton, Cambridgeshire; Stilton can only be produced in Leicestershire, Derbyshire and Nottinghamshire; landlord Liam McGivern: 'It's ridiculous that we can't make Stilton in Stilton.'"),
              s("https://www.fondazioneslowfood.com/en/slow-food-presidia/defense-traditional-production-raw-milk-stilton/", "Slow Food Foundation: Defense of traditional production of raw milk Stilton",
                "In 1996 Stilton obtained PDO status from the European Union; the legislation insists on the obligatory use of pasteurized milk; never being pressed during the production process; the six major dairies together produce over a million cheeses a year.")],
  "primary_query": "Stilton cheese", "hashtags": ["#DAASLuxury", "#Stilton", "#Cheese", "#Shorts"],
  "tags": ["Stilton cheese", "Blue Stilton", "Stilton PDO", "why Stilton can't be made in Stilton", "British cheese rules", "Christmas cheese"],
  "description": "Stilton cheese rules: it can never be made in Stilton village, which is in Cambridgeshire. The protected name allows only Derbyshire, Leicestershire and Nottinghamshire, with PDO status since 1996. Rules: pasteurized cow's milk, a cylinder never pressed and forming its own crust, Penicillium roqueforti blue mould, at least 48% milk fat in the dry matter. In October 2013 Defra rejected an application to add the village; six major dairies make over a million cheeses a year. Sources: UK PDO specification (gov.uk); DairyReporter and ITV News (October 2013); Slow Food Foundation. Question for you: is Stilton on your holiday cheese board?",
  "factors": F, "rationale": "Luxury origin-rules track (seasonal: Stilton is a Christmas cheese-board staple in the next 7 days): Luxury covers Parmigiano, Iberico, Champagne and Kobe but no British PDO; most Stilton videos mention the three counties but skip the never-pressed and 48% fat rules and the rejected October 2013 bid to add the village.",
  "hypothesis": "A contrast paradox hook (never made in Stilton) with a keyword-first payoff title and a payoff ending lifts stayed-to-watch on Luxury."}],
"DAAS-FINANCE": [
 {"n": 2, "title": "Estimated Tax Penalty: The 90%, 100% and 110% Rules",
  "title_candidates": ["Estimated Tax Safe Harbor: Avoid the Underpayment Penalty",
                       "Estimated Tax Penalty: The 90%, 100% and 110% Rules",
                       "January 15 Estimated Tax: Pay It or File by January 31",
                       "Underpayment Penalty Safe Harbor: What the IRS Requires"],
  "script": "You can still owe tax when you file and avoid the underpayment penalty, if you hit a safe harbor. "
            "It applies if you expect to owe at least $1,000 for 2026 after withholding and credits. "
            "Pay the smaller of two amounts. "
            "90% of your 2026 tax. "
            "Or 100% of the tax on your 2025 return. "
            "If your 2025 adjusted gross income was over $150,000, or $75,000 married filing separately, that becomes 110%. "
            "The last 2026 payment is due January 15, 2027. "
            "Or file your 2026 return by January 31 and pay the rest instead. "
            "The penalty is figured for each payment period, even if you're due a refund. "
            "This is education, not advice. "
            "So check last year's return, and the safe harbor tells you what to pay. "
            "Follow DAAS Finance for IRS deadlines and tax rules with sources.",
  "scenes": [sc("Owe at filing, no penalty?", "hook stake", cmp("Safe harbor met", "No underpayment penalty", "Safe harbor missed", "Penalty possible")),
             sc("Applies at $1,000 or more", "threshold", num("$1,000", "expected tax owed after withholding and credits")),
             sc("Pay the smaller of two", "the rule", cmp("Current year", "90% of 2026 tax", "Prior year", "100% of 2025 tax")),
             sc("High income: 110%", "higher earners", bars("Prior-year safe harbor", [("AGI $150,000 or less", 100), ("AGI over $150,000", 110)], "%", 1)),
             sc("January 15, 2027", "deadline", tl(("Jan 15, 2027", "last 2026 payment due"), ("Jan 31, 2027", "file and pay instead"))),
             sc("Figured per payment period", "how it works", ck("Each period separately", "Even if you get a refund", "Form 2210")),
             sc("Check last year's return", "loop takeaway", fl("Last year's tax", "Pay 100% or 110%", "Safe harbor met"))],
  "sources": [s("https://www.irs.gov/publications/p505", "IRS Publication 505 (2026), Tax Withholding and Estimated Tax",
                "You expect to owe at least $1,000 in tax for 2026 after subtracting your withholding and tax credits. The total amount you must pay is the smaller of: 90% of your total expected tax for 2026, or 100% of the total tax shown on your 2025 return; your 2025 tax return must cover all 12 months. If your AGI for 2025 was more than $150,000 ($75,000 if your filing status for 2026 is Married filing separately), substitute 110% for 100%. Payment period Sept. 1 - Dec. 31: due Jan. 15, 2027. If you file your 2026 Form 1040 or 1040-SR by January 31, 2027, and pay the rest of the tax you owe, you don't need to make the payment due on January 15, 2027. The penalty is figured separately for each payment period; you may be charged a penalty even if you are due a refund. The penalty is discussed in the Instructions for Form 2210."),
              s("https://www.irs.gov/faqs/estimated-tax", "IRS: Estimated tax FAQs (last reviewed 16-Oct-2026)",
                "You expect to owe at least $1,000 in tax for the current tax year after subtracting your withholding and refundable credits; 90% of the tax to be shown on your current year's tax return; 100% of the tax shown on your prior year's tax return or 110% of the tax shown on your prior year's tax return if the adjusted gross income for that year was greater than $150,000 ($75,000 if married filing separately); Sept. 1 - Dec. 31 payments are due Jan. 15 of the following year; you may be charged a penalty even if you're due a refund when you file your income tax return; Form 2210, Underpayment of Estimated Tax by Individuals, Estates and Trusts.")],
  "primary_query": "estimated tax penalty", "hashtags": ["#DAASFinance", "#Taxes", "#SelfEmployed", "#Shorts"],
  "tags": ["estimated tax penalty", "estimated tax safe harbor", "underpayment penalty", "110% safe harbor", "estimated tax January 15 2027", "Form 2210", "quarterly estimated taxes"],
  "description": "Estimated tax penalty safe harbor: if you expect to owe at least $1,000 for 2026 after withholding and credits, pay the smaller of 90% of your 2026 tax or 100% of your 2025 tax (110% if 2025 AGI was over $150,000, or $75,000 married filing separately) to avoid the underpayment penalty. The last 2026 payment is due January 15, 2027, or file by January 31, 2027 and pay the rest. The penalty is figured separately for each payment period. Education only, not advice. Sources: IRS Publication 505 (2026); IRS estimated tax FAQs. Question for you: do you pay estimated taxes, or rely on withholding?",
  "factors": F, "rationale": "Finance tax-deadline track (seasonal: the January 15, 2027 fourth-quarter estimated payment, listed in research LATEST.md, inside the next 7-23 days): Finance covers IRA, 401(k), RMD and deduction limits but not estimated tax; most safe-harbor videos give 100% or 110% without the $1,000 threshold, the smaller-of rule, or the January 31 file-and-pay alternative.",
  "hypothesis": "A stakes hook (penalty) with a keyword-first payoff title and a loop ending lifts stayed-to-watch on Finance."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
