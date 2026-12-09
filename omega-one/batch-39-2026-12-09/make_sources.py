"""Batch 39 (2026-12-09) sources: next_script_batch from the render_request plan (Tech 1), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 23/24. Topic: how active noise cancelling
works and why it erases steady low hum but not voices or sudden sounds, a holiday-gift angle no earlier Tech batch
covers (heat pipes, OLED, USB-C, Wi-Fi bands, batteries are covered; headphones are not). Every source was fetched on
2026-12-09 (UTC) and its `supports` note quotes or paraphrases that page; figures (180 degrees, 1 kilohertz) are copied
from the fetched text, and no `computed` evidence entries are needed, so omega-one/policy/ is untouched. E7: loop ending.
Run: python3 omega-one/batch-39-2026-12-09/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-09"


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


ITEMS = {
"DAAS-TECH": [
 {"n": 1, "title": "Noise Canceling Headphones: Why Hum Fades but Voices Don't",
  "title_candidates": ["Noise Canceling Headphones: Why Hum Fades but Voices Don't",
                       "Noise Canceling Explained: The Flipped Sound Wave Trick",
                       "Noise Canceling Headphones: What They Can't Block",
                       "How Noise Canceling Headphones Cancel Engine Hum"],
  "script": "Why do noise canceling headphones erase engine hum below 1 kilohertz, but not voices? Tiny microphones on the ear cups sample the sound around you. A processor builds anti-noise, the same wave flipped 180 degrees, and plays it with your music. Peaks meet troughs and cancel out, which is called destructive interference. Steady low sounds, like airplane hum, are predictable, so the anti-noise keeps up. Most devices do best below about 1 kilohertz. Sudden or high-pitched sounds, like a car horn or a nearby conversation, change too fast to match. That's the job of passive isolation, a physical barrier that blocks higher frequencies. Testing a pair this holiday season? Try a fan's hum, then someone talking. Now you know why noise canceling erases engine hum but lets voices through. Follow DAAS Tech for one gadget mechanism per video.",
  "scenes": [sc("Erases hum, not voices?", "hook question", num("1 kHz", "active noise cancelling works best below about this frequency")),
             sc("Microphones sample the noise", "mics", fl("Outside noise", "Ear-cup microphones", "Processor")),
             sc("Anti-noise: flipped 180 degrees", "phase", cmp("Noise", "wave peak", "Anti-noise", "same wave, 180 degrees out of phase")),
             sc("Peaks meet troughs", "interference", fl("Noise wave", "Plus anti-noise", "Destructive interference")),
             sc("Steady, low sounds cancel", "low", ck("Airplane hum", "Engine drone", "Constant and predictable")),
             sc("Sudden, high sounds slip through", "high", {"kind": "bars", "title": "How well active cancelling copes (illustrative)", "items": [["Steady low hum", 3], ["Car horn", 1], ["Nearby voices", 1]], "unit": "", "highlight": 0}),
             sc("Passive seal blocks the rest", "takeaway", cmp("Active", "low, steady sound", "Passive", "higher frequencies"))],
  "sources": [s("https://builtin.com/hardware/how-does-noise-cancelling-work", "Built In (updated Aug 11, 2023): How Does Noise Cancelling Work?",
                "Active noise cancelling uses microphones and speakers; unwanted noise is matched with an inverted version of itself at the same amplitude, a sound wave 180 degrees out of phase, in a process known as destructive interference; processors analyze the sound and produce neutralizing sound waves via built-in speakers; most active noise cancelling devices do well at blocking sound frequencies below 1 kilohertz (kHz) and have a more difficult time above the 1 kHz threshold; ANC is best for constant, predictable noises and less effective when a sudden noise appears, such as alarms, loud music or people having a conversation close by."),
              s("https://www.sciencefocus.com/science/how-do-noise-cancelling-headphones-cancel-sounds/", "BBC Science Focus (Verity Burns, Oct 18, 2020): How do noise-cancelling headphones cancel sounds?",
                "A microphone on the earcup listens for external sound and reports its frequency and amplitude to the noise-cancelling circuitry, which creates an opposing sound wave 180 degrees out of phase; this is known as destructive interference; the out-of-phase sound is fed into the headphone speakers along with the music you are playing; it works best with lower frequencies, like transport noise, and cannot erase unwanted sound entirely."),
              s("https://www.sonos.com/en-us/blog/how-does-noise-canceling-work", "Sonos blog: How Do Noise-Canceling Headphones Work?",
                "Active noise cancellation uses tiny microphones inside the ear cups to continuously analyze surrounding sound and creates a soundwave that is the exact opposite, played through the internal drivers, so the two cancel out; ANC excels at low-frequency sounds like the hum of an airplane or drone of an engine, which are more constant; high-frequency sounds like the honk of a car horn happen more sporadically; passive noise cancellation works by creating a physical barrier and is best at high-frequency sounds.")],
  "primary_query": "noise canceling headphones", "hashtags": ["#DAASTech", "#NoiseCanceling", "#Headphones", "#Shorts"],
  "tags": ["noise canceling headphones", "how noise cancelling works", "active noise cancellation", "anc headphones", "destructive interference"],
  "description": "Noise canceling headphones explained: microphones sample outside sound, a processor plays the same wave flipped 180 degrees, and the two cancel. It works best on steady hum below about 1 kHz; sudden sounds and voices need the passive seal. Sources: Built In; BBC Science Focus; Sonos. Question for you: what noise do you most want your headphones to block?",
  "factors": [82, 76, 70, 74, 82, 70, 88], "rationale": "Headphones are a top holiday gift; most ANC Shorts are product reviews, ours shows the one mechanism (180-degree anti-noise) and the limit buyers should test for (hum versus voices).",
  "hypothesis": "A question hook (the measured winner) with a number and a loop ending lifts average percentage viewed on Tech."}],
}

for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), it["title"])
