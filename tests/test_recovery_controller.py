import pytest
from cimos_control.recovery_controller import ConflictError, LeaseHeld, Step, load, release_step, run, _save


def counter():
    calls = {}
    def mk(name, fail=False, out=None):
        def fn(ctx):
            calls[name] = calls.get(name, 0) + 1
            if fail:
                raise RuntimeError("boom")
            return out or {"n": calls[name]}
        return fn
    return calls, mk


def test_runs_all_steps_and_persists(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    r = run([Step("a", mk("a")), Step("b", mk("b"), True)], ck, owner="x")
    assert r["status"] == "COMPLETE" and load(ck)["steps"]["b"]["status"] == "DONE"


def test_resume_skips_done_steps(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    steps = [Step("a", mk("a")), Step("b", mk("b", fail=True))]
    assert run(steps, ck, owner="x")["status"] == "STOPPED_FAILED"
    steps2 = [Step("a", mk("a")), Step("b", mk("b"))]
    assert run(steps2, ck, owner="x")["status"] == "COMPLETE"
    assert calls["a"] == 1 and calls["b"] == 2


def test_failure_stops_before_later_steps(tmp_path):
    calls, mk = counter()
    run([Step("a", mk("a", fail=True)), Step("b", mk("b"))], tmp_path / "c.json", owner="x")
    assert "b" not in calls


def test_mutating_step_left_started_is_quarantined_not_rerun(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    doc = load(ck); doc["steps"]["pub"] = {"status": "STARTED"}; _save(ck, doc, 0)
    r = run([Step("pub", mk("pub"), mutating=True)], ck, owner="x")
    assert r["status"] == "STOPPED_QUARANTINED" and "pub" not in calls


def test_mutating_failure_quarantined_on_resume(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    run([Step("pub", mk("pub", fail=True), True)], ck, owner="x")
    r = run([Step("pub", mk("pub"), True)], ck, owner="x")
    assert r["status"] == "STOPPED_QUARANTINED" and calls["pub"] == 1


def test_readonly_step_left_started_is_rerun(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    doc = load(ck); doc["steps"]["rd"] = {"status": "STARTED"}; _save(ck, doc, 0)
    assert run([Step("rd", mk("rd"))], ck, owner="x")["status"] == "COMPLETE" and calls["rd"] == 1


def test_release_requires_human_and_quarantine(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    run([Step("pub", mk("pub", fail=True), True)], ck, owner="x")
    run([Step("pub", mk("pub"), True)], ck, owner="x")
    with pytest.raises(ValueError):
        release_step(ck, "pub", human=" ")
    release_step(ck, "pub", human="owner")
    assert run([Step("pub", mk("pub"), True)], ck, owner="x")["status"] == "COMPLETE"


def test_lease_blocks_second_owner_until_expiry(tmp_path):
    calls, mk = counter(); ck = tmp_path / "c.json"
    doc = load(ck); doc["lease"] = {"owner": "other", "expires": 1000}; _save(ck, doc, 0)
    with pytest.raises(LeaseHeld):
        run([Step("a", mk("a"))], ck, owner="me", now=lambda: 500)
    assert run([Step("a", mk("a"))], ck, owner="me", now=lambda: 2000)["status"] == "COMPLETE"


def test_stale_revision_write_rejected(tmp_path):
    ck = tmp_path / "c.json"; doc = load(ck); _save(ck, doc, 0)
    with pytest.raises(ConflictError):
        _save(ck, {"revision": 0, "steps": {}}, 0)


def test_blocked_step_stops_cleanly_and_resumes(tmp_path):
    from cimos_control.recovery_controller import Blocked
    ck = tmp_path / "c.json"; state = {"ready": False}
    def wait(ctx):
        if not state["ready"]:
            raise Blocked("HUMAN_ACTION")
        return {"ok": 1}
    steps = [Step("a", lambda c: {}), Step("w", wait), Step("z", lambda c: {})]
    assert run(steps, ck, owner="x")["status"] == "STOPPED_BLOCKED" and load(ck)["steps"]["w"]["status"] == "BLOCKED"
    state["ready"] = True
    assert run(steps, ck, owner="x")["status"] == "COMPLETE"
