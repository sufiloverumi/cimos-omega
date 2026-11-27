import shutil
import socket
import subprocess
import urllib.error
import pytest
from cimos_control.media_fetch import fetch_asset

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")


@pytest.fixture
def good(tmp_path):
    p = tmp_path / "src_good.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=red:s=1080x1920:r=30:d=1", "-f", "lavfi",
                    "-i", "sine=d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(p)], check=True)
    return p.read_bytes()


def dns_fail(url):
    raise urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))


def test_local_inbox_retrieves_and_verifies(tmp_path, good):
    inbox = tmp_path / "inbox" / "sub"; inbox.mkdir(parents=True)
    (inbox / "a.mp4").write_bytes(good)
    r = fetch_asset("a.mp4", [{"kind": "local", "location": str(tmp_path / "inbox")}], tmp_path / "out")
    assert r["status"] == "RETRIEVED" and (tmp_path / "out" / "a.mp4").exists() and len(r["sha256"]) == 64


def test_dns_failure_trips_breaker_and_skips_same_host(tmp_path, good):
    calls = []
    def opener(url):
        calls.append(url); return dns_fail(url)
    cands = [{"kind": "url", "location": "https://dead.example/a.mp4"}, {"kind": "url", "location": "https://dead.example/b.mp4"},
             {"kind": "url", "location": "https://ok.example/a.mp4"}]
    def op2(url):
        if "dead" in url:
            calls.append(url); return dns_fail(url)
        return good
    r = fetch_asset("a.mp4", cands, tmp_path, opener=op2)
    assert r["status"] == "RETRIEVED" and len([c for c in calls if "dead" in c]) == 1
    assert r["attempts"][1]["result"] == "SKIPPED_DEAD_HOST"


def test_dead_host_set_persists_across_assets(tmp_path, good):
    dead, calls = set(), []
    def opener(url):
        calls.append(url); return dns_fail(url)
    c = [{"kind": "url", "location": "https://dead.example/x.mp4"}]
    fetch_asset("a.mp4", c, tmp_path, opener=opener, dead_hosts=dead)
    fetch_asset("b.mp4", c, tmp_path, opener=opener, dead_hosts=dead)
    assert len(calls) == 1 and dead == {"dead.example"}


def test_html_error_page_rejected_and_not_kept(tmp_path):
    r = fetch_asset("a.mp4", [{"kind": "url", "location": "https://x.example/a.mp4"}], tmp_path, opener=lambda u: b"<html>Access denied</html>")
    assert r["status"] == "NOT_RETRIEVED" and "REJECTED" in r["attempts"][0]["result"]
    assert list(tmp_path.glob("a.mp4*")) == []


def test_http_error_falls_through_to_next_source(tmp_path, good):
    def op(url):
        if "bad" in url:
            raise urllib.error.HTTPError(url, 403, "forbidden", {}, None)
        return good
    r = fetch_asset("a.mp4", [{"kind": "url", "location": "https://bad.example/a.mp4"}, {"kind": "url", "location": "https://ok.example/a.mp4"}], tmp_path, opener=op)
    assert r["status"] == "RETRIEVED" and r["attempts"][0]["result"].startswith("FETCH_FAILED")


def test_duplicate_content_second_file_rejected(tmp_path, good):
    seen = {}
    c = [{"kind": "url", "location": "https://ok.example/x.mp4"}]
    assert fetch_asset("a.mp4", c, tmp_path, opener=lambda u: good, known_hashes=seen)["status"] == "RETRIEVED"
    r = fetch_asset("b.mp4", c, tmp_path, opener=lambda u: good, known_hashes=seen)
    assert r["status"] == "NOT_RETRIEVED" and r["attempts"][0]["result"] == "DUPLICATE_OF a.mp4"


def test_unsupported_scheme_refused(tmp_path):
    r = fetch_asset("a.mp4", [{"kind": "url", "location": "file:///etc/passwd"}], tmp_path, opener=lambda u: b"x")
    assert r["attempts"][0]["result"] == "UNSUPPORTED_URL"
