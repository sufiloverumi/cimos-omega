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


def test_a_paused_channel_running_dry_is_not_an_exception():
    reg = {**REG, "channels": REG["channels"] + [{"channel_key": "MONEY-SYSTEMS", "slots_local": ["00:00", "12:00"]}]}
    ex = "\n".join(rep.build(PROD, PUB, reg, NOW, None, MAN)["exceptions"])
    assert "EMPTY SLOTS MONEY-SYSTEMS" not in ex and "EMPTY SLOTS DAAS-TECH" in ex and "LOW INVENTORY" in ex
