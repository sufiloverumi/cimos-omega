"""Original stick-figure characters for OMEGA Cinematic long-form (drawn as vector shapes with PIL; no third-party art).

A character is a locked style sheet (colours, line width, accessory) plus a pose library. A pose is a set of joint
angles in degrees, measured clockwise from straight down. Animation interpolates between two poses with easing,
and an idle layer adds breathing and blinking, so a figure is never frozen on screen.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from PIL import ImageDraw

# joints: arm_l/arm_r = (shoulder, elbow) angles; leg_l/leg_r = (hip, knee); head = tilt; body = lean
POSES: dict[str, dict[str, tuple[float, float] | float]] = {
    "neutral":   {"arm_l": (20, 10), "arm_r": (-20, -10), "leg_l": (12, 0), "leg_r": (-12, 0), "head": 0, "body": 0},
    "wave":      {"arm_l": (20, 10), "arm_r": (-150, -40), "leg_l": (12, 0), "leg_r": (-12, 0), "head": -6, "body": 0},
    "point":     {"arm_l": (20, 10), "arm_r": (-95, -5), "leg_l": (12, 0), "leg_r": (-12, 0), "head": 0, "body": -3},
    "point_up":  {"arm_l": (20, 10), "arm_r": (-160, -10), "leg_l": (12, 0), "leg_r": (-12, 0), "head": -8, "body": 0},
    "think":     {"arm_l": (25, 10), "arm_r": (-40, -150), "leg_l": (10, 0), "leg_r": (-10, 0), "head": 10, "body": 2},
    "shrug":     {"arm_l": (60, 110), "arm_r": (-60, -110), "leg_l": (12, 0), "leg_r": (-12, 0), "head": 8, "body": 0},
    "present":   {"arm_l": (80, 20), "arm_r": (-80, -20), "leg_l": (14, 0), "leg_r": (-14, 0), "head": 0, "body": 0},
    "worried":   {"arm_l": (110, 120), "arm_r": (-110, -120), "leg_l": (8, 0), "leg_r": (-8, 0), "head": 12, "body": 4},
    "celebrate": {"arm_l": (155, 20), "arm_r": (-155, -20), "leg_l": (20, 0), "leg_r": (-20, 0), "head": -6, "body": 0},
    "walk_a":    {"arm_l": (-25, -10), "arm_r": (25, 10), "leg_l": (-25, 15), "leg_r": (25, 0), "head": 0, "body": -4},
    "walk_b":    {"arm_l": (25, 10), "arm_r": (-25, -10), "leg_l": (25, 0), "leg_r": (-25, 15), "head": 0, "body": -4},
    "calculate": {"arm_l": (-25, -75), "arm_r": (-15, -85), "leg_l": (12, 0), "leg_r": (-12, 0), "head": 14, "body": 3},
}
EXPRESSIONS = {"smile", "neutral", "surprised", "worried", "confident"}


@dataclass(frozen=True)
class Style:
    name: str
    ink: tuple[int, int, int]
    accent: tuple[int, int, int]
    skin: tuple[int, int, int] = (255, 255, 255)
    accessory: str = "visor"        # visor | tie | glasses | none
    width: int = 9
    head_r: int = 34


STYLES: dict[str, Style] = {
    # one locked, original character per long-form channel
    "MONEY-SYSTEMS": Style("Ledge", (24, 32, 40), (22, 160, 110), accessory="visor"),
    "DAAS-FINANCE": Style("Penn", (24, 32, 40), (40, 110, 210), accessory="glasses"),
    "DAAS-BUSINESS": Style("Tally", (24, 32, 40), (220, 120, 40), accessory="tie"),
}


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def blend_pose(a: str, b: str, t: float) -> dict:
    pa, pb, k = POSES[a], POSES[b], ease(t)
    out = {}
    for j in pa:
        va, vb = pa[j], pb[j]
        out[j] = tuple(x + (y - x) * k for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * k
    return out


def _seg(x: float, y: float, ang: float, ln: float) -> tuple[float, float]:
    r = math.radians(ang)
    return x + math.sin(r) * ln, y + math.cos(r) * ln


@dataclass
class Figure:
    style: Style
    scale: float = 1.0
    extra: dict = field(default_factory=dict)

    def draw(self, d: ImageDraw.ImageDraw, x: float, y_feet: float, pose: dict, *, expression: str = "smile",
             time_s: float = 0.0, facing: int = 1, talking: bool = False) -> tuple[float, float]:
        """Draw at feet position (x, y_feet). Returns the right-hand position (for props held by the figure)."""
        s, st = self.scale, self.style
        w = max(2, int(st.width * s))
        breathe = math.sin(time_s * 2.2) * 3 * s                    # idle motion: never a frozen frame
        if talking:                                                  # gesture sway + head nod while narrating
            sway = math.sin(time_s * 3.1) * 7
            pose = {k: (tuple(a + sway * (1 if i == 0 else 0.6) * (1 if "arm" in k else 0) for i, a in enumerate(v))
                        if isinstance(v, tuple) else v + (math.sin(time_s * 2.3) * 4 if k == "head" else 0))
                    for k, v in pose.items()}
        leg, thigh, torso, upper, fore = 70 * s, 70 * s, 150 * s, 62 * s, 58 * s
        hip = (x, y_feet - leg - thigh + breathe * 0.2)
        af = -facing                                                 # pose angles are authored for a figure facing left; flip for facing right
        lean = pose["body"] * af
        neck = _seg(hip[0], hip[1], 180 + lean, torso)
        neck = (neck[0], neck[1] + breathe)
        ink = st.ink
        for side in ("leg_l", "leg_r"):
            h, k = pose[side]
            knee = _seg(*hip, h * af, thigh)
            foot = _seg(*knee, (h + k) * af, leg)
            d.line([hip, knee, foot], fill=ink, width=w, joint="curve")
        d.line([hip, neck], fill=ink, width=w)
        hand_r = neck
        for side in ("arm_l", "arm_r"):
            sh, el = pose[side]
            elbow = _seg(*neck, sh * af, upper)
            hand = _seg(*elbow, (sh + el) * af, fore)
            d.line([neck, elbow, hand], fill=ink, width=w, joint="curve")
            d.ellipse([hand[0] - w, hand[1] - w, hand[0] + w, hand[1] + w], fill=ink)
            if side == "arm_r":
                hand_r = hand
        # head
        r = st.head_r * s
        tilt = math.radians(pose["head"] * af)
        cx, cy = neck[0] + math.sin(tilt) * r, neck[1] - r * math.cos(tilt) - 4 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=st.skin, outline=ink, width=w)
        blink = (time_s % 3.7) < 0.12                                # idle blink
        ex = r * 0.38
        for sx in (-1, 1):
            px, py = cx + sx * ex + facing * r * 0.12, cy - r * 0.12
            if blink:
                d.line([px - 5 * s, py, px + 5 * s, py], fill=ink, width=max(2, int(4 * s)))
            else:
                er = (7 if expression == "surprised" else 5) * s
                d.ellipse([px - er, py - er, px + er, py + er], fill=ink)
        mx, my, mw = cx + facing * r * 0.12, cy + r * 0.38, r * 0.42
        mouth_open = talking and (math.sin(time_s * 13) + math.sin(time_s * 7.7)) > 0.3
        if mouth_open:
            d.ellipse([mx - mw * 0.55, my - 6 * s, mx + mw * 0.55, my + 16 * s], fill=ink)
        elif expression in ("smile", "confident"):
            d.arc([mx - mw, my - mw * 0.7, mx + mw, my + mw * 0.5], 20, 160, fill=ink, width=max(2, int(4 * s)))
        elif expression == "surprised":
            d.ellipse([mx - 8 * s, my - 8 * s, mx + 8 * s, my + 8 * s], outline=ink, width=max(2, int(4 * s)))
        elif expression == "worried":
            d.arc([mx - mw, my, mx + mw, my + mw], 200, 340, fill=ink, width=max(2, int(4 * s)))
        else:
            d.line([mx - mw * 0.7, my + 4 * s, mx + mw * 0.7, my + 4 * s], fill=ink, width=max(2, int(4 * s)))
        # locked accessory = the character's identity mark
        if st.accessory == "visor":
            d.chord([cx - r * 1.05, cy - r * 1.15, cx + r * 1.05, cy - r * 0.05], 180, 360, fill=st.accent)
            d.line([cx - r * 0.2 * facing, cy - r * 0.55, cx + r * 1.45 * facing, cy - r * 0.45], fill=st.accent, width=max(3, int(10 * s)))
        elif st.accessory == "glasses":
            for sx in (-1, 1):
                px, py = cx + sx * ex + facing * r * 0.12, cy - r * 0.12
                d.ellipse([px - 13 * s, py - 11 * s, px + 13 * s, py + 11 * s], outline=st.accent, width=max(2, int(4 * s)))
        elif st.accessory == "tie":
            tx, ty = neck[0], neck[1] + 6 * s
            d.polygon([(tx - 10 * s, ty), (tx + 10 * s, ty), (tx + 6 * s, ty + 60 * s), (tx, ty + 72 * s), (tx - 6 * s, ty + 60 * s)], fill=st.accent)
        return hand_r
