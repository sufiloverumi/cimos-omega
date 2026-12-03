"""E4 preparation: experiment formats are opt-in per job and fail closed without the owner's policy entry."""
import copy
import json
from pathlib import Path

import pytest

from cimos_control import channel_registry as cr
from cimos_control import duration_profile as dp
from cimos_control import editorial_policy as ep
from cimos_control import job_spec as js
from cimos_control import narrate as nr
from cimos_control.final_av import final_av_gate

ROOT = Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / "omega-one/policy/editorial_policy_v2.json").read_text())
JOB = json.loads((ROOT / "omega-one/batch-30-2026-12-02/jobs/FAC-20261202-001.json").read_text())


def gate(d, **kw):
    return final_av_gate(fps=30, integrated_lufs=-14, clipping_fraction=0, black_frame_status="PASS", visual_motion_status="PASS",
                         caption_safe_zone="PASS", media_integrity_status="PASS", duration_seconds=d, width=1080, height=1920, **kw)


def short_job(words=90):
    j = copy.deepcopy(JOB); j["format"] = "short_30_45"; j["content_id"] = "FAC-20261299-901"
    j["script"] = " ".join(JOB["script"].split()[:words - 4] + ["Follow", "DAAS", "Facts", "now."])
    return j


def test_profiles_default_to_standard_and_unknown_fails():
    assert dp.profile_for({}).name == "standard" and dp.profile_for({"format": "short_30_45"}).max_s == 45.0
    with pytest.raises(dp.FormatUnknown):
        dp.profile_for({"format": "tiktok_9s"})
    assert dp.policy_allows({}, None) and not dp.policy_allows(POLICY, "short_30_45")
    assert dp.policy_allows({"allowed_formats": ["short_30_45"]}, "short_30_45")


def test_final_av_window_defaults_unchanged():
    assert gate(55) == "FINAL_AV_QA_PASS" and gate(38) == "FINAL_AV_QA_FAIL" and gate(61) == "FINAL_AV_QA_FAIL"
    assert gate(38, min_duration_s=30, max_duration_s=45) == "FINAL_AV_QA_PASS"
    assert gate(55, min_duration_s=30, max_duration_s=45) == "FINAL_AV_QA_FAIL"


def test_job_spec_uses_profile_word_bounds(monkeypatch):
    monkeypatch.chdir(ROOT)
    reg = cr.load_registry(Path("omega-one/recovery-2026-11-27/channels/six_channel_registry.json"))
    words = lambda p: [x for x in p if x.startswith("SCRIPT_WORDS") or x.startswith("FORMAT_")]  # noqa: E731
    assert words(js.validate_job(short_job(90), reg)) == []
    assert words(js.validate_job(short_job(120), reg)) == ["SCRIPT_WORDS 120 outside 78-100"]
    std = copy.deepcopy(short_job(90)); std.pop("format")
    assert words(js.validate_job(std, reg))[0].startswith("SCRIPT_WORDS 90 outside")       # standard bounds still apply
    assert js.to_produce_job(short_job(90))["format"] == "short_30_45" and "format" not in js.to_produce_job(JOB)
    assert words(js.validate_job(dict(short_job(90), format="x"), reg)) == ["FORMAT_UNKNOWN x", "SCRIPT_WORDS 90 outside 130-150"]


def test_narrate_word_override(tmp_path):
    wav = tmp_path / "v.wav"
    synth = lambda s, out, ch: out.write_bytes(b"RIFF")  # noqa: E731
    with pytest.raises(ValueError, match="SCRIPT_WORD_COUNT 90"):
        nr.narrate(short_job(90)["script"], wav, "DAAS-FACTS", synth=synth, check=lambda: [])
    assert nr.narrate(short_job(90)["script"], wav, "DAAS-FACTS", synth=synth, check=lambda: [], words=(78, 100))["words"] == 90


def test_editorial_blocks_short_format_until_owner_policy_allows_it(monkeypatch):
    monkeypatch.chdir(ROOT)
    j = short_job(90)
    r = ep.review(j, policy=POLICY, all_jobs=[j], evidence={}, produced={"duration_s": 38.2})
    assert any(b.startswith("FORMAT_NOT_AUTHORIZED_BY_POLICY") for b in r["blocking"])
    assert not any(b.startswith("DURATION_OUT_OF_GATE") for b in r["blocking"])                    # 38 s is inside its own profile
    allowed = dict(POLICY, allowed_formats=["short_30_45"])
    r2 = ep.review(j, policy=allowed, all_jobs=[j], evidence={}, produced={"duration_s": 38.2})
    assert not any(b.startswith("FORMAT_NOT_AUTHORIZED") for b in r2["blocking"])
    r3 = ep.review(j, policy=allowed, all_jobs=[j], evidence={}, produced={"duration_s": 55.0})
    assert "DURATION_OUT_OF_GATE 55.0" in r3["blocking"]
    std = ep.review(JOB, policy=POLICY, all_jobs=[JOB], evidence={}, produced={"duration_s": 38.2})
    assert "DURATION_OUT_OF_GATE 38.2" in std["blocking"]                                             # standard gate unchanged


def test_short_jobs_never_enter_a_batch_manifest():
    for m in ROOT.glob("omega-one/batch-*/batch_*_jobs_manifest.json"):
        assert "short_30_45" not in m.read_text(), m
