import datetime as dt
import json
from pathlib import Path

import pytest
import yaml

from cimos_control import render_request as rr

JOB = "omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"
JOB2 = "omega-one/batch-18-2026-11-30/jobs/TEC-20261120-002.json"


SHIPPED_PAUSED = rr.PRODUCTION_PAUSED
OWNER_PAUSED = frozenset({"DAAS-BUSINESS", "MONEY-SYSTEMS"})


@pytest.fixture(autouse=True)
def _no_channel_paused(monkeypatch):
    """The six-channel fairness and target rules are tested without a pause; the pause has its own tests below."""
    monkeypatch.setattr(rr, "PRODUCTION_PAUSED", frozenset())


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


L0 = rr.empty_ledger()
ON = {"enabled": True, "budget_minutes": 2000, "used_minutes": 0}


def test_valid_request_resolves_to_one_job(req):
    r = rr.resolve([req("R-20261130-901-pilot.json", base())], L0, **ON)
    assert r["include"] == [{"job": JOB, "content_id": "FAC-20261120-001", "request_id": "R-20261130-901"}] and not r["refused"]


@pytest.mark.parametrize("body,code", [
    ("[1, 2]", "REQUEST_MUST_BE_A_JSON_OBJECT"),
    ('"text"', "REQUEST_MUST_BE_A_JSON_OBJECT"),
    ("null", "REQUEST_MUST_BE_A_JSON_OBJECT"),
    ("{not json", "UNREADABLE"),
])
def test_malformed_json_shapes_are_refused_not_crashing(req, body, code):
    r = rr.resolve([req("R-20261130-901-bad.json", body, raw=True)], L0, **ON)
    assert not r["include"] and r["refused"][0]["problems"][0].startswith(code) and r["refused"][0]["request_id"] == "R-20261130-901"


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
    r = rr.resolve([req("R-20261130-901-x.json", base(**kw))], L0, **ON)
    assert not r["include"] and any(p.startswith(code) for p in r["refused"][0]["problems"]), r


def test_job_whose_content_id_does_not_match_its_filename_is_refused(req, tmp_path):
    bad = Path("omega-one/batch-18-2026-11-30/jobs/FAC-20261120-777.json")
    bad.write_text(Path(JOB).read_text())   # content_id inside is FAC-20261120-001
    try:
        r = rr.resolve([req("R-20261130-901-m.json", base(jobs=[str(bad)]))], L0, **ON)
        assert any(p.startswith("JOB_CONTENT_ID_MISMATCH") for p in r["refused"][0]["problems"])
    finally:
        bad.unlink()


def test_owner_kill_switch_renders_nothing_and_keeps_request_open(req):
    r = rr.resolve([req("R-20261130-901-k.json", base())], L0, enabled=False, budget_minutes=2000, used_minutes=0)
    assert not r["include"] and r["skipped"][0]["reason"] == "RENDER_DISABLED_BY_OWNER" and not r["handled"]


# --- minutes budget -------------------------------------------------------------------------------
def test_budget_admits_only_worst_case_that_fits_and_leaves_rest_pending(req):
    f = req("R-20261130-901-c.json", base(jobs=[JOB, JOB2], max_jobs=2))
    # 60 budget - 20 used - 12 overhead = 28 -> one worst case (PRODUCE_TIMEOUT_MIN=20) fits, the second does not
    assert rr.PRODUCE_TIMEOUT_MIN == 20
    r = rr.resolve([f], L0, enabled=True, budget_minutes=60, used_minutes=20)
    assert [x["content_id"] for x in r["include"]] == ["FAC-20261120-001"]
    assert r["skipped"][0]["reason"] == "MINUTE_BUDGET_EXHAUSTED" and r["pending"] == ["R-20261130-901"]


def test_unset_or_garbage_budget_means_nothing_renders(req, capsys):
    f = req("R-20261130-901-u.json", base())
    for b in ("", "abc", "-5"):
        assert rr.main(["resolve", "--enabled", "true", "--budget-minutes", b, "--used-minutes", "0"]) == 0
        r = json.loads(capsys.readouterr().out)
        assert not r["include"] and r["budget"]["videos_admissible_now"] == 0, b
    assert f


def test_billed_minutes_round_up_per_job_count_failures_and_running_jobs_but_not_skipped():
    now = dt.datetime(2026, 11, 30, 12, 0, tzinfo=dt.UTC)
    jobs = [
        {"started_at": "2026-11-30T10:00:00Z", "completed_at": "2026-11-30T10:00:05Z", "conclusion": "success"},    # 1
        {"started_at": "2026-11-30T10:00:00Z", "completed_at": "2026-11-30T10:02:01Z", "conclusion": "failure"},    # 3
        {"started_at": "2026-11-30T10:00:00Z", "completed_at": "2026-11-30T10:01:00Z", "conclusion": "cancelled"},  # 1
        {"started_at": "2026-11-30T11:55:30Z", "completed_at": None, "conclusion": None},                          # 5 (running)
        {"started_at": "2026-11-30T10:00:00Z", "completed_at": "2026-11-30T10:00:00Z", "conclusion": "skipped"},    # 0
        {"started_at": None, "conclusion": None},                                                                  # queued
    ]
    assert rr.billed_minutes(jobs, now) == 10


def test_usage_covers_every_workflow_every_attempt_and_paginates():
    now = dt.datetime(2026, 11, 30, 12, 0, tzinfo=dt.UTC)
    J = {"started_at": "2026-11-30T10:00:00Z", "completed_at": "2026-11-30T10:01:30Z", "conclusion": "success"}  # 2 min
    seen = []
    def fetch(path):
        seen.append(path)
        if path.startswith("repos/o/r/actions/runs?"):
            if "page=1&" in path:
                return {"workflow_runs": [{"id": i, "run_attempt": 1} for i in range(100)]}
            return {"workflow_runs": [{"id": 500, "run_attempt": 2}]}      # a re-run from another workflow
        return {"jobs": [J]}
    used = rr.fetch_usage("o/r", dt.datetime(2026, 11, 1, tzinfo=dt.UTC), fetch, now)
    assert used == 2 * 100 + 2 * 2          # 100 runs x 1 job, plus both attempts of run 500
    assert any("created=>=2026-11-01" in p for p in seen) and not any("workflow_id" in p or "/workflows/" in p for p in seen)


# --- durable ledger -------------------------------------------------------------------------------
def _ledger(**produced):
    return {"schema": 1, "produced": {k: {"channel_key": v, "media_sha256": "h" + k} for k, v in produced.items()}, "requests": {}}


def test_duplicate_prevention_comes_from_the_ledger_not_artifacts_or_run_history(req):
    r = rr.resolve([req("R-20261130-901-d.json", base())], _ledger(**{"FAC-20261120-001": "DAAS-FACTS"}), **ON)
    assert not r["include"] and r["skipped"][0]["reason"] == "ALREADY_PRODUCED" and r["handled"] == ["R-20261130-901"]


def test_handled_or_refused_request_is_never_evaluated_again(req):
    f = req("R-20261130-901-h.json", base())
    led = rr.empty_ledger(); led["requests"]["R-20261130-901"] = {"state": "HANDLED"}
    r = rr.resolve([f], led, **ON)
    assert r == {**r, "include": [], "skipped": [], "refused": [], "handled": []}


def test_request_left_by_a_cancelled_pending_run_is_picked_up_by_the_next_run(req):
    a = req("R-20261130-901-a.json", base())                       # its run was cancelled while pending: not in ledger
    b = req("R-20261130-902-b.json", base(request_id="R-20261130-902", jobs=[JOB2]))
    r = rr.resolve([a, b], L0, **ON)                               # next run evaluates every unhandled request file
    assert sorted(x["content_id"] for x in r["include"]) == ["FAC-20261120-001", "TEC-20261120-002"]


def test_force_rerender_with_reason_bypasses_done(req):
    f = req("R-20261130-901-r.json", base(force_rerender=True, rerender_reason="editor rejected narration pace"))
    assert len(rr.resolve([f], _ledger(**{"FAC-20261120-001": "DAAS-FACTS"}), **ON)["include"]) == 1


def test_same_job_twice_renders_once_and_duplicate_request_id_refused(req):
    a = req("R-20261130-901-a.json", base())
    b = req("R-20261130-902-b.json", base(request_id="R-20261130-902"))
    c = req("R-20261130-902-c.json", base(request_id="R-20261130-902"))
    r = rr.resolve([a, b, c], L0, **ON)
    assert len(r["include"]) == 1 and r["skipped"][0]["reason"] == "DUPLICATE_IN_THIS_RUN"
    assert r["refused"][0]["problems"] == ["DUPLICATE_REQUEST_ID_IN_PUSH"]


def _results(tmp_path, cid, sha, ok=True, channel="DAAS-FACTS"):
    d = tmp_path / f"produced-{cid}-1"; d.mkdir(parents=True)
    (d / "record.json").write_text(json.dumps({"content_id": cid, "channel_key": channel, "sha256": sha, "bytes": 9, "duration_s": 55.0,
        "status": "HOLD_EDITORIAL_REVIEW" if ok else "QUARANTINE",
        "qa": {"verdict": "ELIGIBLE_FOR_EDITORIAL_REVIEW" if ok else "FAIL"}, "spec": {"script_sha256": "s" + cid}}))


def test_record_adds_verified_renders_with_hashes_and_closes_requests(tmp_path):
    _results(tmp_path, "FAC-20261120-001", "m1")
    _results(tmp_path, "TEC-20261120-002", "m2", ok=False)
    led = rr.empty_ledger()
    res = {"include": [{"content_id": "FAC-20261120-001", "request_id": "R-20261130-901"},
                       {"content_id": "TEC-20261120-002", "request_id": "R-20261130-901"}], "refused": [], "handled": [], "pending": []}
    s = rr.record(led, tmp_path, res, "77", "2026-11-30T12:00:00+00:00")
    assert s["recorded"] == ["FAC-20261120-001"] and led["produced"]["FAC-20261120-001"]["media_sha256"] == "m1"
    assert led["produced"]["FAC-20261120-001"]["script_sha256"] == "sFAC-20261120-001"
    assert led["requests"]["R-20261130-901"]["not_rendered"] == ["TEC-20261120-002"]   # failure closed, not auto-retried


def test_record_keeps_budget_pending_requests_open_and_logs_refusals(tmp_path):
    _results(tmp_path, "FAC-20261120-001", "m1")
    led = rr.empty_ledger()
    res = {"include": [{"content_id": "FAC-20261120-001", "request_id": "R-20261130-901"}], "pending": ["R-20261130-901"],
           "handled": [], "refused": [{"request_id": "R-20261130-905", "problems": ["UNKNOWN_KEYS"]}]}
    rr.record(led, tmp_path, res, "77", "now")
    assert "R-20261130-901" not in led["requests"] and led["requests"]["R-20261130-905"]["state"] == "REFUSED"


def test_record_refuses_same_media_under_a_different_content_id(tmp_path):
    _results(tmp_path, "TEC-20261120-002", "hFAC-20261120-001")
    led = _ledger(**{"FAC-20261120-001": "DAAS-FACTS"})
    s = rr.record(led, tmp_path, {"include": [], "refused": [], "handled": [], "pending": []}, "77", "now")
    assert s["duplicate_media"] == [{"content_id": "TEC-20261120-002", "same_media_as": "FAC-20261120-001"}]
    assert "TEC-20261120-002" not in led["produced"]


# --- AUTO: reserve limits, channel isolation, FIFO -----------------------------------------------
def test_auto_from_empty_gives_one_per_channel(req):
    r = rr.resolve([req("R-20261130-903-auto.json", base(request_id="R-20261130-903", jobs="AUTO", max_jobs=6))], L0, **ON)
    assert sorted(x["content_id"][:3] for x in r["include"]) == ["BIZ", "FAC", "FIN", "LUX", "MON", "TEC"]
    assert all(x["content_id"].endswith("-001") for x in r["include"])


def test_auto_skips_a_job_that_failed_in_an_earlier_request_but_explicit_retry_still_works(req):
    led = rr.empty_ledger()
    led["requests"]["R-20261206-821"] = {"state": "HANDLED", "rendered": [], "not_rendered": ["FIN-20261120-001"]}
    r = rr.resolve([req("R-20261130-903-auto.json", base(request_id="R-20261130-903", jobs="AUTO", max_jobs=6))], led, **ON)
    ids = [x["content_id"] for x in r["include"]]
    assert "FIN-20261120-001" not in ids and "FIN-20261120-002" in ids     # the channel keeps moving FIFO
    led["requests"]["R-20261206-821"]["not_rendered"] = [rr._job_problems(JOB)[1]]
    r2 = rr.resolve([req("R-20261130-904.json", base(request_id="R-20261130-904"))], led, **ON)
    assert [x["content_id"] for x in r2["include"]] == [rr._job_problems(JOB)[1]]   # explicit retry is not blocked


def test_auto_fills_smallest_reserve_first_fifo_within_channel(req):
    f = req("R-20261130-901-auto.json", base(jobs="AUTO", max_jobs=6))
    r = rr.resolve([f], _ledger(**{"FAC-20261120-001": "DAAS-FACTS"}), **ON)
    ids = [x["content_id"] for x in r["include"]]
    assert ids == ["LUX-20261120-001", "TEC-20261120-001", "FIN-20261120-001", "BIZ-20261120-001", "MON-20261120-001", "LUX-20261120-002"]


def test_auto_respects_per_channel_reserve_cap_and_published_items_free_the_slot(req):
    f = req("R-20261130-901-auto.json", base(jobs="AUTO", max_jobs=6))
    led = _ledger(**{"FAC-20261120-001": "DAAS-FACTS", "FAC-20261120-002": "DAAS-FACTS"})
    r = rr.resolve([f], led, **ON, reserve_cap=2)
    assert "FAC" not in {x["content_id"][:3] for x in r["include"]}                 # Facts reserve is full
    pub = {"items": {"x": {"state": "CONFIRMED", "media_sha256": "hFAC-20261120-001"}}}
    assert rr.reserve_by_channel(led, pub) == {"DAAS-FACTS": 1}                      # published one leaves reserve
    r2 = rr.resolve([f], led, **ON, reserve_cap=1, publish_ledger=pub)
    assert "FAC" not in {x["content_id"][:3] for x in r2["include"]}
    r3 = rr.resolve([f], led, **ON, reserve_cap=2, publish_ledger=pub)
    assert len(r3["include"]) == 6 and {x["content_id"][:3] for x in r3["include"]} >= {"LUX", "TEC", "FIN", "BIZ", "MON"}


def test_auto_stops_at_total_reserve_cap(req):
    f = req("R-20261130-901-auto.json", base(jobs="AUTO", max_jobs=6))
    r = rr.resolve([f], _ledger(**{"FAC-20261120-001": "DAAS-FACTS", "TEC-20261120-001": "DAAS-TECH"}), **ON, reserve_total=3)
    assert len(r["include"]) == 1 and r["skipped"] == []


def test_unrelated_and_deleted_files_never_trigger(req):
    r = rr.resolve(["README.md", "ops/render-requests/R-20261130-999-gone.json"], L0, **ON)
    assert r["include"] == [] and r["refused"] == []


# --- workflow safety invariants -----------------------------------------------------------------
WF = Path(".github/workflows/omega-render-requests.yml")
W = yaml.safe_load(WF.read_text()); T = WF.read_text()


def test_render_workflow_is_main_only_path_filtered_push_plus_owner_gated_replenishment():
    assert W[True]["push"] == {"branches": ["main"], "paths": ["ops/render-requests/*.json"]}
    assert W[True]["schedule"] == [{"cron": "41 1,13 * * *"}] and set(W[True]) == {"push", "schedule", "workflow_dispatch"} and W[True]["workflow_dispatch"] is None
    # a scheduled run does nothing (no billed job) unless the owner turned replenishment on; budget gates still apply
    assert W["jobs"]["resolve"]["if"] == "github.ref == 'refs/heads/main' && (github.event_name == 'push' || vars.OMEGA_AUTO_REPLENISH == 'true')"
    step = next(s for s in W["jobs"]["resolve"]["steps"] if s.get("if") == "github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'")
    assert '"jobs": "AUTO"' in step["run"] and '"max_jobs": 6' in step["run"] and "R-$(date -u +%Y%m%d)-8$(date -u +%H)" in step["run"]
    assert "git add" not in step["run"] and "git push" not in T


def test_render_workflow_has_no_secrets_no_delivery_no_publish():
    assert "secrets." not in T
    for word in ("R2_", "BUFFER", "produce_one deliver", "buffer_publish", "--execute", "allow-fixture"):
        assert word not in T, word
    # only the record job may write, and it writes only through ledger_sync.sh (which pushes only to omega-ledger)
    writers = [n for n, j in W["jobs"].items() if (j.get("permissions") or {}).get("contents") == "write"]
    assert writers == ["record"] and W["permissions"] == {"contents": "read"}
    rec = " ".join(s.get("run", "") for s in W["jobs"]["record"]["steps"])
    assert "git push" not in rec and "ledger_sync.sh push" in rec


def test_render_workflow_serializes_and_isolates_failures():
    s = W["jobs"]["produce"]["strategy"]
    assert s["max-parallel"] == 1 and s["fail-fast"] is False
    assert W["concurrency"] == {"group": "omega-render", "cancel-in-progress": False}


def test_failed_render_is_never_named_produced():
    steps = W["jobs"]["produce"]["steps"]
    up = [x for x in steps if x.get("uses", "").startswith("actions/upload-artifact")]
    assert {(x["if"], x["with"]["name"].split("-$")[0]) for x in up} == {("success()", "produced"), ("failure()", "failed")}


def test_owner_vars_gate_minutes_budget_and_timeout_matches_reservation():
    assert "vars.OMEGA_RENDER_ENABLED" in T and "vars.OMEGA_RENDER_MONTHLY_MINUTES" in T and "MONTHLY_CAP" not in T
    assert W["jobs"]["produce"]["timeout-minutes"] == rr.PRODUCE_TIMEOUT_MIN
    overhead = sum(W["jobs"][j]["timeout-minutes"] for j in ("resolve", "record", "refusals"))
    assert overhead <= rr.RUN_OVERHEAD_MIN, overhead
    assert "--diff-filter" not in T and "head -300" not in T     # no reliance on push diffs or a capped run history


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


def test_model_cache_is_keyed_by_pinned_hashes_and_bytes_are_always_reverified():
    steps = W["jobs"]["produce"]["steps"]
    cache = next(s for s in steps if s.get("uses", "").startswith("actions/cache") and "kokoro" in s["with"]["key"])
    assert cache["with"]["key"] == "kokoro-${{ env.KOKORO_ONNX_SHA256 }}-${{ env.KOKORO_VOICES_SHA256 }}"
    inst = next(s for s in steps if s.get("name", "").startswith("Install runtime"))["run"]
    assert inst.index('if [ "$CACHE_HIT" != "true" ]') < inst.index("sha256sum -c")      # verified on hit and on miss
    assert "sha256sum -c" not in inst.split("fi\n")[0] and "setup_seconds=" in inst


def test_resolve_job_installs_the_package_before_validating_jobs():
    # live failure 2026-12-01 run 46725956728: job_spec imports Pillow; the bare runner python has none
    steps = W["jobs"]["resolve"]["steps"]
    names = [s.get("uses", s.get("name", "")) for s in steps]
    i_setup = next(i for i, n in enumerate(names) if n.startswith("actions/setup-python"))
    i_inst = next(i for i, s in enumerate(steps) if "pip install -q -e ." in s.get("run", ""))
    i_resolve = next(i for i, s in enumerate(steps) if s.get("id") == "r")
    assert i_setup < i_inst < i_resolve


def test_auto_all_queue_continues_into_the_next_batch_fifo_and_channel_fair(req):
    b18 = json.loads(Path("omega-one/batch-18-2026-11-30/batch_18_jobs_manifest.json").read_text())["items"]
    led = _ledger(**{i["content_id"]: i["channel_key"] for i in b18})          # all 18 produced: reserve 3 per channel
    r = rr.resolve([req("R-20261201-901-auto.json", base(request_id="R-20261201-901", jobs="AUTO", max_jobs=6))], led, **ON)
    ids = [x["content_id"] for x in r["include"]]
    b24 = json.loads(Path("omega-one/batch-24-2026-12-01/batch_24_jobs_manifest.json").read_text())["items"]
    assert sorted(ids) == sorted(i["content_id"] for i in b24[:6])            # oldest batch first, then batch 24 round 1
    assert sorted(i[:3] for i in ids) == ["BIZ", "FAC", "FIN", "LUX", "MON", "TEC"]
    r2 = rr.resolve([req("R-20261201-902-auto.json", base(request_id="R-20261201-902", jobs="AUTO", max_jobs=6))], led, **ON,
                    reserve_cap=3)
    assert r2["include"] == []                                                  # reserve full: nothing renders until publishing frees slots


def test_api_retries_transient_disconnect_then_succeeds(monkeypatch):
    import http.client, io
    monkeypatch.setenv("GH_TOKEN", "x")
    calls = {"n": 0}

    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def opener(req, timeout):
        calls["n"] += 1
        if calls["n"] == 1:
            raise http.client.RemoteDisconnected("Remote end closed connection without response")
        return R(b'{"jobs": []}')
    assert rr._api("repos/o/r/actions/runs", opener=opener, sleep=lambda s: None) == {"jobs": []}
    assert calls["n"] == 2


def test_api_does_not_retry_permanent_errors(monkeypatch):
    import urllib.error
    monkeypatch.setenv("GH_TOKEN", "x")
    calls = {"n": 0}

    def opener(req, timeout):
        calls["n"] += 1
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
    import pytest
    with pytest.raises(urllib.error.HTTPError):
        rr._api("repos/o/r", opener=opener, sleep=lambda s: None)
    assert calls["n"] == 1


def test_api_gives_up_after_bounded_attempts(monkeypatch):
    import http.client
    monkeypatch.setenv("GH_TOKEN", "x")
    calls = {"n": 0}

    def opener(req, timeout):
        calls["n"] += 1
        raise http.client.RemoteDisconnected("drop")
    import pytest
    with pytest.raises(http.client.RemoteDisconnected):
        rr._api("repos/o/r", opener=opener, sleep=lambda s: None)
    assert calls["n"] == 3


# --- 2026-12-07 inventory model: 48 publish-ready (8 per channel) + 24 unrendered scripts -----------------
def _scheduled(led, state="SUBMITTED"):
    return {"items": {f"i-{cid}": {"content_id": cid, "media_sha256": r["media_sha256"], "state": state, "due_at": "2099-01-01T00:00:00.000Z"}
                      for cid, r in led["produced"].items()}}


def test_scheduled_ahead_videos_count_as_inventory_so_the_old_zero_reserve_reading_cannot_recur():
    led = _ledger(**{"FAC-20261120-001": "DAAS-FACTS", "FAC-20261120-002": "DAAS-FACTS"})
    assert rr.reserve_by_channel(led, _scheduled(led)) == {}                       # the Friday symptom: "reserve 0"
    assert rr.inventory_by_channel(led, _scheduled(led)) == {"DAAS-FACTS": 2}      # but 2 publish-ready videos exist
    assert rr.inventory_by_channel(led, _scheduled(led, "CONFIRMED")) == {}        # publishing consumes inventory


def test_auto_keeps_rendering_while_everything_is_scheduled_until_the_channel_holds_8(req):
    led = _ledger(**{f"FAC-20261120-00{i}": "DAAS-FACTS" for i in range(1, 4)})    # 3 rendered, all scheduled ahead
    r = rr.resolve([req("R-20261207-901-auto.json", base(request_id="R-20261207-901", jobs="AUTO", max_jobs=6))], led, **ON,
                   publish_ledger=_scheduled(led))
    assert r["inventory_before"] == {"DAAS-FACTS": 3} and len(r["include"]) == 6
    full = _ledger(**{f"X{i}": "DAAS-FACTS" for i in range(8)})
    r2 = rr.resolve([req("R-20261207-902-auto.json", base(request_id="R-20261207-902", jobs="AUTO", max_jobs=6))], full, **ON,
                    publish_ledger=_scheduled(full))
    assert not any(x["content_id"].startswith("FAC") for x in r2["include"])     # Facts at target: other channels only
    assert rr.INVENTORY_TARGET_PER_CHANNEL * 6 == rr.INVENTORY_TARGET_TOTAL == 48


def test_plan_says_when_to_render_and_when_to_write_scripts():
    led = _ledger(**{f"X{i}": "DAAS-FACTS" for i in range(8)})
    p = rr.plan(led, _scheduled(led))
    assert p["deficit"]["DAAS-FACTS"] == 0 and p["deficit"]["DAAS-TECH"] == 8 and p["inventory_target"] == 48
    assert p["file_render"] is True and 1 <= p["max_jobs"] <= rr.MAX_JOBS and p["requests_needed"] >= 1
    assert p["script_target"] == 24 and isinstance(p["write_scripts"], bool)
    nothing = rr.plan(led, _scheduled(led), queue="omega-one/does-not-exist.json")
    assert nothing["file_render"] is False and nothing["write_scripts"] is True   # no scripts: write, don't render


def test_script_batch_round_robin_lowest_first():
    from cimos_control import render_request as rr
    need = {"DAAS-BUSINESS": 4, "DAAS-FACTS": 4, "DAAS-FINANCE": 4, "DAAS-LUXURY": 3, "DAAS-TECH": 3, "MONEY-SYSTEMS": 4}
    scripts = {"DAAS-LUXURY": 1, "DAAS-TECH": 1}
    inv = {"DAAS-BUSINESS": 9, "DAAS-FACTS": 9, "DAAS-FINANCE": 9, "DAAS-LUXURY": 8, "DAAS-TECH": 9, "MONEY-SYSTEMS": 9}
    order, batch = rr.script_batch(need, scripts, inv)
    assert order[:4] == ["DAAS-BUSINESS", "DAAS-FACTS", "DAAS-FINANCE", "MONEY-SYSTEMS"]  # 0 scripts first
    assert sum(batch.values()) == 12 and set(batch.values()) == {2}
    order2, batch2 = rr.script_batch({k: v - batch.get(k, 0) for k, v in need.items()}, scripts, inv)
    assert sum(batch2.values()) == 10                                 # second run finishes the 22-script shortfall
    _, small = rr.script_batch({"DAAS-TECH": 1, "DAAS-FACTS": 3}, {"DAAS-TECH": 3, "DAAS-FACTS": 1}, {}, limit=3)
    assert small == {"DAAS-FACTS": 2, "DAAS-TECH": 1}
    assert rr.script_batch({c: 0 for c in need}, {}, {}) == ([], {})


def test_usage_counts_every_run_attempt_and_page_and_fails_closed():
    now = dt.datetime(2026, 12, 22, tzinfo=dt.UTC)
    job = {"started_at": "2026-12-01T00:00:00Z", "completed_at": "2026-12-01T00:01:30Z", "conclusion": "success"}      # 2 minutes
    runs = [{"id": i, "run_attempt": 2 if i == 5 else 1} for i in range(130)]

    def fetch(url):
        if "/jobs?" in url:
            return {"jobs": [job]}
        page = int(url.split("page=")[2].split("&")[0])
        return {"workflow_runs": runs[(page - 1) * 100:page * 100]}
    assert rr.fetch_usage("o/r", now.replace(day=1), fetch, now) == 131 * 2

    def broken(url):
        if "/runs/7/" in url:
            raise OSError("api down")
        return fetch(url)
    with pytest.raises(OSError):
        rr.fetch_usage("o/r", now.replace(day=1), broken, now)


# --- 2026-12-23: 47 "publish-ready" were reported while about half could not be published -----------------
def test_blocked_overdue_and_held_videos_are_not_inventory():
    led = _ledger(**{f"F{i}": "DAAS-FACTS" for i in range(8)})
    pub = _scheduled(led)
    for row, state in zip(pub["items"].values(), ["QUARANTINED", "INTENT", "RETIRED_DUPLICATE", "CONFIRMED", "SUBMITTED",
                                                  "SUBMITTED", "RELEASED_ABSENT"]):
        row["state"] = state
    pub["items"]["i-F5"]["due_at"] = "2020-01-01T00:00:00.000Z"          # overdue: does not cover a coming slot
    del pub["items"]["i-F7"]
    assert rr.inventory_by_channel(led, pub) == {"DAAS-FACTS": 3}        # F4 scheduled, F6 proven absent, F7 awaiting review
    led["produced"]["F7"]["at"] = "2026-12-22T01:00:00+00:00"
    led["editorial"] = {"F7": {"decision": "ESCALATE", "at": "2026-12-22T02:00:00Z"}}
    assert rr.inventory_by_channel(led, pub) == {"DAAS-FACTS": 2}        # held by the editorial policy
    led["produced"]["F7"]["at"] = "2026-12-23T17:00:00+00:00"
    assert rr.inventory_by_channel(led, pub) == {"DAAS-FACTS": 3}        # re-rendered since: waiting for its own review


def test_one_channel_without_scripts_asks_for_scripts_even_when_the_total_is_full(monkeypatch):
    monkeypatch.setattr(rr, "_auto_candidates", lambda q: [{"content_id": str(i), "channel_key": "DAAS-FACTS"} for i in range(24)])
    p = rr.plan({}, {})
    assert p["unrendered_total"] == 24 and p["write_scripts"] is True and "DAAS-FACTS" not in p["next_script_batch"]


def test_paused_channels_get_no_new_renders_or_scripts_and_the_others_still_do(req, monkeypatch):
    monkeypatch.setattr(rr, "PRODUCTION_PAUSED", OWNER_PAUSED)
    r = rr.resolve([req("R-20261223-901-auto.json", base(request_id="R-20261223-901", jobs="AUTO", max_jobs=6))], _ledger(), **ON)
    got = {x["content_id"][:3] for x in r["include"]}
    assert got == {"FAC", "FIN", "LUX", "TEC"} and len(r["include"]) == 6
    p = rr.plan({}, {}, queue="omega-one/does-not-exist.json")
    assert p["inventory_target"] == 32 and p["script_target"] == 16 and p["write_scripts"] is True
    assert not OWNER_PAUSED & set(p["next_script_batch"]) and all(p["deficit"][c] == 0 for c in OWNER_PAUSED)


def test_all_six_channels_produce_again_and_held_scripts_are_neither_rendered_nor_counted():
    assert SHIPPED_PAUSED == frozenset()                                 # owner decision 2026-12-30
    ids = [c["content_id"] for c in rr._auto_candidates("ALL")]
    assert rr.HELD_SCRIPTS <= set(ids)                                   # real queued scripts, not typos
    done = {"produced": {i: {"channel_key": "DAAS-FACTS"} for i in ids if i not in rr.HELD_SCRIPTS}}
    p = rr.plan(done, {})
    assert p["unrendered_total"] == 0 and p["file_render"] is False and p["inventory_target"] == 48
    assert {"DAAS-BUSINESS", "MONEY-SYSTEMS"} <= set(p["scripts_needed_per_channel"]) and p["scripts_needed_per_channel"]["MONEY-SYSTEMS"] == 4
