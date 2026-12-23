import subprocess
import copy
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest
from cimos_control import buffer_publish as bp
from cimos_control import channel_registry as cr
from cimos_control import publish_ledger as pl
from cimos_control import title_style as ts

REG = cr.load_registry(bp.REGISTRY)
NOW = datetime(2026, 11, 28, 0, 0, tzinfo=timezone.utc)   # 16:00 PT Nov 27
CH = [{"id": "chB", "name": "DAAS-Business", "displayName": "DAAS Business", "service": "youtube"},
      {"id": "chM", "name": "The Money Systems", "displayName": "", "service": "youtube"},
      {"id": "chT", "name": "TikTok x", "displayName": "", "service": "tiktok"}]


def rec(**kw):
    r = {"content_id": "BIZ-20261128-001", "channel_key": "DAAS-BUSINESS", "title": "Three habits", "description": "Desc #shorts", "sha256": "a" * 64,
         "status": "DELIVERED", "editorial": {"approved": True}, "delivery": {"media_url": "https://pub.example/v.mp4", "verified_sha256": "a" * 64}, "spec": {"is_fixture": False}}
    r.update(kw); return r


def due(): return bp.next_slot(REG, "DAAS-BUSINESS", NOW)


class Fake:
    def __init__(s, post=None, fail=None, create=None):
        s.calls = []; s.fail = fail; s.created = create; s.post = post
    def call(s, q):
        s.calls.append(q)
        if s.fail: raise s.fail
        return {"createPost": s.created if s.created is not None else {"post": {"id": "P1"}}}
    def get_post(s, pid):
        if isinstance(s.post, Exception): raise s.post
        return s.post


def good_post(d, **kw):
    p = {"id": "P1", "channelId": "chB", "dueAt": bp.iso(d), "text": "Three habits\n\nDesc", "status": "scheduled", "externalLink": None}; p.update(kw); return p


def run(r=None, ledger=None, fake=None, execute=True, confirm=None, d=None, ch="chB"):
    r = r or rec(); ledger = {"items": {}} if ledger is None else ledger; d = d or due(); saves = []
    deps = bp.Deps(call=fake.call if fake else None, get_post=fake.get_post if fake else None, now=lambda: NOW, channels=CH)
    conf = confirm if confirm is not None else f"SCHEDULE {r['content_id']} {bp.iso(d)}"
    out = bp.schedule(r, REG, ledger, ch, d, deps, execute=execute, confirm=conf, save=lambda l: saves.append(copy.deepcopy(l)))
    return out, ledger, saves


def test_no_channel_is_on_hold():
    assert bp.PUBLISHING_HOLDS == frozenset()       # owner decision 2026-12-23: Finance posts daily


def test_finance_hold_blocks_new_bookings_before_creating_an_intent(monkeypatch):
    monkeypatch.setattr(bp, "PUBLISHING_HOLDS", frozenset({"DAAS-FINANCE"}))
    monkeypatch.setattr(bp, "verify_destination", lambda *args: [])
    fake = Fake()
    finance = rec(channel_key="DAAS-FINANCE", content_id="FIN-20261212-006")
    out, ledger, saves = run(r=finance, d=bp.next_slot(REG, "DAAS-FINANCE", NOW), fake=fake)
    assert out == {"status": "REFUSED", "problems": ["CHANNEL_PUBLISHING_ON_HOLD"]}
    assert not ledger["items"] and not saves and not fake.calls


def test_query_uses_customScheduled_and_dueAt_not_shareNow():
    q = bp.build_query(channel_id="c", title='T "q"', description="d", media_url="https://x/v.mp4", due_at=due())
    assert "mode: customScheduled" in q and 'dueAt: "' in q and "shareNow" not in q and '\\"q\\"' in q


def test_posted_title_and_description_carry_an_emoji_and_readback_still_verifies():
    out, _, _ = run(execute=False)
    title = json.loads('"' + re.search(r'short title: "(.*?)" categoryId', out["query"])[1] + '"')
    text = json.loads('"' + re.search(r'text: "(.*?)" channelId', out["query"])[1] + '"')
    assert ts.EMOJI.search(title) and title.startswith("Three habits ") and text.startswith(title + "\n\n")
    assert ts.EMOJI.match(text.split("\n\n")[1]) and "Three habits" in text      # what _verify_readback looks for


def test_next_slot_is_registry_slot_ahead_of_now_and_skips_taken():
    d1 = due(); assert d1 - NOW >= bp.MIN_LEAD
    assert d1.astimezone(bp.ZoneInfo(REG["timezone"])).strftime("%H:%M") in ("10:00", "22:00")
    d2 = bp.next_slot(REG, "DAAS-BUSINESS", NOW, {bp.iso(d1)}); assert d2 > d1


def test_dry_run_makes_no_call_and_no_ledger_write():
    f = Fake(); out, ledger, saves = run(fake=f, execute=False)
    assert out["status"] == "DRY_RUN_OK" and f.calls == [] and ledger == {"items": {}} and saves == []


def test_execute_without_exact_confirmation_is_refused_and_calls_nothing():
    f = Fake(); out, ledger, _ = run(fake=f, confirm="yes")
    assert out["status"] == "REFUSED" and f.calls == [] and ledger == {"items": {}}


def test_happy_path_intent_saved_before_call_and_readback_verified():
    d = due(); f = Fake(post=good_post(d)); seen = []
    orig = f.call; f.call = lambda q: (seen.append(True), orig(q))[1]
    out, ledger, saves = run(fake=f, d=d)
    assert out["status"] == "SCHEDULED_VERIFIED" and len(f.calls) == 1
    assert saves[0]["items"][out["key"]]["state"] == pl.INTENT          # durable before the call
    assert ledger["items"][out["key"]]["state"] == pl.SUBMITTED and ledger["items"][out["key"]]["provider_post_id"] == "P1"


@pytest.mark.parametrize("exc", [TimeoutError("t"), ConnectionError("c")])
def test_ambiguous_call_is_quarantined_and_never_retried(exc):
    f = Fake(fail=exc); out, ledger, _ = run(fake=f)
    assert out["status"] == "QUARANTINED" and len(f.calls) == 1
    out2, _, _ = run(ledger=ledger, fake=f)                              # second attempt must be refused
    assert out2["status"] == "REFUSED" and any("LEDGER_ALREADY_HAS_ITEM" in x for x in out2["problems"]) and len(f.calls) == 1


def test_missing_post_id_quarantines():
    out, ledger, _ = run(fake=Fake(create={"post": {}})); assert out["status"] == "QUARANTINED"


def test_definite_rejection_releases_ledger_so_a_corrected_retry_is_possible():
    out, ledger, _ = run(fake=Fake(create={"message": "bad media"}))
    assert out["status"] == "REJECTED_BY_BUFFER" and ledger["items"][out["key"]]["state"] == pl.RELEASED


@pytest.mark.parametrize("field,val,tag", [("channelId", "other", "CHANNEL"), ("dueAt", "2030-01-01T00:00:00.000Z", "DUE_AT"), ("text", "different", "TEXT"), ("status", "error", "STATUS")])
def test_readback_mismatch_quarantines(field, val, tag):
    d = due(); out, ledger, _ = run(fake=Fake(post=good_post(d, **{field: val})), d=d)
    assert out["status"] == "QUARANTINED" and tag in out["reason"]


def test_readback_exception_quarantines_with_post_id_kept():
    out, ledger, _ = run(fake=Fake(post=RuntimeError("x")))
    assert out["status"] == "QUARANTINED" and ledger["items"][out["key"]]["provider_post_id"] == "P1"


@pytest.mark.parametrize("mut,code", [
    (lambda r: r.update(status="HOLD_EDITORIAL_REVIEW"), "RECORD_NOT_APPROVED"),
    (lambda r: r["editorial"].update(approved=False), "RECORD_NOT_APPROVED"),
    (lambda r: r["delivery"].update(verified_sha256="b" * 64), "DELIVERY_NOT_BYTE_VERIFIED"),
    (lambda r: r.update(spec={"is_fixture": True}), "FIXTURE_RECORD"),
    (lambda r: r.update(channel_key="NOPE"), "UNKNOWN_CHANNEL"),
])
def test_record_gates(mut, code):
    r = rec(); mut(r); out, _, _ = run(r=r, fake=Fake()); assert out["status"] == "REFUSED" and any(code in x for x in out["problems"])


def test_destination_verification_blocks_wrong_name_wrong_service_unknown_and_other_channels_account():
    f = Fake()
    for ch, code in (("chM", "BELONGS_TO MONEY-SYSTEMS"), ("chT", "NOT_YOUTUBE"), ("nope", "NOT_FOUND")):
        out, _, _ = run(fake=f, ch=ch); assert out["status"] == "REFUSED" and any(code in x for x in out["problems"]), out
    assert f.calls == []


def test_due_must_be_future_and_a_registry_slot_and_untaken():
    out, _, _ = run(d=NOW + timedelta(minutes=5), fake=Fake()); assert any("LESS_THAN_15" in x for x in out["problems"]) and any("NOT_A_REGISTRY_SLOT" in x for x in out["problems"])
    d = due(); out1, ledger, _ = run(fake=Fake(post=good_post(d)), d=d)
    r2 = rec(content_id="BIZ-20261128-002", sha256="c" * 64, delivery={"media_url": "https://p/2.mp4", "verified_sha256": "c" * 64})
    out2, _, _ = run(r=r2, ledger=ledger, fake=Fake(), d=d); assert any("SLOT_ALREADY_TAKEN" in x for x in out2["problems"])


def test_same_media_on_any_channel_blocked():
    d = due(); _, ledger, _ = run(fake=Fake(post=good_post(d)), d=d)
    r2 = rec(content_id="BIZ-20261128-009"); d2 = bp.next_slot(REG, "DAAS-BUSINESS", NOW, {bp.iso(d)})
    out, _, _ = run(r=r2, ledger=ledger, fake=Fake(), d=d2); assert any("MEDIA_ALREADY_USED" in x for x in out["problems"])


def test_reconcile_scheduled_states():
    L = {"items": {}}
    for i, st in enumerate(["sent", "scheduled", "error", "weird"]):
        k = pl.begin(L, channel_key="DAAS-BUSINESS", content_id=f"BIZ-20261128-10{i}", media_sha256=f"{i}" * 64); pl.mark_submitted(L, k, f"P{i}")
    posts = {"P0": {"status": "sent", "externalLink": "https://youtu.be/abc"}, "P1": {"status": "scheduled"}, "P2": {"status": "error"}, "P3": {"status": "weird"}}
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=lambda p: posts[p]), lambda l: None)
    assert (len(out["confirmed"]), len(out["still_pending"]), len(out["quarantined"]), len(out["unknown"])) == (1, 1, 1, 1)


def test_reconcile_sent_without_link_is_not_confirmed_and_lookup_failure_is_unknown():
    L = {"items": {}}; k = pl.begin(L, channel_key="DAAS-BUSINESS", content_id="BIZ-20261128-111", media_sha256="9" * 64); pl.mark_submitted(L, k, "P9")
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=lambda p: {"status": "sent"}), lambda l: None); assert out["confirmed"] == [] and L["items"][k]["state"] == pl.SUBMITTED
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=lambda p: (_ for _ in ()).throw(TimeoutError())), lambda l: None); assert out["unknown"] == [k]


def test_cli_dry_run_end_to_end(tmp_path, capsys):
    rp, lp, cp = tmp_path / "r.json", tmp_path / "l.json", tmp_path / "c.json"
    rp.write_text(json.dumps(rec())); cp.write_text(json.dumps(CH))
    code = bp.main(["validate", "--record", str(rp), "--ledger", str(lp), "--buffer-channels", str(cp), "--buffer-channel-id", "chB", "--due", bp.iso(bp.next_slot(REG, "DAAS-BUSINESS", datetime.now(timezone.utc) + timedelta(days=1)))])
    assert code == 0 and "DRY_RUN_OK" in capsys.readouterr().out and not lp.exists()


def test_resolve_channel_id_registry_id_name_match_and_ambiguity():
    allch = CH + [{"id": "6af24d0962b70b94b0d7a8aa", "name": "DAAS Luxury", "displayName": "", "service": "youtube"}]
    assert bp.resolve_channel_id(REG, "DAAS-LUXURY", allch) == "6af24d0962b70b94b0d7a8aa"
    with pytest.raises(RuntimeError, match="NOT_VISIBLE"):
        bp.resolve_channel_id(REG, "DAAS-LUXURY", CH)
    assert bp.resolve_channel_id(REG, "DAAS-BUSINESS", CH) == "chB"
    with pytest.raises(RuntimeError, match="NONE"):
        bp.resolve_channel_id(REG, "DAAS-FACTS", CH)
    with pytest.raises(RuntimeError, match="AMBIGUOUS"):
        bp.resolve_channel_id(REG, "DAAS-BUSINESS", CH + [{"id": "chB2", "name": "DAAS-Business", "service": "youtube"}])


def test_discover_channels_reads_all_orgs():
    calls = []
    def call(q):
        calls.append(q)
        return {"account": {"organizations": [{"id": "o1"}, {"id": "o2"}]}} if "GetOrganizations" in q else {"channels": [{"id": q[-60:]}]}
    assert len(bp.discover_channels(call)) == 2 and all("mutation" not in q for q in calls)


def test_ledger_push_hook_runs_after_every_save_and_failure_aborts_before_buffer_call(tmp_path, monkeypatch, capsys):
    rp, lp, cp, log = tmp_path / "r.json", tmp_path / "l.json", tmp_path / "c.json", tmp_path / "push.log"
    rp.write_text(json.dumps(rec())); cp.write_text(json.dumps(CH))
    d = bp.next_slot(REG, "DAAS-BUSINESS", datetime.now(timezone.utc) + timedelta(days=1))
    calls = []
    monkeypatch.setattr(bp, "_live_deps", lambda: bp.Deps(call=lambda q: calls.append(q) or {"createPost": {"post": {"id": "P1"}}}, get_post=lambda i: good_post(d)))
    monkeypatch.setenv("CIMOS_LEDGER_PUSH_CMD", f"echo x >> {log}")
    argv = ["schedule", "--record", str(rp), "--ledger", str(lp), "--buffer-channels", str(cp), "--buffer-channel-id", "chB", "--due", bp.iso(d), "--execute", "--confirm", f"SCHEDULE BIZ-20261128-001 {bp.iso(d)}"]
    # the pilot's own now() is real time, so the slot is in the future for it too
    assert bp.main(argv) == 0 and len(log.read_text().split()) >= 3 and len(calls) == 1
    monkeypatch.setattr(bp.os, "environ", {**bp.os.environ, "CIMOS_LEDGER_PUSH_CMD": "false"})
    lp.unlink(); calls.clear()
    with pytest.raises(subprocess.CalledProcessError):
        bp.main(argv)
    assert calls == []


# --- credential rejection: release intent only on a conclusive transport 401 ---
def _err(msg):
    return RuntimeError(msg)


def test_http_401_releases_intent_and_reports_credential_rejected():
    out, ledger, saves = run(fake=Fake(fail=_err("BUFFER_HTTP_ERROR status=401 retry_after=0 body={}")))
    assert out["status"] == "CREDENTIAL_REJECTED"
    assert ledger["items"][out["key"]]["state"] == pl.RELEASED
    assert saves[0]["items"][out["key"]]["state"] == pl.INTENT  # intent durable before the call


def test_http_403_is_quarantined_not_released():
    out, ledger, _ = run(fake=Fake(fail=_err("BUFFER_HTTP_ERROR status=403 retry_after=0 body=forbidden")))
    assert out["status"] == "QUARANTINED" and out["credential_problem"] is True
    assert ledger["items"][out["key"]]["state"] == pl.QUARANTINED
    assert ledger["items"][out["key"]]["reason"] == "CREDENTIAL_FORBIDDEN_OUTCOME_UNCONFIRMED"


@pytest.mark.parametrize("msg", [
    "BUFFER_HTTP_ERROR status=502 retry_after=0 body=upstream said BUFFER_HTTP_ERROR status=401",  # 401 only inside the body
    "BUFFER_HTTP_ERROR status=4010 retry_after=0 body=",                                           # not a 401
    "BUFFER_GRAPHQL_ERROR [{'message': 'Unauthorized', 'extensions': {'code': 'UNAUTHENTICATED'}}]",
    "TimeoutError: status=401",                                                                     # wrong prefix
])
def test_anything_short_of_a_transport_401_quarantines(msg):
    out, ledger, _ = run(fake=Fake(fail=_err(msg)))
    assert out["status"] == "QUARANTINED"
    assert ledger["items"][out["key"]]["state"] == pl.QUARANTINED


def test_graphql_auth_error_is_flagged_as_credential_problem_but_quarantined():
    out, _, _ = run(fake=Fake(fail=_err("BUFFER_GRAPHQL_ERROR [{'extensions': {'code': 'UNAUTHENTICATED'}}]")))
    assert out["status"] == "QUARANTINED" and out.get("credential_problem") is True


def test_released_401_item_can_be_rescheduled_but_quarantined_403_blocks():
    _, ledger, _ = run(fake=Fake(fail=_err("BUFFER_HTTP_ERROR status=401 retry_after=0 body=")))
    out2, _, _ = run(ledger=ledger, fake=Fake(post=None))
    assert out2["status"] != "REFUSED"  # 401 freed the slot and media for a corrected attempt
    _, ledger3, _ = run(fake=Fake(fail=_err("BUFFER_HTTP_ERROR status=403 retry_after=0 body=")))
    out4, _, _ = run(ledger=ledger3, fake=Fake())
    assert out4["status"] == "REFUSED" and any("LEDGER_ALREADY_HAS_ITEM" in p for p in out4["problems"])


def test_reconcile_flags_credential_problem_from_anchored_status_only():
    ledger = {"items": {"k": {"state": pl.SUBMITTED, "provider_post_id": "P1", "channel_key": "DAAS-BUSINESS", "media_sha256": "x"}}}
    f = Fake(post=_err("BUFFER_HTTP_ERROR status=403 retry_after=0 body="))
    out = bp.reconcile_scheduled(ledger, bp.Deps(get_post=f.get_post), save=lambda l: None)
    assert out["credential_problem"] is True and out["unknown"] == ["k"]
    assert ledger["items"]["k"]["state"] == pl.SUBMITTED  # lookup failure never changes state


def test_intent_durably_records_approval_and_delivery_url_before_the_call():
    r = rec(editorial={"approved": True, "by": "Editor Name", "at": "2026-12-01T18:00:00+00:00", "sha256": "a" * 64})
    d = due()
    out, ledger, saves = run(r=r, fake=Fake(post=good_post(due())), d=d)
    first = next(iter(saves[0]["items"].values()))           # the INTENT save, before Buffer was called
    assert first["state"] == pl.INTENT and first["media_url"] == "https://pub.example/v.mp4"
    assert first["approved_by"] == "Editor Name" and first["approved_at"] == "2026-12-01T18:00:00+00:00"
    assert out["status"] == "SCHEDULED_VERIFIED"


def test_multikey_get_post_lookup_error_is_not_missing():
    """2026-12-03 regression: one account erroring made 14 live posts look MISSING and they were quarantined."""
    def raw(q, k):
        if k == "k2":
            raise RuntimeError("BUFFER_HTTP_ERROR status=503")
        if k == "k3":
            raise RuntimeError("BUFFER_GRAPHQL_ERROR Post not found")
        return {"post": None}
    m = bp.MultiKeyBuffer(["k1", "k2"], raw)
    with pytest.raises(RuntimeError, match="BUFFER_POST_LOOKUP_INCOMPLETE"):
        m.get_post("P1")
    assert bp.MultiKeyBuffer(["k1", "k2"], lambda q, k: {"post": None}).get_post("P1") == {}
    assert bp.MultiKeyBuffer(["k1", "k3"], raw).get_post("P1") == {}      # GraphQL "not found" is a clean answer
    assert bp.MultiKeyBuffer(["k1", "k2"], lambda q, k: {"post": {"id": "P1", "status": "scheduled"}} if k == "k2" else {"post": None}).get_post("P1")["id"] == "P1"
    L = {"items": {}}; k = pl.begin(L, channel_key="DAAS-TECH", content_id="TEC-20261203-001", media_sha256="7" * 64); pl.mark_submitted(L, k, "P1")
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=m.get_post), lambda l: None)
    assert out["unknown"] == [k] and L["items"][k]["state"] == pl.SUBMITTED


def test_missing_quarantine_is_requalified_only_from_its_own_post():
    L = {"items": {}}
    for i in range(5):
        kk = pl.begin(L, channel_key="DAAS-FINANCE", content_id=f"FIN-20261203-00{i}", media_sha256=f"{i}" * 64); pl.mark_submitted(L, kk, f"P{i}")
        L["items"][kk].update(state=pl.QUARANTINED, reason="BUFFER_STATUS_MISSING")
    ks = list(L["items"])
    L["items"][ks[4]]["reason"] = "READBACK_MISMATCH TEXT"          # other reasons are never auto-released
    posts = {"P0": {"id": "P0", "status": "sent", "externalLink": "https://www.youtube.com/watch?v=rUEICVTcAGA"},
             "P1": {"id": "P1", "status": "scheduled"}, "P2": {}, "P4": {"id": "P4", "status": "scheduled"}}
    def get(p):
        if p == "P3":
            raise RuntimeError("BUFFER_POST_LOOKUP_INCOMPLETE")
        return posts[p]
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=get), lambda l: None)
    it = [L["items"][x] for x in ks]
    assert it[0]["state"] == pl.CONFIRMED and it[0]["youtube_video_id"] == "rUEICVTcAGA" and it[0]["requalified_from"] == "BUFFER_STATUS_MISSING"
    assert it[1]["state"] == pl.SUBMITTED and it[1]["buffer_status"] == "SCHEDULED" and "reason" not in it[1]
    assert it[2]["state"] == pl.QUARANTINED and it[3]["state"] == pl.QUARANTINED and it[4]["state"] == pl.QUARANTINED
    assert out["requalified"] == ks[:2] and ks[3] in out["unknown"]


# T36: Buffer request budget (key slot 1 exhausted its quota on 2026-12-13)
def _sub(L, cid, pid, due_at=None):
    k = pl.begin(L, channel_key="DAAS-FINANCE", content_id=cid, media_sha256=cid[-3:] * 21 + "a")
    pl.mark_submitted(L, k, pid)
    if due_at:
        L["items"][k]["due_at"] = due_at
    return k


def test_reconcile_reads_only_the_window_and_stale_items_once_a_day():
    now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    L = {"items": {}}
    future = _sub(L, "FIN-20261213-101", "Pf", bp.iso(now + timedelta(hours=5)))
    soon = _sub(L, "FIN-20261213-102", "Ps", bp.iso(now + timedelta(minutes=30)))
    recent = _sub(L, "FIN-20261213-103", "Pr", bp.iso(now - timedelta(hours=20)))
    old = _sub(L, "FIN-20261213-104", "Po", bp.iso(now - timedelta(hours=100)))
    draft = _sub(L, "FIN-20261213-105", "Pd")
    reads = []
    get = lambda p: reads.append(p) or {"status": "scheduled"}
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=get), lambda l: None, now=now)
    assert sorted(reads) == ["Pd", "Po", "Pr", "Ps"] and out["not_due_yet"] == [future]
    assert L["items"][old]["checked_at"] == bp.iso(now) and "checked_at" not in L["items"][recent]
    assert L["items"][future]["state"] == pl.SUBMITTED          # skipping a read never changes state
    reads.clear()
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=get), lambda l: None, now=now + timedelta(hours=3))
    assert "Po" not in reads and out["stale_checked_recently"] == [old]
    reads.clear()
    bp.reconcile_scheduled(L, bp.Deps(get_post=get), lambda l: None, now=now + timedelta(hours=25))
    assert "Po" in reads and "Pd" in reads


def test_confirmed_items_are_never_read():
    L = {"items": {}}; k = _sub(L, "FIN-20261213-106", "Pc"); pl.confirm(L, k, "Pc")
    reads = []
    bp.reconcile_scheduled(L, bp.Deps(get_post=lambda p: reads.append(p) or {}), lambda l: None)
    assert reads == []


def test_rate_limited_key_is_not_called_again_and_requests_are_counted():
    sent = []

    def raw(q, k):
        sent.append(k)
        if k == "k1":
            raise RuntimeError("BUFFER_HTTP_ERROR status=429 retry_after=1369702 body=Too many requests")
        return {"post": {"id": "P1", "status": "scheduled"}}
    m = bp.MultiKeyBuffer(["k1", "k2"], raw)
    for _ in range(5):
        assert m.get_post("P1")["id"] == "P1"
    assert sent.count("k1") == 1 and sent.count("k2") == 5
    assert m.requests == {1: 1, 2: 5} and m.rate_limited == {"k1"}
    m2 = bp.MultiKeyBuffer(["k1", "k2"], lambda q, k: (_ for _ in ()).throw(RuntimeError("BUFFER_HTTP_ERROR status=429 x")) if k == "k1" else {"post": None})
    for _ in range(2):                                             # a skipped key never turns "missing" into proof
        with pytest.raises(RuntimeError, match="LOOKUP_INCOMPLETE"):
            m2.get_post("P1")
    assert m2.requests == {1: 1, 2: 2}


def test_channel_hint_routes_lookups_to_the_owning_key_first():
    sent = []

    def raw(q, k):
        sent.append(k)
        return {"post": {"id": "P", "status": "scheduled"}} if k == "k2" else {"post": None}
    m = bp.MultiKeyBuffer(["k1", "k2"], raw)
    L = {"items": {}}
    for i in range(4):
        _sub(L, f"FIN-20261213-2{i}0", f"P{i}")
    bp.reconcile_scheduled(L, bp.Deps(call=m.call, get_post=m.get_post), lambda l: None)
    assert sent == ["k1", "k2", "k2", "k2", "k2"]                 # 5 requests instead of 8


def test_ops_cycle_reports_buffer_request_counts():
    from cimos_control import ops_request as orq
    m = bp.MultiKeyBuffer(["k1", "k2"], lambda q, k: {})
    m.requests = {1: 3, 2: 7}; m.rate_limited = {"k1"}
    out = orq.buffer_request_count(bp.Deps(call=m.call))
    assert out == {"total": 10, "by_key_slot": {"1": 3, "2": 7}, "rate_limited_key_slots": [1]}
    assert orq.buffer_request_count(bp.Deps(call=lambda q: {})) == {}


def test_query_sets_youtube_type_short_explicitly_t24():
    # Buffer's YouTube metadata declares `type` (short | regularVideo) as required; OMEGA only ships vertical Shorts.
    q = bp.build_query(channel_id="c", title="T", description="d", media_url="https://x/v.mp4", due_at=due())
    assert "youtube: { type: short title:" in q and "regularVideo" not in q


def test_graphql_validation_error_is_a_definite_rejection_not_a_quarantine_t24():
    class Raising:
        def call(self, q): raise RuntimeError("BUFFER_GRAPHQL_ERROR [{'message': 'Value \"short\" does not exist in \"YoutubePostType\" enum.', 'extensions': {'code': 'GRAPHQL_VALIDATION_FAILED'}}]")
        def get_post(self, i): raise AssertionError("no readback after a validation failure")
    out, ledger, saves = run(fake=Raising(), execute=True)
    assert out["status"] == "REJECTED_GRAPHQL_VALIDATION"
    item = ledger["items"][out["key"]]
    assert item["state"] == bp.pl.RELEASED and item["reason"].startswith("REJECTED_GRAPHQL_VALIDATION")


def test_other_graphql_errors_still_quarantine_t24():
    assert not bp.graphql_validation_failed(RuntimeError("BUFFER_GRAPHQL_ERROR [{'message': 'Internal server error'}]"))
    assert not bp.graphql_validation_failed(RuntimeError("BUFFER_HTTP_ERROR status=500 Unknown argument"))
    assert bp.graphql_validation_failed(RuntimeError("BUFFER_GRAPHQL_ERROR Unknown argument \"type\" on field"))


def test_quarantined_error_records_buffers_own_reason_read_only():
    """8 BUFFER_STATUS_ERROR quarantines carried no cause (2026-12-15): the reader never asked Buffer why."""
    sent = []

    def raw(q, k):
        assert "mutation" not in q
        sent.append((k, "GetPostError" in q))
        if k == "k1":
            raise RuntimeError("BUFFER_HTTP_ERROR status=429 x")
        if "GetPostError" in q:
            return {"post": {"id": "PX", "error": {"message": "Daily limit " + "a" * 40}}}
        return {"post": {"id": "PX", "status": "error", "externalLink": None}}
    m = bp.MultiKeyBuffer(["k1", "k2"], raw)
    L = {"items": {}}
    k = _sub(L, "FAC-20261215-001", "PX")
    deps = bp.Deps(call=m.call, get_post=m.get_post, get_post_error=m.get_post_error)
    L["items"][k].update(state=pl.QUARANTINED, reason="BUFFER_STATUS_ERROR")          # an existing quarantine is back-filled
    bp.reconcile_scheduled(L, deps, lambda l: None)
    it = L["items"][k]
    assert it["state"] == pl.QUARANTINED and it["reason"] == "BUFFER_STATUS_ERROR"
    assert it["buffer_error"] == "Daily limit [redacted]"
    n = len(sent)
    bp.reconcile_scheduled(L, deps, lambda l: None)
    assert len(sent) == n                                                              # recorded once, never read again


def test_unreadable_error_reason_never_breaks_reconcile():
    L = {"items": {}}
    k = _sub(L, "FAC-20261215-002", "PY")
    def boom(*a, **kw): raise RuntimeError("schema changed")
    out = bp.reconcile_scheduled(L, bp.Deps(get_post=lambda p: {"id": p, "status": "error"}, get_post_error=boom), lambda l: None)
    assert out["quarantined"] == [k] and "buffer_error" not in L["items"][k]
