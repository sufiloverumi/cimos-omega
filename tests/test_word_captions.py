import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from cimos_control import produce_one as po
from cimos_control import word_captions as wc
from cimos_control.fallback_render import SAFE_BOTTOM, _font, render

sys.path.insert(0, str(Path(__file__).parent))
from test_narrate_and_produce_one import SCRIPT, fake_deps, job  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")


def spoken(words, step=0.1):
    t, out = 0.2, []
    for w in words:
        for c in w:
            out.append((c, round(t, 3), round(t + step, 3))); t += step
        out.append((" ", round(t, 3), round(t + step, 3))); t += step
    return out


def test_words_get_the_time_of_their_own_phonemes():
    timed, share = wc.align([("One", "wʌn"), ("two", "tuː"), ("three.", "θɹiː.")], spoken(["wʌn", "tuː", "θɹiː"]))
    assert share == 1.0 and [w["w"] for w in timed] == ["One", "two", "three."]
    assert [w["start"] for w in timed] == [0.2, 0.6, 1.0]


def test_joined_words_and_changed_vowels_still_align():
    timed, share = wc.align([("of", "ʌv"), ("the", "ðə"), ("bank", "bæŋk")], spoken(["əvðə", "bæŋk"]))
    assert share == 1.0 and [w["start"] for w in timed] == [0.2, 0.4, 0.7]


def test_words_that_do_not_match_the_audio_are_reported():
    _, share = wc.align([("bank", "bæŋk"), ("zoo", "zzz")], spoken(["bæŋk", "tip"]))
    assert share == 0.5


def test_phrases_are_short_and_stop_at_punctuation():
    ph = wc.phrases([{"w": w} for w in "One two, three four five six seven. Eight".split()])
    assert [[w["w"] for w in g] for g in ph] == [["One", "two,"], ["three", "four", "five", "six"], ["seven."], ["Eight"]]


def test_schedule_is_ordered_without_overlap_and_within_two_frames_of_the_audio():
    timed, _ = wc.align([(w, w) for w in ["abc", "de", "fgh.", "ij"]], spoken(["abc", "de", "fgh", "ij"]))
    plan = wc.schedule(timed, 5.0)
    assert len(plan) == 4 and all(a[1] <= b[0] for a, b in zip(plan, plan[1:])) and plan[-1][1] <= 150
    assert all(abs(f0 / wc.FPS - w["start"]) <= 2 / wc.FPS for (f0, *_), w in zip(plan, timed))


def test_strip_stays_inside_the_safe_zone_even_for_long_words():
    assert wc.TOP + wc.HEIGHT <= SAFE_BOTTOM
    assert wc._draw([{"w": "$15,000,000"}, {"w": "extraordinarily"}], 0, _font)[1]
    assert not wc._draw([{"w": "W" * 60}], 0, _font)[1]


def test_policy_is_off_and_a_job_can_pin_its_arm(tmp_path):
    root = Path(__file__).resolve().parents[1]
    assert wc.load_policy(root / wc.POLICY)["enabled"] is False
    assert wc.load_policy(tmp_path / "none.json")["enabled"] is False
    on = {"enabled": True, "word_share": 0.5}
    arms = [wc.arm_for({"content_id": f"X-{i}"}, on) for i in range(400)]
    assert 0.4 < arms.count("word") / 400 < 0.6 and arms == [wc.arm_for({"content_id": f"X-{i}"}, on) for i in range(400)]
    assert wc.arm_for({"content_id": "X"}, {"enabled": False}) == "scene"
    assert wc.arm_for({"captions": {"word_level": True}}, {}) == "word"


def timings_file(wav, words):
    wc.timings_path(wav).write_text(json.dumps({"words": [[w, w] for w in words], "phonemes": spoken(words)}))


@needs_ffmpeg
def test_rendered_highlight_follows_the_schedule(tmp_path):
    wav = tmp_path / "voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=4", str(wav)], check=True)
    timings_file(wav, ["abc", "def", "ghi"])
    strip = wc.build(wc.timings_path(wav), 4.0, tmp_path / "w", font_for=_font)
    render([{"text": "One", "visual_intent": "money"}, {"text": "Two", "visual_intent": "growth"}], wav, tmp_path / "o.mp4",
           channel_key="DAAS-BUSINESS", work=tmp_path / "w", strip=strip)
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(tmp_path / "o.mp4"), "-vf", f"crop=1080:{wc.HEIGHT}:0:{wc.TOP}",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, wc.HEIGHT, 1080, 3).astype(int)
    lit = (v[..., 0] > 170) & (v[..., 1] > 140) & (v[..., 2] < 110)
    first = next(i for i, f in enumerate(lit) if f.any())
    assert abs(first / 30 - 0.2) <= 0.1


@needs_ffmpeg
def test_missing_timings_drop_the_strip_and_never_fail_the_video(tmp_path):
    jp = tmp_path / "job.json"; jp.write_text(json.dumps(job(script=SCRIPT)))
    res = po.produce(jp, tmp_path / "out", fake_deps(caption_policy=lambda: {"enabled": True, "word_share": 1.0}))
    rec = json.loads(Path(res["record"]).read_text())
    assert rec["captions"]["status"] == "WORD_CAPTIONS_DROPPED" and "NO_NARRATION_TIMINGS" in rec["captions"]["error"]
    assert rec["status"] == "HOLD_EDITORIAL_REVIEW"
