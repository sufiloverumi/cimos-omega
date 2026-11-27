import copy
import json
from pathlib import Path
import pytest
from cimos_control import buffer_reconcile as br
from cimos_control import publish_ledger as pl

MAN = json.loads(Path("omega-one/recovery-2026-11-27/seven_assets_recovery_manifest.json").read_text())
FX = json.loads(Path("tests/fixtures/buffer_posts_synthetic.json").read_text())["posts"]
EXPECTED_IDS = """6af52c4b3d8c751bfd0e9baf 6af52c77cb4c7286fd0d6ffa 6af52c792f7f0a6952e8870f 6af52c7b2f7f0a6952e88805
6af52c80bc9f3773a1b851ef 6af52c822f7f0a6952e888bc 6af52c84bfa789f62104833e 6af52c7dcb4c7286fd0d715f""".split()
look = lambda pid: copy.deepcopy(FX.get(pid, {}))
rows = lambda rep: {r["post_id"]: r for r in rep["rows"]}


def test_manifest_contains_exactly_the_eight_supplied_ids_with_right_channels():
    posts = br.posts_from_manifest(MAN)
    assert [p["post_id"] for p in posts] == EXPECTED_IDS and all(br.ID_RE.match(p["post_id"]) for p in posts)
    ch = {p["post_id"]: (p["channel_key"], p["hold"]) for p in posts}
    assert ch["6af52c4b3d8c751bfd0e9baf"] == ("DAAS-BUSINESS", False)
    assert ch["6af52c7dcb4c7286fd0d715f"] == ("MONEY-SYSTEMS", True)
    assert sum(1 for p in posts if p["channel_key"] == "DAAS-BUSINESS") == 4 and sum(1 for p in posts if p["channel_key"] == "MONEY-SYSTEMS") == 4


def test_eight_posts_seven_unique_files():
    rep = br.reconcile(br.posts_from_manifest(MAN), look)
    assert rep["total_posts"] == 8 and rep["unique_files"] == 7 and rep["reads_only"] is True


def test_actions_per_state():
    r = rows(br.reconcile(br.posts_from_manifest(MAN), look))
    assert r["6af52c4b3d8c751bfd0e9baf"]["action"] == "VERIFY_PUBLIC_ON_YOUTUBE"   # sent + link
    assert r["6af52c77cb4c7286fd0d6ffa"]["action"] == "KEEP_DO_NOT_TOUCH"           # scheduled
    assert r["6af52c7b2f7f0a6952e88805"]["action"] == "KEEP_DRAFT_UNPUBLISHED"      # draft
    assert r["6af52c84bfa789f62104833e"]["action"] == "NEEDS_HUMAN_REVIEW_FAILURE"  # error
    assert r["6af52c7dcb4c7286fd0d715f"]["action"] == "HOLD_DUPLICATE_HUMAN_DECIDES"


def test_duplicate_that_was_already_sent_is_an_incident():
    fx = copy.deepcopy(FX); fx["6af52c7dcb4c7286fd0d715f"].update(status="sent", externalLink="https://youtube.com/shorts/ZZZZZZZZZZZ")
    r = rows(br.reconcile(br.posts_from_manifest(MAN), lambda p: copy.deepcopy(fx[p])))
    assert r["6af52c7dcb4c7286fd0d715f"]["action"] == "INCIDENT_DUPLICATE_ALREADY_SENT"


def test_not_found_and_lookup_error_need_human_and_are_not_retried():
    calls = []
    def lk(pid):
        calls.append(pid)
        if pid.endswith("baf"):
            raise TimeoutError("api down")
        return {} if pid.endswith("6ffa") else copy.deepcopy(FX[pid])
    r = rows(br.reconcile(br.posts_from_manifest(MAN), lk))
    assert r["6af52c4b3d8c751bfd0e9baf"]["state"] == "LOOKUP_ERROR" and r["6af52c77cb4c7286fd0d6ffa"]["state"] == "NOT_FOUND"
    assert len(calls) == 8 and len(set(calls)) == 8


def test_returned_id_mismatch_detected():
    r = rows(br.reconcile(br.posts_from_manifest(MAN), lambda p: {**copy.deepcopy(FX[p]), "id": "other"}))
    assert all(x["state"] == "ID_MISMATCH" and x["action"] == "NEEDS_HUMAN" for x in r.values())


def test_channel_inconsistency_inside_group_flagged():
    fx = copy.deepcopy(FX); fx["6af52c77cb4c7286fd0d6ffa"]["channelId"] = "SYNTH-OTHER"
    r = rows(br.reconcile(br.posts_from_manifest(MAN), lambda p: copy.deepcopy(fx[p])))
    assert "CHANNEL_INCONSISTENT_WITHIN_GROUP" in r["6af52c4b3d8c751bfd0e9baf"]["problems"]


def test_both_channels_on_same_buffer_channel_flagged():
    r = rows(br.reconcile(br.posts_from_manifest(MAN), lambda p: {**copy.deepcopy(FX[p]), "channelId": "ONE"}))
    assert all("TWO_CHANNELS_SHARE_ONE_BUFFER_CHANNEL" in x["problems"] for x in r.values())


def test_expected_channel_id_enforced_when_known():
    rep = br.reconcile(br.posts_from_manifest(MAN), look, expected_channel_ids={"DAAS-BUSINESS": "WRONG"})
    r = rows(rep)
    assert r["6af52c4b3d8c751bfd0e9baf"]["state"] == "CHANNEL_MISMATCH" and r["6af52c80bc9f3773a1b851ef"]["state"] != "CHANNEL_MISMATCH"


def test_bad_or_duplicate_ids_rejected_without_lookup():
    seen = []
    posts = [{"post_id": "xyz", "channel_key": "DAAS-BUSINESS", "filename": "a", "hold": False}]
    rep = br.reconcile(posts, lambda p: seen.append(p) or {})
    assert rep["rows"][0]["state"] == "INVALID_INPUT" and not seen


def test_ledger_seeding_blocks_resubmission_and_the_duplicate():
    rep = br.reconcile(br.posts_from_manifest(MAN), look)
    ledger = {}
    out = br.seed_ledger(rep, ledger)
    assert out["seeded"] == 6 and out["quarantined"] == 1 and len(ledger["items"]) == 7 and len(out["blocked"]) == 1 and "MEDIA_ALREADY_USED" in out["blocked"][0]["reason"]
    k = pl.key_for("DAAS-BUSINESS", "002_government_contracts_for_beginners.mp4")
    assert ledger["items"][k]["state"] == pl.SUBMITTED and ledger["items"][k]["provider_post_id"] == "6af52c77cb4c7286fd0d6ffa"
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(ledger, channel_key="DAAS-BUSINESS", content_id="002_government_contracts_for_beginners.mp4", media_sha256="anything")
    assert pl.recover(ledger, lambda it: it["provider_post_id"])["quarantined"] == []
    kf = pl.key_for("MONEY-SYSTEMS", "008_dscr_loan_explained.mp4")
    assert ledger["items"][kf]["state"] == pl.QUARANTINED
    with pytest.raises(pl.DuplicatePublish):
        pl.begin(ledger, channel_key="MONEY-SYSTEMS", content_id="008_dscr_loan_explained.mp4", media_sha256="x")


def test_missing_channel_id_is_not_checked_and_raises_no_false_conflict():
    from cimos_control import buffer_reconcile as br
    posts = [{"post_id": "6af52c4b3d8c751bfd0e9baf", "channel_key": "DAAS-BUSINESS", "filename": "a.mp4", "hold": False},
             {"post_id": "6af52c80bc9f3773a1b851ef", "channel_key": "MONEY-SYSTEMS", "filename": "b.mp4", "hold": False}]
    rep = br.reconcile(posts, lambda pid: {"id": pid, "status": "draft"})
    assert [r["action"] for r in rep["rows"]] == ["KEEP_DRAFT_UNPUBLISHED"] * 2 and all(not r["problems"] for r in rep["rows"])
