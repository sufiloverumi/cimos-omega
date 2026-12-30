"""Animated style: every scene kind draws, the pace and music stay as approved, and any failure falls back safely."""
import json
from pathlib import Path

import numpy as np
import pytest

from cimos_control import motion_audio as ma, motion_render as mr, produce_one as po

KINDS = [{"kind": "number", "value": "$35,000", "label": "a limit"}, {"kind": "bars", "items": [["A", 7500], ["B", 35000]], "unit": "$", "highlight": 0},
         {"kind": "bars", "items": [["Ice", 0.917], ["Water", 1.0]], "unit": "g/cm3"}, {"kind": "flow", "steps": ["One", "Two", "Three"], "loop": True},
         {"kind": "compare", "left": {"title": "Ice", "points": ["forms the plug"]}, "right": {"title": "Trapped water", "points": ["does the damage"]}},
         {"kind": "checklist", "items": ["First", "A much longer second item that has to wrap onto two lines"]}, {"kind": "formula", "lines": ["1 + 1", "= 2"]},
         {"kind": "timeline", "segments": [["Collect", 20], ["Pay", -15]]}, {"kind": "timeline", "segments": ["January", "Year-end"]}]
WORDS = [{"w": w, "start": i * .4, "end": i * .4 + .3} for i, w in enumerate("Ice does not burst a frozen pipe. Water does.".split())]


@pytest.mark.parametrize("channel", sorted(mr.TH))
def test_every_kind_draws_on_every_channel(channel, tmp_path):
    scenes = [{"text": f"Scene {i} text", "visual": v} for i, v in enumerate(KINDS)]
    mr.render(scenes, None, tmp_path / "f", channel_key=channel, title="Frozen pipes", durations=[2.0] * len(scenes), words=WORDS, total=2.0 * len(scenes),
              stills=[i * 2 + 1.6 for i in range(len(scenes))])
    assert len(list(tmp_path.glob("f*.png"))) == len(KINDS)


def test_unknown_scene_is_refused(tmp_path):
    with pytest.raises(ValueError, match="MOTION_UNSUPPORTED_SCENE"):
        mr.render([{"text": "x"}], None, tmp_path / "f", channel_key="DAAS-TECH", title="t", durations=[1.0], words=WORDS, total=1.0)


def test_numbers_keep_their_exact_final_value():
    assert mr.fmt(35000, 35000, "$") == "$35,000" and mr.fmt(0.917, 0.917, "g/cm3") == "0.917 g/cm3" and mr.fmt(9, 9, "%") == "9%"


def test_music_is_original_deterministic_and_relaxed():
    a, b = ma.compose("DAAS-LUXURY", 6, "X-1"), ma.compose("DAAS-LUXURY", 6, "X-1")
    assert np.array_equal(a, b) and abs(a).max() <= .81 and max(ma.BPM.values()) <= 80 and set(ma.BPM) == set(mr.TH)


def test_policy_covers_all_channels_and_failure_falls_back(tmp_path):
    policy = json.loads(Path("omega-one/policy/motion_policy.json").read_text())
    assert set(policy["channels"]) == set(mr.TH) and policy["review_after"] == "2027-01-04"
    got = po._animated({"channel_key": "DAAS-TECH", "content_id": "X", "title": "t", "scenes": []}, tmp_path / "missing.wav", tmp_path, 1.0, [])
    assert got["status"] == "FELL_BACK_TO_STILL_STYLE"


def test_audible_music_is_not_noise_but_a_noisy_voice_or_silent_mix_still_fails(tmp_path, monkeypatch):
    from cimos_control import audio_qa, av_checks as ac
    clean = {"status": "PASS", "reasons": [], "metrics": {"no_audio": False}}
    monkeypatch.setattr(ac, "verify", lambda p: {"ok": True})
    monkeypatch.setattr(ac, "probe_output", lambda p: type("E", (), {"duration_seconds": 54.0})())
    monkeypatch.setattr(ac, "fast_final_av", lambda *a, **k: {"final_av_qa_status": "FINAL_AV_QA_PASS"})

    def verdict(voice, mix):
        monkeypatch.setattr(audio_qa, "analyze", lambda p: dict(voice if p.name == "voice.wav" else mix))
        return ac.run_checks(tmp_path / "video.mp4", narration=tmp_path / "voice.wav")["verdict"]
    beat = {"status": "FAIL", "reasons": ["SNR_DB=14.8"], "metrics": {"no_audio": False}}
    assert verdict(clean, beat) == "ELIGIBLE_FOR_EDITORIAL_REVIEW"
    assert verdict(beat, clean) == "FAIL_AUDIO_QA"
    assert verdict(clean, {"status": "FAIL", "reasons": [], "metrics": {"no_audio": True}}) == "FAIL_AUDIO_QA"
