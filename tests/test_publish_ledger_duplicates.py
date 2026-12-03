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


def _legacy():
    return {"items": {
        "a": {"channel_key": "DAAS-BUSINESS", "content_id": "002_gov.mp4", "media_sha256": "NAME:2", "state": "SUBMITTED",
              "provider_post_id": "6af52c77cb4c7286fd0d6ffa", "buffer_status": "DRAFT"},
        "b": {"channel_key": "DAAS-BUSINESS", "content_id": "004_sam.mp4", "media_sha256": "NAME:4", "state": "SUBMITTED",
              "provider_post_id": "6af52c792f7f0a6952e8870f", "buffer_status": "SCHEDULED", "due_at": "2026-12-09T18:00:00.000Z"},
        "c": {"channel_key": "MONEY-SYSTEMS", "content_id": "003_cap.mp4", "media_sha256": "NAME:3", "state": "SUBMITTED",
              "provider_post_id": "6af52c80bc9f3773a1b851ef", "buffer_status": "DRAFT"},
        "d": {"channel_key": "DAAS-FACTS", "content_id": "FAC-1", "media_sha256": "m", "state": "SUBMITTED",
              "provider_post_id": "not-on-the-list", "buffer_status": "DRAFT"}}}


def test_legacy_drafts_retire_only_when_live_draft_unscheduled_and_unapproved():
    led = _legacy()
    out = pl.retire_legacy_drafts(led, "t", live_pending={"a", "b", "d"}, approved_ids=set())
    assert out == ["a"]                                   # b is scheduled; c was not confirmed live this cycle; d not listed
    assert led["items"]["a"]["state"] == pl.RETIRED_LEGACY and led["items"]["a"]["provider_post_id"]   # record preserved
    assert [led["items"][k]["state"] for k in "bcd"] == ["SUBMITTED"] * 3
    led2 = _legacy()
    assert pl.retire_legacy_drafts(led2, "t", {"a", "c"}, approved_ids={"003_cap.mp4"}) == ["a"]     # approved content kept
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(led, channel_key="DAAS-TECH", content_id="x", media_sha256="NAME:2")                 # file never reused
