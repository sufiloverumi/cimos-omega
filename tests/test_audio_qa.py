import subprocess

import numpy as np
import pytest

from cimos_control import audio_qa as aq

SR = aq.SR


def tone(s, f=220.0, amp=0.3):
    t = np.arange(int(s * SR)) / SR
    # amplitude-modulated tone ~ syllable rhythm, never fully silent inside a "word"
    return (amp * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t))).astype(np.float32)


def sil(s, noise=0.0):
    n = int(s * SR)
    return (np.random.default_rng(0).normal(0, noise, n) if noise else np.zeros(n)).astype(np.float32)


def narration(lead=0.2, tail=0.3, gap=0.3, words=40, noise=0.0):
    parts = [sil(lead, noise)]
    for _ in range(words):
        parts += [tone(1.0), sil(gap, noise)]
    parts[-1] = sil(tail, noise)
    return np.concatenate(parts)


def test_clean_narration_passes():
    m = aq.measure(narration())
    g = aq.grade(m)
    assert g["status"] == "PASS", (m, g)
    assert m["leading_silence_s"] == pytest.approx(0.2, abs=0.04)
    assert m["trailing_silence_s"] == pytest.approx(0.3, abs=0.04)
    assert m["longest_gap_s"] == pytest.approx(0.3, abs=0.04)


@pytest.mark.parametrize("kw,reason", [
    ({"lead": 1.6}, "LEADING_SILENCE_S"),
    ({"tail": 3.2}, "TRAILING_SILENCE_S"),
    ({"gap": 0.9, "words": 20}, "SPEECH_RATIO"),
])
def test_defects_fail(kw, reason):
    g = aq.grade(aq.measure(narration(**kw)))
    assert g["status"] == "FAIL" and any(r.startswith(reason) for r in g["reasons"]), g


def test_single_abnormal_internal_gap_fails():
    x = np.concatenate([narration(tail=0.0, words=20), sil(2.6), narration(lead=0.0, words=20)])
    m = aq.measure(x)
    assert m["longest_gap_s"] == pytest.approx(2.6, abs=0.06)
    assert aq.grade(m)["status"] == "FAIL"


def test_noisy_floor_fails_clarity_proxy():
    m = aq.measure(narration(noise=0.05))
    g = aq.grade(m)
    assert m["snr_db"] < 15 and g["status"] == "FAIL", m


def test_silent_track_fails():
    assert aq.grade(aq.measure(sil(30)))["status"] == "FAIL"


def test_analyze_decodes_a_real_file(tmp_path):
    wav = tmp_path / "n.wav"
    pcm = (narration(words=10) * 32767).astype(np.int16).tobytes()
    raw = tmp_path / "n.raw"; raw.write_bytes(pcm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", str(raw), str(wav)], check=True)
    out = aq.analyze(wav)
    assert out["status"] == "PASS" and out["metrics"]["duration_s"] == pytest.approx(13.2, abs=0.1)
