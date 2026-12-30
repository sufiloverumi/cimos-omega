import copy
import io
import json
import urllib.error
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml

from cimos_control import omega_direct as od
from cimos_control import publish_ledger as pl

NOW = datetime(2026, 12, 30, 19, 0, tzinfo=UTC)                     # Wed 11:00 PT
CFG = json.loads(Path("config/omega_direct_v1.json").read_text())
REG = json.loads(Path(od.REGISTRY).read_text())
IDS = {c["channel_key"]: c["youtube_channel_id"] for c in REG["channels"]}
FAC = "DAAS-FACTS"
ENV = {"YT_UPLOAD_CLIENT_ID": "id", "YT_UPLOAD_CLIENT_SECRET": "sec", "YT_UPLOAD_REFRESH_DAAS_FACTS": "tok"}
ERR = {"state": pl.QUARANTINED, "reason": "BUFFER_STATUS_ERROR", "provider_post_id": "p1", "buffer_error": "limit"}


def rel(cid, ch=FAC, **kw):
    return {"channel_key": ch, "title": f"Why {cid} Works in 5 Days", "description": "Five days of facts. #DAASFacts #Shorts", "media_url": "https://m/" + cid,
            "verified_sha256": "s" + cid, "approved_media_sha256": "s" + cid, "approved_by": "policy", "delivered_at": "2026-12-23T00:00:00Z", **kw}


def item(cid, ch=FAC, **kw):
    return {"channel_key": ch, "content_id": cid, "media_sha256": "s" + cid, **kw}


def led(*items):
    return {"items": {pl.key_for(i["channel_key"], i["content_id"]): i for i in items}}


class Store:
    def __init__(self, pub, released):
        self.pub, self.prod, self.before = pub, {"released": released}, None

    def load(self):
        return copy.deepcopy(self.pub), self.prod

    def commit(self, change, attempts=6):
        if self.before:                                              # another writer gets in first
            f, self.before = self.before, None
            f(self.pub)
        p = copy.deepcopy(self.pub)
        if not change(p):
            return False
        self.pub = p
        return True

    def it(self, cid, ch=FAC):
        return self.pub["items"][pl.key_for(ch, cid)]


class YT:
    def __init__(self, ch=FAC, uploads=(), fail=None):
        self.ch, self.list, self.fail, self.calls, self.videos = IDS.get(ch, ch), list(uploads), fail, [], {}

    def channel(self):
        return self.ch, "UU"

    def uploads(self, _):
        return list(self.list)

    def video(self, vid):
        return self.videos.get(vid, {})

    def insert(self, title, desc, at, data):
        self.calls.append((title, at))
        if self.fail:
            raise self.fail
        vid = f"v{len(self.calls)}"
        self.videos[vid] = {"channel": self.ch, "privacy": "private", "publish_at": at.replace(".000Z", "Z")}
        return vid


def go(store, yt, *, execute=True, now=NOW, env=ENV, cfg=CFG, run_id="r1"):
    return od.run(cfg, REG, store, env, execute=execute, now=lambda: now, login=lambda *a: yt, media=lambda u, s: b"mp4", run_id=run_id)


def test_without_logins_nothing_happens_and_the_run_is_green():
    r = go(Store(led(), {"FAC-1": rel("FAC-1")}), None, env={})
    assert not r["problems"] and {c["status"] for c in r["channels"].values()} == {"NOT_AUTHORIZED"}


def test_first_upload_is_one_private_test_then_the_channel_goes_live():
    st, yt = Store(led(), {c: rel(c) for c in ("FAC-1", "FAC-2", "FAC-3")}), YT()
    r = go(st, yt)
    assert [u["content_id"] for u in r["uploaded"]] == ["FAC-1"] and not r["problems"]
    i = st.it("FAC-1")
    assert (i["state"], i["route"], i["scheduled_youtube_id"], i["due_at"]) == (pl.SUBMITTED, od.ROUTE, "v1", "2026-12-31T21:00:00.000Z")
    assert go(st, yt, run_id="r2")["uploaded"] == []                  # one in flight until it is public
    yt.videos["v1"]["privacy"] = "public"
    r = go(st, yt, now=NOW + timedelta(hours=27), run_id="r3")
    assert st.it("FAC-1")["state"] == pl.CONFIRMED and st.it("FAC-1")["youtube_video_id"] == "v1"
    assert [u["publish_at"] for u in r["uploaded"]] == ["2027-01-01T21:00:00.000Z", "2027-01-02T21:00:00.000Z"]    # one a day


def test_wrong_channel_login_never_uploads():
    st, yt = Store(led(), {"FAC-1": rel("FAC-1")}), YT("DAAS-TECH")
    r = go(st, yt)
    assert "WRONG_CHANNEL" in r["problems"][0] and not yt.calls and st.pub == led()


@pytest.mark.parametrize("it, free", [
    ({"state": pl.SUBMITTED, "provider_post_id": "p"}, False),                                        # still queued in Buffer
    ({"state": pl.CONFIRMED, "youtube_video_id": "x"}, False),
    ({"state": pl.QUARANTINED, "reason": "BUFFER_STATUS_MISSING", "provider_post_id": "p"}, False),   # may have been sent
    ({"state": pl.QUARANTINED, "reason": "INTENT_WITHOUT_POST_ID", "route": "zapier-youtube-backup"}, False),   # another route's claim
    ({**ERR, "due_at": "2026-12-30T18:30:00.000Z"}, False),                                          # failed only 30 minutes ago
    ({**ERR, "due_at": "2026-12-30T09:45:00.000Z"}, True),
    ({"state": pl.RELEASED}, True)])
def test_only_conclusively_unpublished_items_are_free(it, free):
    p = led(item("FAC-1", **it))
    assert (od.ineligible("FAC-1", rel("FAC-1"), p, CFG, NOW) is None) is free


def test_same_media_elsewhere_held_and_undelivered_items_are_never_free():
    other = item("FAC-9", state=pl.CONFIRMED) | {"media_sha256": "sFAC-1"}
    assert od.ineligible("FAC-1", rel("FAC-1"), led(other), CFG, NOW) == "MEDIA_ALREADY_USED"
    assert od.ineligible("FAC-20261222-001", rel("FAC-20261222-001"), led(), CFG, NOW) == "HELD"
    assert od.ineligible("FAC-1", rel("FAC-1", verified_sha256="zz"), led(), CFG, NOW) == "NOT_DELIVERED"


def test_a_title_already_on_the_channel_is_never_uploaded_again():
    st, yt = Store(led(), {"FAC-1": rel("FAC-1")}), YT(uploads=[{"id": "old", "title": "Why FAC-1 Works in 5 Days", "privacy": "private"}])
    r = go(st, yt)
    assert r["channels"][FAC]["already_on_channel"] == ["FAC-1"] and not yt.calls and st.pub == led()


def test_a_failed_buffer_post_is_recovered_with_its_history():
    st, yt = Store(led(item("FAC-1", due_at="2026-12-30T09:45:00.000Z", **ERR)), {"FAC-1": rel("FAC-1")}), YT()
    go(st, yt)
    i = st.it("FAC-1")
    assert i["state"] == pl.SUBMITTED and i["buffer_history"][0]["provider_post_id"] == "p1" and "reason" not in i


def test_losing_the_race_for_the_ledger_means_no_upload():
    st, yt = Store(led(), {"FAC-1": rel("FAC-1")}), YT()

    def rival(p):
        p["items"].update(led(item("FAC-1", state=pl.SUBMITTED, provider_post_id="b", due_at="2026-12-31T21:00:00.000Z"))["items"])
    real, n = st.commit, [0]

    def commit(change, attempts=6):
        n[0] += 1
        st.before = rival if n[0] == 1 else None
        return real(change, attempts)
    st.commit = commit
    go(st, yt)
    assert not yt.calls and st.it("FAC-1")["provider_post_id"] == "b"


def test_an_unclear_upload_is_quarantined_then_found_or_freed_but_never_repeated_blindly():
    st, yt = Store(led(), {"FAC-1": rel("FAC-1")}), YT(fail=TimeoutError())
    r = go(st, yt)
    assert st.it("FAC-1")["reason"] == od.UNCLEAR and od.UNCLEAR in r["problems"][0]
    yt.fail = None
    go(st, yt, now=NOW + timedelta(hours=1), run_id="r2")
    assert len(yt.calls) == 1                                         # too early to conclude anything
    found = copy.deepcopy(st)
    yt2 = YT(uploads=[{"id": "real", "title": "Why FAC-1 Works in 5 Days"}])
    go(found, yt2, now=NOW + timedelta(hours=1), run_id="r2")
    assert found.it("FAC-1")["scheduled_youtube_id"] == "real" and not yt2.calls
    go(st, yt, now=NOW + timedelta(hours=3), run_id="r3")
    assert len(yt.calls) == 2 and st.it("FAC-1")["state"] == pl.SUBMITTED


def test_a_refusal_frees_the_video_and_stops_that_channel_only():
    st, yt = Store(led(), {"FAC-1": rel("FAC-1"), "FAC-2": rel("FAC-2")}), YT(fail=od.Refused("400 uploadLimitExceeded"))
    r = go(st, yt)
    assert len(yt.calls) == 1 and st.it("FAC-1")["state"] == pl.RELEASED and "uploadLimitExceeded" in r["problems"][0]


def test_days_queued_in_a_failing_buffer_are_free_but_a_working_buffer_keeps_them():
    q = item("FAC-Q", state=pl.SUBMITTED, provider_post_id="b", due_at="2026-12-30T21:00:00.000Z")
    live = item("FAC-0", state=pl.CONFIRMED, route=od.ROUTE, due_at="2026-12-28T21:00:00.000Z")
    args = (FAC, "FAC-1", led(q, live), REG, CFG, NOW)
    assert od.next_free(*args, True).day == 30 and od.next_free(*args, False).day == 31
    assert od.next_free(FAC, "FAC-1", led(q), REG, CFG, NOW, True).day == 31          # test stage: private for at least 4 hours
    assert od.next_free(FAC, "FAC-Q", led(q, live), REG, CFG, NOW, False).day == 30   # its own old booking does not block it


def test_an_expired_topic_gets_no_slot():
    cfg = {**CFG, "expires": {"FAC-1": "2026-12-30T20:00:00Z"}}
    assert od.next_free(FAC, "FAC-1", led(), REG, cfg, NOW, False) is None


def test_check_mode_changes_nothing():
    st, yt = Store(led(), {"FAC-1": rel("FAC-1")}), YT()
    r = go(st, yt, execute=False)
    assert "FAC-1" in r["channels"][FAC]["would_upload"][0] and not yt.calls and st.pub == led()


def test_ledger_commit_reapplies_the_change_after_a_rejected_push(tmp_path):
    pushes = []

    def sync(a):
        if a == "checkout":
            (tmp_path / "publish_ledger.json").write_text('{"items": {}, "n": %d}' % len(pushes)); (tmp_path / "production_ledger.json").write_text("{}")
            return True
        pushes.append(json.loads((tmp_path / "publish_ledger.json").read_text()))
        return len(pushes) == 3
    assert od.Ledger(tmp_path, sync).commit(lambda p: p.update(mine=1) or True)
    assert [p["n"] for p in pushes] == [0, 1, 2] and all(p["mine"] for p in pushes)


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_login_needs_the_upload_permission_and_errors_never_show_a_credential():
    ok = {"access_token": "AT", "scope": "https://www.googleapis.com/auth/youtube.readonly"}
    with pytest.raises(od.RouteError, match="UPLOAD_PERMISSION_MISSING"):
        od.YouTube.login("i", "s", "SECRETVALUE", lambda *a, **k: Resp(json.dumps(ok).encode()))

    def denied(req, **k):
        raise urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO(b'{"error": "invalid_grant"}'))
    with pytest.raises(od.RouteError) as e:
        od.YouTube.login("i", "s", "SECRETVALUE", denied)
    assert str(e.value) == "LOGIN_REJECTED invalid_grant"


def test_upload_request_is_private_scheduled_disclosed_and_attempted_once():
    seen = []

    def opener(req, **k):
        seen.append(req)
        return Resp(b'{"id": "abc"}')
    assert od.YouTube("AT", opener).insert("T", "Text #One #Shorts", "2026-12-31T21:00:00.000Z", b"MP4") == "abc"
    meta = json.loads(seen[0].data.split(b"\r\n\r\n")[1].split(b"\r\n--")[0])
    assert meta["status"] == {"privacyStatus": "private", "publishAt": "2026-12-31T21:00:00.000Z", "selfDeclaredMadeForKids": False,
                              "containsSyntheticMedia": True, "embeddable": True} and meta["snippet"]["tags"] == ["One", "Shorts"]

    def broken(req, **k):
        seen.append(req)
        raise urllib.error.HTTPError("u", 503, "x", {}, io.BytesIO(b""))
    with pytest.raises(urllib.error.HTTPError):                       # 5xx is unclear, not a refusal
        od.YouTube("AT", broken).insert("T", "d", "x", b"m")
    assert len(seen) == 2


def test_config_matches_the_registry_and_the_workflow_passes_every_login():
    assert set(CFG["order"]) == set(CFG["channels"]) == set(IDS)
    for c in REG["channels"]:
        assert CFG["channels"][c["channel_key"]]["daily_slot"] in c["slots_local"]
    w = yaml.safe_load(Path(".github/workflows/omega-direct-youtube.yml").read_text())
    env = w["jobs"]["direct"]["env"]
    for ch in IDS:
        n = "YT_UPLOAD_REFRESH_" + ch.replace("-", "_")
        assert env[n] == "${{ secrets.%s }}" % n
    assert w["permissions"] == {"contents": "write"} and "push" not in w[True]
