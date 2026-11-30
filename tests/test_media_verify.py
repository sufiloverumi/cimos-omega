import shutil
import subprocess
import pytest
from cimos_control.media_verify import verify, verify_many

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")


def make(path, size="1080x1920", rate=30, vcodec="libx264", audio=True, extra=()):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=blue:s={size}:r={rate}:d=1"]
    if audio:
        cmd += ["-f", "lavfi", "-i", "sine=frequency=440:d=1"]
    cmd += ["-c:v", vcodec, "-pix_fmt", "yuv420p", *extra]
    if audio:
        cmd += ["-c:a", "aac", "-shortest"]
    subprocess.run(cmd + [str(path)], check=True)


def test_valid_video_passes(tmp_path):
    p = tmp_path / "a.mp4"; make(p)
    r = verify(p)
    assert r["ok"] and r["problems"] == [] and len(r["sha256"]) == 64


def test_wrong_resolution_fails(tmp_path):
    p = tmp_path / "a.mp4"; make(p, size="640x360")
    assert any(x.startswith("WIDTH_MISMATCH") for x in verify(p)["problems"])


def test_wrong_fps_fails(tmp_path):
    p = tmp_path / "a.mp4"; make(p, rate=24)
    assert any(x.startswith("FPS_MISMATCH") for x in verify(p)["problems"])


def test_no_audio_fails(tmp_path):
    p = tmp_path / "a.mp4"; make(p, audio=False)
    assert "NO_AUDIO_STREAM" in verify(p)["problems"]


def test_html_error_page_saved_as_mp4_fails(tmp_path):
    p = tmp_path / "a.mp4"; p.write_text("<html>403</html>")
    r = verify(p)
    assert not r["ok"] and r["problems"][0].startswith("NOT_A_VALID_MEDIA_FILE")


def test_empty_and_missing_fail(tmp_path):
    e = tmp_path / "e.mp4"; e.write_bytes(b"")
    assert verify(e)["problems"] == ["EMPTY_OR_MISSING"]
    assert verify(tmp_path / "none.mp4")["problems"] == ["EMPTY_OR_MISSING"]


def test_duplicate_content_detected(tmp_path):
    a = tmp_path / "a.mp4"; make(a)
    b = tmp_path / "b.mp4"; b.write_bytes(a.read_bytes())
    r = verify_many([a, b])
    assert r[0]["ok"] and not r[1]["ok"] and r[1]["problems"][-1] == "DUPLICATE_OF a.mp4"
