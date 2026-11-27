import shutil
import subprocess
from pathlib import Path
import pytest
from cimos_control import scene_timing as st

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg missing")
WORDS = [12, 25, 9, 30, 14, 18, 10, 22]          # uneven sentences
SEC_PER_WORD, GAP = 0.3, 0.35


def script():
    return " ".join(" ".join(["word"] * (w - 1) + ["end."]) for w in WORDS)


def make_voice(path: Path):
    ins, parts = [], []
    for i, w in enumerate(WORDS):
        ins += ["-f", "lavfi", "-t", f"{w * SEC_PER_WORD}", "-i", "sine=frequency=200:sample_rate=24000"]
        parts.append(f"[{2 * i}:a]")
        if i < len(WORDS) - 1:
            ins += ["-f", "lavfi", "-t", f"{GAP}", "-i", "anullsrc=r=24000:cl=mono"]
            parts.append(f"[{2 * i + 1}:a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[a]", "-map", "[a]", str(path)], check=True)


def truth_boundaries(groups):
    """true sentence-gap midpoints for the scene partition (cumulative words -> time)."""
    t, mids, acc, gi, cum = 0.0, [], 0, 0, 0
    bounds = []
    for g in groups[:-1]:
        cum += g; bounds.append(cum)
    words_done = 0
    for i, w in enumerate(WORDS):
        t += w * SEC_PER_WORD; words_done += w
        if words_done in bounds:
            mids.append(t + GAP / 2)
        t += GAP
    return mids


def test_group_words_is_contiguous_balanced_and_handles_few_sentences():
    g = st.group_words(WORDS, 7); assert sum(g) == sum(WORDS) and len(g) == 7 and min(g) > 0
    assert sum(st.group_words([40, 60], 7)) == 100 and len(st.group_words([40, 60], 7)) == 7


def test_aligned_boundaries_beat_equal_split_and_land_on_real_pauses(tmp_path):
    wav = tmp_path / "v.wav"; make_voice(wav)
    total = sum(w * SEC_PER_WORD for w in WORDS) + GAP * (len(WORDS) - 1)
    durs = st.scene_durations(script(), 7, wav, total)
    assert len(durs) == 7 and abs(sum(durs) - total) < 0.01 and min(durs) >= st.MIN_SCENE
    truth = truth_boundaries(st.group_words(WORDS, 7))
    aligned_edges = [sum(durs[:i + 1]) for i in range(6)]
    equal_edges = [total * (i + 1) / 7 for i in range(6)]
    err_aligned = max(abs(a - b) for a, b in zip(aligned_edges, truth))
    err_equal = max(abs(a - b) for a, b in zip(equal_edges, truth))
    assert err_aligned < 0.2 and err_equal > 1.0, (err_aligned, err_equal)


def test_scene_shorter_than_minimum_falls_back_to_proportional(tmp_path):
    wav = tmp_path / "v.wav"; make_voice(wav)
    d = st.scene_durations(script(), 7, wav, 14.0)       # absurdly short audio: scenes would be < MIN_SCENE
    assert abs(sum(d) - 14.0) < 0.01


def test_render_uses_given_durations_and_rejects_bad_ones(tmp_path):
    from cimos_control import fallback_render as fr
    wav = tmp_path / "v.wav"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=180:duration=14", "-ar", "24000", str(wav)], check=True)
    sc = [{"text": f"scene {i}", "visual_intent": "data chart"} for i in range(7)]
    with pytest.raises(ValueError, match="DURATIONS"):
        fr.render(sc, wav, tmp_path / "o.mp4", channel_key="DAAS-FACTS", work=tmp_path / "w", durations=[1, 2, 3])
    with pytest.raises(ValueError, match="MOTION"):
        fr.render(sc, wav, tmp_path / "o.mp4", channel_key="DAAS-FACTS", work=tmp_path / "w", motion="spin")
    r = fr.render(sc, wav, tmp_path / "o.mp4", channel_key="DAAS-FACTS", work=tmp_path / "w", durations=[1, 1, 1, 1, 2, 3, 5], motion="pan")
    assert r["scene_seconds"] == [1, 1, 1, 1, 2, 3, 5] and r["motion"] == "pan" and (tmp_path / "o.mp4").stat().st_size > 1000
