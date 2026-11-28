import pytest

from cimos_control import batch_runner as br
from cimos_control import recovery_controller as rc


class Prog:
    """Scripted step behaviour: list of outcomes per (item, step); 'ok' or an exception instance."""
    def __init__(self, script): self.script = {k: list(v) for k, v in script.items()}; self.calls = []
    def step(self, item, name, mutating=False):
        def fn(ctx):
            self.calls.append((item, name))
            seq = self.script.get((item, name), ["ok"])
            out = seq.pop(0) if len(seq) > 1 else seq[0]
            if isinstance(out, BaseException): raise out
            return {"ok": True}
        return rc.Step(name, fn, mutating)
    def item(self, iid, steps=(("render", False), ("deliver", True))):
        return br.Item(iid, [self.step(iid, n, m) for n, m in steps])


def test_one_failed_item_does_not_stop_the_others(tmp_path):
    p = Prog({("B", "render"): [ValueError("bad frame")]})
    out = br.run_batch([p.item("A"), p.item("B"), p.item("C")], tmp_path, owner="t")
    assert sorted(out["summary"]["COMPLETE"]) == ["A", "C"] and out["summary"]["FAILED"] == ["B"]


def test_transient_read_only_failure_gets_exactly_one_retry(tmp_path):
    p = Prog({("A", "render"): [TimeoutError("timed out"), "ok"]})
    out = br.run_batch([p.item("A")], tmp_path, owner="t")
    assert out["summary"]["COMPLETE"] == ["A"] and p.calls.count(("A", "render")) == 2


def test_transient_failure_twice_is_failed_after_one_retry(tmp_path):
    p = Prog({("A", "render"): [TimeoutError("timed out")]})
    out = br.run_batch([p.item("A")], tmp_path, owner="t")
    assert out["summary"]["FAILED"] == ["A"] and p.calls.count(("A", "render")) == 2


def test_permanent_error_is_not_retried(tmp_path):
    p = Prog({("A", "render"): [FileNotFoundError("missing.mp4")]})
    br.run_batch([p.item("A")], tmp_path, owner="t")
    assert p.calls.count(("A", "render")) == 1


def test_mutating_step_is_never_retried_even_if_transient(tmp_path):
    p = Prog({("A", "deliver"): [TimeoutError("timed out"), "ok"]})
    out = br.run_batch([p.item("A")], tmp_path, owner="t")
    assert p.calls.count(("A", "deliver")) == 1 and out["summary"]["FAILED"] == ["A"]
    # a resume must NOT re-run it: the controller quarantines the ambiguous mutating step
    br.release_item(tmp_path, "A", human="Owner")
    out2 = br.run_batch([p.item("A")], tmp_path, owner="t")
    assert out2["summary"]["QUARANTINED"] == ["A"] and p.calls.count(("A", "deliver")) == 1


def test_breaker_opens_after_threshold_and_defers_rest_then_half_open_probe_closes_it(tmp_path):
    down = ConnectionError("r2 down")
    p = Prog({(i, "deliver"): [down] for i in "ABC"})
    items = lambda: [p.item(i, steps=(("deliver", False),)) for i in "ABCD"]
    out = br.run_batch(items(), tmp_path, owner="t", max_retries=0)
    assert sorted(out["summary"]["FAILED"]) == ["A", "B"]
    assert sorted(out["summary"]["DEFERRED_BREAKER_OPEN"]) == ["C", "D"] and out["breakers"]["deliver"]["state"] == "OPEN"
    assert ("D", "deliver") not in p.calls
    p.script[("C", "deliver")] = ["ok"]                      # provider recovered
    out2 = br.run_batch(items(), tmp_path, owner="t", max_retries=0)
    assert sorted(out2["summary"]["COMPLETE"]) == ["C", "D"] and out2["breakers"]["deliver"]["state"] == "CLOSED"


def test_half_open_probe_failure_reopens_immediately(tmp_path):
    p = Prog({(i, "deliver"): [ConnectionError("down")] for i in "ABCD"})
    items = lambda: [p.item(i, steps=(("deliver", False),)) for i in "ABCD"]
    br.run_batch(items(), tmp_path, owner="t", max_retries=0)
    out2 = br.run_batch(items(), tmp_path, owner="t", max_retries=0)
    assert out2["summary"]["FAILED"].count("C") == 1 and "D" in out2["summary"]["DEFERRED_BREAKER_OPEN"]


def test_resume_skips_completed_items_and_completed_steps(tmp_path):
    p = Prog({})
    br.run_batch([p.item("A")], tmp_path, owner="t")
    n = len(p.calls)
    br.run_batch([p.item("A"), p.item("B")], tmp_path, owner="t")
    assert p.calls[n:] == [("B", "render"), ("B", "deliver")]


def test_release_requires_failed_item_and_named_human(tmp_path):
    p = Prog({})
    br.run_batch([p.item("A")], tmp_path, owner="t")
    with pytest.raises(ValueError):
        br.release_item(tmp_path, "A", human="Owner")      # COMPLETE, not FAILED
    with pytest.raises(ValueError):
        br.release_item(tmp_path, "nope", human="")


def test_lease_held_item_is_skipped_not_failed(tmp_path):
    p = Prog({})
    ck = br._ckpt(tmp_path, "A")
    rc.atomic_write_json(ck, {"revision": 1, "lease": {"owner": "other", "expires": 9e12}, "steps": {}})
    out = br.run_batch([p.item("A"), p.item("B")], tmp_path, owner="t")
    assert out["summary"]["SKIPPED_LEASE_HELD"] == ["A"] and out["summary"]["COMPLETE"] == ["B"]
