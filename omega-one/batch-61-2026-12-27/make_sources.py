"""Batch 61 (2026-12-27) sources: next_script_batch from the render_request plan (TEC 1; 1 script), GROWTH MODE rules.

Written by the scheduled script-writer run because unrendered scripts were 22/24 (plan target 16, write_scripts true). Every
source was fetched in this run (2026-12-27 UTC) and its `supports` note quotes that page. Every figure in the script is copied
from a fetched page (931.32 GB: Kingston FAQ), so no `computed` evidence entries are needed and omega-one/policy/ is untouched.
Content ID: TEC-20261227-001.
Run: python3 omega-one/batch-61-2026-12-27/make_sources.py  (writes source/<CHANNEL>.json)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "2026-12-27"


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
"DAAS-TECH": [
 {"n": 1, "title": "Why Does a 1TB Drive Show Only 931GB?",
  "title_candidates": ["Why Does a 1TB Drive Show Only 931GB?",
                       "1TB Drive Shows 931GB: Where the Missing Space Went",
                       "1TB Drive, 931GB on Screen: Gigabytes vs Gibibytes",
                       "Your 1TB Drive Isn't Short: Decimal vs Binary Gigabytes"],
  "script": "A new 1 terabyte drive shows only about 931 gigabytes, yet not a single byte is missing. "
            "The label counts in decimal. Apple notes that storage makers define one gigabyte as 1 billion bytes, and one terabyte as 1 trillion. "
            "Some apps and operating systems count in binary instead, where one gigabyte is 1,073,741,824 bytes. "
            "Divide 1 trillion bytes by that bigger gigabyte and you get about 931. Same bytes, smaller number. "
            "In December 1998, the IEC gave the binary unit its own name, the gibibyte, written GiB, yet many screens still label it GB. "
            "Formatting and the operating system also use some space, so free space drops further. "
            "So before you return that new drive, check whether the 931 gigabytes it shows are really gibibytes. "
            "Follow DAAS Tech for the device numbers printed on the box.",
  "scenes": [sc("1TB drive shows 931GB", "hook number", num("931 GB", "what a 1 TB drive shows when counted in binary")),
             sc("The label counts in decimal", "the label", ck("1 GB = 1 billion bytes", "1 TB = 1 trillion bytes", "Decimal, base 10")),
             sc("Binary GB: 1,073,741,824 bytes", "the other count", cmp("Decimal gigabyte", "1,000,000,000 bytes", "Binary gigabyte", "1,073,741,824 bytes")),
             sc("1 trillion bytes ÷ binary GB = 931", "the worked example", fl("1,000,000,000,000 bytes", "÷ 1,073,741,824 bytes per binary GB", "about 931")),
             sc("GB vs GiB, named in 1998", "the name", cmp("GB (gigabyte)", "10^9 bytes", "GiB (gibibyte)", "2^30 bytes")),
             sc("Formatting and the OS use space", "the second gap", ck("Formatting", "Operating system", "Free space drops further")),
             sc("Check: GB or GiB?", "loop", fl("New 1 TB drive", "Shows 931", "Counting gibibytes, nothing missing"))],
  "sources": [s("https://support.apple.com/102119", "Apple Support: How storage capacity is measured on Apple devices",
                "Manufacturers of storage devices measure storage capacity using the decimal system (base 10). 1GB = 1 billion bytes, and 1TB = 1 trillion bytes; actual formatted capacity less. Actual formatted capacity means that the storage device's formatting uses some of this storage space. Additional storage space is used by factors such as the device's operating system. When storage capacity is measured using the binary system, 1GB = 1,073,741,824 bytes, and 1TB = 1,099,511,627,776 bytes. Some apps and operating systems, such as iOS 10 and earlier and OS X Leopard and earlier, report storage capacity using the binary system."),
              s("https://www.physics.nist.gov/cgi-bin/cuu/Info/Units/binary.html", "NIST Reference on Constants, Units and Uncertainty: Prefixes for binary multiples",
                "In December 1998 the International Electrotechnical Commission (IEC) approved as an IEC International Standard names and symbols for prefixes for binary multiples. One gibibyte: 1 GiB = 2^30 B = 1 073 741 824 B. One gigabyte: 1 GB = 10^9 B = 1 000 000 000 B. The names are formed by adding the letters bi, which recalls the word binary. The manufacturers of computer storage devices usually use the term megabyte to mean 1 000 000 bytes."),
              s("https://www.kingston.com/en/support/technical/products/kc-s44", "Kingston Technology: FURY 3D SSD support (FAQ KDT-010611-GEN-06, available capacity)",
                "Hard drive manufacturers calculate a megabyte (or 1,000x1,000 bytes) as 1,000KBs, whereas the binary calculation for flash-based storage is 1,024KBs. For a 1TB flash-based storage device, Windows will calculate it as having a capacity of 931.32GB (1,000,000,000,000 / 1,024 / 1,024 / 1,024 = 931.32GB). Kingston reserves some of the listed capacity for formatting.")],
  "primary_query": "1TB drive shows 931GB", "hashtags": ["#DAASTech", "#Storage", "#Gibibyte", "#Shorts"],
  "tags": ["1TB drive shows 931GB", "why does my hard drive show less space", "GB vs GiB", "gibibyte", "decimal vs binary storage", "SSD capacity", "storage capacity explained"],
  "description": "1TB drive shows 931GB? Nothing is missing. Storage makers count in decimal (1 GB = 1 billion bytes, 1 TB = 1 trillion bytes), while some apps and operating systems count in binary, where one gigabyte is 1,073,741,824 bytes. 1 trillion bytes divided by that binary gigabyte is about 931. The IEC named the binary unit the gibibyte (GiB) in December 1998. Formatting and the operating system also use some space. Sources: Apple Support; NIST (prefixes for binary multiples); Kingston Technology support FAQ. Question for you: what number did your new drive or phone show?",
  "factors": [78, 72, 72, 76, 80, 70, 76], "rationale": "Tech direction (owner 2026-12-23): everyday device numbers people search for; the best Tech video so far was about storage sizes. Backlog item 'GB vs GiB storage gap', never covered by Tech. Seasonal: new drives, laptops and phones after the holidays. Gap: most clips blame 'formatting' or call it a scam; few show the one division (10^12 / 2^30 = 931) and the GiB name.",
  "hypothesis": "A storage number the viewer sees on their own new device, with the 931 figure in title and hook, beats Tech's 18.5 median views."}],
}
for ch, items in ITEMS.items():
    (HERE / "source").mkdir(exist_ok=True)
    (HERE / "source" / f"{ch}.json").write_text(json.dumps({"channel_key": ch, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    for it in items:
        print(ch, it["n"], len(it["script"].split()), len(it["title"]), len(it["script"].split(".")[0].split()), it["title"])
