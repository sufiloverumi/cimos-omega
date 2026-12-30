import re
from zoneinfo import ZoneInfo
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml

from cimos_control import buffer_publish as bp
from cimos_control import channel_registry as cr
from cimos_control import ops_request as op
from cimos_control import publish_ledger as pl

NOW = datetime(2026, 12, 1, 18, 0, tzinfo=UTC)          # 10:00 PT
SHA = "a" * 64
PROD = {"produced": {"FAC-20261120-001": {"channel_key": "DAAS-FACTS", "media_sha256": SHA, "run_id": "46506519183",
                                          "at": "2026-11-30T20:31:24+00:00", "route": "omega-pilot produce (manual dispatch)"},
                     "TEC-20261120-001": {"channel_key": "DAAS-TECH", "media_sha256": "b" * 64, "run_id": "777",
                                          "at": "2026-12-01T02:00:00+00:00"}},
        "requests": {}}
APPROVAL = {"approved_by": "Pat Editor", "approved_at": "2026-12-01T17:30:00Z", "media_sha256": SHA,
            "notes": "Watched full video on phone; facts match USGS; captions readable"}


def rel(**kw):
    r = {"request_id": "O-20261201-001", "action": "release", "requested_by": "ChatGPT for DAAS Management",
         "content_id": "FAC-20261120-001", "approval": dict(APPROVAL)}
    for k, v in kw.items():
        if k.startswith("a_"):
            r["approval"][k[2:]] = v
        else:
            r[k] = v
    return r


@pytest.fixture
def req(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / op.REQ_DIR).mkdir(parents=True)

    def write(name, obj):
        p = Path(op.REQ_DIR) / name
        p.write_text(obj if isinstance(obj, str) else json.dumps(obj))
        return str(p)
    return write


def test_valid_release_resolves_with_the_right_artifact_name(req):
    a = req("O-20261201-001-fac.json", rel())
    b = req("O-20261201-002-tec.json", rel(request_id="O-20261201-002", content_id="TEC-20261120-001", a_media_sha256="b" * 64))
    r = op.resolve([a, b], PROD, {"items": {}}, NOW)
    assert not r["refused"], r
    arts = {x["content_id"]: x["artifact"] for x in r["release"]}
    assert arts == {"FAC-20261120-001": "produced-46506519183", "TEC-20261120-001": "produced-TEC-20261120-001-777"}


@pytest.mark.parametrize("kw,code", [
    ({"a_approved_by": "ChatGPT"}, "APPROVER_AI_CANNOT_APPROVE"),
    ({"a_approved_by": "Claude (on behalf of owner)"}, "APPROVER_AI_CANNOT_APPROVE"),
    ({"a_approved_by": "OMEGA autopilot"}, "APPROVER_AI_CANNOT_APPROVE"),
    ({"a_approved_by": ""}, "APPROVER_HUMAN_NAME_REQUIRED"),
    ({"a_media_sha256": "c" * 64}, "APPROVAL_IS_FOR_DIFFERENT_MEDIA"),
    ({"a_media_sha256": "short"}, "APPROVAL_MEDIA_SHA256_REQUIRED"),
    ({"a_approved_at": "2026-12-02T00:00:00Z"}, "APPROVED_AT_IN_THE_FUTURE"),
    ({"a_approved_at": "2026-11-30T19:00:00Z"}, "APPROVED_BEFORE_THE_VIDEO_EXISTED"),
    ({"a_approved_at": "yesterday"}, "APPROVED_AT_ISO_UTC_REQUIRED"),
    ({"a_notes": "ok"}, "APPROVAL_NOTES_REQUIRED"),
    ({"content_id": "FAC-20261120-009"}, "NOT_IN_PRODUCTION_LEDGER"),
    ({"request_id": "R-20261201-001"}, "REQUEST_ID_FORMAT"),
    ({"surprise": 1}, "UNKNOWN_KEYS"),
    ({"action": "publish_now"}, "UNKNOWN_ACTION"),
    ({"approval": "yes"}, "APPROVAL_OBJECT_REQUIRED"),
])
def test_release_without_genuine_hash_bound_human_approval_is_refused(req, kw, code):
    r = op.resolve([req("O-20261201-001-x.json", rel(**kw))], PROD, {"items": {}}, NOW)
    assert not r["release"] and any(p.startswith(code) for p in r["refused"][0]["problems"]), r


def test_released_or_already_scheduled_content_cannot_be_released_again(req):
    f = req("O-20261201-001-x.json", rel())
    done = {**PROD, "released": {"FAC-20261120-001": {}}}
    assert op.resolve([f], done, {"items": {}}, NOW)["refused"][0]["problems"] == ["ALREADY_RELEASED"]
    pub = {"items": {"k": {"content_id": "FAC-20261120-001", "state": pl.SUBMITTED}}}
    assert op.resolve([f], PROD, pub, NOW)["refused"][0]["problems"] == ["ALREADY_IN_PUBLISH_LEDGER"]


def test_request_ids_are_used_once_and_same_content_once_per_run(req):
    a = req("O-20261201-001-a.json", rel())
    b = req("O-20261201-002-b.json", rel(request_id="O-20261201-002"))
    r = op.resolve([a, b], PROD, {"items": {}}, NOW)
    assert len(r["release"]) == 1 and r["refused"][0]["problems"] == ["CONTENT_ALREADY_RELEASED_IN_THIS_RUN"]
    closed = {**PROD, "ops_requests": {"O-20261201-001": {"state": "REFUSED"}, "O-20261201-002": {"state": "DONE"}}}
    assert op.resolve([a, b], closed, {"items": {}}, NOW) == {"release": [], "reconcile": [], "recover": [], "refused": []}


def test_recover_needs_a_quarantined_item_and_a_human(req):
    k = pl.key_for("MONEY-SYSTEMS", "001_llc_vs_s_corp.mp4")
    pub = {"items": {k: {"channel_key": "MONEY-SYSTEMS", "content_id": "001_llc_vs_s_corp.mp4", "state": pl.QUARANTINED, "media_sha256": "x"}}}
    good = {"request_id": "O-20261201-003", "action": "recover", "requested_by": "ChatGPT", "channel_key": "MONEY-SYSTEMS",
            "content_id": "001_llc_vs_s_corp.mp4", "released_by": "Pat Owner", "reason": "Deleted the duplicate draft in Buffer myself"}
    assert op.resolve([req("O-20261201-003-r.json", good)], PROD, pub, NOW)["recover"][0]["released_by"] == "Pat Owner"
    bad = {**good, "request_id": "O-20261201-004", "released_by": "ChatGPT"}
    assert "RELEASER_AI_CANNOT_APPROVE (name a human)" in op.resolve([req("O-20261201-004-r.json", bad)], PROD, pub, NOW)["refused"][0]["problems"]


def _delivered(sha=SHA):
    return {"content_id": "FAC-20261120-001", "channel_key": "DAAS-FACTS", "status": "DELIVERED", "sha256": sha, "title": "Why does ice float?",
            "description": "d", "bytes": 1, "duration_s": 53.8,
            "delivery": {"media_url": "https://pub-x.r2.dev/v.mp4", "metadata_url": "https://pub-x.r2.dev/m.json", "verified_sha256": sha}}


def test_record_release_persists_approval_and_verified_delivery_and_rejects_other_bytes():
    item = {"request_id": "O-20261201-001", "content_id": "FAC-20261120-001", "approval": APPROVAL}
    prod = json.loads(json.dumps(PROD))
    gh = {"reviewer": "sufiloverumi", "comment": "watched", "environment": "omega-release"}
    with pytest.raises(RuntimeError, match="NO_GITHUB_ENVIRONMENT_APPROVAL"):
        op.record_release(json.loads(json.dumps(PROD)), item, _delivered(), "99", "t")          # name + hash alone: refused
    op.record_release(prod, item, _delivered(), "99", "2026-12-01T18:05:00Z", gh)
    r = prod["released"]["FAC-20261120-001"]
    assert r["github_approval"]["reviewer"] == "sufiloverumi" and r["media_source"] == "artifact"
    assert (r["approved_by"], r["approved_media_sha256"], r["verified_sha256"], r["media_url"]) == ("Pat Editor", SHA, SHA, "https://pub-x.r2.dev/v.mp4")
    rec = op.delivered_record(prod, "FAC-20261120-001")
    assert rec["status"] == "DELIVERED" and rec["editorial"]["approved"] and rec["delivery"]["verified_sha256"] == rec["sha256"] == SHA
    with pytest.raises(RuntimeError, match="DELIVERY_NOT_VERIFIED"):
        op.record_release(json.loads(json.dumps(PROD)), item, _delivered("d" * 64), "99", "t", gh)


def test_human_release_may_append_only_an_allowlisted_disclosure(req):
    ok = op.resolve([req("O-20261201-001-x.json", rel(description_append=" Education only."))], PROD, {"items": {}}, NOW)
    assert not ok["refused"] and ok["release"][0]["description_append"] == " Education only."
    plain = op.resolve([req("O-20261201-002-x.json", rel(request_id="O-20261201-002"))], PROD, {"items": {}}, NOW)
    assert plain["release"][0]["description_append"] == ""
    bad = op.resolve([req("O-20261201-003-x.json", rel(request_id="O-20261201-003", description_append=" Guaranteed 20% returns!"))],
                     PROD, {"items": {}}, NOW)
    assert not bad["release"] and bad["refused"][0]["problems"][0].startswith("DESCRIPTION_APPEND_MUST_BE_ONE_OF")


def test_record_release_applies_the_disclosure_once_and_records_the_original():
    gh = {"reviewer": "sufiloverumi", "comment": "watched", "environment": "omega-release"}
    item = {"request_id": "O-20261201-001", "content_id": "FAC-20261120-001", "approval": APPROVAL, "description_append": " Education only."}
    prod = json.loads(json.dumps(PROD))
    op.record_release(prod, item, _delivered(), "99", "t", gh)
    r = prod["released"]["FAC-20261120-001"]
    assert r["description"] == "d Education only." and r["description_corrected"]["append"] == " Education only."
    assert op.delivered_record(prod, "FAC-20261120-001")["description"] == "d Education only."
    prod2, d = json.loads(json.dumps(PROD)), {**_delivered(), "description": "Cash flow basics. Education only."}
    op.record_release(prod2, item, d, "99", "t", gh)                                       # already present: unchanged
    assert prod2["released"]["FAC-20261120-001"]["description"] == "Cash flow basics. Education only."
    assert "description_corrected" not in prod2["released"]["FAC-20261120-001"]
    with pytest.raises(RuntimeError, match="DESCRIPTION_APPEND_NOT_ALLOWED"):
        op.record_release(json.loads(json.dumps(PROD)), {**item, "description_append": " Buy now"}, _delivered(), "99", "t", gh)


# --- scheduling with live Buffer capacity ---------------------------------------------------------
REG = cr.load_registry(bp.REGISTRY)
CHANNELS = [{"id": "ch-fac", "name": "DAAS Facts", "displayName": "DAAS-Facts", "service": "youtube", "organizationId": "orgB"},
            {"id": "6af24d2e62b70b94b0d7a9b4", "name": "DAAS Tech", "displayName": "DAAS-Tech", "service": "youtube", "organizationId": "orgB"}]


class FakeBuffer:
    def __init__(self, queue=None, limit=False, fail=()):
        self.queue, self.limit, self.fail, self.created = queue or {}, limit, set(fail), []

    def call(self, q):
        ch = "ch-fac" if "ch-fac" in q else "6af24d2e62b70b94b0d7a9b4"
        if "dailyPostingLimits" in q:
            if "limits" in self.fail:
                raise TimeoutError
            return {"dailyPostingLimits": [{"channelId": ch, "isAtLimit": self.limit, "scheduled": 1}]}
        if "query Queue" in q:
            if "queue" in self.fail:
                raise TimeoutError
            return {"posts": {"edges": [{"node": {"id": "x", "dueAt": d, "channelId": ch, "status": "scheduled"}} for d in self.queue.get(ch, [])],
                              "pageInfo": {"hasNextPage": False, "endCursor": None}}}
        if "createPost" in q:
            due = q.split('dueAt: "')[1].split('"')[0]
            self.created.append((ch, due))
            return {"createPost": {"post": {"id": f"p{len(self.created)}", "dueAt": due, "channelId": ch, "status": "scheduled", "text": q}}}
        raise AssertionError(q)

    def get_post(self, pid):
        ch, due = self.created[int(pid[1:]) - 1]
        return {"id": pid, "channelId": ch, "dueAt": due, "status": "scheduled", "text": "Why does ice float?"}


def _released(*cids):
    prod = json.loads(json.dumps(PROD)); prod["released"] = {}
    for i, cid in enumerate(cids):
        key = "DAAS-FACTS" if cid.startswith("FAC") else "DAAS-TECH"
        prod["released"][cid] = {"stage": "DELIVERED", "channel_key": key, "approved_by": "Pat Editor", "approved_at": "t",
                                 "approved_media_sha256": f"{i}" * 64, "verified_sha256": f"{i}" * 64, "media_url": f"https://r2/{cid}.mp4",
                                 "title": "Why does ice float?", "description": "d", "delivered_at": f"2026-12-01T1{i}:00:00Z"}
    return prod


def _run(fake, prod, pub=None):
    pub = pub if pub is not None else {"items": {}}
    deps = bp.Deps(call=fake.call, get_post=fake.get_post, now=lambda: NOW)
    return op.schedule_pending(prod, pub, REG, deps, lambda led: None, CHANNELS, execute=True), pub


def test_finance_hold_keeps_existing_booking_and_allows_other_channels(monkeypatch):
    monkeypatch.setattr(bp, "PUBLISHING_HOLDS", frozenset({"DAAS-FINANCE"}))
    fake = FakeBuffer()
    prod = _released("FIN-20261212-001", "FIN-20261212-006", "FAC-20261120-001")
    for cid, row in prod["released"].items():
        if cid.startswith("FIN-"):
            row["channel_key"] = "DAAS-FINANCE"
    existing = {"content_id": "FIN-20261212-001", "channel_key": "DAAS-FINANCE",
                "state": "SUBMITTED", "media_sha256": "0" * 64, "due_at": "2026-12-25T05:00:00Z"}
    out, pub = _run(fake, prod, {"items": {"booked": existing.copy()}})
    assert [(x["content_id"], x["status"]) for x in out] == [
        ("FIN-20261212-006", "SKIPPED_CHANNEL_ON_HOLD"), ("FAC-20261120-001", "SCHEDULED_VERIFIED")]
    assert pub["items"]["booked"] == existing
    assert [channel for channel, _ in fake.created] == ["ch-fac"]


def test_schedules_fifo_into_slots_free_in_ledger_and_live_buffer_queue():
    fake = FakeBuffer(queue={"ch-fac": ["2026-12-01T21:00:00Z"]})     # 13:00 PT slot taken by a hand-made Buffer post
    out, pub = _run(fake, _released("FAC-20261120-001", "FAC-20261120-002"))
    assert [o["status"] for o in out] == ["SCHEDULED_VERIFIED", "SCHEDULED_VERIFIED"]
    assert [d for _, d in fake.created] == [bp.iso(bp.parse_utc(x)) for x in ("2026-12-02T21:15:00Z", "2026-12-03T21:30:00Z")]  # one post per 24 h 15 min: 13:15, then 13:30 PT
    assert all(i["state"] == pl.SUBMITTED for i in pub["items"].values())
    out2, _ = _run(fake, _released("FAC-20261120-001", "FAC-20261120-002"), pub)             # idempotent: nothing new
    assert out2 == [] and len(fake.created) == 2


def test_unknown_capacity_or_posting_limit_never_schedules_and_other_channels_continue():
    prod = _released("FAC-20261120-001", "TEC-20261120-001")
    for broken in ("Queue", "Limits"):                     # Facts capacity unreadable; Tech healthy
        fake = FakeBuffer()
        fake_call = fake.call
        fake.call = lambda q, f=fake_call, b=broken: (_ for _ in ()).throw(TimeoutError()) if "ch-fac" in q and b in q else f(q)
        out, _ = _run(fake, prod)
        st = {o["content_id"]: o["status"] for o in out}
        assert st["FAC-20261120-001"] == "CAPACITY_UNKNOWN" and st["TEC-20261120-001"] == "SCHEDULED_VERIFIED"
        assert all(ch == "6af24d2e62b70b94b0d7a9b4" for ch, _ in fake.created)
    out, _ = _run(FakeBuffer(limit=True), _released("FAC-20261120-001"))
    assert out[0]["status"] == "SKIPPED_AT_POSTING_LIMIT"


def test_live_occupancy_reads_all_pages_and_fails_closed_on_bad_shape():
    pages = [{"posts": {"edges": [{"node": {"dueAt": "2026-12-02T09:00:00.000Z", "channelId": "c"}}], "pageInfo": {"hasNextPage": True, "endCursor": "n"}}},
             {"posts": {"edges": [{"node": {"dueAt": "2026-12-02T21:00:00Z", "channelId": "c"}}], "pageInfo": {"hasNextPage": False, "endCursor": None}}}]
    seen = []
    assert bp.live_occupancy(lambda q: (seen.append(q), pages[len(seen) - 1])[1], "org", "c") == {bp.iso(bp.parse_utc(x)) for x in ("2026-12-02T09:00:00Z", "2026-12-02T21:00:00Z")}
    assert 'after: "n"' in seen[1] and "status: [scheduled]" in seen[0]
    for bad in ({"posts": None}, {"nope": 1}):
        with pytest.raises(bp.CapacityUnknown):
            bp.live_occupancy(lambda q, b=bad: b, "org", "c")
    with pytest.raises(bp.CapacityUnknown, match="FOREIGN_CHANNEL"):
        bp.live_occupancy(lambda q: {"posts": {"edges": [{"node": {"dueAt": "2026-12-02T09:00:00Z", "channelId": "other"}}],
                                               "pageInfo": {"hasNextPage": False}}}, "org", "c")


# --- workflow safety ---------------------------------------------------------------------------------
W = yaml.safe_load(Path(".github/workflows/omega-ops-requests.yml").read_text())
T = Path(".github/workflows/omega-ops-requests.yml").read_text()


def test_ops_workflow_is_owner_gated_single_lease_and_writes_only_the_ledger_branch():
    assert W[True]["push"] == {"branches": ["main"], "paths": ["ops/ops-requests/*.json"]}
    assert set(W[True]) == {"push", "schedule", "workflow_dispatch"} and W[True]["workflow_dispatch"] is None
    assert W["permissions"] == {"contents": "read"} and W["concurrency"] == {"group": "omega-ops", "cancel-in-progress": False}
    assert W["jobs"]["resolve"]["if"] == "github.ref == 'refs/heads/main' && vars.OMEGA_OPS_ENABLED == 'true'"       # every other job needs resolve
    for name, job in W["jobs"].items():
        if name != "resolve":
            assert "resolve" in (job["needs"] if isinstance(job["needs"], list) else [job["needs"]]), name
        if (job.get("permissions") or {}).get("contents") == "write":
            assert job["concurrency"]["group"] == "omega-ledger-writer", name
    assert "git push" not in T and "produce_one produce" not in T and "kokoro" not in T.lower()   # never renders


def test_secrets_are_scoped_to_the_jobs_that_need_them():
    def secrets(job):
        return sorted({v.split("secrets.")[1].split()[0] for v in json.dumps(W["jobs"][job]).split("${{") if "secrets." in v})
    assert secrets("resolve") == [] and secrets("refusals") == []
    assert secrets("release") == ["R2_ACCESS_KEY_ID", "R2_ACCOUNT_ID", "R2_SECRET_ACCESS_KEY"]
    assert secrets("cycle") == ["BUFFER_API_KEY", "BUFFER_API_KEY_2"]


def test_release_checks_the_exact_approved_bytes_before_delivery():
    steps = " ".join(s.get("run", "") for s in W["jobs"]["release"]["steps"])
    assert 'sha256sum -c' in steps and 'r["sha256"] == os.environ["SHA"]' in steps and "HOLD_EDITORIAL_REVIEW" in steps
    assert steps.index("sha256sum -c") < steps.index("produce_one deliver")


@pytest.mark.parametrize("link,vid", [
    ("https://www.youtube.com/shorts/AbCdEfGhIj0", "AbCdEfGhIj0"), ("https://youtu.be/AbCdEfGhIj0?si=x", "AbCdEfGhIj0"),
    ("https://www.youtube.com/watch?feature=share&v=AbCdEfGhIj0", "AbCdEfGhIj0"), ("https://www.youtube.com/@daasfacts", None),
    ("https://example.com/shorts/AbCdEfGhIj0", None), ("https://youtu.be/AbCdEfGhIj0X", None)])
def test_youtube_video_id_is_extracted_only_from_real_video_links(link, vid):
    assert bp.youtube_video_id(link) == vid


def test_reconcile_persists_youtube_video_id_on_confirmed_publication():
    k = pl.key_for("DAAS-FACTS", "FAC-20261120-001")
    led = {"items": {k: {"channel_key": "DAAS-FACTS", "content_id": "FAC-20261120-001", "media_sha256": SHA,
                         "state": pl.SUBMITTED, "provider_post_id": "p1"}}}
    deps = bp.Deps(get_post=lambda pid: {"id": pid, "status": "sent", "externalLink": "https://youtube.com/shorts/AbCdEfGhIj0"})
    out = bp.reconcile_scheduled(led, deps, lambda x: None)
    assert out["confirmed"] == [k] and led["items"][k]["state"] == pl.CONFIRMED and led["items"][k]["youtube_video_id"] == "AbCdEfGhIj0"


def test_github_approval_must_be_an_approved_review_of_the_release_environment():
    good = [{"state": "approved", "comment": "ok", "user": {"login": "sufiloverumi"}, "environments": [{"name": "omega-release"}]}]
    assert op.github_approval(good)["reviewer"] == "sufiloverumi"
    for bad in ([], [{**good[0], "state": "rejected"}], [{**good[0], "environments": [{"name": "other"}]}], [{**good[0], "user": {}}]):
        with pytest.raises(RuntimeError, match="NO_GITHUB_ENVIRONMENT_APPROVAL"):
            op.github_approval(bad)


def test_archive_source_must_be_the_content_folder_on_the_archive_branch(req):
    ok = op.resolve([req("O-20261201-001-a.json", rel(archive={"path": "media/FAC-20261120-001/"}))], PROD, {"items": {}}, NOW)
    assert ok["release"][0]["archive_path"] == "media/FAC-20261120-001/" and not ok["refused"]
    for arc in ({"path": "media/TEC-20261120-001/"}, {"path": "../secrets/"}, {"path": "media/FAC-20261120-001/", "branch": "main"}, "x"):
        r = op.resolve([req("O-20261201-002-b.json", rel(request_id="O-20261201-002", archive=arc))], PROD, {"items": {}}, NOW)
        assert any(p.startswith("ARCHIVE_MUST_BE") for p in r["refused"][0]["problems"]), arc


def test_release_job_waits_for_the_environment_reviewer_and_refuses_an_unprotected_environment():
    job = W["jobs"]["release"]
    gate = W["jobs"]["gate"]
    assert gate["environment"] == "omega-release" and "environment" not in job       # one approval click per run
    assert job["needs"] == ["resolve", "gate"] and "needs.gate.result == 'success'" in job["if"]
    assert str(job["steps"][0].get("uses", "")).startswith("actions/checkout")   # code first, then the check
    first = next(st["run"] for st in job["steps"] if "run" in st)                  # the first command is the reviewer check
    assert "required_reviewers" in first and '[ "$n" -ge 1 ]' in first and "/approvals" in first
    rec = next(s for s in job["steps"] if s.get("name", "").startswith("Record approval"))["run"]
    assert '--approvals "$RUNNER_TEMP/approvals.json"' in rec
    fetch = next(s for s in job["steps"] if s.get("id") == "fetch")["run"]
    assert fetch.index("omega-archive") < fetch.index("sha256sum -c")          # archived bytes face the same hash check


def test_schedules_are_documented_as_fixed_utc():
    assert "FIXED UTC" in T and "PDT" in T



def batch(**kw):
    r = {"request_id": "O-20261201-010", "action": "release_batch", "requested_by": "ChatGPT for DAAS Management",
         "approval": {"approved_by": "Pat Editor", "approved_at": "2026-12-01T17:30:00Z",
                      "notes": "Watched all listed videos; facts and captions checked"},
         "items": [{"content_id": "FAC-20261120-001", "media_sha256": SHA},
                   {"content_id": "TEC-20261120-001", "media_sha256": "b" * 64}]}
    r.update(kw)
    return r


def test_batch_release_expands_to_hash_bound_items_under_one_human_approval(req):
    r = op.resolve([req("O-20261201-010-batch.json", batch())], PROD, {"items": {}}, NOW)
    assert not r["refused"] and [x["content_id"] for x in r["release"]] == ["FAC-20261120-001", "TEC-20261120-001"]
    assert all(x["approval"]["approved_by"] == "Pat Editor" for x in r["release"])
    assert [x["approval"]["media_sha256"] for x in r["release"]] == [SHA, "b" * 64]


@pytest.mark.parametrize("kw,code", [
    ({"items": [{"content_id": "FAC-20261120-001", "media_sha256": "c" * 64}]}, "FAC-20261120-001: APPROVAL_IS_FOR_DIFFERENT_MEDIA"),
    ({"items": []}, "ITEMS_MUST_BE_A_LIST_OF_1_TO_24"),
    ({"items": [{"content_id": "FAC-20261120-001", "media_sha256": SHA}] * 2}, "DUPLICATE_CONTENT_IN_BATCH"),
    ({"items": [{"content_id": "FAC-20261120-001"}]}, "EACH_ITEM_NEEDS_EXACTLY"),
    ({"approval": {"approved_by": "ChatGPT", "approved_at": "2026-12-01T17:30:00Z", "notes": "looks great overall"}},
     "FAC-20261120-001: APPROVER_AI_CANNOT_APPROVE"),
    ({"approval": {"approved_by": "Pat Editor", "approved_at": "2026-12-01T17:30:00Z", "notes": "ok", "media_sha256": SHA}},
     "BATCH_APPROVAL_KEYS_MUST_BE"),
    ({"request_id": "bad"}, "REQUEST_ID_FORMAT"),
])
def test_batch_release_refuses_the_whole_batch_on_any_bad_item(req, kw, code):
    r = op.resolve([req("O-20261201-010-batch.json", batch(**kw))], PROD, {"items": {}}, NOW)
    assert not r["release"] and any(p.startswith(code) for p in r["refused"][0]["problems"]), r


def test_preserve_plan_lists_unarchived_unreleased_videos_with_the_right_artifact(tmp_path, capsys):
    prod = json.loads(json.dumps(PROD)); prod["released"] = {"TEC-20261120-001": {}}
    (tmp_path / "p.json").write_text(json.dumps(prod))
    op.main(["preserve-plan", "--production", str(tmp_path / "p.json"), "--archived", ""])
    inc = json.loads(capsys.readouterr().out)["include"]
    assert inc == [{"content_id": "FAC-20261120-001", "run_id": "46506519183", "artifact": "produced-46506519183", "media_sha256": SHA}]
    op.main(["preserve-plan", "--production", str(tmp_path / "p.json"), "--archived", "FAC-20261120-001"])
    assert json.loads(capsys.readouterr().out)["include"] == []


def test_preserve_workflow_verifies_bytes_and_keeps_90_days_and_release_falls_back_to_it():
    w = yaml.safe_load(Path(".github/workflows/omega-preserve.yml").read_text())
    t = Path(".github/workflows/omega-preserve.yml").read_text()
    assert "secrets." not in t and "contents: write" not in t
    steps = w["jobs"]["preserve"]["steps"]
    assert "sha256sum -c" in steps[0]["run"] and steps[1]["with"]["retention-days"] == 90
    fetch = next(s for s in W["jobs"]["release"]["steps"] if s.get("id") == "fetch")["run"]
    assert fetch.index("archive-${CID}") < fetch.index("sha256sum -c")
    r = yaml.safe_load(Path(".github/workflows/omega-render-requests.yml").read_text())
    up = next(s for s in r["jobs"]["produce"]["steps"] if "produced-${{ matrix.content_id }}" in str(s.get("with", {}).get("name", "")))
    assert up["with"]["retention-days"] == 90


def test_every_step_using_repo_code_runs_after_checkout():
    # regression: run 46780026753 checked the reviewer approval before checkout -> ModuleNotFoundError on every release
    for name, job in W["jobs"].items():
        seen = False
        for st in job.get("steps", []):
            if str(st.get("uses", "")).startswith("actions/checkout"):
                seen = True
            body = st.get("run", "")
            if ("cimos_control" in body or "ledger_sync.sh" in body) and not seen:
                raise AssertionError(f"{name}: step '{st.get('name', body[:40])}' uses repo code before actions/checkout")


def test_full_today_books_next_day_using_slot_date_in_limit_query():
    """2026-12-13/14 regression: dailyPostingLimits without `date` checks NOW, so a full day blocked every future slot."""
    asked = []

    class DayLimited(FakeBuffer):
        def call(self, q):
            if "dailyPostingLimits" in q:
                m = re.search(r'date: "([^"]+)"', q)
                asked.append(m.group(1) if m else None)
                day = bp.parse_utc(m.group(1)).astimezone(ZoneInfo(REG["timezone"])).date() if m else None
                full = day is None or day == NOW.astimezone(ZoneInfo(REG["timezone"])).date()
                ch = "ch-fac" if "ch-fac" in q else "6af24d2e62b70b94b0d7a9b4"
                return {"dailyPostingLimits": [{"channelId": ch, "isAtLimit": full, "scheduled": 2}]}
            return super().call(q)

    fake = DayLimited()
    out, _ = _run(fake, _released("FAC-20261120-001"))
    assert out[0]["status"] == "SCHEDULED_VERIFIED"
    assert all(a is not None for a in asked)                                   # date always sent
    tz = ZoneInfo(REG["timezone"])
    booked = bp.parse_utc(fake.created[0][1]).astimezone(tz).date()
    assert booked > NOW.astimezone(tz).date()                                   # not today


def test_limit_still_fails_closed_when_every_day_is_full():
    out, _ = _run(FakeBuffer(limit=True), _released("FAC-20261120-001"))
    assert out[0]["status"] == "SKIPPED_AT_POSTING_LIMIT"


# --- Buffer's rolling 24 h limit (T38) ----------------------------------------------------------------
def _utc(x):
    return bp.parse_utc(x)


def test_rolling_limit_reproduces_the_dec_failures_and_shifts_by_minutes():
    """MON-20261212-003 (2026-12-16 20:00Z) failed 24 h after the 2026-12-15 20:04Z send: one post per rolling 24 h."""
    fit = bp.fit_rolling_limit
    assert bp.ROLLING_LIMIT == 1
    assert fit(_utc("2026-12-16T20:00:00Z"), {_utc("2026-12-15T20:00:00Z")}) == _utc("2026-12-16T20:15:00Z")
    assert fit(_utc("2026-12-13T09:00:00Z"), {_utc("2026-12-12T21:00:00Z")}) is None                  # 12 h later: skip the slot
    assert fit(_utc("2026-12-13T09:00:00Z"), {_utc("2026-12-12T10:00:00Z")}) is None                  # would need +75 min
    gap = {_utc("2026-12-12T08:00:00Z"), _utc("2026-12-13T21:00:00Z")}                                # filling a gap must not sink a later post
    assert fit(_utc("2026-12-13T09:00:00Z"), gap) is None


def test_a_week_of_scheduling_never_exceeds_one_post_per_rolling_24h():
    cids = [f"FAC-20261120-{n:03d}" for n in range(1, 7)]
    prod = json.loads(json.dumps(PROD)); prod["released"] = {}
    for i, cid in enumerate(cids):
        sha = f"{i:064x}"
        prod["released"][cid] = {"stage": "DELIVERED", "channel_key": "DAAS-FACTS", "approved_by": "Pat Editor", "approved_at": "t",
                                 "approved_media_sha256": sha, "verified_sha256": sha, "media_url": f"https://r2/{cid}.mp4",
                                 "title": "Why does ice float?", "description": "d", "delivered_at": f"2026-12-01T10:{i:02d}:00Z"}
    fake = FakeBuffer()
    out, pub = _run(fake, prod)
    assert [o["status"] for o in out] == ["SCHEDULED_VERIFIED"] * len(cids)
    dues = sorted(_utc(d) for _, d in fake.created)
    assert all(b - a >= bp.ROLLING_WINDOW for a, b in zip(dues, dues[1:]))
    slots = [bp.registry_slot(REG, "DAAS-FACTS", d) for d in dues]
    assert None not in slots and len(set(slots)) == len(cids)                             # one post per slot
    assert (dues[-1] - dues[0]).total_seconds() / 3600 <= 24 * len(cids) + 12             # at most about one slot lost


def test_failed_posts_do_not_count_toward_the_limit_but_ambiguous_ones_do():
    it = lambda reason: {"items": {"a": {"channel_key": "DAAS-FACTS", "state": pl.QUARANTINED, "reason": reason, "due_at": "2026-12-12T09:00:00.000Z"}}}
    assert bp.channel_dues(it("BUFFER_STATUS_ERROR"), "DAAS-FACTS") == set()
    assert len(bp.channel_dues(it("AMBIGUOUS_CALL TimeoutError"), "DAAS-FACTS")) == 1


def test_shifted_post_still_occupies_its_slot():
    from cimos_control import ops_state
    pub = {"items": {"a": {"channel_key": "DAAS-FACTS", "state": pl.SUBMITTED, "due_at": "2026-12-02T09:45:00.000Z"}}}
    assert bp.pick_slot(REG, "DAAS-FACTS", pub, set(), _utc("2026-12-02T08:00:00Z")) == _utc("2026-12-02T21:00:00Z")
    assert "2026-12-02T09:00:00Z" not in ops_state.free_slots(REG, pub, _utc("2026-12-02T08:00:00Z"))["DAAS-FACTS"]


def test_a_newer_render_of_an_escalated_item_gets_its_own_review():
    row = {"run_id": "1", "media_sha256": "a" * 64, "at": "2026-12-22T01:00:00+00:00"}
    prod = {"produced": {"LUX-20261212-002": row},
            "editorial": {"LUX-20261212-002": {"decision": "ESCALATE", "policy": "editorial-v3", "at": "2026-12-22T02:00:00Z"}}}
    assert op.auto_candidates(prod, set(), "editorial-v3") == []                      # final for the bytes it judged
    row.update(at="2026-12-23T17:41:25+00:00", run_id="2", media_sha256="b" * 64)     # fixed and re-rendered
    c = op.auto_candidates(prod, set(), "editorial-v3")
    assert [(x["run_id"], x["media_sha256"]) for x in c] == [("2", "b" * 64)]
    assert op.auto_candidates(prod, {"LUX-20261212-002"}, "editorial-v3") == []       # an open human request still owns it
    row["at"] = None
    assert op.auto_candidates(prod, set(), "editorial-v3") == []                      # unreadable time: stays held
