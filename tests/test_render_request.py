import json
from pathlib import Path

import pytest
import yaml

from cimos_control import render_request as rr

JOB = "omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"
JOB2 = "omega-one/batch-18-2026-11-30/jobs/TEC-20261120-002.json"


@pytest.fixture()
def req(tmp_path, monkeypatch):
    d = Path("ops/render-requests"); d.mkdir(parents=True, exist_ok=True)
    made = []
    def write(name, body):
        p = d / name; p.write_text(json.dumps(body)); made.append(p); return str(p)
    yield write
    for p in made:
        p.unlink(missing_ok=True)


def base(**kw):
    b = {"request_id": "R-20261130-901", "phase": "produce", "jobs": [JOB], "requested_by": "ChatGPT", "budget_confirmed_by": "Owner", "max_jobs": 1}
    b.update(kw); return b


def test_valid_request_resolves_to_one_job(req):
    f = req("R-20261130-901-pilot.json", base())
    r = rr.resolve([f], set())
    assert r["include"] == [{"job": JOB, "content_id": "FAC-20261120-001", "request_id": "R-20261130-901"}] and not r["refused"]


@pytest.mark.parametrize("kw,code", [
    ({"phase": "deliver"}, "ONLY_PHASE_PRODUCE_IS_ALLOWED_HERE"),
    ({"budget_confirmed_by": ""}, "BUDGET_CONFIRMED_BY_REQUIRED"),
    ({"requested_by": " "}, "REQUESTED_BY_REQUIRED"),
    ({"jobs": ["../../etc/passwd.json"]}, "JOB_PATH_NOT_ALLOWED"),
    ({"jobs": ["omega-one/nope.json"]}, "JOB_FILE_MISSING"),
    ({"jobs": [JOB, JOB2]}, "TOO_MANY_JOBS"),
    ({"jobs": [JOB, JOB], "max_jobs": 2}, "DUPLICATE_JOB_IN_REQUEST"),
    ({"request_id": "bad"}, "REQUEST_ID_FORMAT"),
])
def test_bad_requests_are_refused_with_reason(req, kw, code):
    f = req("R-20261130-901-x.json", base(**kw))
    r = rr.resolve([f], set())
    assert not r["include"] and any(p.startswith(code) for p in r["refused"][0]["problems"]), r


def test_cap_is_six_even_if_request_asks_for_more(req):
    jobs = sorted(str(p) for p in Path("omega-one/batch-18-2026-11-30/jobs").glob("*.json"))[:7]
    f = req("R-20261130-901-big.json", base(jobs=jobs, max_jobs=50))
    assert any(p.startswith("TOO_MANY_JOBS 7>6") for p in rr.resolve([f], set())["refused"][0]["problems"])


def test_already_produced_is_skipped_not_rerendered(req):
    f = req("R-20261130-901-again.json", base())
    r = rr.resolve([f], {"FAC-20261120-001"})
    assert not r["include"] and r["skipped"][0]["reason"] == "ALREADY_PRODUCED_ARTIFACT_EXISTS"


def test_same_job_in_two_requests_of_one_push_renders_once(req):
    a = req("R-20261130-901-a.json", base())
    b = req("R-20261130-902-b.json", base(request_id="R-20261130-902"))
    r = rr.resolve([a, b], set())
    assert len(r["include"]) == 1 and r["skipped"][0]["reason"] == "DUPLICATE_IN_THIS_PUSH"


def test_unrelated_deleted_or_unreadable_files(req, tmp_path):
    bad = Path("ops/render-requests/R-20261130-903-broken.json"); bad.write_text("{not json")
    try:
        r = rr.resolve(["README.md", "ops/render-requests/R-20261130-999-gone.json", str(bad)], set())
        assert not r["include"] and r["refused"][0]["problems"][0].startswith("UNREADABLE")
    finally:
        bad.unlink()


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


def test_render_workflow_validates_and_preflights_before_produce():
    names = [x.get("name", "") for x in W["jobs"]["produce"]["steps"]]
    assert names.index(next(n for n in names if n.startswith("Validate job"))) < names.index(next(n for n in names if n.startswith("Produce")))
    assert "kokoro-onnx==0.6.1" in T
