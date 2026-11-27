import pytest
from cimos_control import recovery_manifest as rm

B = rm.R2_PUBLIC_BASE
NOW = "2026-11-27T22:00:00Z"
ok = lambda url: (200, "video/mp4", 1000)


def c(cid, ch="DAAS-FACTS", url=None, **kw):
    d = {"content_id": cid, "channel_key": ch, "media_url": url if url is not None else f"{B}/x/{cid}.mp4"}
    d.update(kw)
    return d


def status(cands, **kw):
    return [i["status"] for i in rm.classify(cands, now=NOW, probe=kw.pop("probe", ok), **kw)]


@pytest.mark.parametrize("key", list(rm.CHANNELS))
def test_all_six_channels_accepted(key):
    assert status([c("A", key)]) == [rm.READY]

def test_exactly_six_channels():
    assert set(rm.CHANNELS) == {"DAAS-FACTS", "DAAS-BUSINESS", "MONEY-SYSTEMS",
                                "DAAS-LUXURY", "DAAS-TECH", "DAAS-FINANCE"}

def test_unknown_channel_not_remapped():
    r = rm.classify([c("A", "DAAS-SIDE-HUSTLES")], now=NOW, probe=ok)[0]
    assert r["status"] == rm.UNKNOWN_CHANNEL and r["channel_key"] == "DAAS-SIDE-HUSTLES"

def test_missing_identity():
    assert status([c("")]) == [rm.MISSING_IDENTITY]

def test_duplicate_content_id_second_held():
    assert status([c("A"), c("A", "DAAS-TECH")]) == [rm.READY, rm.DUPLICATE_CONTENT_ID]

def test_duplicate_hash_across_channels_held():
    assert status([c("A", sha256="ab"), c("B", "DAAS-TECH", sha256="AB")]) == [rm.READY, rm.DUPLICATE_MEDIA_HASH]

def test_failed_candidate_does_not_reserve_identity():
    bad = lambda u: (404, "text/html", 0)
    first = rm.classify([c("A")], now=NOW, probe=bad)[0]["status"]
    assert first == rm.MEDIA_INACCESSIBLE
    assert status([c("A"), c("A")]) == [rm.READY, rm.DUPLICATE_CONTENT_ID]

def test_already_published_blocked():
    assert status([c("A")], published_ids={"A"}) == [rm.ALREADY_PUBLISHED]

def test_expired_artifact_without_durable_url():
    assert status([c("A", url="", artifact_expires_at="2026-11-01T00:00:00Z")]) == [rm.ARTIFACT_EXPIRED]
    assert status([c("A", artifact_expired=True)]) == [rm.ARTIFACT_EXPIRED]

def test_expired_artifact_with_verified_r2_url_still_ready():
    assert status([c("A", artifact_expires_at="2026-11-01T00:00:00Z")]) == [rm.READY]

@pytest.mark.parametrize("resp", [(403, "video/mp4", 5), (200, "text/html", 5), (200, "video/mp4", 0)])
def test_inaccessible_media(resp):
    assert status([c("A")], probe=lambda u: resp) == [rm.MEDIA_INACCESSIBLE]

def test_probe_exception_is_inaccessible():
    def boom(u): raise OSError("dns")
    assert status([c("A")], probe=boom) == [rm.MEDIA_INACCESSIBLE]

def test_no_probe_means_hold_never_ready():
    assert rm.classify([c("A")], now=NOW, probe=None)[0]["status"] == rm.MEDIA_NOT_VERIFIED

def test_foreign_host_rejected_without_probe_call():
    called = []
    r = rm.classify([c("A", url="https://drive.google.com/x")], now=NOW,
                    probe=lambda u: called.append(u) or (200, "video/mp4", 1))[0]
    assert r["status"] == rm.MEDIA_INACCESSIBLE and not called

def test_manifest_counts_cap_and_never_publishes():
    cands = [c(f"F{i}") for i in range(3)] + [c("T0", "DAAS-TECH")]
    m = rm.build_manifest(cands, now=NOW, probe=ok, per_channel_cap=2)
    assert m["channels"]["DAAS-FACTS"] == {"display_name": "DAAS-Facts", "ready": 2, "held": 1}
    assert m["channels"]["DAAS-TECH"]["ready"] == 1 and m["publishes"] is False
    assert [i["status"] for i in m["items"]][2] == "OVER_CHANNEL_CAP"

def test_blocked_channel_does_not_consume_other_quota():
    m = rm.build_manifest([c("A", "DAAS-BUSINESS", url="")], now=NOW, probe=ok)
    assert m["channels"]["DAAS-BUSINESS"]["ready"] == 0 and m["channels"]["DAAS-FACTS"]["ready"] == 0
