import datetime as dt
import json

from cimos_control import autopilot as ap

NOW = dt.datetime(2026, 12, 9, 6, 30, tzinfo=dt.UTC)
PLAN = {"file_render": True, "requests_needed": 2, "max_jobs": 6, "inventory_total": 42, "unrendered_total": 24}


def test_files_auto_requests_with_autopilot_ids():
    rs = ap.render_requests(PLAN, [], False, "20261209", ["R-20261209-040-auto.json", "R-20261209-701-auto.json"])
    assert [r["request_id"] for r in rs] == ["R-20261209-702", "R-20261209-703"]
    assert all(r["jobs"] == "AUTO" and r["max_jobs"] == 6 and r["phase"] == "produce" for r in rs)


def test_no_request_when_pending_running_or_full():
    assert ap.render_requests(PLAN, ["R-20261209-040"], False, "20261209", []) == []
    assert ap.render_requests(PLAN, [], True, "20261209", []) == []
    assert ap.render_requests({**PLAN, "file_render": False}, [], False, "20261209", []) == []


def test_unhandled_requests(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps({"request_id": "R-20261209-001"})); b.write_text(json.dumps({"request_id": "R-20261209-002"}))
    assert ap.unhandled_requests([str(a), str(b)], {"requests": {"R-20261209-001": {}}}) == ["R-20261209-002"]


def test_ai_health_ok_degraded_and_runway():
    ok = ap.ai_health({"unrendered_total": 23, "inventory_total": 48}, NOW - dt.timedelta(hours=2), 0, NOW)
    assert ok["status"] == "OK"
    bad = ap.ai_health({"unrendered_total": 23, "inventory_total": 48}, NOW - dt.timedelta(hours=9), 0, NOW)
    assert bad["status"] == "AI_DEGRADED" and bad["runway_days_without_ai"] == 5.9
    assert ap.ai_health({"unrendered_total": 24, "inventory_total": 48}, None, 7, NOW)["status"] == "AI_DEGRADED"
    assert ap.ai_health({"unrendered_total": 24, "inventory_total": 48}, None, 1, NOW)["status"] == "OK"
    assert "Runway" in ap.issue_body(bad)


def test_paused_channels_do_not_look_like_an_ai_outage():
    p = {"unrendered_total": 16, "inventory_total": 32, "script_target": 16, "scripts_needed_total": 0}
    assert ap.ai_health(p, None, 0, NOW)["status"] == "OK"
    assert ap.ai_health({**p, "scripts_needed_total": 2}, None, 0, NOW)["status"] == "AI_DEGRADED"


def test_autopilot_dispatch_cannot_loop_or_flood():
    import yaml
    text = {n: open(f".github/workflows/omega-{n}.yml").read() for n in ("autopilot", "ops-requests", "render-requests")}
    w = {n: yaml.safe_load(t) for n, t in text.items()}
    assert w["autopilot"][True]["workflow_run"]["workflows"] == [w["ops-requests"]["name"]]       # a render never wakes the autopilot
    assert "workflow_run" not in w["ops-requests"][True] and "workflow_run" not in w["render-requests"][True]
    assert "/dispatches" not in text["ops-requests"] + text["render-requests"]                     # only the autopilot starts another workflow
    assert text["autopilot"].count("/dispatches") == 2
    assert '[ "$age" -gt 360 ]' in text["autopilot"] and '[ "$rage" -gt 180 ]' in text["autopilot"]   # ops: 6 h old; render: 3 h old
    assert w["autopilot"]["permissions"] == {"contents": "read", "issues": "write", "actions": "write"}
