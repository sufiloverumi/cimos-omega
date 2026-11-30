import json
import shutil
import subprocess
from types import SimpleNamespace
from pathlib import Path
import pytest
from cimos_control import produce_one as po
from cimos_control.narrate import NarrationUnavailable, narrate, preflight, word_bounds

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")
SCRIPT = " ".join(["word"] * 140)


def tone_synth(script, out, channel):  # TEST-ONLY stand-in for Kokoro
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=52,volume='if(lt(mod(t\\,1.3)\\,1.0)\\,1\\,0)':eval=frame", "-af", "volume=0.6", "-ar", "44100", str(out)], check=True)


def job(**kw):
    j = {"content_id": "T-001", "channel_key": "DAAS-BUSINESS", "title": "t", "description": "d", "script": SCRIPT,
         "scenes": [{"text": f"Point {i}", "visual_intent": v} for i, v in enumerate(["business", "document", "money", "growth", "business", "document", "money"])]}
    j.update(kw); return j


def fake_deps(**kw):
    d = po.Deps(narrator=lambda s, w, c: narrate(s, w, c, synth=tone_synth, check=lambda: []),
                voice_qa=lambda p: SimpleNamespace(passed=True, duration_seconds=52.0), now=lambda: "2026-11-27T00:00:00Z",
                env={"R2_ACCOUNT_ID": "acct", "AWS_ACCESS_KEY_ID": "k", "AWS_SECRET_ACCESS_KEY": "s"})
    for k, v in kw.items():
        setattr(d, k, v)
    return d


def test_word_bounds_read_from_channel_config():
    assert word_bounds("DAAS-BUSINESS") == (130, 150)
    assert word_bounds("DAAS-LUXURY") == (130, 150)   # no config file exists for Luxury/Tech: defaults used


def test_script_length_enforced(tmp_path):
    with pytest.raises(ValueError, match="SCRIPT_WORD_COUNT"):
        narrate("too short", tmp_path / "v.wav", "DAAS-BUSINESS", synth=tone_synth, check=lambda: [])


def test_missing_kokoro_stops_with_exact_list_and_no_fallback_voice(tmp_path):
    called = []
    env = {"CIMOS_KOKORO_MODEL_PATH": str(tmp_path / "nope.onnx"), "CIMOS_KOKORO_VOICES_PATH": str(tmp_path / "nope.bin")}
    with pytest.raises(NarrationUnavailable) as e:
        narrate(SCRIPT, tmp_path / "v.wav", "DAAS-BUSINESS", synth=lambda *a: called.append(a), check=lambda: preflight(env))
    assert "CIMOS_KOKORO_MODEL_PATH" in str(e.value) and "CIMOS_KOKORO_VOICES_PATH" in str(e.value) and not called


@pytest.fixture(scope="module")
def produced(tmp_path_factory):
    base = tmp_path_factory.mktemp("run"); jp = base / "job.json"; jp.write_text(json.dumps(job()))
    res = po.produce(jp, base / "out", fake_deps())
    return base, res


def test_produce_ends_in_editorial_hold_never_approved(produced):
    base, res = produced
    rec = json.loads((base / "out" / "record.json").read_text())
    assert res["status"] == "HOLD_EDITORIAL_REVIEW" and rec["status"] == "HOLD_EDITORIAL_REVIEW"
    assert rec["editorial"] == {"approved": False} and rec["qa"]["verdict"] == "ELIGIBLE_FOR_EDITORIAL_REVIEW" and len(rec["sha256"]) == 64


def test_deliver_refused_before_approval(produced, tmp_path):
    d = tmp_path / "r"; shutil.copytree(produced[0] / "out", d)
    with pytest.raises(RuntimeError, match="DELIVERY_REQUIRES_APPROVAL"):
        po.deliver(d / "record.json", fake_deps(), execute=True)


def test_approval_needs_named_human_and_notes(produced, tmp_path):
    d = tmp_path / "r"; shutil.copytree(produced[0] / "out", d)
    for h, n in (("", "ok"), ("Name", " ")):
        with pytest.raises(ValueError):
            po.approve(d / "record.json", human=h, notes=n, deps=fake_deps())


def test_full_path_approve_dry_run_then_execute_and_idempotent(produced, tmp_path):
    d = tmp_path / "r"; shutil.copytree(produced[0] / "out", d); rp = d / "record.json"
    po.approve(rp, human="Owner", notes="watched full video", deps=fake_deps())
    assert po.deliver(rp, fake_deps())["status"] == "DRY_RUN"
    assert json.loads(rp.read_text())["status"] == "APPROVED_FOR_DELIVERY"
    cmds = []
    r = po.deliver(rp, fake_deps(aws=cmds.append, opener=lambda u: (d / "video.mp4").read_bytes()), execute=True)
    assert r["status"] == "DELIVERED" and len(cmds) == 2 and "/cimos/recovery/DAAS-BUSINESS/T-001/" in r["media_url"]
    assert po.deliver(rp, fake_deps(aws=cmds.append), execute=True)["status"] == "ALREADY_DELIVERED" and len(cmds) == 2


def test_readback_mismatch_blocks_delivered_status(produced, tmp_path):
    d = tmp_path / "r"; shutil.copytree(produced[0] / "out", d); rp = d / "record.json"
    po.approve(rp, human="Owner", notes="ok", deps=fake_deps())
    with pytest.raises(RuntimeError, match="R2_READBACK_MISMATCH"):
        po.deliver(rp, fake_deps(aws=lambda c: None, opener=lambda u: b"<html>"), execute=True)
    assert json.loads(rp.read_text())["status"] == "APPROVED_FOR_DELIVERY"


def test_video_changed_after_qa_is_refused(produced, tmp_path):
    d = tmp_path / "r"; shutil.copytree(produced[0] / "out", d); rp = d / "record.json"
    (d / "video.mp4").write_bytes(b"tampered")
    with pytest.raises(RuntimeError, match="VIDEO_CHANGED_SINCE_QA"):
        po.approve(rp, human="Owner", notes="ok", deps=fake_deps())


def test_execute_needs_credentials_before_any_upload(produced, tmp_path):
    d = tmp_path / "r"; shutil.copytree(produced[0] / "out", d); rp = d / "record.json"
    po.approve(rp, human="Owner", notes="ok", deps=fake_deps()); cmds = []
    with pytest.raises(RuntimeError, match="DELIVERY_ENV_MISSING"):
        po.deliver(rp, fake_deps(aws=cmds.append, env={}), execute=True)
    assert cmds == []


def test_produce_is_idempotent_and_validates_job(produced, tmp_path):
    jp = produced[0] / "job.json"
    assert po.produce(jp, produced[0] / "out", fake_deps())["status"] == "ALREADY_PRODUCED"
    bad = tmp_path / "bad.json"; bad.write_text(json.dumps(job(channel_key="DAAS-SIDE-HUSTLES")))
    with pytest.raises(ValueError, match="JOB_UNKNOWN_CHANNEL"):
        po.produce(bad, tmp_path / "o", fake_deps())


def test_voice_qa_failure_stops_before_render(tmp_path):
    jp = tmp_path / "j.json"; jp.write_text(json.dumps(job()))
    res = po.produce(jp, tmp_path / "o", fake_deps(voice_qa=lambda p: SimpleNamespace(passed=False, duration_seconds=1.0)))
    assert res["status"] == "STOPPED_FAILED" and not (tmp_path / "o" / "video.mp4").exists()


# --- one bounded Kokoro re-narration when the first take misses the 50-59 s window -------------------------------
def _speed_case(tmp_path, durations, monkeypatch):
    import dataclasses, json, os
    from cimos_control import produce_one as po2
    calls = []
    def narrator(script, wav, key):
        calls.append(float(os.environ.get("CIMOS_KOKORO_SPEED", "0.92"))); wav.write_bytes(b"x"); return {"source": "kokoro"}
    seq = iter(durations)
    def vqa(w):
        return type("V", (), {"passed": True, "duration_seconds": next(seq)})()
    d = dataclasses.replace(po2.Deps(), narrator=narrator, voice_qa=vqa)
    job = tmp_path / "j.json"
    j = json.loads(Path("omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json").read_text())
    job.write_text(json.dumps(j))
    monkeypatch.delenv("CIMOS_KOKORO_SPEED", raising=False)
    out = po2.produce(job, tmp_path / "o", d)
    ck = json.loads((tmp_path / "o" / "checkpoint.json").read_text())
    return calls, ck, os.environ.get("CIMOS_KOKORO_SPEED")


def test_long_first_take_is_renarrated_faster_once(tmp_path, monkeypatch):
    calls, ck, env = _speed_case(tmp_path, [62.0, 55.0], monkeypatch)
    assert calls[0] == 0.92 and calls[1] == round(0.92 * 62 / 54.5, 3) and len(calls) == 2
    assert ck["steps"]["narrate"]["data"]["speed_adjusted"]["first_duration_s"] == 62.0 and env is None   # env restored


def test_speed_is_clamped_and_still_fails_closed(tmp_path, monkeypatch):
    calls, ck, _ = _speed_case(tmp_path, [80.0, 70.0], monkeypatch)
    assert calls[1] == 1.10 and ck["steps"]["narrate"]["status"] == "FAILED" and "OUTSIDE_50_59" in ck["steps"]["narrate"]["error"]


def test_in_range_first_take_is_not_renarrated(tmp_path, monkeypatch):
    calls, ck, _ = _speed_case(tmp_path, [54.0], monkeypatch)
    assert calls == [0.92] and "speed_adjusted" not in ck["steps"]["narrate"]["data"]
