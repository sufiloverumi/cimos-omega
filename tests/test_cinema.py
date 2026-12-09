"""OMEGA Cinematic engine: storyboard gates, characters, props, renderer, resumable narration, thumbnail, QA."""
import json
import shutil
import sys
import wave
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cimos_control.cinema import production as pr  # noqa: E402
from cimos_control.cinema import render as rd  # noqa: E402
from cimos_control.cinema import storyboard as sbm  # noqa: E402
from cimos_control.cinema.character import POSES, STYLES, Figure  # noqa: E402
from cimos_control.cinema.props import PROPS, REQUIRED, draw_prop  # noqa: E402

L1 = Path(__file__).resolve().parents[1] / "omega-one/longform/MON-LF-20261208-001/story.json"
FFMPEG = shutil.which("ffmpeg") is not None


def test_l1_storyboard_passes_every_gate():
    sb = sbm.load(L1)
    assert sbm.validate(sb) == []
    est = sbm.estimate_durations(sb)
    assert 7.5 <= sum(est) / 60 <= 9.6
    ch = sbm.chapter_lines(sbm.chapters(sb, est))
    assert ch[0].startswith("0:00 ") and len(ch) >= 4          # YouTube chapters need 0:00 first


def test_l1_numbers_are_consistent_with_computed_block():
    sb = sbm.load(L1)
    c, text = sb["computed"], sbm.script(sb)
    for k in ("noi", "loan", "max_loan_7", "gap", "ads_7"):
        assert f"${c[k]:,.0f}" in text, k
    assert f"{c['dscr_7']:.2f}" in text and f"{c['dscr_8']:.2f}" in text


def test_validator_catches_problems():
    sb = json.loads(L1.read_text())
    sb["scenes"] = sb["scenes"][:10]
    sb["scenes"][0]["prop"] = {"kind": "hologram"}
    sb["scenes"][1]["pose"] = ["moonwalk"]
    sb["description"] = "no disclaimer"
    sb["title"] = "Guaranteed returns " + "x" * 60
    p = " ".join(sbm.validate(sb))
    for flag in ("SCENE_COUNT", "UNKNOWN_PROP", "UNKNOWN_POSE", "TIER_C_DESCRIPTION", "PROHIBITED_PROMISE", "TITLE_GT_70"):
        assert flag in p, flag


def test_every_pose_and_style_draws_and_points_forward():
    im = Image.new("RGB", (800, 600), "white")
    d = ImageDraw.Draw(im)
    for st in STYLES.values():
        f = Figure(st)
        for name, pose in POSES.items():
            f.draw(d, 300, 560, pose, time_s=1.0, talking=True)
        hand = f.draw(d, 300, 560, POSES["point"], time_s=0.0)
        assert hand[0] > 300 + 50                                 # facing right: the point gesture reaches toward the prop


def test_every_prop_draws_at_every_entrance_stage():
    im = Image.new("RGB", (1920, 1080), "white")
    d = ImageDraw.Draw(im)
    samples = {"progress": {"steps": ["NOI", "Cap rate", "DSCR"], "done": 1, "current": 1, "question": "q?"}, "title": {"text": "T", "sub": "s"}, "number": {"value": "$70,000", "label": "l"},
               "equation": {"terms": ["a", "÷", "b", "=", "c"]}, "bars": {"items": [{"label": "a", "value": 3}, {"label": "b", "value": 1}]},
               "waterfall": {"steps": [{"label": "g", "value": 100}, {"label": "v", "value": -10}]}, "gauge": {"value": 1.09},
               "building": {}, "checklist": {"items": ["x", "y"]}, "compare": {"left": {"title": "a"}, "right": {"title": "b"}},
               "warning": {"text": "w"}, "flow": {"nodes": ["a", "b c d e f", "g"]}}
    assert set(samples) == set(PROPS) == set(REQUIRED)
    for kind, spec in samples.items():
        for p in (0.0, 0.3, 0.7, 1.0):
            draw_prop(d, kind, rd.PROP_BOX, p, spec, (0, 0, 0), (0, 150, 100))


def test_caption_chunks_cover_all_words():
    t = "one two three four five six seven eight nine ten eleven"
    assert " ".join(rd.caption_chunks(t, 4)).split() == t.split()


def _fake_synth(calls, fail_on=None):
    def synth(text, path, channel):
        calls.append(path.name)
        if fail_on and fail_on in path.name and not getattr(synth, "failed", False):
            synth.failed = True
            raise RuntimeError("simulated Kokoro crash")
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b"\x00\x00" * 24000)
    return synth


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg not installed")
def test_narration_resumes_after_a_crash_without_redoing_scenes(tmp_path):
    sb = {"channel_key": "MONEY-SYSTEMS", "scenes": [{"id": f"S{i:03d}", "text": "hello there"} for i in range(1, 5)]}
    calls = []
    synth = _fake_synth(calls, fail_on="S003")
    with pytest.raises(RuntimeError):
        pr.narrate_scenes(sb, tmp_path, synth=synth)
    assert not (tmp_path / "S003.wav").exists()                   # a crashed scene leaves no half file behind
    calls.clear()
    voice, durs = pr.narrate_scenes(sb, tmp_path, synth=synth)
    assert [c.split(".")[0] for c in calls] == ["S003", "S004"]   # S001/S002 reused
    assert len(durs) == 4 and all(abs(x - 1.25) < 0.01 for x in durs) and voice.is_file()


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg not installed")
def test_render_small_story_and_video_gates(tmp_path):
    sb = sbm.load(L1)
    stats = rd.render(sb, [2.2, 2.2], tmp_path / "v.mp4", limit_scenes=2, preset="ultrafast")
    assert stats["frames"] == 132
    q = pr.qa(tmp_path / "v.mp4", narrated=False)
    assert (q["width"], q["height"], q["fps"]) == (1920, 1080, 30.0) and q["status"] == "PASS", q


def test_thumbnail_is_1280x720(tmp_path):
    out = pr.thumbnail(sbm.load(L1), tmp_path / "t.png")
    assert Image.open(out).size == (1280, 720)


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg not installed")
def test_master_meets_true_peak_and_loudness(tmp_path):
    import subprocess
    hot = tmp_path / "hot.wav"                                    # a deliberately hot signal (peaks near 0 dBFS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=12,volume=0.98",
                    "-f", "lavfi", "-i", "anoisesrc=d=12:a=0.4", "-filter_complex", "amix=inputs=2:normalize=0", str(hot)], check=True)
    pr.normalize_audio(hot, tmp_path / "m.wav")
    v = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=12", "-i", str(tmp_path / "m.wav"),
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", str(v)], check=True)
    q = pr.qa(v, narrated=True)
    assert q["true_peak"] <= -1.0 and -16.5 <= q["lufs"] <= -13.5, q


def test_mobile_minimum_text_sizes():
    """Phone portrait player is ~390 px wide (0.2x of 1920): captions >= 60 px and prop text >= 40 px keep text >= 8-12 px."""
    import re
    src = open("src/cimos_control/cinema/props.py").read()
    sizes = [int(n) for n in re.findall(r"font\((\d+)", src)] + [int(n) for n in re.findall(r"_fit\([^)]*?,\s*(\d+)\s*(?:,|\))", src)]
    assert min(sizes) >= 40, sorted(sizes)[:5]
    assert "min_size=40" in src
    assert "font(60, True)" in open("src/cimos_control/cinema/render.py").read()


def test_l1_figures_recomputed_independently():
    """Independent amortization check of every money figure in L1 (not using build_story's own functions)."""
    import json
    s = json.load(open("omega-one/longform/MON-LF-20261208-001/story.json"))["computed"]
    r, n = 0.07 / 12, 360
    pay = lambda L, r: L * r / (1 - (1 + r) ** -n)
    annuity = lambda r: (1 - (1 + r) ** -n) / r
    assert s["noi"] == 120000 * 0.95 - 44000 == 70000
    assert round(pay(806250, r) * 12) == s["ads_7"] == 64368
    assert round(pay(806250, 0.08 / 12) * 12) == s["ads_8"] == 70992
    assert round(70000 / 1.25 / 12 * annuity(r)) == s["max_loan_7"] == 701435
    assert round(70000 / 1.25 / 12 * annuity(0.08 / 12)) == s["max_loan_8"] == 635990
    assert s["gap"] == 806250 - 701435 == 104815
    assert s["noi_stress"] == 120000 * 0.90 - 44000 * 1.06
    assert round(70000 / 0.075) == s["value_at_7_5"]
