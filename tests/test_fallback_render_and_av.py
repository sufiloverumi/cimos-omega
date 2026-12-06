import shutil
import subprocess
import pytest
from cimos_control.av_checks import run_checks
from cimos_control.fallback_render import render
from cimos_control.media_verify import verify

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")
SCENES = [{"text": "Why an LLC may save tax", "visual_intent": "business"}, {"text": "Check your state rules first", "visual_intent": "document"}]


def tone(path, secs):  # TEST-ONLY stand-in for an approved narration file
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=f=220:d={secs},volume='if(lt(mod(t\\,1.3)\\,1.0)\\,1\\,0)':eval=frame", "-af", "volume=0.6", "-ar", "44100", str(path)], check=True)


def test_render_conforms_to_spec_and_is_hold(tmp_path):
    v = tmp_path / "v.wav"; tone(v, 6)
    r = render(SCENES, v, tmp_path / "o.mp4", channel_key="DAAS-BUSINESS", work=tmp_path / "w")
    assert r["status"] == "HOLD_EDITORIAL_REVIEW_REQUIRED"
    assert verify(tmp_path / "o.mp4")["ok"]


def test_short_clip_fails_production_duration_gate(tmp_path):
    v = tmp_path / "v.wav"; tone(v, 6)
    render(SCENES, v, tmp_path / "o.mp4", channel_key="DAAS-BUSINESS", work=tmp_path / "w")
    res = run_checks(tmp_path / "o.mp4")
    assert res["technical"]["ok"] and res["verdict"] == "FAIL_FINAL_AV"
    assert res["final_av"]["visual_motion_status"] == "PASS" and res["final_av"]["black_frame_status"] == "PASS"


def test_missing_voice_refused_not_synthesized(tmp_path):
    with pytest.raises(FileNotFoundError):
        render(SCENES, tmp_path / "none.wav", tmp_path / "o.mp4", channel_key="DAAS-BUSINESS", work=tmp_path / "w")


def test_no_scenes_refused(tmp_path):
    with pytest.raises(ValueError):
        render([], tmp_path / "v.wav", tmp_path / "o.mp4", channel_key="DAAS-BUSINESS", work=tmp_path)


def test_silent_video_fails_checks(tmp_path):
    p = tmp_path / "s.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=blue:s=1080x1920:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)], check=True)
    assert run_checks(p)["verdict"] == "FAIL_TECHNICAL"


def _clip(path, vf="", secs=3, audio="sine=f=220:d=3,volume=0.6"):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=1080x1920:r=30:d={secs}", "-f", "lavfi", "-i", audio]
    if vf:
        cmd += ["-vf", vf]
    subprocess.run(cmd + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)


@pytest.mark.parametrize("name,kw", [("moving", {}), ("black", {"vf": "drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill"}),
                                     ("loud", {"audio": "sine=f=220:d=3,volume=8"}), ("frozen", {"vf": "loop=loop=-1:size=1:start=0"})])
def test_fast_scan_matches_existing_gate_exactly(tmp_path, name, kw):
    p = tmp_path / f"{name}.mp4"; _clip(p, **kw)
    a, b = run_checks(p, fast=True), run_checks(p, fast=False)
    assert a["final_av"] == b["final_av"] and a["verdict"] == b["verdict"]


# --- captions are composited after the motion: zoom/pan can no longer push them off-frame (found in a 2026-11-30 render) ---
def test_caption_stays_fixed_while_background_zooms(tmp_path):
    import numpy as np
    from PIL import Image
    from cimos_control import fallback_render as fr
    voice = tmp_path / "v.wav"; tone(voice, 4)
    out = tmp_path / "cap.mp4"
    r = fr.render([{"text": "Real return: about 2%", "visual_intent": "chart"}, {"text": "Second", "visual_intent": "network"}],
                  voice, out, channel_key="DAAS-FINANCE", work=tmp_path / "w")
    assert r["caption_safe_zone"] == "PASS"
    crops = []
    for t in (0.1, 1.8):   # start and end of scene 0: the zoom has moved the background by then
        png = tmp_path / f"f{t}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(out), "-frames:v", "1", str(png)], check=True)
        crops.append(np.asarray(Image.open(png).convert("L").crop((120, 905, 960, 1000)), dtype=float))
    assert np.abs(crops[0] - crops[1]).mean() < 6.0   # caption band unchanged (only codec noise)


def test_caption_safe_zone_is_measured_not_assumed(tmp_path):
    from cimos_control import fallback_render as fr
    assert fr._caption(tmp_path / "ok.png", "Real return: about 2%") is True
    assert fr._caption(tmp_path / "bad.png", "Supercalifragilisticexpialidocious-unbreakable-token") is False


def test_overhanging_first_glyph_stays_in_safe_zone(tmp_path):
    """Regression (run 47591563487, TEC-20261204-002 FAILED_QA): 'Juice jacking: real risk or rare?' wrapped by advance
    width; the leading 'J' overhangs left, so its glyph box sat at x=87.95 < SAFE_X=90 and the safe-zone check failed."""
    from cimos_control import fallback_render as fr
    from cimos_control import scene_diagrams as sd
    assert fr._caption(tmp_path / "j.png", "Juice jacking: real risk or rare?", sd.CAPTION_TOP) is True
    assert fr._caption(tmp_path / "j2.png", "Juice jacking: real risk or rare?") is True


def test_every_committed_scene_caption_fits_the_safe_zone(tmp_path):
    import glob
    import json
    from cimos_control import fallback_render as fr
    from cimos_control import scene_diagrams as sd
    bad = []
    for f in sorted(glob.glob("omega-one/batch-*/jobs/*.json")):
        j = json.load(open(f))
        for s in j.get("scenes", []):
            top = sd.CAPTION_TOP if s.get("visual") else None
            if not fr._caption(tmp_path / "c.png", s["text"], top):
                bad.append((f, s["text"]))
    assert not bad, bad
