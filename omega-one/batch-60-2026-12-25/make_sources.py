"""Batch 60 (2026-12-25) sources: next_script_batch from the render_request plan (FAC 1; 1 script), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-25 UTC) and its `supports` note quotes that page. Every figure in the script is copied
from a fetched page, so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content ID: FAC-20261225-002 (FAC-20261225-001 is batch 59).
Run: python3 omega-one/batch-60-2026-12-25/make_sources.py  (writes source/<CHANNEL>.json)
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
 {"n": 2, "title": "Why Do Sun Dogs Sit 22 Degrees From the Sun?",
  "title_candidates": ["Why Do Sun Dogs Sit 22 Degrees From the Sun?",
                       "Sun Dogs: Two Mock Suns, Always 22 Degrees Away",
                       "Sun Dogs in Winter: Ice Prisms 22 Degrees From the Sun",
                       "Two Extra Suns at Sunset? Look 22 Degrees to Each Side"],
  "script": "Two bright spots beside a low winter Sun are sun dogs, and they sit about 22 degrees from it. "
            "They're also called mock suns, or parhelia. "
            "They form when sunlight passes through flat, hexagonal ice crystals floating horizontally in high cirrus clouds. "
            "Each crystal acts like part of a 60 degree prism, bending sunlight by about 22 degrees. "
            "Color is the clue: red on the side closest to the Sun, blue on the outer edge. "
            "Look when the Sun is near the horizon; you may see one spot, or two. "
            "In especially cold weather, ice crystals near the ground, called diamond dust, can make them too. "
            "So when a low winter Sun shows two bright spots, look 22 degrees to each side. "
            "Follow DAAS Facts for the winter weather science you can see outside.",
  "scenes": [sc("Sun dogs: 22 degrees from the Sun", "hook number", num("22°", "sun dogs sit about 22 degrees from the Sun")),
             sc("Mock suns, or parhelia", "the names", ck("Sun dogs", "Mock suns", "Parhelia")),
             sc("Flat hexagonal ice crystals", "the cause", fl("Sunlight", "Flat hexagonal ice crystals, floating horizontally", "High cirrus clouds")),
             sc("A 60° prism bends light 22°", "the mechanism", fl("60° prism (crystal sides)", "Light bends about 22°", "Bright spot 22° out")),
             sc("Red inside, blue outside", "the giveaway", cmp("Side nearest the Sun", "red", "Outer edge", "blue")),
             sc("Low Sun: one spot or two", "when to look", ck("Sun close to the horizon", "One spot, or two", "Very cold air: diamond dust")),
             sc("Look 22° to each side", "loop", fl("Low winter Sun", "Two bright spots", "22° each side: sun dogs"))],
  "sources": [s("https://www.weather.gov/arx/why_halos_sundogs_pillars", "National Weather Service (La Crosse): Why halos, sundogs and pillars",
                "Sundogs are colored spots of light that develop due to the refraction of light through ice crystals. Sundogs are also known as mock suns or parhelia. They are located approximately 22 degrees either left, right, or both, from the sun, depending on where the ice crystals are present. The colors usually go from red closest to the sun, out to blue on the outside of the sundog."),
              s("https://www.metoffice.gov.uk/learning/optics/parhelion", "Met Office: Parhelia (sun dogs)",
                "Parhelia are the result of sunlight passing through hexagonal ice crystals contained within cirrus cloud, with a minimum deflection of 22 degrees. Light refracts from hexagonal ice crystals from cirrus cloud or, during especially cold weather, ice crystals which have fallen to low levels - known as diamond dust. Sometimes only one will appear."),
              s("https://www.rmets.org/metmatters/haloes-and-sun-dogs", "Royal Meteorological Society (MetMatters): Haloes and sun dogs",
                "A bright, colourful spot of light that appears on one or both sides of the Sun, close to the 22 degree halo, when sunlight refracts through flat, hexagonal plate-like ice crystals floating horizontally in high cirrus or cirrostratus clouds. The ice crystals act like tiny glass prisms, with red on the side closest to the real Sun, fading through to blue on the outer edge."),
              s("https://www.hko.gov.hk/en/education/earth-science/general/00140-sun-dogs.html", "Hong Kong Observatory: Sun dogs",
                "Sundogs are formed when sunlight is refracted by 22 degrees through the flat plates of hexagonal ice crystals. Sundogs can be seen when the sun is close to the horizon and the air is filled with ice crystals or when cirrus clouds are present in the sky."),
              s("https://hyperphysics.gsu.edu/hbase/atmos/halo22.html", "HyperPhysics (Georgia State University): The 22 degree halo and sun dogs",
                "Since hexagonal ice crystals make up a section of a 60 degree prism, they separate the colors of white light. With the 60 degree apex angle and the index of refraction of ice one can calculate the angle of minimum deviation to be 21.84 degrees. The parhelia often show rainbow colors from the dispersion in the ice crystals.")],
  "primary_query": "sun dogs", "hashtags": ["#DAASFacts", "#SunDogs", "#WinterSky", "#Shorts"],
  "tags": ["sun dogs", "what are sun dogs", "sundogs explained", "parhelia", "mock suns", "22 degree halo", "winter sky phenomena"],
  "description": "Sun dogs sit about 22 degrees from the Sun: two bright spots, also called mock suns or parhelia, beside a low winter Sun. They form when sunlight passes through flat, hexagonal ice crystals floating horizontally in high cirrus or cirrostratus clouds; each crystal works like part of a 60-degree prism that bends light by about 22 degrees. Red sits on the side nearest the Sun, blue on the outer edge. You may see one or two, and in especially cold weather low-level ice crystals (diamond dust) can make them too. Sources: National Weather Service; Met Office; Royal Meteorological Society; Hong Kong Observatory; HyperPhysics (Georgia State University). Question for you: have you spotted sun dogs where you live?",
  "factors": F, "rationale": "Facts pattern (something the viewer can see outside this week; owner direction 2026-12-23): Facts covered snow, frost, twinkling stars and the supermoon, never halos or sun dogs. Gap: most sun dog clips show the photo and call it rare; few explain why the spots always sit 22 degrees out or which side is red.",
  "hypothesis": "A see-it-outside winter sky topic with the 22-degree number in the hook matches the Facts winners (autumn leaves, Geminid peak)."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
