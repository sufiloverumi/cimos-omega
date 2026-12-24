"""Batch 58 (2026-12-24) sources: next_script_batch from the render_request plan (LUX 3, TEC 1; 4 scripts), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 19/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-24 UTC) and its `supports` note quotes or paraphrases that page. Every figure in a
script is copied from a fetched page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content IDs: LUX-20261224-002..004 (LUX-20261224-001 exists, batch 57) and TEC-20261224-001.
E7: LUX-20261224-004 (saffron) and TEC-20261224-001 end on a loop; the other two end on a payoff (2 loops of 4).
Run: python3 omega-one/batch-58-2026-12-24/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-24"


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

KONA_DAB = s("https://dab.hawaii.gov/add/files/2025/08/Hawaiis-Coffee-Production-Exports-and-Labeling-and-Blend-Requirements_07212025.pdf",
             "Hawaii Department of Agriculture and Biosecurity: Hawaii's coffee production, exports, and labeling and blend requirements (2025)",
             "Hawaii enacted a law in 1991, requiring that coffee labeled with a regional name (e.g., Kona coffee) contain a minimum of 10% coffee beans, by weight. The 10% coffee contains 10% of Kona coffee beans by weight, with the remaining 90% made up of beans from other regions. Act 211 (2023) and Act 198 (2024) mandated that the percentage of Hawaii-grown beans in coffee blends be increased from 10% to 51% by weight, effective July 1, 2027. Green coffee production totaled 3.4 million pounds, valued at $67 million (2023-2024 season), on approximately 1,000 farms across 7,400 acres on five Hawaiian Islands.")
KONA_BILL = s("https://data.capitol.hawaii.gov/sessions/session2024/bills/HB2298_CD1_.PDF", "Hawaii Legislature: HB 2298 CD1 (2024), coffee labeling",
              "Until June 30, 2027, ten per cent coffee by weight from that geographic origin; on or after July 1, 2027, fifty-one per cent coffee by weight from that geographic origin. Label: the per cent coffee by weight of one of the Hawaii-grown coffees used in the blend, followed by the geographic origin and the term Coffee Blend; a list consisting of the term Contains:. Finding: in a coffee blend that is ten per cent Kona coffee, the flavor of the Kona coffee is often undetectable. This Act shall take effect on July 1, 2024.")
KONA_NEWS = s("https://www.hawaiitribune-herald.com/2024/07/01/hawaii-news/new-hawaii-coffee-labeling-law-takes-effect-today/",
              "Hawaii Tribune-Herald (July 1, 2024): New Hawaii coffee labeling law takes effect today",
              "Only a minimum of 10% Hawaii coffee must be in packages of blended coffee. Act 211, enacted in July 2023, requires front-label disclosure of the origin and percentage, taking effect July 1, 2024. Under HB 2298, blends will have to contain at least 51% of coffee grown in a region of Hawaii from July 1, 2027. Enforcement is complaint-driven.")

ITEMS = {
"DAAS-LUXURY": [
 {"n": 2, "title": "Kona Coffee Blend Can Be 90% Other Beans",
  "title_candidates": ["Kona Coffee Blend Can Be 90% Other Beans",
                       "Kona Blend Coffee: Only Ten Percent Must Be Kona",
                       "Hawaii's Kona Blend Rule Jumps to 51% in 2027",
                       "Kona Coffee Blend Labels: What the Percent Means"],
  "script": "A Kona coffee blend can be 90 percent beans from somewhere else. "
            "Hawaii's 1991 law set the floor: coffee sold under a regional name like Kona needed just 10 percent of those beans. "
            "Since July 1, 2024, the label must state that share up front, in the form ten percent Kona Coffee Blend, followed by a Contains list. "
            "The big change: July 1, 2027. "
            "A blend using a Hawaii origin name will need at least 51 percent coffee from that origin. "
            "Lawmakers wrote that in a ten percent Kona blend, the Kona flavor is often undetectable. "
            "Supply is limited: all of Hawaii grew 3.4 million pounds of green coffee in the 2023 to 2024 season. "
            "So check the percentage before you pay a Kona price. "
            "Follow DAAS Luxury for the label rules behind premium coffee, wine and food.",
  "scenes": [sc("Kona blend: 90% other beans", "hook stake", bars("A 10% Kona blend, by weight", [("Kona", 10), ("Other beans", 90)], "%", 1)),
             sc("1991: a 10% floor", "the old rule", num("10%", "Kona beans by weight required in a Kona blend since Hawaii's 1991 law")),
             sc("The percent goes up front", "the label", ck("Percent by weight", "Origin: Kona", "Coffee Blend", "Contains: list")),
             sc("July 1, 2027: 51%", "the change", tl(("1991", "10% floor"), ("July 1, 2024", "percent on the label"), ("July 1, 2027", "51% floor"))),
             sc("10% vs 51%", "before and after", cmp("Until June 30, 2027", "10% from the named origin", "From July 1, 2027", "51% from the named origin")),
             sc("Often undetectable at 10%", "why it changed", fl("10% Kona blend", "Kona flavor often undetectable", "Lawmakers raise the floor")),
             sc("Check the percent first", "payoff", num("3.4M lb", "green coffee grown in all of Hawaii, 2023-2024 season"))],
  "sources": [KONA_DAB, KONA_BILL, KONA_NEWS],
  "primary_query": "Kona coffee blend", "hashtags": ["#DAASLuxury", "#KonaCoffee", "#Hawaii", "#Shorts"],
  "tags": ["Kona coffee blend", "Kona blend 10 percent", "Hawaii coffee labeling law", "100% Kona vs Kona blend", "Kona coffee 51 percent 2027", "why Kona coffee is expensive", "coffee labels explained"],
  "description": "A Kona coffee blend can be 90% beans from other regions. Hawaii's 1991 law required only 10% Kona beans by weight in a coffee sold under a regional name; since July 1, 2024 the label must show the percentage up front (for example, 10% Kona Coffee Blend, with a Contains: list). From July 1, 2027, blends using a Hawaii origin name need at least 51% coffee from that origin. Lawmakers found the Kona flavor often undetectable in a 10% blend. All of Hawaii grew 3.4 million pounds of green coffee in 2023-2024. Sources: Hawaii Department of Agriculture and Biosecurity; Hawaii Legislature HB 2298 CD1; Hawaii Tribune-Herald. Question for you: have you ever checked the percentage on a Kona blend?",
  "factors": F, "rationale": "Luxury pattern (one object, why it costs what it does; coffee is a top holiday gift this week): Luxury has covered Champagne, balsamic and Parmigiano label rules but never coffee; most Kona videos are farm tours or taste tests that skip the 10% blend floor, the 2024 front-label percentage and the 51% rule coming July 1, 2027.",
  "hypothesis": "A number hook (90 percent) on a label-law surprise with a near-term change date keeps Luxury viewers past the first sentence."},
 {"n": 3, "title": "Is Your Manuka Honey Real? New Zealand's Five-Marker Test",
  "title_candidates": ["Is Your Manuka Honey Real? New Zealand's Five-Marker Test",
                       "Manuka Honey Isn't Manuka Until It Passes Five Markers",
                       "Manuka Honey Test: Four Nectar Chemicals and One DNA Marker",
                       "Monofloral vs Multifloral Manuka Honey: The Lab Line"],
  "script": "In New Zealand, honey isn't manuka for export until it passes five lab markers. "
            "In December 2017, the Ministry for Primary Industries finalised a science definition: four chemicals from nectar and one DNA marker from manuka pollen. "
            "All honey labelled manuka for export must be tested by an MPI-recognised laboratory. "
            "Miss even one marker, and it is not manuka honey. "
            "The monofloral label needs at least 400 milligrams per kilogram of a chemical called 3-phenyllactic acid. "
            "Multifloral manuka sits between 20 and 400. "
            "MPI also raised one chemical's required level, which it says makes blending in other honey harder. "
            "Building the definition took over 800 honey samples and over 700 plants. "
            "MPI's stated reason: keeping the premium prices New Zealand's bee products earn overseas. "
            "Follow DAAS Luxury for the science behind premium food labels.",
  "scenes": [sc("Five markers or not manuka", "hook contrast", ck("4 chemicals from nectar", "1 DNA marker from manuka pollen")),
             sc("December 2017: the definition", "the rule", tl(("April 2017", "MPI consultation opens"), ("December 2017", "science definition finalised"))),
             sc("Tested before export", "the process", fl("Honey labelled manuka", "MPI-recognised lab", "Chemical test + DNA test", "Export")),
             sc("Miss one, not manuka", "the stakes", cmp("Passes all 5", "manuka honey", "Fails 1 or more", "not manuka")),
             sc("Monofloral: 400+ mg/kg", "the grades", bars("3-phenyllactic acid, mg/kg", [("Multifloral (from)", 20), ("Monofloral (at least)", 400)], " mg/kg", 1)),
             sc("Harder to blend", "anti-blending", fl("Higher required level of one chemical", "Blending other honey in fails")),
             sc("800+ samples, 700+ plants", "payoff", ck("800+ honey samples", "700+ plants", "Protects premium prices overseas"))],
  "sources": [s("https://www.mpi.govt.nz/growing-and-harvesting/honey-and-bees/manuka-honey", "Ministry for Primary Industries (NZ): Manuka honey",
                "A combination of 5 attributes (4 chemicals from nectar and 1 DNA marker from manuka pollen). In December 2017, MPI finalised a robust and sophisticated scientific definition. All honey labelled as manuka for export must be tested by an MPI-recognised laboratory. Increased the required level of one of the chemicals (2'-methoxyacetophenone), making it harder to blend different types of honey with manuka honey to meet the definition. Collecting and testing over 800 honey samples and over 700 plants from 2 flowering seasons. Essential to maintain New Zealand's premium position in overseas markets; otherwise we may lose the premium prices our bee products command overseas."),
              s("https://www.mpi.govt.nz/dmsdocument/17374/direct", "Ministry for Primary Industries (NZ): Manuka honey science definition (July 2018)",
                "Monofloral manuka honey: 3-phenyllactic acid at a level greater than or equal to 400 mg/kg; 2'-methoxyacetophenone greater than or equal to 5 mg/kg. Multifloral manuka honey: 3-phenyllactic acid at a level greater than or equal to 20 mg/kg but less than 400 mg/kg. If the honey fails to meet 1 or more of the attributes, it is non-manuka. Two laboratory tests: chemical and DNA."),
              s("https://www.mpi.govt.nz/news-and-resources/media-releases/mpi-begins-consultation-on-science-based-definition-for-manuka-honey-and-new-export-requirements/",
                "Ministry for Primary Industries (NZ), 11 April 2017: consultation on a science-based definition for manuka honey",
                "Consultation starts on Tuesday 11 April 2017. Questions have been raised in overseas markets about the authenticity of some honey.")],
  "primary_query": "manuka honey", "hashtags": ["#DAASLuxury", "#ManukaHoney", "#NewZealand", "#Shorts"],
  "tags": ["manuka honey", "is manuka honey real", "manuka honey test", "monofloral vs multifloral manuka", "MPI manuka definition", "why manuka honey is expensive", "food labels explained"],
  "description": "Manuka honey from New Zealand isn't manuka for export until it passes five markers: four chemicals from nectar and one DNA marker from manuka pollen, tested by an MPI-recognised lab. New Zealand's Ministry for Primary Industries finalised the science definition in December 2017. Fail one marker and it's not manuka; monofloral needs at least 400 mg/kg of 3-phenyllactic acid, multifloral 20 to under 400. MPI raised one chemical's level to make blending harder, and built the definition from over 800 honey samples and over 700 plants. Sources: Ministry for Primary Industries (manuka honey page; science definition, July 2018; April 2017 release). Question for you: do you check for monofloral or multifloral on the jar?",
  "factors": F, "rationale": "Luxury pattern (one object, why it costs what it does; honey is a common holiday food gift): Luxury has never covered honey; most manuka videos repeat UMF or MGO marketing numbers and skip the government's five-marker export test and the monofloral 400 mg/kg line.",
  "hypothesis": "A contrast hook (isn't manuka) with a question title tests whether Luxury viewers respond to authenticity framing as well as to price framing."},
 {"n": 4, "title": "Why Saffron Costs Up to Five Thousand Dollars a Pound",
  "title_candidates": ["Why Saffron Costs Up to Five Thousand Dollars a Pound",
                       "Saffron: Three Hand-Picked Threads per Flower",
                       "Saffron Harvest: Picked by Hand at Dawn, Thread by Thread",
                       "Why Saffron Has Been Worth More Than Gold"],
  "script": "A pound of saffron can cost up to five thousand dollars. "
            "It comes from the saffron crocus, Crocus sativus. "
            "Each flower holds just three stigmas, the red threads you buy, and they must be separated by hand. "
            "The flowers bloom in autumn, and pickers harvest them at dawn, shortly after sunrise. "
            "One pound of saffron can take up to 170,000 flowers. "
            "That's why, pound for pound, saffron has at times been worth more than gold. "
            "Most of it, about 90 percent, comes from Iran, while Spain, Greece and India grow it too. "
            "So that tiny jar is a small share of a hand-picked harvest. "
            "A full pound of saffron, up to five thousand dollars, holds the threads of up to 170,000 flowers. "
            "Follow DAAS Luxury for the craft behind the world's priciest ingredients.",
  "scenes": [sc("Up to $5,000 a pound", "hook stake", num("$5,000", "up to, for one pound of saffron")),
             sc("Crocus sativus", "the plant", cmp("Plant", "saffron crocus, Crocus sativus", "Part you buy", "the red stigmas")),
             sc("Three threads per flower", "the bottleneck", ck("3 stigmas per flower", "Separated by hand")),
             sc("Picked at dawn", "the harvest", fl("Autumn bloom", "Harvest at dawn", "Stigmas plucked by hand", "Dried threads")),
             sc("Up to 170,000 flowers", "the scale", num("170,000", "flowers, up to, for one pound of saffron")),
             sc("About 90% from Iran", "where it grows", bars("Saffron supply", [("Iran", 90), ("Everyone else", 10)], "%", 0)),
             sc("Worth more than gold, at times", "loop", cmp("Saffron", "up to $5,000 a pound", "Gold", "at times worth less, by weight"))],
  "sources": [s("https://recipes.howstuffworks.com/food-facts/saffron.htm", "HowStuffWorks: Why saffron is more expensive than gold",
                "The saffron crocus (Crocus sativus) plant typically yields just three stigma that must be extracted by hand. It takes up to 170,000 individual flowers to yield just 1 pound (0.45 kilograms) of saffron. A pound of saffron can cost up to $5,000. Flowering only during the months of October and November; saffron flowers are harvested at dawn. Iran itself producing 90 percent of the world's supply."),
              s("https://www.tastingtable.com/827060/the-real-reason-saffron-is-so-expensive/", "Tasting Table: The real reason saffron is so expensive",
                "It takes approximately 170,000 flowers to harvest just one pound of saffron. One pound of saffron can cost upward of $5,000 per pound. This process of separating flowers from stigma must be done by hand. Pound for pound, saffron is more valuable than gold. Iran leads the way in saffron production."),
              s("https://www.rd.com/article/why-saffron-worlds-most-expensive-spice/", "Reader's Digest: Why saffron is the world's most expensive spice",
                "There are only three of the orange-yellow stigmas in each flower. The only way to properly remove their stigmas is to pluck them by hand. Ready to harvest in mid to late autumn; the threads must be plucked shortly after sunrise. The majority of saffron is grown in Iran, Spain, Greece and India; about 90 percent is grown in Iran. There have been periods in history when saffron, by weight, was more expensive than gold.")],
  "primary_query": "why saffron is expensive", "hashtags": ["#DAASLuxury", "#Saffron", "#Spices", "#Shorts"],
  "tags": ["why saffron is expensive", "saffron price per pound", "saffron vs gold", "Crocus sativus", "how saffron is harvested", "Iran saffron", "most expensive spice"],
  "description": "Why saffron is expensive: a pound can cost up to $5,000. Each saffron crocus (Crocus sativus) flower holds just three stigmas, separated by hand, harvested at dawn in autumn, and one pound can take up to 170,000 flowers. Pound for pound, saffron has at times been worth more than gold. About 90% comes from Iran; Spain, Greece and India grow it too. Sources: HowStuffWorks; Tasting Table; Reader's Digest. Question for you: what dish would you save real saffron for?",
  "factors": F, "rationale": "Luxury pattern (one object, why it costs what it does; holiday cooking week): Luxury has covered caviar, wagyu and balsamic but never a spice; most saffron videos are recipes, and the price explainers rarely put the three-threads-per-flower bottleneck and the dawn hand harvest side by side.",
  "hypothesis": "A price-stakes hook with a loop ending back to the price tests whether a replay callback lifts Luxury retention on a cost explainer."}],
"DAAS-TECH": [
 {"n": 1, "title": "NIST Password Rules: Never Force a Scheduled Change",
  "title_candidates": ["Stop Forced Password Changes: NIST's Length Rule",
                       "NIST Password Rules: Never Force a Scheduled Change",
                       "Password Rules Changed: Length Beats Symbols, Says NIST",
                       "NIST Says Your Password Needs 15 Characters, Not Symbols"],
  "script": "NIST says websites should never force you to change your password on a schedule. "
            "Its guidelines say sites shall not require periodic changes. "
            "Change is required only on evidence of compromise. "
            "If a password is your only login factor, it must be at least 15 characters. "
            "Used with multi-factor authentication, the minimum is eight. "
            "Sites should accept passwords of at least 64 characters. "
            "Rules demanding a mix of symbols, numbers and capitals? Not allowed. "
            "Instead, new passwords are checked against a blocklist of common or compromised ones. "
            "Password hints and security questions are out too. "
            "Sites must allow password managers and autofill, so a long password is easy to use. "
            "So if a site still forces password changes on a schedule, it's behind NIST's guidance. "
            "Follow DAAS Tech for security rules that make your logins safer.",
  "scenes": [sc("Never force scheduled password changes", "hook contrast", cmp("Old habit", "change every few months", "NIST", "change only on evidence of compromise")),
             sc("Change only if compromised", "the rule", fl("Evidence of compromise", "Forced change", "Otherwise, keep it")),
             sc("15 characters minimum", "the length", bars("Minimum password length", [("Only factor", 15), ("With MFA", 8)], " chars", 0)),
             sc("Accept 64 characters", "the ceiling", num("64", "characters: the maximum length sites should accept, at least")),
             sc("No forced symbol mixes", "composition", cmp("Out", "required mix of symbols, numbers, capitals", "In", "length plus a blocklist check")),
             sc("Hints and questions: out", "what's banned", ck("No password hints", "No security questions", "Blocklist of compromised passwords")),
             sc("Password managers allowed", "loop", ck("Password managers and autofill allowed", "Long passwords, easy to use", "No scheduled changes"))],
  "sources": [s("https://pages.nist.gov/800-63-4/sp800-63b/authenticators", "NIST SP 800-63B-4: Authenticators (passwords, section 3.1.1)",
                "Verifiers and CSPs SHALL require passwords used as a single-factor authentication mechanism to be a minimum of 15 characters in length; passwords used only as part of multi-factor authentication may be shorter but SHALL be a minimum of eight characters. Verifiers and CSPs SHOULD permit a maximum password length of at least 64 characters. SHALL NOT impose other composition rules (e.g., requiring mixtures of different character types). SHALL NOT require subscribers to change passwords periodically; verifiers SHALL force a change if there is evidence that the authenticator has been compromised. Verifiers SHALL compare the prospective secret against a blocklist that contains known commonly used, expected, or compromised passwords. SHALL NOT permit the subscriber to store a hint; SHALL NOT prompt subscribers to use knowledge-based authentication or security questions. Verifiers SHALL allow the use of password managers and autofill functionality."),
              s("https://www.kaspersky.com/blog/2024-password-and-otp-requirements-nist-sp-800-63/52544/", "Kaspersky (Nov 6, 2024): NIST SP 800-63 password requirements",
                "Passwords shorter than eight characters are prohibited, with a minimum of 15 characters recommended. Maximum password length, if enforced, must be at least 64 characters. It's prohibited to impose requirements on password composition. Scheduled, mandatory password rotation is considered an outdated practice and therefore prohibited. Commonly used passwords must be eliminated through a stop-list of popular or leaked passwords. Using and storing password hints or security questions is prohibited."),
              s("https://darkreading.com/identity-access-management-security/nist-drops-password-complexity-mandatory-reset-rules", "Dark Reading (Sept 25, 2024): NIST drops password complexity, mandatory reset rules",
                "NIST is no longer recommending using a mixture of character types in passwords or regularly changing passwords; password resets in the case of a credential breach only; CSPs were instructed to stop using knowledge-based authentication or security questions.")],
  "primary_query": "NIST password rules", "hashtags": ["#DAASTech", "#Passwords", "#CyberSecurity", "#Shorts"],
  "tags": ["NIST password rules", "NIST 800-63B passwords", "password length 15 characters", "should I change my password regularly", "password complexity rules", "password manager", "password security"],
  "description": "NIST password rules: sites should never force scheduled password changes. NIST SP 800-63B-4 says verifiers shall not require periodic changes, only a change on evidence of compromise. A password that is your only factor must be at least 15 characters (8 with multi-factor authentication); sites should accept at least 64. No forced mixes of symbols, numbers and capitals; instead, a blocklist of common or compromised passwords. No hints or security questions, and password managers and autofill must be allowed. Sources: NIST SP 800-63B-4; Kaspersky; Dark Reading. Question for you: does any site still make you change your password on a schedule?",
  "factors": F, "rationale": "Tech pattern (one mechanism; New Year security resets next week): Tech has covered passkeys and authenticator apps but never NIST's password rules; most password videos still recommend symbol mixes and regular changes, the opposite of the NIST text, and skip the 15-character single-factor minimum.",
  "hypothesis": "A contrast hook that overturns a common habit (scheduled password changes) holds Tech viewers as well as the scam-warning hooks."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
