import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from cimos_control import scene_diagrams as sd
from cimos_control.fallback_render import _caption

JOBS = sorted(Path("omega-one/batch-18-2026-11-30/jobs").glob("*.json"))
SAMPLES = [
    {"kind": "number", "value": "9%", "label": "less dense than liquid water"},
    {"kind": "bars", "title": "t", "items": [["a", 1], ["b", 2]], "unit": "%", "highlight": 1},
    {"kind": "formula", "lines": ["Real = (1 + n) ÷ (1 + i) − 1", "1.05 ÷ 1.03 − 1 ≈ 1.94%"]},
    {"kind": "flow", "steps": ["a", "b", "c"], "loop": True},
    {"kind": "compare", "left": {"title": "L", "points": ["x"]}, "right": {"title": "R", "points": ["Phishing-resistant"]}},
    {"kind": "timeline", "segments": [["Inventory", 30], ["Collect", 20], ["Pay", -15]], "total": "35 days"},
    {"kind": "timeline", "segments": ["January", "Mid-year", "Year-end deadline"]},
    {"kind": "checklist", "items": ["one", "two"]},
]


@pytest.mark.parametrize("v", SAMPLES, ids=lambda v: v["kind"])
def test_every_kind_validates_and_renders_inside_margins(v, tmp_path):
    assert sd.validate_visual(v) == []
    out = tmp_path / "s.png"
    sd.render_diagram("DAAS-FACTS", v, 2, 7, out)
    a = np.asarray(Image.open(out).convert("RGB")).astype(int)
    assert a.shape == (1920, 1080, 3)
    edge = np.concatenate([a[:, :70], a[:, -70:]], axis=1)   # outer 70 px must hold only the background gradient
    assert (edge.max(axis=2) < 200).all(), "bright diagram pixels inside the crop margin"


@pytest.mark.parametrize("bad,code", [
    ({"kind": "pie"}, "VISUAL_KIND_MUST_BE_ONE_OF"),
    ({"kind": "bars", "items": [["only", 1]]}, "VISUAL_BARS_NEED_2_TO_5"),
    ({"kind": "bars", "items": [["a", "x"], ["b", 2]]}, "VISUAL_BARS_NEED_2_TO_5"),
    ({"kind": "flow", "steps": ["1", "2", "3", "4", "5", "6"]}, "VISUAL_FLOW_NEED_2_TO_5"),
    ({"kind": "number", "value": "9%"}, "VISUAL_NUMBER_MISSING_LABEL"),
    ({"kind": "formula", "lines": ["a", "b", "c", "d"]}, "VISUAL_FORMULA_MAX_3_LINES"),
    ({"kind": "timeline", "segments": ["a", ["b", 2]]}, "VISUAL_TIMELINE_SEGMENTS"),
    ({"kind": "timeline", "segments": [["a", "x"], ["b", "y"]]}, "VISUAL_TIMELINE_SEGMENTS"),
])
def test_bad_visuals_are_rejected(bad, code):
    assert any(p.startswith(code) for p in sd.validate_visual(bad))


def test_fit_block_never_drops_words_and_respects_width():
    from PIL import ImageDraw
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    text = "Inventory is recorded at cost and checked against Phishing-resistant constraints"
    f, lines = sd._fit_block(d, text, 300, 42, 3)
    assert " ".join(lines) == text
    assert all(d.textlength(l, font=f) <= 300 for l in lines) or f.size <= 28


def test_all_batch_18_scenes_have_valid_diagrams_and_safe_captions(tmp_path):
    assert len(JOBS) == 18
    for f in JOBS:
        j = json.loads(f.read_text())
        assert len(j["scenes"]) == 7
        for i, s in enumerate(j["scenes"]):
            assert sd.validate_visual(s["visual"]) == [], (f.name, i)
            assert _caption(tmp_path / "c.png", s["text"], sd.CAPTION_TOP), (f.name, i)


def test_diagram_caption_band_is_below_the_panel_and_inside_safe_zone():
    from cimos_control.fallback_render import SAFE_BOTTOM
    assert sd.BOTTOM + 30 < sd.CAPTION_TOP - 24 and sd.CAPTION_TOP + 3 * 84 + 8 <= SAFE_BOTTOM


def test_build_up_stages_cut_between_elements_and_end_on_the_full_diagram(tmp_path):
    from PIL import Image

    from cimos_control.scene_diagrams import render_diagram
    cases = {"flow": ({"kind": "flow", "steps": ["a", "b", "c"]}, 3), "checklist": ({"kind": "checklist", "items": ["x", "y"]}, 2),
             "compare": ({"kind": "compare", "left": {"title": "L", "points": ["p"]}, "right": {"title": "R", "points": ["q"]}}, 2),
             "number": ({"kind": "number", "value": "9%", "label": "less dense"}, 2)}
    for name, (v, n) in cases.items():
        out = tmp_path / f"{name}.png"
        paths = render_diagram("DAAS-FACTS", v, 0, 3, out, stages=True)
        assert len(paths) == n and paths[-1] == out and all(p.is_file() for p in paths), name
        imgs = [Image.open(p).convert("L") for p in paths]
        ink = [sum(1 for px in im.tobytes() if px > 200) for im in imgs]
        assert ink == sorted(ink) and ink[0] < ink[-1], (name, ink)            # each stage adds content, never removes
    assert render_diagram("DAAS-FACTS", {"kind": "flow", "steps": ["a", "b"]}, 0, 1, tmp_path / "plain.png") == [tmp_path / "plain.png"]


def test_every_committed_job_visual_validates_and_renders(tmp_path):
    """Regression: batch-31 FIN-20261204-002 / LUX-20261204-002 used label-only timelines and crashed the renderer
    (TypeError in _timeline, run 47571624739). Every committed job's visuals must validate AND draw."""
    files = sorted(Path("omega-one").glob("batch-*/jobs/*.json"))
    assert files
    for f in files:
        j = json.loads(f.read_text())
        for i, s in enumerate(j.get("scenes", [])):
            v = s.get("visual")
            if v is None:
                continue
            assert sd.validate_visual(v) == [], (f.name, i)
            if v["kind"] == "timeline":
                sd.render_diagram(j.get("channel_key", "DAAS-FACTS"), v, i + 1, 7, tmp_path / "t.png")
