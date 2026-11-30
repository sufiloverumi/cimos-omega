import copy
import json
import shutil
import subprocess
from pathlib import Path
import pytest
from cimos_control import av_checks as ac

EXC_PATH = Path("omega-one/recovery-2026-11-27/policy/duration_exception_62s.json")
pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg missing")


def make(path: Path, dur: float, amp: float = 0.25):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size=1080x1920:rate=30:duration={dur}", "-f", "lavfi", "-i",
                    f"sine=frequency=220:sample_rate=44100:duration={dur},volume='if(lt(mod(t\\,1.3)\\,1.0)\\,1\\,0)':eval=frame", "-af", f"volume={amp / 0.125}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "38", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(path)], check=True)


@pytest.fixture(scope="module")
def v62(tmp_path_factory):
    p = tmp_path_factory.mktemp("v") / "x_v2.mp4"; make(p, 62.0); return p


def approved(path, **kw):
    d = ac._digests(path)
    e = {"schema": 1, "scope": "DURATION_ONLY", "max_duration_s": 62.5, "expires": "2026-12-31", "approved_by": "Owner", "approved_at": "2026-11-27",
         "applies_to": [{"md5": d["md5"]}]}
    e.update(kw); return e


def test_shipped_exception_is_inactive_until_owner_approves_and_lists_the_seven_v2_md5s():
    e = json.loads(EXC_PATH.read_text())
    assert e["scope"] == "DURATION_ONLY" and e["approved_by"] == "" and e["approved_at"] == "" and len(e["applies_to"]) == 7
    m = json.loads(Path("omega-one/recovery-2026-11-27/drive_media_candidates_2026-11-27.json").read_text())
    assert {x["md5"] for x in e["applies_to"]} == {a["drive_v2"]["md5"] for a in m["assets"]}
    assert not any("original" in x["filename"] for x in e["applies_to"]) and all(x["filename"].endswith("_v2.mp4") for x in e["applies_to"])


def test_without_exception_62s_fails_the_gate_unchanged(v62):
    r = ac.run_checks(v62); assert r["verdict"] == "FAIL_FINAL_AV" and "duration_exception" not in r


def test_unapproved_exception_does_not_apply(v62):
    r = ac.run_checks(v62, duration_exception=approved(v62, approved_by="", approved_at=""), today="2026-11-28")
    assert r["verdict"] == "FAIL_FINAL_AV" and "EXCEPTION_NOT_APPROVED_BY_OWNER" in r["duration_exception"]["problems"]


def test_approved_exception_makes_only_this_file_eligible_for_editorial_review(v62):
    r = ac.run_checks(v62, duration_exception=approved(v62), today="2026-11-28")
    assert r["verdict"] == ac.EXC_VERDICT and r["duration_exception"]["applied"] and r["final_av"]["final_av_qa_status"] == "FINAL_AV_QA_FAIL"   # raw gate result is preserved


def test_unlisted_file_expired_scope_and_range_are_refused(v62):
    other = approved(v62); other["applies_to"] = [{"md5": "0" * 32}]
    assert "FILE_NOT_LISTED_IN_EXCEPTION" in ac.run_checks(v62, duration_exception=other, today="2026-11-28")["duration_exception"]["problems"]
    assert "EXCEPTION_EXPIRED" in ac.run_checks(v62, duration_exception=approved(v62), today="2027-01-01")["duration_exception"]["problems"]
    assert "EXCEPTION_SCOPE_NOT_DURATION_ONLY" in ac.run_checks(v62, duration_exception=approved(v62, scope="ANY"), today="2026-11-28")["duration_exception"]["problems"]
    assert any("NOT_IN_EXCEPTION_RANGE" in x for x in ac.run_checks(v62, duration_exception=approved(v62, max_duration_s=61.0), today="2026-11-28")["duration_exception"]["problems"])


def test_exception_never_rescues_another_failing_component(tmp_path):
    quiet = tmp_path / "quiet.mp4"; make(quiet, 62.0, amp=0.0005)          # far below -24 LUFS
    r = ac.run_checks(quiet, duration_exception=approved(quiet), today="2026-11-28")
    assert r["verdict"] == "FAIL_FINAL_AV" and r["duration_exception"]["only_duration_failed"] is False


def test_file_inside_gate_is_unaffected_by_exception(tmp_path):
    ok = tmp_path / "ok.mp4"; make(ok, 55.0)
    r = ac.run_checks(ok, duration_exception=approved(ok), today="2026-11-28"); assert r["verdict"] == "ELIGIBLE_FOR_EDITORIAL_REVIEW" and "duration_exception" not in r
