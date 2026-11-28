import copy
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import pytest
from cimos_control import adopt_asset as ad
from cimos_control import av_checks as ac
from cimos_control import buffer_publish as bp
from cimos_control import produce_one as po
from cimos_control import publish_ledger as pl

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg missing")
NOW = datetime(2026, 11, 28, 0, 0, tzinfo=timezone.utc)


def make(path, dur, amp=0.25):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size=1080x1920:rate=30:duration={dur}", "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=44100:duration={dur},volume='if(lt(mod(t\\,1.3)\\,1.0)\\,1\\,0)':eval=frame",
                    "-af", f"volume={amp / 0.125}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "38", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)


@pytest.fixture(scope="module")
def v55(tmp_path_factory):
    p = tmp_path_factory.mktemp("a") / "001_llc_vs_s_corp_v2.mp4"; make(p, 55.0); return p


def kw(**o):
    d = dict(channel_key="DAAS-BUSINESS", content_id="BIZ-20261128-901", title="LLC vs S corp", description="d", expect_md5=None); d.update(o); return d


def test_adopt_copies_original_untouched_binds_hash_and_holds_for_review(v55, tmp_path):
    before = ac._digests(v55)
    r = ad.adopt(v55, tmp_path / "o", **kw(expect_md5=before["md5"]))
    rec = json.loads(Path(r["record"]).read_text())
    assert r["status"] == "HOLD_EDITORIAL_REVIEW" and rec["sha256"] == before["sha256"] and rec["source_filename"] == v55.name
    assert ac._digests(v55) == before and ac._digests(tmp_path / "o" / "video.mp4") == before


def test_adopt_refuses_wrong_md5_wrong_prefix_unknown_channel_and_overwrite(v55, tmp_path):
    with pytest.raises(ValueError, match="MD5_MISMATCH"): ad.adopt(v55, tmp_path / "a", **kw(expect_md5="0" * 32))
    with pytest.raises(ValueError, match="PREFIX"): ad.adopt(v55, tmp_path / "b", **kw(content_id="FAC-20261128-901"))
    with pytest.raises(ValueError, match="UNKNOWN_CHANNEL"): ad.adopt(v55, tmp_path / "c", **kw(channel_key="NOPE"))
    ad.adopt(v55, tmp_path / "d", **kw())
    with pytest.raises(FileExistsError): ad.adopt(v55, tmp_path / "d", **kw())


def test_adopted_record_runs_through_existing_approve_and_approval_is_bound_to_the_bytes(v55, tmp_path):
    r = ad.adopt(v55, tmp_path / "o", **kw()); rec = Path(r["record"])
    po.approve(rec, human="Reviewer", notes="watched all", deps=po.Deps())
    assert json.loads(rec.read_text())["status"] == "APPROVED_FOR_DELIVERY"
    (tmp_path / "o" / "video.mp4").write_bytes(b"tampered")
    with pytest.raises(Exception):
        po.deliver(rec, execute=False, deps=po.Deps())          # bytes changed after approval -> refused


def test_62s_adopts_only_with_an_approved_exception(tmp_path):
    p = tmp_path / "x_v2.mp4"; make(p, 62.0); d = ac._digests(p)
    assert ad.adopt(p, tmp_path / "n", **kw())["status"] == "FAILED_QA"
    exc = {"schema": 1, "scope": "DURATION_ONLY", "max_duration_s": 62.5, "expires": "2026-12-31", "approved_by": "Owner", "approved_at": "2026-11-27", "applies_to": [{"md5": d["md5"]}]}
    assert ad.adopt(p, tmp_path / "y", **kw(), exception=exc, today="2026-11-28")["verdict"] == ac.EXC_VERDICT


# --- scheduling defects found in review -------------------------------------------------------------------------------------------------
REG = bp.cr.load_registry(bp.REGISTRY)
CH = [{"id": "chB", "name": "DAAS-Business", "service": "youtube"}]


def delivered(cid, created, ch="DAAS-BUSINESS", sha=None, **kw):
    r = {"content_id": cid, "channel_key": ch, "title": "T " + cid, "description": "d", "sha256": sha or cid.ljust(64, "0"), "created_at": created, "status": "DELIVERED",
         "editorial": {"approved": True}, "delivery": {"media_url": "https://p/v.mp4", "verified_sha256": sha or cid.ljust(64, "0")}, "spec": {"is_fixture": False}}
    r.update(kw); return r


def test_recovered_file_with_an_existing_buffer_draft_cannot_become_a_second_post():
    ledger = {"items": {}}; k = pl.begin(ledger, channel_key="DAAS-BUSINESS", content_id="001_llc_vs_s_corp.mp4", media_sha256="NAME:001_llc_vs_s_corp.mp4"); pl.mark_submitted(ledger, k, "6af52c4b3d8c751bfd0e9baf")
    r = delivered("BIZ-20261128-901", "2026-11-28", source_filename="001_llc_vs_s_corp.mp4")
    deps = bp.Deps(now=lambda: NOW, channels=CH); due = bp.next_slot(REG, "DAAS-BUSINESS", NOW)
    assert any("BUFFER_DRAFT_ALREADY_EXISTS_FOR_FILE" in x for x in bp.validate(r, REG, ledger, "chB", due, deps))
    assert not any("BUFFER_DRAFT_ALREADY_EXISTS" in x for x in bp.validate(delivered("BIZ-20261128-902", "2026-11-28"), REG, ledger, "chB", due, deps))


def test_fifo_oldest_first_per_channel_distinct_slots_and_isolation():
    recs = [delivered("BIZ-3", "2026-11-27T03", ch="DAAS-BUSINESS"), delivered("BIZ-1", "2026-11-27T01"), delivered("BIZ-2", "2026-11-27T02"),
            delivered("FAC-1", "2026-11-27T05", ch="DAAS-FACTS"), delivered("TEC-X", "2026-11-27T06", ch="DAAS-TECH", status="HOLD_EDITORIAL_REVIEW")]
    out = bp.fifo_plan(recs, REG, {"items": {}}, NOW)
    biz = [p for p in out["plan"] if p["channel_key"] == "DAAS-BUSINESS"]
    assert [p["content_id"] for p in biz] == ["BIZ-1", "BIZ-2", "BIZ-3"] and len({p["due_at"] for p in biz}) == 3 and [p["due_at"] for p in biz] == sorted(p["due_at"] for p in biz)
    assert any(p["content_id"] == "FAC-1" for p in out["plan"]) and out["skipped"] == [{"content_id": "TEC-X", "reason": "NOT_APPROVED_AND_DELIVERED"}]


def test_fifo_respects_taken_slots_and_ledger_entries():
    led = {"items": {}}; first = bp.next_slot(REG, "DAAS-BUSINESS", NOW)
    k = pl.begin(led, channel_key="DAAS-BUSINESS", content_id="BIZ-OLD", media_sha256="x"); led["items"][k]["due_at"] = bp.iso(first)
    out = bp.fifo_plan([delivered("BIZ-1", "a"), delivered("BIZ-OLD", "b")], REG, led, NOW)
    assert out["plan"][0]["due_at"] != bp.iso(first) and out["skipped"] == [{"content_id": "BIZ-OLD", "reason": "ALREADY_IN_LEDGER"}]


def test_expired_credential_is_a_definite_refusal_not_an_ambiguity_and_is_flagged_in_reconcile():
    d = bp.next_slot(REG, "DAAS-BUSINESS", NOW); ledger = {"items": {}}
    def boom(q): raise RuntimeError("BUFFER_HTTP_ERROR status=401 retry_after=0 body=unauthorized")
    deps = bp.Deps(call=boom, now=lambda: NOW, channels=CH)
    r = delivered("BIZ-20261128-001", "x")
    out = bp.schedule(r, REG, ledger, "chB", d, deps, execute=True, confirm=f"SCHEDULE {r['content_id']} {bp.iso(d)}", save=lambda l: None)
    assert out["status"] == "CREDENTIAL_REJECTED" and ledger["items"][out["key"]]["state"] == pl.RELEASED          # retry allowed after key replaced
    L = {"items": {}}; k = pl.begin(L, channel_key="DAAS-BUSINESS", content_id="c", media_sha256="m"); pl.mark_submitted(L, k, "P1")
    rep = bp.reconcile_scheduled(L, bp.Deps(get_post=boom), lambda l: None)
    assert rep["credential_problem"] is True and rep["unknown"] == [k] and L["items"][k]["state"] == pl.SUBMITTED
