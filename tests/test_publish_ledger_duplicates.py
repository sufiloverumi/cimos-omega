import pytest

from cimos_control import publish_ledger as pl


def _l():
    return {"items": {
        "biz": {"channel_key": "DAAS-BUSINESS", "content_id": "001_llc.mp4", "media_sha256": "NAME:x", "state": "SUBMITTED"},
        "mon": {"channel_key": "MONEY-SYSTEMS", "content_id": "001_llc.mp4", "media_sha256": "NAME:x", "state": "QUARANTINED",
                "reason": "DUPLICATE_DRAFT_HELD: same file as DAAS-BUSINESS draft"},
        "amb": {"channel_key": "DAAS-FACTS", "content_id": "FAC-1", "media_sha256": "m", "state": "QUARANTINED", "reason": "NO_POST_ID_IN_RESPONSE"}}}


def test_held_cross_channel_duplicate_is_retired_and_still_blocks_reuse():
    led = _l()
    assert pl.auto_resolve_duplicates(led, "t") == ["mon"]
    assert led["items"]["mon"]["state"] == pl.RETIRED and "KEPT DAAS-BUSINESS" in led["items"]["mon"]["resolution"]
    assert led["items"]["amb"]["state"] == "QUARANTINED"                  # ambiguous publish is never auto-resolved
    assert pl.auto_resolve_duplicates(led, "t") == []                      # idempotent
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(led, channel_key="DAAS-TECH", content_id="new", media_sha256="NAME:x")   # same file still refused anywhere


def test_duplicate_without_a_live_kept_copy_stays_quarantined():
    led = _l()
    led["items"]["biz"]["state"] = "QUARANTINED"                           # no live copy elsewhere: a human still decides
    assert pl.auto_resolve_duplicates(led, "t") == []
    led = _l()
    led["items"]["biz"]["channel_key"] = "MONEY-SYSTEMS"                   # same channel is not a cross-channel duplicate
    assert pl.auto_resolve_duplicates(led, "t") == []
