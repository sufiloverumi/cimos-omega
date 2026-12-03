"""editorial-v1: the automated editorial gate must pass clean content, catch defects, and never act without owner authorization."""
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cimos_control import content_dedupe as cd  # noqa: E402
from cimos_control import editorial_policy as ep  # noqa: E402
from cimos_control import ops_request as o  # noqa: E402

POLICY = json.loads((ROOT / "omega-one/policy/editorial_policy_v1.json").read_text())
EVIDENCE = json.loads((ROOT / "omega-one/policy/editorial_evidence.json").read_text())


@pytest.fixture(scope="module")
def jobs():
    import os
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        return cd.load_jobs()
    finally:
        os.chdir(cwd)


def by(jobs, cid):
    return json.loads(json.dumps(next(j for j in jobs if j["content_id"] == cid)))


def run(job, jobs, **kw):
    return ep.review(job, policy=kw.pop("policy", POLICY), all_jobs=jobs, evidence=EVIDENCE, legacy="intelligence" not in job, **kw)


def test_current_batch_baseline(jobs):
    res = ep.review_all(jobs, {}, POLICY, EVIDENCE)
    experiments = {j["content_id"] for j in jobs if j.get("format")}            # E4 pilot: fail-closed until the owner's policy allows it
    assert experiments and all(r["blocking"] == [f"FORMAT_NOT_AUTHORIZED_BY_POLICY {j['format']}"]
                               for r in res for j in jobs if r["content_id"] == j["content_id"] and j["content_id"] in experiments)
    esc = {r["content_id"] for r in res if r["decision"] == "ESCALATE"} - experiments
    assert esc <= {"MON-20261120-003", "FAC-20261128-001"}, esc      # known, genuine findings only
    assert sum(r["decision"] == "AUTO_PASS" for r in res) >= 40


def test_false_figure_in_finance_escalates(jobs):
    j = by(jobs, "FIN-20261201-001")
    j["script"] = j["script"].replace("two hundred eight thousand", "two hundred ninety thousand")
    r = run(j, jobs)
    assert r["decision"] == "ESCALATE" and any("FIGURE_UNVERIFIED" in b for b in r["blocking"])


def test_evidence_arithmetic_is_rerun_not_trusted():
    with pytest.raises(ValueError):
        ep.figure_coverage({"script": "x", "sources": []}, {"computed": [{"expr": "600/6", "states": 120}]})
    with pytest.raises(ValueError):
        ep.safe_eval("__import__('os').system('id')")


def test_prohibited_finance_language_and_missing_disclaimer(jobs):
    j = by(jobs, "FIN-20261201-003")
    j["script"] = j["script"].replace("This is education, not advice.", "It is a guaranteed return.")
    r = run(j, jobs)
    assert "FIN_SCRIPT_DISCLAIMER_MISSING" in r["blocking"] and any(b.startswith("FINANCE_PROHIBITED") for b in r["blocking"])


def test_wrong_channel_cta_and_identity(jobs):
    j = by(jobs, "FAC-20261201-003")
    j["script"] = j["script"].replace("Follow DAAS Facts", "Follow DAAS Tech")
    j["channel_key"] = "DAAS-FACTS"
    r = run(j, jobs)
    assert r["decision"] == "ESCALATE" and any("CTA" in b or "OTHER_CHANNEL" in b for b in r["blocking"])


def test_script_changed_after_render_escalates(jobs):
    j = by(jobs, "TEC-20261201-001")
    r = run(j, jobs, produced={"script_sha256": "0" * 64, "duration_s": 55.0, "media_sha256": "a" * 64})
    assert any(b.startswith("RENDER_SCRIPT_HASH_MISMATCH") for b in r["blocking"])


def test_media_record_qa_and_audio_warn_rules(jobs):
    j = by(jobs, "FAC-20261201-002")
    prod = {"duration_s": 55.0, "media_sha256": "m" * 64}
    good = {"sha256": "m" * 64, "qa": {"verdict": "ELIGIBLE_FOR_EDITORIAL_REVIEW", "audio_qa": {"status": "WARN", "warnings": ["TRAILING_SILENCE_S=1.2"]}}}
    assert run(j, jobs, produced=prod, record=good)["decision"] == "AUTO_PASS"
    bad = {"sha256": "m" * 64, "qa": {"verdict": "ELIGIBLE_FOR_EDITORIAL_REVIEW", "audio_qa": {"status": "WARN", "warnings": ["SNR_DB=9"]}}}
    assert run(j, jobs, produced=prod, record=bad)["decision"] == "ESCALATE"


def test_tier_outside_authorized_scope_escalates(jobs):
    r = run(by(jobs, "MON-20261201-003"), jobs, policy=dict(POLICY, auto_pass_tiers=["A", "B"]))
    assert r["decision"] == "ESCALATE" and "TIER_C_OUTSIDE_AUTHORIZED_SCOPE" in r["blocking"]


def test_auto_correct_repairs_metadata_only_before_render(jobs):
    j = by(jobs, "MON-20261201-002")
    j["description"] = j["description"].replace("Education only.", "").strip()
    res = ep.review_all([j] + [x for x in jobs if x["content_id"] != j["content_id"]], {}, POLICY, EVIDENCE, only={j["content_id"]})
    assert res[0]["decision"] == "AUTO_PASS" and res[0]["corrected_from"]
    assert "Education only" in res[0]["_fixed_job"]["description"]
    res2 = ep.review_all([j], {j["content_id"]: {"duration_s": 55.0, "media_sha256": "x"}}, POLICY, EVIDENCE)
    assert res2[0]["decision"] == "ESCALATE"                         # rendered: metadata is baked in, so a human decides


def test_policy_token_changes_with_any_edit(tmp_path):
    p = tmp_path / "p.json"
    p.write_text('{"a": 1}')
    t1 = ep.policy_token(p)
    p.write_text('{"a": 2}')
    assert t1 != ep.policy_token(p) and t1.startswith("v1:")


def test_candidates_skip_released_decided_and_open_human_requests():
    prod = {"produced": {c: {"run_id": "1", "media_sha256": c} for c in ("A", "B", "C", "D")},
            "released": {"A": {}}, "editorial": {"B": {"decision": "ESCALATE"}}}
    assert [c["content_id"] for c in o.auto_candidates(prod, {"C"})] == ["D"]


def test_policy_release_record_requires_policy_approved_delivery():
    rec = {"status": "DELIVERED", "sha256": "s", "channel_key": "DAAS-FACTS", "title": "t", "description": "d",
           "delivery": {"media_url": "u", "verified_sha256": "s"}, "editorial": {"by": "policy:editorial-v1", "authorization": {"token": "v1:abc"}}}
    prod = {}
    o.record_release_policy(prod, "FAC-1", "s", rec, "9", "now", policy="editorial-v1", token="v1:abc", evaluation_sha256="e" * 64)
    assert prod["released"]["FAC-1"]["approved_by"] == "policy:editorial-v1" and prod["released"]["FAC-1"]["github_approval"] is None
    with pytest.raises(RuntimeError):
        o.record_release_policy({}, "FAC-1", "s", dict(rec, editorial={"by": "sufiloverumi"}), "9", "now",
                                policy="editorial-v1", token="v1:abc", evaluation_sha256="e" * 64)


def test_workflow_auto_path_is_gated_by_owner_variable_and_token():
    wf = yaml.safe_load((ROOT / ".github/workflows/omega-ops-requests.yml").read_text())
    for name in ("auto_editorial", "auto_release"):
        assert "vars.OMEGA_AUTO_EDITORIAL != ''" in wf["jobs"][name]["if"]
    steps = json.dumps(wf["jobs"]["auto_editorial"]["steps"]) + json.dumps(wf["jobs"]["auto_release"]["steps"])
    assert steps.count("editorial_policy token") >= 2                 # token re-checked in both jobs (fail closed)
    assert wf["jobs"]["release"]["needs"] == ["resolve", "gate"] and wf["jobs"]["gate"]["environment"] == "omega-release"
    assert "--human" not in json.dumps(wf["jobs"]["auto_release"]["steps"])   # the policy never signs as a person


def test_r2_readback_sends_an_explicit_user_agent(monkeypatch):
    # regression: Cloudflare r2.dev returned 403 (error 1010) to the default Python-urllib agent, failing every delivery
    from cimos_control import produce_one as po
    seen = {}

    class R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b"ok"

    def fake(req, timeout=0):
        seen["ua"] = req.get_header("User-agent")
        return R()
    monkeypatch.setattr(po.urllib.request, "urlopen", fake)
    assert po._http_get("https://pub-x.r2.dev/a") == b"ok"
    assert seen["ua"] and "python-urllib" not in seen["ua"].lower()
