import json
from pathlib import Path

import pytest
import yaml

from cimos_control import render_request as rr

JOB = "omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"
JOB2 = "omega-one/batch-18-2026-11-30/jobs/TEC-20261120-002.json"
ON = dict(enabled=True, monthly_cap=40, used_this_month=0)


@pytest.fixture()
def req():
    d = Path("ops/render-requests"); d.mkdir(parents=True, exist_ok=True)
    made = []
    def write(name, body, raw=False):
        p = d / name; p.write_text(body if raw else json.dumps(body)); made.append(p); return str(p)
    yield write
    for p in made:
        p.unlink(missing_ok=True)


def base(**kw):
    b = {"request_id": "R-20261130-901", "phase": "produce", "jobs": [JOB], "requested_by": "ChatGPT", "max_jobs": 1}
    b.update(kw); return b


def test_valid_request_resolves_to_one_job(req):
    r = rr.resolve([req("R-20261130-901-pilot.json", base())], set(), **ON)
    assert r["include"] == [{"job": JOB, "content_id": "FAC-20261120-001", "request_id": "R-20261130-901"}] and not r["refused"]


@pytest.mark.parametrize("body,code", [
    ("[1, 2]", "REQUEST_MUST_BE_A_JSON_OBJECT"),
    ('"text"', "REQUEST_MUST_BE_A_JSON_OBJECT"),
    ("null", "REQUEST_MUST_BE_A_JSON_OBJECT"),
    ("{not json", "UNREADABLE"),
])
def test_malformed_json_shapes_are_refused_not_crashing(req, body, code):
    r = rr.resolve([req("R-20261130-901-bad.json", body, raw=True)], set(), **ON)
    assert not r["include"] and r["refused"][0]["problems"][0].startswith(code)


@pytest.mark.parametrize("kw,code", [
    ({"phase": "deliver"}, "ONLY_PHASE_PRODUCE_IS_ALLOWED_HERE"),
    ({"requested_by": " "}, "REQUESTED_BY_REQUIRED"),
    ({"requested_by": 5}, "REQUESTED_BY_REQUIRED"),
    ({"jobs": ["../../etc/passwd.json"]}, "JOB_PATH_NOT_ALLOWED"),
    ({"jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-999.json"]}, "JOB_FILE_MISSING"),
    ({"jobs": ["omega-one/batch-18-2026-11-30/jobs/fac-1.json"]}, "JOB_PATH_NOT_ALLOWED"),
    ({"jobs": [JOB, JOB2]}, "TOO_MANY_JOBS"),
    ({"jobs": [JOB, JOB], "max_jobs": 2}, "DUPLICATE_JOB_IN_REQUEST"),
    ({"jobs": [7]}, "JOB_PATH_NOT_ALLOWED"),
    ({"jobs": "FAC-20261120-001"}, "JOBS_MUST_BE_A_LIST_OR_AUTO"),
    ({"max_jobs": "3"}, "MAX_JOBS_MUST_BE_INT"),
    ({"max_jobs": True}, "MAX_JOBS_MUST_BE_INT"),
    ({"max_jobs": 50}, "MAX_JOBS_MUST_BE_INT"),
    ({"request_id": "bad"}, "REQUEST_ID_FORMAT"),
    ({"surprise": 1}, "UNKNOWN_KEYS"),
    ({"force_rerender": "yes"}, "FORCE_RERENDER_MUST_BE_BOOLEAN"),
    ({"force_rerender": True}, "RERENDER_REASON_REQUIRED"),
])
def test_bad_requests_are_refused_with_reason(req, kw, code):
    r = rr.resolve([req("R-20261130-901-x.json", base(**kw))], set(), **ON)
    assert not r["include"] and any(p.startswith(code) for p in r["refused"][0]["problems"]), r


def test_job_whose_content_id_does_not_match_its_filename_is_refused(req, tmp_path):
    bad = Path("omega-one/batch-18-2026-11-30/jobs/FAC-20261120-777.json")
    bad.write_text(Path(JOB).read_text())   # content_id inside is FAC-20261120-001
    try:
        r = rr.resolve([req("R-20261130-901-m.json", base(jobs=[str(bad)]))], set(), **ON)
        assert any(p.startswith("JOB_CONTENT_ID_MISMATCH") for p in r["refused"][0]["problems"])
    finally:
        bad.unlink()


def test_owner_kill_switch_refuses_everything(req):
    r = rr.resolve([req("R-20261130-901-k.json", base())], set(), enabled=False, monthly_cap=40, used_this_month=0)
    assert not r["include"] and "RENDER_DISABLED_BY_OWNER" in r["refused"][0]["problems"][0]


def test_monthly_cap_limits_renders_and_unset_cap_means_none(req):
    f = req("R-20261130-901-c.json", base(jobs=[JOB, JOB2], max_jobs=2))
    r = rr.resolve([f], set(), enabled=True, monthly_cap=10, used_this_month=9)
    assert len(r["include"]) == 1 and r["skipped"][0]["reason"] == "MONTHLY_CAP_REACHED"
    assert rr.main(["resolve", "--added", f, "--history", _hist([]), "--enabled", "true", "--monthly-cap", "", "--month", "2026-11"]) == 0


def _hist(runs):
    p = Path("/tmp/omega_hist.json"); p.write_text(json.dumps(runs)); return str(p)


def test_history_marks_success_done_and_counts_all_completed_runs_this_month():
    h = rr.history_summary([
        {"created_at": "2026-11-30T10:00:00Z", "jobs": [{"name": "produce FAC-20261120-001", "conclusion": "success"},
                                                        {"name": "produce TEC-20261120-001", "conclusion": "failure"},
                                                        {"name": "resolve", "conclusion": "success"}]},
        {"created_at": "2026-10-02T10:00:00Z", "jobs": [{"name": "produce LUX-20261120-001", "conclusion": "success"}]},
        {"created_at": "2026-11-30T11:00:00Z", "jobs": [{"name": "produce BIZ-20261120-001", "conclusion": "cancelled"}]},
    ], "2026-11")
    assert h["done"] == ["FAC-20261120-001", "LUX-20261120-001"] and h["used_this_month"] == 2


def test_duplicate_prevention_survives_artifact_expiry(req, capsys):
    f = req("R-20261130-901-d.json", base())
    hist = _hist([{"created_at": "2026-11-01T00:00:00Z", "jobs": [{"name": "produce FAC-20261120-001", "conclusion": "success"}]}])
    rr.main(["resolve", "--added", f, "--history", hist, "--live-produced", "", "--enabled", "true", "--monthly-cap", "40", "--month", "2026-12"])
    r = json.loads(capsys.readouterr().out)
    assert not r["include"] and r["skipped"][0]["reason"] == "ALREADY_PRODUCED"


def test_failed_render_is_not_done_so_a_new_request_retries_it(req, capsys):
    f = req("R-20261130-901-f.json", base())
    hist = _hist([{"created_at": "2026-11-30T00:00:00Z", "jobs": [{"name": "produce FAC-20261120-001", "conclusion": "failure"}]}])
    rr.main(["resolve", "--added", f, "--history", hist, "--enabled", "true", "--monthly-cap", "40", "--month", "2026-11"])
    assert len(json.loads(capsys.readouterr().out)["include"]) == 1


def test_force_rerender_with_reason_bypasses_done(req):
    f = req("R-20261130-901-r.json", base(force_rerender=True, rerender_reason="editor rejected narration pace"))
    assert len(rr.resolve([f], {"FAC-20261120-001"}, **ON)["include"]) == 1


def test_same_job_twice_in_one_push_renders_once_and_duplicate_request_id_refused(req):
    a = req("R-20261130-901-a.json", base())
    b = req("R-20261130-902-b.json", base(request_id="R-20261130-902"))
    c = req("R-20261130-902-c.json", base(request_id="R-20261130-902"))
    r = rr.resolve([a, b, c], set(), **ON)
    assert len(r["include"]) == 1 and r["skipped"][0]["reason"] == "DUPLICATE_IN_THIS_PUSH"
    assert r["refused"][0]["problems"] == ["DUPLICATE_REQUEST_ID_IN_PUSH"]


def test_auto_balances_channels_fifo_and_skips_done(req):
    f = req("R-20261130-901-auto.json", base(jobs="AUTO", max_jobs=6))
    r = rr.resolve([f], {"FAC-20261120-001"}, **ON, produced_by_channel={"DAAS-FACTS": 1})
    ids = [x["content_id"] for x in r["include"]]
    # Facts already has one produced video, so the five empty channels go first (each its FIFO head), then the
    # tie at one-per-channel is broken by queue order: LUX-002 precedes FAC-002 in the manifest.
    assert ids == ["LUX-20261120-001", "TEC-20261120-001", "FIN-20261120-001", "BIZ-20261120-001", "MON-20261120-001", "LUX-20261120-002"]


def test_auto_from_empty_gives_one_per_channel(req):
    r = rr.resolve([req("R-20261130-903-auto.json", base(request_id="R-20261130-903", jobs="AUTO", max_jobs=6))], set(), **ON)
    assert sorted(x["content_id"][:3] for x in r["include"]) == ["BIZ", "FAC", "FIN", "LUX", "MON", "TEC"]
    assert all(x["content_id"].endswith("-001") for x in r["include"])


def test_unrelated_and_deleted_files_never_trigger(req):
    r = rr.resolve(["README.md", "ops/render-requests/R-20261130-999-gone.json"], set(), **ON)
    assert r["include"] == [] and r["refused"] == []


# --- workflow safety invariants -----------------------------------------------------------------
WF = Path(".github/workflows/omega-render-requests.yml")
W = yaml.safe_load(WF.read_text()); T = WF.read_text()


def test_render_workflow_is_main_only_path_filtered_push():
    assert W[True] == {"push": {"branches": ["main"], "paths": ["ops/render-requests/*.json"]}}


def test_render_workflow_has_no_secrets_no_delivery_no_publish():
    assert "secrets." not in T
    for word in ("R2_", "BUFFER", "deliver", "schedule", "--execute", "allow-fixture", "contents: write"):
        assert word not in T.replace("delivery/scheduling stay", ""), word


def test_render_workflow_serializes_and_isolates_failures():
    s = W["jobs"]["produce"]["strategy"]
    assert s["max-parallel"] == 1 and s["fail-fast"] is False
    assert W["concurrency"] == {"group": "omega-render", "cancel-in-progress": False}


def test_failed_render_is_never_named_produced():
    steps = W["jobs"]["produce"]["steps"]
    up = [x for x in steps if x.get("uses", "").startswith("actions/upload-artifact")]
    assert {(x["if"], x["with"]["name"].split("-$")[0]) for x in up} == {("success()", "produced"), ("failure()", "failed")}


def test_only_added_request_files_trigger_and_owner_vars_gate_budget():
    assert "--diff-filter=A" in T and "--diff-filter=AM" not in T
    assert "vars.OMEGA_RENDER_ENABLED" in T and "vars.OMEGA_RENDER_MONTHLY_CAP" in T
    assert W["jobs"]["produce"]["timeout-minutes"] <= 12


def test_qa_is_verified_before_the_produced_artifact_and_job_name_carries_content_id():
    steps = W["jobs"]["produce"]["steps"]; names = [x.get("name", "") for x in steps]
    i_ver = next(i for i, n in enumerate(names) if n.startswith("Verify QA"))
    i_up = next(i for i, s in enumerate(steps) if s.get("with", {}).get("name", "").startswith("produced-"))
    assert i_ver < i_up and W["jobs"]["produce"]["name"] == "produce ${{ matrix.content_id }}"
    assert "ELIGIBLE_FOR_EDITORIAL_REVIEW" in steps[i_ver]["run"] and "${{ matrix" not in steps[i_ver]["run"]


def test_kokoro_model_hashes_are_pinned_and_checked():
    assert "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a" in T and "sha256sum -c" in T


def test_render_workflow_validates_and_preflights_before_produce():
    names = [x.get("name", "") for x in W["jobs"]["produce"]["steps"]]
    assert names.index(next(n for n in names if n.startswith("Validate job"))) < names.index(next(n for n in names if n.startswith("Produce")))
    assert "kokoro-onnx==0.6.1" in T
