import json
import shutil
import subprocess
from pathlib import Path
import pytest
from cimos_control import media_optimize as mo

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg missing")


def make(path: Path, *, total: float, voice_until: float, motion_until: float):
    """Small synthetic Short: pulsing 'narration' tone until voice_until, moving video until motion_until, then silence/frozen frame."""
    vf = f"testsrc2=size=216x384:rate=30:duration={motion_until}[m];[m]tpad=stop_mode=clone:stop_duration={total - motion_until}[v]"
    af = f"aevalsrc='0.4*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*1.5*t))*lt(t,{voice_until})':s=24000:d={total}[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)], check=True)


def test_dead_air_tail_is_cut_only_when_silent_and_frozen(tmp_path):
    src = tmp_path / "in.mp4"; make(src, total=62, voice_until=55, motion_until=55)
    r = mo.optimize(src, tmp_path / "o")
    assert r["decision"]["method"] == "DEAD_AIR_TAIL" and r["status"].startswith("OPTIMIZED") and r["problems"] == []
    assert 55.5 < r["after"]["duration"] < 57 and not r["input_modified"]


def test_end_card_with_motion_is_not_trimmed_it_is_retimed_uniformly(tmp_path):
    src = tmp_path / "in.mp4"; make(src, total=62, voice_until=55, motion_until=62)      # silent but still moving = possible end card
    r = mo.optimize(src, tmp_path / "o")
    assert r["decision"]["method"] == "UNIFORM_RETIME" and r["problems"] == []
    assert abs(r["after"]["duration"] - mo.TARGET) < 0.3
    assert abs(r["after"]["speech_seconds"] - r["analysis"]["speech_seconds"] / r["decision"]["factor"]) < 0.03 * r["analysis"]["speech_seconds"]


def test_narration_running_to_the_end_is_retimed_not_cut(tmp_path):
    src = tmp_path / "in.mp4"; make(src, total=62, voice_until=61.8, motion_until=62)
    r = mo.optimize(src, tmp_path / "o"); assert r["decision"]["method"] == "UNIFORM_RETIME" and r["problems"] == []


def test_too_long_needs_human_and_inside_gate_is_untouched(tmp_path):
    long_ = tmp_path / "long.mp4"; make(long_, total=70, voice_until=70, motion_until=70)
    r = mo.optimize(long_, tmp_path / "o"); assert r["status"] == "REFUSED" and "EXCEEDS" in r["decision"]["reason"] and not (tmp_path / "o").exists()
    ok = tmp_path / "ok.mp4"; make(ok, total=55, voice_until=54, motion_until=55)
    assert mo.optimize(ok, tmp_path / "o2")["decision"]["reason"] == "ALREADY_INSIDE_GATE"


def test_original_is_byte_identical_and_output_is_a_new_file_never_overwritten(tmp_path):
    src = tmp_path / "in.mp4"; make(src, total=62, voice_until=61.8, motion_until=62); before = mo.sha256_file(src)
    r = mo.optimize(src, tmp_path / "o")
    assert mo.sha256_file(src) == before and r["output"] != str(src) and r["output_sha256"] != before
    with pytest.raises(FileExistsError):
        mo.optimize(src, tmp_path / "o")


def test_verify_flags_changed_narration_and_out_of_gate():
    b = {"duration": 62, "video_duration": 62, "audio_duration": 62, "width": 1080, "height": 1920, "speech_seconds": 58.0}
    a = {**b, "duration": 61, "speech_seconds": 40.0}
    bad = mo.verify(b, a, {"method": "UNIFORM_RETIME", "factor": 1.04})
    assert any("DURATION_OUTSIDE_GATE" in x for x in bad) and any("NARRATION_TOTAL_CHANGED" in x for x in bad)
