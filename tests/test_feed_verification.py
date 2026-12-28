from datetime import UTC, datetime

from cimos_control import buffer_publish as bp
from cimos_control import publish_ledger as pl

NOW = datetime(2026, 12, 14, 9, 0, tzinfo=UTC)


def _item(cid, ch="DAAS-TECH", due="2026-12-13T14:00:00.000Z", state=pl.SUBMITTED, **kw):
    return {"content_id": cid, "channel_key": ch, "due_at": due, "state": state, "provider_post_id": "p" + cid,
            "media_sha256": "s" + cid, **kw}


def _feed(**videos):
    return {"videos": {vid: {"channel_key": ch, "title": t, "published": p} for vid, (ch, t, p) in videos.items()}}


def _ledger(*items):
    return {"items": {f"{it['channel_key']}::{it['content_id']}": it for it in items}}


def test_exact_title_same_channel_in_window_confirms():
    led = _ledger(_item("TEC-1"))
    out = bp.confirm_from_public_feed(led, _feed(FcXTRj2TTHg=("DAAS-TECH", "Unknown Tracker Alert", "2026-12-13T14:03:18+00:00")),
                                      {"TEC-1": "Unknown Tracker Alert"}, NOW)
    it = led["items"]["DAAS-TECH::TEC-1"]
    assert out["confirmed"] == ["DAAS-TECH::TEC-1"]
    assert it["state"] == pl.CONFIRMED and it["youtube_video_id"] == "FcXTRj2TTHg"
    assert it["verified_by"] == "youtube_public_feed" and it["provider_post_id"] == "pTEC-1"


def test_wrong_channel_wrong_title_or_outside_window_change_nothing():
    for feed in (_feed(v1aaaaaaaaa=("DAAS-FINANCE", "T", "2026-12-13T14:03:00+00:00")),      # other channel
                 _feed(v1aaaaaaaaa=("DAAS-TECH", "T!", "2026-12-13T14:03:00+00:00")),        # title differs
                 _feed(v1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T13:40:00+00:00")),         # 20 min early
                 _feed(v1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T20:30:00+00:00"))):        # 6.5 h late
        led = _ledger(_item("TEC-1"))
        assert bp.confirm_from_public_feed(led, feed, {"TEC-1": "T"}, NOW)["confirmed"] == []
        assert led["items"]["DAAS-TECH::TEC-1"]["state"] == pl.SUBMITTED


def test_quarantined_future_and_already_identified_items_untouched():
    led = _ledger(_item("TEC-1", state=pl.QUARANTINED, reason="BUFFER_STATUS_ERROR"),
                  _item("TEC-2", due="2026-12-14T14:00:00.000Z"),
                  _item("TEC-3", youtube_video_id="x"))
    feed = _feed(a1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T14:01:00+00:00"),
                 b1aaaaaaaaa=("DAAS-TECH", "T2", "2026-12-14T08:59:00+00:00"))
    out = bp.confirm_from_public_feed(led, feed, {"TEC-1": "T", "TEC-2": "T2", "TEC-3": "T"}, NOW)
    assert out["confirmed"] == []
    assert led["items"]["DAAS-TECH::TEC-1"]["state"] == pl.QUARANTINED


def test_video_already_held_by_another_item_is_never_reused():
    led = _ledger(_item("TEC-1"), _item("TEC-0", state=pl.CONFIRMED, youtube_video_id="a1aaaaaaaaa"))
    out = bp.confirm_from_public_feed(led, _feed(a1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T14:01:00+00:00")), {"TEC-1": "T"}, NOW)
    assert out["confirmed"] == [] and led["items"]["DAAS-TECH::TEC-1"]["state"] == pl.SUBMITTED


def test_two_matching_videos_or_two_claimants_are_ambiguous():
    led = _ledger(_item("TEC-1"))
    feed = _feed(a1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T14:01:00+00:00"),
                 b1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T14:05:00+00:00"))
    out = bp.confirm_from_public_feed(led, feed, {"TEC-1": "T"}, NOW)
    assert out == {"confirmed": [], "ambiguous": ["DAAS-TECH::TEC-1"]}
    led = _ledger(_item("TEC-1"), _item("TEC-2", due="2026-12-13T15:00:00.000Z"))
    out = bp.confirm_from_public_feed(led, _feed(a1aaaaaaaaa=("DAAS-TECH", "T", "2026-12-13T15:01:00+00:00")),
                                      {"TEC-1": "T", "TEC-2": "T"}, NOW)
    assert out["confirmed"] == [] and sorted(out["ambiguous"]) == ["DAAS-TECH::TEC-1", "DAAS-TECH::TEC-2"]


def test_missing_title_or_empty_analytics_is_a_no_op():
    led = _ledger(_item("TEC-1"))
    assert bp.confirm_from_public_feed(led, {}, {"TEC-1": "T"}, NOW) == {"confirmed": [], "ambiguous": []}
    assert bp.confirm_from_public_feed(led, _feed(a1aaaaaaaaa=("DAAS-TECH", "", "2026-12-13T14:01:00+00:00")), {}, NOW)["confirmed"] == []


def test_recorded_scheduled_id_confirms_despite_reworded_title():
    led = _ledger(_item("FIN-6", ch="DAAS-FINANCE", scheduled_youtube_id="xOhxFj_1omg"))
    feed = _feed(xOhxFj_1omg=("DAAS-FINANCE", "Inherited IRA 10-Year Rule", "2026-12-13T14:00:28+00:00"))
    out = bp.confirm_from_public_feed(led, feed, {"FIN-6": "Inherited IRA Ten Year Rule"}, NOW)
    it = led["items"]["DAAS-FINANCE::FIN-6"]
    assert out["confirmed"] == ["DAAS-FINANCE::FIN-6"] and it["youtube_video_id"] == "xOhxFj_1omg"


def test_recorded_scheduled_id_on_other_channel_or_outside_window_changes_nothing():
    for ch, pub in (("DAAS-TECH", "2026-12-13T14:00:28+00:00"), ("DAAS-FINANCE", "2026-12-13T21:00:00+00:00")):
        led = _ledger(_item("FIN-6", ch="DAAS-FINANCE", scheduled_youtube_id="xOhxFj_1omg"))
        out = bp.confirm_from_public_feed(led, _feed(xOhxFj_1omg=(ch, "X", pub)), {"FIN-6": "Y"}, NOW)
        assert out["confirmed"] == [] and led["items"]["DAAS-FINANCE::FIN-6"]["state"] == pl.SUBMITTED
