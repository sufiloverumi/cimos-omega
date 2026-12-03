"""Week 2026-W50 (Mon Dec 7 - Sun Dec 13) Community pilot packs: DAAS-Facts and The Money Systems.
Every factual claim reuses a source already fetched and recorded for a video job (cited by job id below), or the
AIP page fetched 2026-12-03 for the E4 pilot. Run from the repo root: PYTHONPATH=src python3 omega-one/community/2026-W50/make_packs.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DAYS = ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13"]


def src(job, idx=None):
    j = json.loads(next(ROOT.glob(f"omega-one/*/jobs/{job}.json")).read_text()) if list(ROOT.glob(f"omega-one/*/jobs/{job}.json")) \
        else json.loads(next(ROOT.glob(f"omega-one/experiments/*/jobs/{job}.json")).read_text())
    s = j["sources"] if idx is None else [j["sources"][i] for i in idx]
    return [{"url": x["url"], "title": x["title"], "supports": x["supports"], "via_job": job} for x in s]


FACTS = [
    {"type": "image", "text": "The shortest day of the year is not the coldest one.\n\nWater holds about 4 times more heat than air, so oceans and land keep releasing summer warmth for weeks. The worst cold usually arrives about a month after the solstice.\n\nSource: AIP Inside Science.",
     "image": {"headline": "Why winter's coldest days come later", "visual": {"kind": "bars", "title": "Heat held, relative", "items": [["Water", 4], ["Air", 1]], "unit": "x", "highlight": 0}},
     "hashtags": ["#DAASFacts", "#WinterSolstice", "#Science"], "sources": src("FAC-20261203-101", [0])},
    {"type": "quiz", "text": "Seawater is salty, but which two elements make up most of what's dissolved in it?",
     "quiz": {"options": ["Calcium and iron", "Sodium and chloride", "Magnesium and sulfur", "Potassium and carbon"], "correct": 1,
              "explanation": "Chloride and sodium make up most of the dissolved ions in seawater, and they stay there because organisms don't take them up the way they use some other elements (NOAA, WHOI)."},
     "hashtags": ["#DAASFacts", "#Ocean"], "sources": src("FAC-20261202-001")},
    {"type": "poll", "text": "You pick our next winter Short. Which mystery should we explain?",
     "poll": {"options": ["Why snow is white but ice is clear", "Why your breath shows in the cold", "Why the Moon looks huge near the horizon"]},
     "hashtags": ["#DAASFacts", "#Winter"], "sources": []},
    {"type": "promo", "video_id": "Xxvg1-NpZwc", "text": "Same room, same temperature, yet metal feels colder than wood. The answer is about how fast heat leaves your hand.",
     "hashtags": ["#DAASFacts", "#Physics"], "sources": []},
    {"type": "image", "text": "Rivers taste fresh, yet the sea stays salty.\n\nSeawater averages about 3.5% salt by weight. Rivers keep delivering dissolved salts, and about the same amount settles to the seafloor, so the ocean is probably not getting saltier.\n\nSources: NOAA, WHOI.",
     "image": {"headline": "Seawater is about 3.5% salt", "visual": {"kind": "number", "value": "≈ 3.5%", "label": "salt by weight in average seawater"}},
     "hashtags": ["#DAASFacts", "#Ocean", "#EarthScience"], "sources": src("FAC-20261202-001")},
    {"type": "quiz", "text": "Autumn leaves turn yellow. Where does that yellow come from?",
     "quiz": {"options": ["It's made fresh each autumn", "It was there all summer, hidden by green", "Frost damages the leaf", "Sunlight bleaches the leaf"], "correct": 1,
              "explanation": "Yellow and orange carotenoids are present all season. As nights lengthen, chlorophyll breaks down and unmasks them. Reds are different: most are made fresh in autumn (USDA Forest Service, Harvard Forest)."},
     "hashtags": ["#DAASFacts", "#Nature"], "sources": src("FAC-20261202-003")},
    {"type": "image", "text": "We only ever see one side of the Moon, and it still spins.\n\nIt turns once on its axis in the same time it takes to orbit Earth, so the same face always points at us. A slight wobble lets us see about 59% of its surface over time.\n\nSources: NASA, University of Hawaii.\n\nNew science answers every day. Follow DAAS Facts so you don't miss the next one.",
     "image": {"headline": "One spin per orbit", "visual": {"kind": "compare", "left": {"title": "Moon's spin", "points": ["once per orbit"]}, "right": {"title": "What we see", "points": ["same face", "about 59% over time"]}}},
     "hashtags": ["#DAASFacts", "#Space", "#Moon"], "sources": src("FAC-20261202-002")},
]

MONEY = [
    {"type": "image", "text": "Closing an old credit card can raise your utilization even if you don't spend a cent more.\n\nExample: limits of $3,000 and $5,000 with a $2,400 balance is 30%. Close the $5,000 card and the same balance is 80% of your remaining limit.\n\nEducation only. Sources: CFPB, Experian.",
     "image": {"headline": "Same balance, 30% → 80%", "visual": {"kind": "compare", "left": {"title": "Both cards open", "points": ["$8,000 limit", "30% used"]}, "right": {"title": "Close the $5,000 card", "points": ["$3,000 limit", "80% used"]}}},
     "computed": [{"expr": "3000+5000", "states": 8000}, {"expr": "2400/8000*100", "states": 30}, {"expr": "2400/3000*100", "states": 80}],
     "hashtags": ["#TheMoneySystems", "#CreditScore", "#MoneyTips"], "sources": src("MON-20261202-001")},
    {"type": "quiz", "text": "You keep $300,000 at one bank, all in single accounts in your name. How much is FDIC-insured?",
     "quiz": {"options": ["All $300,000", "$250,000", "$150,000", "None of it"], "correct": 1,
              "explanation": "Single accounts at the same bank are added together and insured up to $250,000 per depositor, per bank, per ownership category, so $50,000 would sit above the limit. Education only (FDIC)."},
     "computed": [{"expr": "180000+120000", "states": 300000}, {"expr": "300000-250000", "states": 50000}],
     "hashtags": ["#TheMoneySystems", "#FDIC"], "sources": src("MON-20261202-002")},
    {"type": "poll", "text": "You choose our next money Short. Which rule should we break down? Education only.",
     "poll": {"options": ["Escrow shortage letters", "Pay-later plans in a budget", "Statement date vs due date"]},
     "hashtags": ["#TheMoneySystems", "#PersonalFinance"], "sources": []},
    {"type": "promo", "video_id": "ugbp_HNE0lg", "text": "How big should an emergency fund be? The answer depends on your monthly costs, not a magic number.",
     "hashtags": ["#TheMoneySystems", "#EmergencyFund"], "sources": []},
    {"type": "image", "text": "Mistakes on a credit report can quietly cost you when you borrow. The CFPB lists three kinds to look for.\n\nYou can check your reports from all three bureaus free every week at AnnualCreditReport.com, and checking your own report does not lower your score.\n\nEducation only. Sources: FTC, CFPB.",
     "image": {"headline": "3 credit report errors to check", "visual": {"kind": "checklist", "items": ["Identity: wrong name, address or someone else's account", "Status: closed shown open, or a false late payment", "Data: wrong balance or credit limit"]}},
     "hashtags": ["#TheMoneySystems", "#CreditReport"], "sources": src("MON-20261202-003")},
    {"type": "quiz", "text": "Your escrow account comes up short by less than one month's escrow payment. Which of these can your servicer NOT require?",
     "quiz": {"options": ["Repay the shortage within 30 days", "Spread it over at least 12 months", "Pay it all at once next week"], "correct": 2,
              "explanation": "Under Regulation X, for a shortage under one month's escrow payment the servicer may let it be, ask for repayment within 30 days, or spread it in equal payments over at least 12 months. Education only (CFPB)."},
     "hashtags": ["#TheMoneySystems", "#Mortgage"], "sources": src("MON-20261203-101", [1])},
    {"type": "image", "text": "Smallest debt first, or most expensive first? Both work if you keep making every minimum payment.\n\nAvalanche targets the highest interest rate and usually costs less over time. Snowball clears the smallest balance first for quick wins. No method is right for everyone.\n\nEducation only. Practical money rules, one at a time: follow The Money Systems.",
     "image": {"headline": "Avalanche or snowball?", "visual": {"kind": "compare", "left": {"title": "Avalanche", "points": ["highest rate first", "usually costs less"]}, "right": {"title": "Snowball", "points": ["smallest balance first", "quick wins"]}}},
     "hashtags": ["#TheMoneySystems", "#DebtFree", "#MoneyTips"], "sources": src("MON-20261202-004")},
]


def pack(channel, prefix, posts, time_local):
    out = {"schema": 1, "channel_key": channel, "week": "2026-W50", "status": "PREPARED_NOT_SCHEDULED", "posts": []}
    for i, (day, p) in enumerate(zip(DAYS, posts)):
        out["posts"].append({"post_id": f"{prefix}-P-2026W50-{i + 1:02d}", "day": day, "time_local": time_local, **p})
    d = HERE / channel
    d.mkdir(exist_ok=True)
    (d / "pack.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


pack("DAAS-FACTS", "FAC", FACTS, "11:00")
pack("MONEY-SYSTEMS", "MON", MONEY, "16:30")
print("packs written")
