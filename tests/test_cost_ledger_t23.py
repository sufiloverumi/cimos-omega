from cimos_control import ops_report as orp
from cimos_control import render_request as rr


def test_record_stores_measured_actions_minutes():
    led = rr.empty_ledger()
    rr.record(led, __import__("pathlib").Path("/nonexistent"), {"budget": {"used_minutes": 412, "budget_minutes": 1800}},
              "123", "2026-12-14T12:00:00+00:00")
    assert led["usage"] == {"month": "2026-12", "actions_minutes_used": 412, "budget_minutes": 1800,
                            "measured_at": "2026-12-14T12:00:00+00:00", "run_id": "123"}


def test_record_without_measurement_writes_nothing():
    led = rr.empty_ledger()
    rr.record(led, __import__("pathlib").Path("/nonexistent"), {}, "1", "2026-12-14T12:00:00+00:00")
    assert "usage" not in led


def test_cost_line_unknown_is_never_zero():
    assert "Actions UNKNOWN" in orp.cost_line(None)
    line = orp.cost_line({"month": "2026-12", "actions_minutes_used": 412, "budget_minutes": 1800, "measured_at": "t"})
    assert "412 min in 2026-12" in line and "R2 storage UNKNOWN" in line and "$0 billed" in line
