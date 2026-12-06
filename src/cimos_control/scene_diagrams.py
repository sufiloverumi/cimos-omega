"""Topic-specific explanatory diagrams for scenes (original artwork drawn from the job's own data, no stock imagery).

A scene may carry an optional structured "visual" object. When present it replaces the abstract keyword artwork:

  {"kind": "number",    "value": "9%", "label": "less dense than liquid water"}
  {"kind": "bars",      "title": "...", "items": [["Ice", 0.917], ["Water", 1.0]], "unit": "g/cm³", "highlight": 0}
  {"kind": "formula",   "lines": ["Real = (1 + n) ÷ (1 + i) − 1", "1.05 ÷ 1.03 − 1 ≈ 1.94%"]}
  {"kind": "flow",      "steps": ["Evaporate", "Vapor moves", "Condense", "Wick returns"], "loop": true}
  {"kind": "compare",   "left": {"title": "Password", "points": [...]}, "right": {"title": "Passkey", "points": [...]}}
  {"kind": "timeline",  "segments": [["Inventory", 30], ["Collect", 20], ["Pay suppliers", -15]], "total": "35 days"}
  {"kind": "timeline",  "segments": ["January", "Mid-year", "Year-end deadline"]}   (ordered phases, equal widths, no day counts)
  {"kind": "checklist", "items": ["...", "..."]}

Layout: the diagram occupies the upper panel (y 170-1020); the caption layer is placed in a fixed band from y 1130 (inside the
420-1500 safe zone) and composited later, so it never covers the diagram; a footer (y 1620-1730) carries channel and progress.
Every element stays at least 90 px from the frame edge, so the gentle centred motion used for diagrams cannot crop it.
"""
from __future__ import annotations

from pathlib import Path

from PIL import ImageDraw, ImageFont

from .local_media import _gradient_image, scene_palette

W, H = 1080, 1920
TOP, BOTTOM = 170, 1020         # diagram panel (caption sits in a fixed band below it, see CAPTION_TOP)
CAPTION_TOP = 1130               # diagram scenes: caption band starts here (inside the 420-1500 safe zone)
M = 110                         # side margin
KINDS = {"number", "bars", "formula", "flow", "compare", "timeline", "checklist"}
BOLD = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",)
REG = ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",)
CHANNEL_NAMES = {"DAAS-LUXURY": "DAAS LUXURY", "DAAS-TECH": "DAAS TECH", "DAAS-FINANCE": "DAAS FINANCE",
                 "DAAS-BUSINESS": "DAAS BUSINESS", "MONEY-SYSTEMS": "THE MONEY SYSTEMS", "DAAS-FACTS": "DAAS FACTS"}


def font(size: int, bold: bool = True):
    for f in (BOLD if bold else REG):
        if Path(f).is_file():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def validate_visual(v: object) -> list[str]:
    """Problems with a scene's visual spec (empty list = OK). Pure; used by job_spec."""
    if v is None:
        return []
    if not isinstance(v, dict) or v.get("kind") not in KINDS:
        return [f"VISUAL_KIND_MUST_BE_ONE_OF {sorted(KINDS)}"]
    k = v["kind"]
    need = {"number": ("value", "label"), "bars": ("items",), "formula": ("lines",), "flow": ("steps",),
            "compare": ("left", "right"), "timeline": ("segments",), "checklist": ("items",)}[k]
    p = [f"VISUAL_{k.upper()}_MISSING_{f.upper()}" for f in need if not v.get(f)]
    if k == "bars" and v.get("items") and (not 2 <= len(v["items"]) <= 5 or any(len(i) != 2 or not isinstance(i[1], (int, float)) for i in v["items"])):
        p.append("VISUAL_BARS_NEED_2_TO_5_[label,number]")
    if k in ("flow", "checklist") and v.get(need[0]) and not 2 <= len(v[need[0]]) <= 5:
        p.append(f"VISUAL_{k.upper()}_NEED_2_TO_5")
    if k == "formula" and v.get("lines") and len(v["lines"]) > 3:
        p.append("VISUAL_FORMULA_MAX_3_LINES")
    if k == "timeline" and v.get("segments") and not 2 <= len(v["segments"]) <= 4:
        p.append("VISUAL_TIMELINE_NEED_2_TO_4")
    if k == "timeline" and v.get("segments") and _timeline_mode(v["segments"]) is None:
        p.append("VISUAL_TIMELINE_SEGMENTS_ALL_[label,number]_OR_ALL_LABELS")
    return p


def _timeline_mode(segs) -> str | None:
    """'span' for [label, signed days] pairs, 'phase' for plain labels, None for anything else (mixed/malformed)."""
    if all(isinstance(s, (list, tuple)) and len(s) == 2 and isinstance(s[1], (int, float)) and not isinstance(s[1], bool) for s in segs):
        return "span"
    if all(isinstance(s, str) and s.strip() for s in segs):
        return "phase"
    return None


def _fit(d: ImageDraw.ImageDraw, text: str, max_w: int, start: int, bold: bool = True, min_size: int = 26):
    s = start
    while s > min_size and d.textlength(text, font=font(s, bold)) > max_w:
        s -= 2
    return font(s, bold)


def _wrap(d, text, f, max_w):
    lines, cur = [], ""
    for w in text.split():
        c = (cur + " " + w).strip()
        if cur and d.textlength(c, font=f) > max_w:
            lines.append(cur); cur = w
        else:
            cur = c
    return lines + ([cur] if cur else [])


def _fit_block(d, text, max_w, start, max_lines, bold=True, min_size=28):
    """Largest font at which `text` wraps into <= max_lines lines of max_w. Never drops words."""
    sz = start
    while True:
        f = font(sz, bold); lines = _wrap(d, text, f, max_w)
        if (len(lines) <= max_lines and all(d.textlength(l, font=f) <= max_w for l in lines)) or sz <= min_size:
            return f, lines
        sz -= 2


def _center(d, y, text, f, fill):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def _panel(d, accent, light):
    d.rounded_rectangle((M - 30, TOP - 30, W - M + 30, BOTTOM + 30), radius=36, outline=light, width=4)   # outline only: gradient shows through


def _number(d, v, ink, accent, light):
    fv = _fit(d, v["value"], W - 2 * M, 300)
    bb = d.textbbox((0, 0), v["value"], font=fv)
    _center(d, TOP + (BOTTOM - TOP - (bb[3] - bb[1])) // 2 - 110, v["value"], fv, accent)
    fl, lines = _fit_block(d, v["label"], W - 2 * M - 40, 48, 2, bold=False)
    for i, ln in enumerate(lines):
        _center(d, BOTTOM - 170 + i * (fl.size + 14), ln, fl, ink)


def _bars(d, v, ink, accent, light):
    if v.get("title"):
        _center(d, TOP + 10, v["title"], _fit(d, v["title"], W - 2 * M, 46), ink)
    items = v["items"]; hi = v.get("highlight", -1); unit = v.get("unit", "")
    vmax = max(abs(x[1]) for x in items) or 1
    x0, x1 = M + 20, W - M - 20
    band = (BOTTOM - (TOP + 90)) / len(items)
    lf, nf = font(44, True), font(46, True)
    for i, (label, val) in enumerate(items):
        y = TOP + 90 + i * band
        d.text((x0, y), str(label), font=lf, fill=ink)
        bw = max(8, (x1 - x0 - 230) * abs(val) / vmax)
        d.rounded_rectangle((x0, y + 52, x0 + bw, y + band - 26), radius=14, fill=accent if i == hi else light)
        num = f"{val:g}{(' ' + unit) if unit else ''}"
        d.text((x0 + bw + 18, y + 54), num, font=nf, fill=ink)


def _formula(d, v, ink, accent, light):
    lines = v["lines"]
    gap = (BOTTOM - TOP) / (len(lines) + 1)
    for i, ln in enumerate(lines):
        col = accent if i == len(lines) - 1 and len(lines) > 1 else ink
        f = font(64 if i == 0 else 58)
        parts = [ln] if d.textlength(ln, font=f) <= W - 2 * M - 40 else _wrap(d, ln, f, W - 2 * M - 40)   # wrap long formulas, don't shrink them
        for k, part in enumerate(parts[:2]):
            _center(d, TOP + gap * (i + 1) - 40 + (k - (len(parts[:2]) - 1) / 2) * 80, part, _fit(d, part, W - 2 * M - 40, f.size), col)
        if i < len(lines) - 1:
            d.line((M + 120, TOP + gap * (i + 1) + 52, W - M - 120, TOP + gap * (i + 1) + 52), fill=light, width=3)


def _arrow(d, a, b, col, w=8):
    import math
    d.line((a, b), fill=col, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.6, -2.6):
        d.line((b, (b[0] + 30 * math.cos(ang + s), b[1] + 30 * math.sin(ang + s))), fill=col, width=w)


def _flow(d, v, ink, accent, light):
    steps = v["steps"]; n = len(steps)
    bh = min(140, (BOTTOM - TOP - 60 * (n - 1)) / n)
    gap = (BOTTOM - TOP - n * bh) / max(1, n - 1)
    xL, xR = M + 60, W - M - 140
    for i, s in enumerate(steps):
        y = TOP + i * (bh + gap)
        d.rounded_rectangle((xL, y, xR, y + bh), radius=24, fill=accent if i == 0 else light)
        ff = _fit(d, s, xR - xL - 40, 44)
        d.text(((xL + xR - d.textlength(s, font=ff)) / 2, y + (bh - 48) / 2), s, font=ff, fill=(20, 20, 20))
        if i < n - 1:
            _arrow(d, ((xL + xR) / 2, y + bh + 4), ((xL + xR) / 2, y + bh + gap - 6), ink, 6)
    if v.get("loop"):
        xr = xR + 60
        d.line(((xR, TOP + (n - 1) * (bh + gap) + bh / 2), (xr, TOP + (n - 1) * (bh + gap) + bh / 2)), fill=ink, width=6)
        d.line(((xr, TOP + (n - 1) * (bh + gap) + bh / 2), (xr, TOP + bh / 2)), fill=ink, width=6)
        _arrow(d, (xr, TOP + bh / 2), (xR + 6, TOP + bh / 2), ink, 6)


def _compare(d, v, ink, accent, light):
    mid = W // 2
    for side, (xa, xb, col) in (("left", (M, mid - 20, light)), ("right", (mid + 20, W - M, accent))):
        s = v[side]
        d.rounded_rectangle((xa, TOP, xb, BOTTOM), radius=28, fill=col)
        tf = _fit(d, s["title"], xb - xa - 40, 50)
        d.text(((xa + xb - d.textlength(s["title"], font=tf)) / 2, TOP + 30), s["title"], font=tf, fill=(20, 20, 20))
        y = TOP + 130
        for pt in s.get("points", [])[:4]:
            pf, lines = _fit_block(d, pt, xb - xa - 80, 42, 3, bold=False)
            for j, ln in enumerate(lines):
                d.text((xa + 26 if j == 0 else xa + 52, y), ("• " if j == 0 else "") + ln, font=pf, fill=(20, 20, 20)); y += pf.size + 12
            y += 30


def _timeline(d, v, ink, accent, light):
    if _timeline_mode(v["segments"]) == "phase":
        return _phases(d, v, ink, accent, light)
    segs = v["segments"]; total = sum(abs(s[1]) for s in segs) or 1
    x, y0, y1 = M, TOP + 300, TOP + 420
    span = W - 2 * M
    nf = font(40, True)
    for label, days in segs:
        w = span * abs(days) / total
        neg = days < 0
        d.rounded_rectangle((x, y0, x + w - 6, y1), radius=18, fill=light if neg else accent, outline=ink if neg else None, width=3)
        num = f"{'−' if neg else '+'}{abs(days):g}d"
        d.text((x + (w - d.textlength(num, font=nf)) / 2, y0 + 36), num, font=nf, fill=(20, 20, 20))
        lf2, lines = _fit_block(d, str(label), max(120, w - 10), 34, 2)
        for j, ln in enumerate(lines):
            d.text((x + 4, y1 + 22 + j * (lf2.size + 6)), ln, font=lf2, fill=ink)
        x += w
    if v.get("total"):
        _center(d, TOP + 120, "= " + v["total"], _fit(d, "= " + v["total"], W - 2 * M, 96), accent)


def _phases(d, v, ink, accent, light):
    """Ordered phases on one bar: equal widths, step number inside, label below (no invented durations)."""
    segs = v["segments"]; n = len(segs)
    x, y0, y1 = M, TOP + 300, TOP + 420
    w = (W - 2 * M) / n
    nf = font(44, True)
    for i, label in enumerate(segs):
        d.rounded_rectangle((x, y0, x + w - 6, y1), radius=18, fill=accent if i == n - 1 else light, outline=ink, width=3)
        num = str(i + 1)
        d.text((x + (w - 6 - d.textlength(num, font=nf)) / 2, y0 + 34), num, font=nf, fill=(20, 20, 20))
        lf2, lines = _fit_block(d, str(label), max(120, w - 10), 34, 3)
        for j, ln in enumerate(lines):
            d.text((x + 4, y1 + 22 + j * (lf2.size + 6)), ln, font=lf2, fill=ink)
        x += w
    if v.get("total"):
        _center(d, TOP + 120, v["total"], _fit(d, v["total"], W - 2 * M, 96), accent)


def _checklist(d, v, ink, accent, light):
    items = v["items"]; n = len(items)
    rowh = (BOTTOM - TOP) / n
    f = font(50, True)
    for i, it in enumerate(items):
        y = TOP + i * rowh + rowh / 2 - 40
        d.rounded_rectangle((M + 20, y, M + 100, y + 80), radius=16, outline=accent, width=6)
        d.line(((M + 36, y + 42), (M + 56, y + 62), (M + 88, y + 18)), fill=accent, width=8)
        fi, lines = _fit_block(d, it, W - 2 * M - 150, f.size, 2)
        for j, ln in enumerate(lines):
            d.text((M + 130, y + 2 + j * (fi.size + 8)), ln, font=fi, fill=ink)


DRAW = {"number": _number, "bars": _bars, "formula": _formula, "flow": _flow, "compare": _compare, "timeline": _timeline, "checklist": _checklist}


def _reveal_cuts(d, v) -> tuple[str, list[float]]:
    """Where the diagram is cut for a step-by-step build: ("y"|"x", cut positions). Each cut ends one stage; the last stage
    is the full diagram. Cuts fall between elements (never through a box), using the same geometry as the drawing code."""
    k = v["kind"]
    if k == "flow":
        n = len(v["steps"]); bh = min(140, (BOTTOM - TOP - 60 * (n - 1)) / n); gap = (BOTTOM - TOP - n * bh) / max(1, n - 1)
        return "y", [TOP + i * (bh + gap) - 2 for i in range(1, n)]
    if k == "checklist":
        n = len(v["items"]); return "y", [TOP + i * (BOTTOM - TOP) / n for i in range(1, n)]
    if k == "bars":
        n = len(v["items"]); band = (BOTTOM - (TOP + 90)) / n
        return "y", [TOP + 90 + i * band for i in range(1, n)]
    if k == "formula":
        n = len(v["lines"]); gap = (BOTTOM - TOP) / (n + 1)
        return "y", [TOP + gap * i + 62 for i in range(1, n)]
    if k == "number":
        return "y", [BOTTOM - 185]
    if k == "compare":
        return "x", [W // 2]
    return "y", []          # timeline: one piece


def render_diagram(channel_key: str, visual: dict, index: int, total: int, output_path: Path, intent: str = "",
                   stages: bool = False) -> list[Path]:
    """Draws the diagram to output_path. With stages=True also writes output_path.stageN.png build-up frames (first element
    only, then one more each time; the full diagram is output_path itself) and returns all paths in display order."""
    p, a, s = scene_palette(channel_key, intent or visual["kind"], index)
    img = _gradient_image((W, H), tuple(max(0, c // 2) for c in p), tuple(max(0, c // 5) for c in p)).convert("RGBA")
    d = ImageDraw.Draw(img)
    ink = (245, 245, 245)
    accent = tuple(min(255, c + 70) for c in a)
    light = tuple(min(255, 150 + c // 3) for c in s)
    _panel(d, accent, light)
    # footer: channel identity + scene progress (consistent branding across all six channels)
    name = CHANNEL_NAMES.get(channel_key, channel_key)
    _center(d, 1640, name, font(40, True), ink)
    cx = W / 2 - (total - 1) * 22
    for i in range(total):
        r = 11 if i == index else 7
        d.ellipse((cx + i * 44 - r, 1725 - r, cx + i * 44 + r, 1725 + r), fill=accent if i == index else light)
    base = img.copy()
    DRAW[visual["kind"]](d, visual, ink, accent, light)
    img.convert("RGB").save(output_path, format="PNG", optimize=True)
    if not stages:
        return [output_path]
    axis, cuts = _reveal_cuts(d, visual)
    out = []
    for i, c in enumerate(cuts):
        c = round(c); st = base.copy()
        box = (0, 0, W, c) if axis == "y" else (0, 0, c, H)
        st.paste(img.crop(box), box[:2])
        sp = output_path.with_name(f"{output_path.stem}.stage{i}.png")
        st.convert("RGB").save(sp, format="PNG", optimize=True)
        out.append(sp)
    return out + [output_path]
