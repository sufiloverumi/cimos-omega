"""Animated explainer props for OMEGA Cinematic (original vector shapes, 1920x1080 stage).

Every prop draws inside a box (x0, y0, x1, y1) at entrance progress p in [0, 1] (0 = hidden, 1 = settled), so
the renderer can animate pops, count-ups, bar growth and needle sweeps without any stock art.
"""
from __future__ import annotations

import math
import re

from PIL import ImageDraw

from ..scene_diagrams import font
from .character import ease

RED, AMBER, GREEN = (214, 69, 65), (232, 160, 32), (34, 160, 100)
GREY, PAPER = (150, 158, 166), (255, 255, 255)


def _num_text(text: str, p: float) -> str:
    """Count-up for the first number in text (1,234.5 style kept); words untouched."""
    m = re.search(r"\d[\d,]*(\.\d+)?", text)
    if not m or p >= 1:
        return text
    raw = m.group(0)
    val = float(raw.replace(",", ""))
    dec = len(m.group(1)) - 1 if m.group(1) else 0
    cur = val * ease(p)
    s = f"{cur:,.{dec}f}" if "," in raw or val >= 1000 else f"{cur:.{dec}f}"
    return text[: m.start()] + s + text[m.end():]


def _center_text(d, box, y, text, f, fill):
    x0, _, x1, _ = box
    w = d.textlength(text, font=f)
    d.text(((x0 + x1 - w) / 2, y), text, font=f, fill=fill)


def _fit(d, text, max_w, size, min_size=40, bold=True):
    while size > min_size and d.textlength(text, font=font(size, bold)) > max_w:
        size -= 4
    return font(size, bold)


def title(d: ImageDraw.ImageDraw, box, p, spec, ink, accent):
    x0, y0, x1, y1 = box
    k = ease(p)
    f = _fit(d, spec["text"], x1 - x0 - 40, 96)
    y = y0 + (y1 - y0) * 0.35 + (1 - k) * 60
    _center_text(d, box, y, spec["text"], f, ink)
    if spec.get("sub"):
        _center_text(d, box, y + 130, spec["sub"], _fit(d, spec["sub"], x1 - x0 - 40, 48, bold=False), GREY)
    lw = (x1 - x0) * 0.5 * k
    cx = (x0 + x1) / 2
    d.line([cx - lw / 2, y - 30, cx + lw / 2, y - 30], fill=accent, width=10)


def number(d, box, p, spec, ink, accent):
    x0, y0, x1, y1 = box
    k = ease(min(1, p * 1.3))
    txt = _num_text(spec["value"], p)
    f = _fit(d, spec["value"], x1 - x0 - 60, 150)
    _center_text(d, box, y0 + (y1 - y0) * 0.30, txt, f, spec.get("color") and tuple(spec["color"]) or accent)
    if spec.get("label"):
        fl = _fit(d, spec["label"], x1 - x0 - 60, 52, bold=False)
        _center_text(d, box, y0 + (y1 - y0) * 0.30 + 190, spec["label"], fl, ink)
    d.rounded_rectangle([x0 + 20, y0 + 20, x1 - 20, y1 - 20], radius=28, outline=(*accent, ), width=max(1, int(6 * k)))


def equation(d, box, p, spec, ink, accent):
    """terms: list of strings like ["NOI $70,000", "÷", "Debt service $64,368", "=", "1.09"]; revealed one by one."""
    x0, y0, x1, y1 = box
    terms = spec["terms"]
    shown = max(1, math.ceil(ease(p) * len(terms))) if p > 0 else 0
    y = y0 + 80
    f = font(58, True)
    fo = font(70, True)
    for i, t in enumerate(terms[:shown]):
        op = t in ("÷", "=", "×", "+", "−", "-")
        ff = fo if op else _fit(d, t, x1 - x0 - 80, 58)
        col = accent if (i == len(terms) - 1 and not op) else ink
        _center_text(d, box, y, t, ff, col)
        y += 92 if op else 100
        if y > y1 - 60:
            break


def bars(d, box, p, spec, ink, accent):
    """items: [{label, value, color?}]; horizontal bars grow left to right."""
    x0, y0, x1, y1 = box
    items = spec["items"]
    vmax = max(abs(i["value"]) for i in items) or 1
    n = len(items)
    row = min(150, (y1 - y0 - 60) / n)
    fl, fv = font(46, False), font(46, True)
    for i, it in enumerate(items):
        y = y0 + 40 + i * row
        k = ease(max(0.0, min(1.0, p * 1.4 - i * 0.15)))
        bw = (x1 - x0 - 380) * abs(it["value"]) / vmax * k
        col = tuple(it["color"]) if it.get("color") else accent
        d.text((x0 + 20, y), it["label"], font=fl, fill=ink)
        d.rounded_rectangle([x0 + 20, y + 52, x0 + 20 + max(6, bw), y + 52 + row * 0.38], radius=10, fill=col)
        val = it.get("text") or f"${abs(it['value']):,.0f}"
        d.text((x0 + 40 + max(6, bw), y + 50), _num_text(val, k), font=fv, fill=ink)


def waterfall(d, box, p, spec, ink, accent):
    """steps: [{label, value}] first = start total, others negative/positive deltas, last shown as result."""
    x0, y0, x1, y1 = box
    steps = spec["steps"]
    total = steps[0]["value"]
    hmax = max(total, 1)
    n = len(steps) + 1
    colw = (x1 - x0 - 80) / n
    base = y1 - 120
    scale = (base - y0 - 80) / hmax
    run = 0.0
    fl, fv = font(44, False), font(44, True)
    for i, st in enumerate(steps + [{"label": spec.get("result_label", "Result"), "value": None}]):
        k = ease(max(0.0, min(1.0, p * 1.5 - i * 0.18)))
        cx = x0 + 40 + i * colw
        if st["value"] is None:
            top, bot, col, txt = base - run * scale, base, accent, f"${run:,.0f}"
        elif i == 0:
            run = st["value"]
            top, bot, col, txt = base - run * scale, base, GREY, f"${run:,.0f}"
        else:
            new = run + st["value"]
            top, bot = base - max(run, new) * scale, base - min(run, new) * scale
            col, txt = (RED if st["value"] < 0 else GREEN), f"{'-' if st['value'] < 0 else '+'}${abs(st['value']):,.0f}"
            run = new
        h = (bot - top) * k
        d.rectangle([cx, bot - h, cx + colw * 0.7, bot], fill=col)
        if k > 0.6:
            d.text((cx, bot - h - 48), txt, font=fv, fill=ink)
        d.text((cx, base + 18), st["label"], font=fl, fill=ink)


def gauge(d, box, p, spec, ink, accent):
    """DSCR-style gauge: needle sweeps to value; zones red < bad, amber < good, green above."""
    x0, y0, x1, y1 = box
    lo, hi = spec.get("min", 0.5), spec.get("max", 1.75)
    bad, good = spec.get("bad", 1.0), spec.get("good", 1.25)
    cx, cy, r = (x0 + x1) / 2, y1 - 160, min((x1 - x0) / 2 - 40, y1 - y0 - 220)

    def ang(v):  # 180 deg (left) .. 0 deg (right)
        return 180 - 180 * (max(lo, min(hi, v)) - lo) / (hi - lo)
    for a, b, col in ((lo, bad, RED), (bad, good, AMBER), (good, hi, GREEN)):
        d.arc([cx - r, cy - r, cx + r, cy + r], 360 - ang(a), 360 - ang(b), fill=col, width=48)
    v = lo + (spec["value"] - lo) * ease(p)
    a = math.radians(ang(v))
    d.line([cx, cy, cx + math.cos(a) * (r - 30), cy - math.sin(a) * (r - 30)], fill=ink, width=12)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=ink)
    _center_text(d, box, cy + 40, f"{v:.2f}x", font(84, True), ink)
    if spec.get("label"):
        _center_text(d, box, y0 + 10, spec["label"], _fit(d, spec["label"], x1 - x0 - 40, 50), ink)


def building(d, box, p, spec, ink, accent):
    """Original apartment building: floors x units windows; units light up as p grows. label under it."""
    x0, y0, x1, y1 = box
    floors, cols = spec.get("floors", 2), spec.get("cols", 4)
    bw, bh = min(560, x1 - x0 - 80), min(520, y1 - y0 - 160)
    bx, by = (x0 + x1 - bw) / 2, y1 - 120 - bh * ease(min(1, p * 1.6))
    d.rectangle([bx, by, bx + bw, y1 - 120], fill=(236, 230, 220), outline=ink, width=8)
    d.polygon([(bx - 30, by), (bx + bw / 2, by - 90), (bx + bw + 30, by)], fill=accent, outline=ink)
    lit = min(int(ease(p) * floors * cols), floors * cols - int(spec.get("vacant", 0)))   # vacant units stay dark
    ww, wh = bw / (cols * 1.6), (bh - 60) / (floors * 1.8)
    for f_ in range(floors):
        for c in range(cols):
            i = f_ * cols + c
            wx = bx + (c + 0.3) * bw / cols
            wy = by + 40 + f_ * (bh - 40) / floors
            if wy + wh < y1 - 130:
                d.rectangle([wx, wy, wx + ww, wy + wh], fill=(255, 214, 90) if i < lit else (90, 110, 130), outline=ink, width=4)
    if spec.get("label"):
        _center_text(d, box, y1 - 100, spec["label"], _fit(d, spec["label"], x1 - x0 - 40, 48), ink)


def checklist(d, box, p, spec, ink, accent):
    x0, y0, x1, y1 = box
    items = spec["items"]
    f = font(46, True)
    for i, t in enumerate(items):
        k = ease(max(0.0, min(1.0, p * 1.3 * len(items) - i)))
        if k <= 0:
            continue
        y = y0 + 50 + i * 120
        mark = spec.get("mark", "check")
        col = GREEN if mark == "check" else RED
        d.rounded_rectangle([x0 + 30, y, x0 + 100, y + 70], radius=12, outline=col, width=8)
        if k > 0.5:
            if mark == "check":
                d.line([(x0 + 45, y + 38), (x0 + 62, y + 56), (x0 + 90, y + 14)], fill=col, width=10)
            else:
                d.line([(x0 + 45, y + 15), (x0 + 85, y + 55)], fill=col, width=10)
                d.line([(x0 + 85, y + 15), (x0 + 45, y + 55)], fill=col, width=10)
        ft = _fit(d, t, x1 - x0 - 170, 46)
        d.text((x0 + 130 + (1 - k) * 40, y + 6), t, font=ft, fill=ink)


def compare(d, box, p, spec, ink, accent):
    """Two columns: left/right {title, lines}; the right one can be marked as the winner/warning."""
    x0, y0, x1, y1 = box
    mid = (x0 + x1) / 2
    for side, (cx0, cx1) in (("left", (x0 + 10, mid - 15)), ("right", (mid + 15, x1 - 10))):
        k = ease(max(0.0, min(1.0, p * 1.6 - (0.3 if side == "right" else 0))))
        if k <= 0:
            continue
        c = spec[side]
        col = tuple(c["color"]) if c.get("color") else (accent if side == "right" else GREY)
        d.rounded_rectangle([cx0, y0 + 20 + (1 - k) * 50, cx1, y1 - 20], radius=24, outline=col, width=8, fill=PAPER)
        ft = _fit(d, c["title"], cx1 - cx0 - 40, 50)
        d.text((cx0 + 24, y0 + 50), c["title"], font=ft, fill=col)
        lines = c.get("lines", [])
        big = len(lines) <= 2                              # short comparisons: the numbers are the message
        for i, line in enumerate(lines):
            fl = _fit(d, line, cx1 - cx0 - 48, 80 if big else 50, bold=big)
            d.text((cx0 + 24, y0 + 150 + i * (110 if big else 70)), _num_text(line, k), font=fl, fill=ink)


def warning(d, box, p, spec, ink, accent):
    x0, y0, x1, y1 = box
    k = ease(min(1, p * 1.5))
    cx, top = (x0 + x1) / 2, y0 + 60
    s = 170 * (0.6 + 0.4 * k)
    d.polygon([(cx, top), (cx - s, top + s * 1.6), (cx + s, top + s * 1.6)], fill=AMBER, outline=ink)
    d.rectangle([cx - 12, top + s * 0.55, cx + 12, top + s * 1.15], fill=ink)
    d.ellipse([cx - 14, top + s * 1.28, cx + 14, top + s * 1.48], fill=ink)
    if spec.get("text"):
        _center_text(d, box, top + s * 1.6 + 40, spec["text"], _fit(d, spec["text"], x1 - x0 - 40, 54), ink)


def flow(d, box, p, spec, ink, accent):
    """Money flow: nodes left->right with arrows; each node appears in turn."""
    x0, y0, x1, y1 = box
    nodes = spec["nodes"]
    n = len(nodes)
    cw = (x1 - x0) / n
    fy = (y0 + y1) / 2
    for i, t in enumerate(nodes):
        k = ease(max(0.0, min(1.0, p * 1.4 * n / 2 - i * 0.7)))
        if k <= 0:
            continue
        cx = x0 + cw * (i + 0.5)
        d.rounded_rectangle([cx - cw * 0.40, fy - 90, cx + cw * 0.40, fy + 90], radius=20, fill=PAPER, outline=accent if i == n - 1 else ink, width=6)
        ft = font(46, True)
        words_, lines, cur = t.split(), [], ""
        for w_ in words_:                                  # wrap to the box instead of shrinking the text
            if cur and d.textlength(cur + " " + w_, font=ft) > cw * 0.72:
                lines.append(cur); cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        for li, ln in enumerate(lines[:3]):
            tw = d.textlength(ln, font=ft)
            d.text((cx - tw / 2, fy - 24 * len(lines[:3]) + li * 50), ln, font=ft, fill=ink)
        if i and k > 0.5:
            ax = x0 + cw * i                               # arrow lives in the gap between boxes
            d.line([ax - cw * 0.09, fy, ax + cw * 0.04, fy], fill=ink, width=8)
            d.polygon([(ax + cw * 0.04, fy - 16), (ax + cw * 0.09, fy), (ax + cw * 0.04, fy + 16)], fill=ink)


def progress(d, box, p, spec, ink, accent):
    """Recurring 'where are we' card (pattern interrupt between calculation chapters): numbered step pills, done ones
    filled, the current one outlined in accent and pulsing; a question line underneath keeps the opening hook alive."""
    x0, y0, x1, y1 = box
    steps, done, cur = spec["steps"], int(spec.get("done", 0)), int(spec.get("current", -1))
    n = len(steps)
    pw, gap = (x1 - x0 - 80 - (n - 1) * 30) / n, 30
    py0, py1 = y0 + 90, y0 + 380
    for i, t in enumerate(steps):
        k = ease(max(0.0, min(1.0, p * 1.6 * n - i)))
        if k <= 0:
            continue
        px = x0 + 40 + i * (pw + gap)
        if i < done:
            d.rounded_rectangle([px, py0, px + pw, py1], 24, fill=accent, outline=ink, width=5)
            col = (255, 255, 255)
        elif i == cur:
            w = 6 + int(4 * abs(((p * 3) % 2) - 1))
            d.rounded_rectangle([px, py0, px + pw, py1], 24, fill=(255, 255, 255), outline=accent, width=w)
            col = ink
        else:
            d.rounded_rectangle([px, py0, px + pw, py1], 24, fill=(240, 236, 228), outline=(170, 170, 170), width=4)
            col = (150, 150, 150)
        _center_text(d, (px, py0, px + pw, py1), py0 + 40, str(i + 1), font(84, True), col)
        _center_text(d, (px, py0, px + pw, py1), py0 + 170, t, _fit(d, t, pw - 30, 58), col)
    if spec.get("question") and p > 0.35:
        q = spec["question"]
        _center_text(d, box, py1 + 120, q, _fit(d, q, x1 - x0 - 60, 68), ink)


PROPS = {f.__name__: f for f in (title, number, equation, bars, waterfall, gauge, building, checklist, compare, warning, flow, progress)}
REQUIRED = {"progress": ["steps"], "title": ["text"], "number": ["value"], "equation": ["terms"], "bars": ["items"], "waterfall": ["steps"],
            "gauge": ["value"], "building": [], "checklist": ["items"], "compare": ["left", "right"], "warning": [], "flow": ["nodes"]}


def draw_prop(d, kind: str, box, p: float, spec: dict, ink, accent) -> None:
    PROPS[kind](d, box, p, spec, ink, accent)
