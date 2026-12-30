from datetime import UTC, datetime

from cimos_control import ops_report as rep

REG = {"timezone": "America/Los_Angeles", "channels": [
    {"channel_key": "DAAS-FACTS", "slots_local": ["01:00", "13:00"]}, {"channel_key": "DAAS-TECH", "slots_local": ["06:00", "18:00"]}]}
NOW = datetime(2026, 12, 2, 23, 0, tzinfo=UTC)          # Wed 15:00 PT
PUB = {"items": {
    "a": {"channel_key": "DAAS-FACTS", "content_id": "FAC-1", "state": "CONFIRMED", "due_at": "2026-12-02T21:00:00.000Z",
          "youtube_video_id": "ADCMRh9iZUI"},
    "b": {"channel_key": "DAAS-TECH", "content_id": "TEC-1", "state": "SUBMITTED", "due_at": "2026-12-02T14:00:00.000Z"},  # 9 h late
    "c": {"channel_key": "DAAS-TECH", "content_id": "TEC-2", "state": "SUBMITTED", "due_at": "2026-12-03T02:00:00.000Z"},
    "d": {"channel_key": "DAAS-FACTS", "content_id": "FAC-2", "state": "SUBMITTED", "due_at": "2026-12-02T22:00:00.000Z"},  # 1 h ago
    "q": {"channel_key": "DAAS-FACTS", "content_id": "X", "state": "QUARANTINED", "reason": "DUP"}}}
PROD = {"produced": {"FAC-1": {}, "TEC-1": {}, "TEC-2": {}, "FAC-2": {}},
        "released": {"TEC-3": {"channel_key": "DAAS-TECH"}}}
MAN = [{"items": [{"content_id": "FAC-9", "channel_key": "DAAS-FACTS"}, {"content_id": "FAC-1", "channel_key": "DAAS-FACTS"}]}]


def test_report_counts_inventory_and_lists_only_real_exceptions():
    r = rep.build(PROD, PUB, REG, NOW, None, MAN)
    assert r["published_total"] == 1 and r["published_24h"][0]["youtube_video_id"] == "ADCMRh9iZUI"
    assert r["awaiting_confirmation"] == ["FAC-2"]                       # within 2 h of due: not an exception yet
    ex = "\n".join(r["exceptions"])
    assert "OVERDUE TEC-1" in ex and "QUARANTINED X" in ex and "LOW SCRIPTS: 1" in ex and "FAC-2" not in ex
    t = r["per_channel"]["DAAS-TECH"]
    assert t["scheduled_ahead"] == 1 and t["released_unscheduled"] == 1 and t["covered_until"] == "Wed Dec 02 18:00 PT"
    assert r["per_channel"]["DAAS-FACTS"]["unrendered_scripts"] == 1
    assert r["audience"]["DAAS-FACTS"] == "UNKNOWN"                       # no analytics: UNKNOWN, never 0


def test_rendered_markdown_has_every_section():
    md = rep.render(rep.build(PROD, PUB, REG, NOW, None, MAN))
    for h in ("## Exceptions", "## Channels", "## Published in the last 24 h", "## Next 24 h", "## Cost and revenue"):
        assert h in md
    assert "https://www.youtube.com/watch?v=ADCMRh9iZUI" in md and "Revenue: UNKNOWN" in md


def test_old_failure_already_on_the_channel_feed_is_not_an_owner_decision():
    pub = {"items": {"q": {**PUB["items"]["b"], "state": "QUARANTINED", "reason": "BUFFER_STATUS_ERROR"}}}
    prod = {"produced": {}, "released": {"TEC-1": {"channel_key": "DAAS-TECH", "title": "USB-C Law"}}}
    v = {"channel_key": "DAAS-TECH", "title": "USB-C Law", "published": "2026-12-02T20:00:00+00:00"}
    r = rep.build(prod, pub, REG, NOW, {"videos": {"vid1": v}})
    assert r["already_public"] == {"TEC-1": "vid1"} and "TEC-1" not in "\n".join(r["exceptions"])
    assert "never re-post" in rep.render(r) and pub["items"]["q"]["state"] == "QUARANTINED"      # ledger untouched
    for videos in ({"vid1": {**v, "channel_key": "DAAS-FACTS"}}, {"vid1": v, "vid2": v}, {"vid1": {**v, "title": "USB-C"}},
                   {"vid1": {**v, "published": "2026-12-01T00:00:00+00:00"}}):                    # wrong, ambiguous or older: still reported
        assert "QUARANTINED TEC-1" in "\n".join(rep.build(prod, pub, REG, NOW, {"videos": videos})["exceptions"])


def test_a_paused_channel_running_dry_is_not_an_exception(monkeypatch):
    monkeypatch.setattr(rep.render_request, "PRODUCTION_PAUSED", frozenset({"MONEY-SYSTEMS"}))
    reg = {**REG, "channels": REG["channels"] + [{"channel_key": "MONEY-SYSTEMS", "slots_local": ["00:00", "12:00"]}]}
    ex = "\n".join(rep.build(PROD, PUB, reg, NOW, None, MAN)["exceptions"])
    assert "EMPTY SLOTS MONEY-SYSTEMS" not in ex and "EMPTY SLOTS DAAS-TECH" in ex and "LOW INVENTORY" in ex


def _buf(cid, state, due, **kw):
    return {"channel_key": "DAAS-FACTS", "content_id": cid, "state": state, "due_at": due, **kw}


def test_a_failing_buffer_route_is_reported_once_with_the_posts_at_risk():
    err = {"reason": "BUFFER_STATUS_ERROR"}
    moved = _buf("F2", "INTENT", "2026-12-03T21:00:00Z", route="backup", buffer_history=[{"due_at": "2026-12-02T09:00:00Z", **err}])
    items = [_buf("OK", "CONFIRMED", "2026-12-01T09:00:00Z"), _buf("F1", "QUARANTINED", "2026-12-01T21:00:00Z", **err), moved,
             _buf("N1", "SUBMITTED", "2026-12-03T09:00:00Z"), _buf("N2", "SUBMITTED", "2026-12-04T09:00:00Z", route="backup")]
    r = rep.build({"produced": {}, "released": {}}, {"items": dict(enumerate(items))}, REG, NOW)
    line = next(e for e in r["exceptions"] if e.startswith("BUFFER ROUTE FAILING"))
    assert "last 2" in line and "N1" in line and "N2" not in line and r["per_channel"]["DAAS-FACTS"]["at_risk"] == 1
    assert "WAITING FOR UPLOAD F2" not in "\n".join(r["exceptions"])                      # only claimed items are reported as waiting
    moved["claimed_by"] = "operator"
    assert "WAITING FOR UPLOAD F2" in "\n".join(rep.build({"produced": {}, "released": {}}, {"items": dict(enumerate(items))}, REG, NOW)["exceptions"])
    only = [i for i in items if i["content_id"] != "N2"]
    assert rep.build({"produced": {}, "released": {}}, {"items": dict(enumerate(only))}, REG, NOW)["per_channel"]["DAAS-FACTS"]["health"] == "RED"
    items.append(_buf("OK2", "CONFIRMED", "2026-12-02T20:00:00Z"))                      # one later success clears it
    assert rep.build({"produced": {}, "released": {}}, {"items": dict(enumerate(items))}, REG, NOW)["buffer_failures"] == 0
    assert rep.buffer_route_failing(items[:2], NOW) == 0                                  # a single failure is not a pattern


def test_render_capacity_is_exhausted_short_ok_or_unknown_never_zero():
    u = {"month": "2026-12", "budget_minutes": 3000, "measured_at": "2026-12-27T18:37:10+00:00"}
    now = datetime(2026, 12, 30, 18, tzinfo=UTC)
    c = rep.capacity({**u, "actions_minutes_used": 3005}, now)
    assert c["status"] == "EXHAUSTED" and c["reset"] == datetime(2027, 1, 1, tzinfo=UTC)
    assert rep.capacity({**u, "actions_minutes_used": 2500}, now)["status"] == "SHORT"
    assert rep.capacity({**u, "actions_minutes_used": 1000}, now)["status"] == "OK"
    for bad in (None, {**u, "month": "2026-11", "actions_minutes_used": 5}, {**u, "actions_minutes_used": None}):
        assert rep.capacity(bad, now)["status"] == "UNKNOWN"
    assert "UNKNOWN" in rep.capacity_line(rep.capacity(None, now))


def test_health_and_spares_do_not_count_blocked_or_claimed_videos():
    items = [_buf("B1", "QUARANTINED", "2026-12-01T09:00:00Z", reason="BUFFER_STATUS_ERROR"),
             _buf("W1", "QUARANTINED", "2026-12-04T09:00:00Z", reason="INTENT_WITHOUT_POST_ID", claimed_by="x", route="backup")]
    prod = {"produced": {}, "released": {c: {"channel_key": "DAAS-FACTS", "title": c} for c in ("B1", "W1", "S1")}}
    r = rep.build(prod, {"items": dict(enumerate(items))}, REG, NOW)
    f = r["per_channel"]["DAAS-FACTS"]
    assert (f["spare"], f["blocked"], f["health"]) == (1, 2, "RED")
    ex = "\n".join(r["exceptions"])
    assert "WAITING FOR UPLOAD W1" in ex and "OWNER DECISION: QUARANTINED B1" in ex and "QUARANTINED W1" not in ex
    assert "## Health" in rep.render(r)
