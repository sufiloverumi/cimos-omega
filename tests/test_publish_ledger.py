import pytest
from cimos_control import publish_ledger as pl


def new(l=None, ch="DAAS-BUSINESS", cid="C1", sha="aa"):
    l = {} if l is None else l
    return l, pl.begin(l, channel_key=ch, content_id=cid, media_sha256=sha)


def test_same_content_cannot_begin_twice():
    l, _ = new()
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(l, channel_key="DAAS-BUSINESS", content_id="C1", media_sha256="bb")


def test_same_media_blocked_even_on_other_channel():
    l, _ = new()
    with pytest.raises(pl.DuplicatePublish, match="MEDIA_ALREADY_USED"):
        pl.begin(l, channel_key="MONEY-SYSTEMS", content_id="C2", media_sha256="aa")


def test_llc_duplicate_scenario_second_draft_blocked():
    l, _ = new(sha="llc")
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(l, channel_key="MONEY-SYSTEMS", content_id="LLC-DRAFT-2", media_sha256="llc")


def test_recover_confirms_when_provider_has_it_else_quarantines_never_resubmits():
    l, k1 = new(cid="C1", sha="a1"); pl.mark_submitted(l, k1)
    k2 = pl.begin(l, channel_key="DAAS-TECH", content_id="C2", media_sha256="a2")  # crashed at INTENT
    s = pl.recover(l, lambda it: "POST9" if it["content_id"] == "C1" else None)
    assert s == {"confirmed": [k1], "quarantined": [k2]}
    assert l["items"][k1]["state"] == pl.CONFIRMED and l["items"][k2]["state"] == pl.QUARANTINED


def test_quarantined_blocks_rebegin_until_human_release():
    l, k = new(); l["items"][k]["state"] = pl.QUARANTINED
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(l, channel_key="DAAS-BUSINESS", content_id="C1", media_sha256="aa")
    with pytest.raises(pl.DuplicatePublish):
        pl.release(l, k, human="")
    pl.release(l, k, human="owner")
    assert pl.begin(l, channel_key="DAAS-BUSINESS", content_id="C1", media_sha256="aa") == k


def test_confirmed_is_terminal_for_submit():
    l, k = new(); pl.confirm(l, k, "P1")
    with pytest.raises(pl.DuplicatePublish):
        pl.mark_submitted(l, k)


def test_recover_ignores_confirmed_items():
    l, k = new(); pl.confirm(l, k, "P1")
    assert pl.recover(l, lambda it: None) == {"confirmed": [], "quarantined": []}
