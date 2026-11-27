import json
from pathlib import Path
import pytest
from cimos_control import channel_registry as cr
from cimos_control import job_spec as js
from cimos_control import regen_plan as rp

REG = cr.load_registry(js.REGISTRY)
M = json.loads(Path("omega-one/recovery-2026-11-27/seven_assets_recovery_manifest.json").read_text())


def report(states):
    rows = []
    for a in M["assets"] + M["held_duplicates"]:
        s = states.get(a["filename"] + a["channel_key"], states.get("*", "SENT"))
        rows.append({"post_id": a["buffer_post_id"], "filename": a["filename"], "channel_key": a["channel_key"], "state": s, "problems": [], "external_link": "https://youtu.be/x"})
    return {"rows": rows}


def by_file(res): return {(d["filename"], d["channel_key"]): d for d in res["items"]}


def test_no_report_blocks_every_regeneration():
    res = rp.plan(M, None, set(), REG, day="20261128", known_ids=set())
    assert res["summary"] == {"BLOCKED_HISTORY_NOT_RECONCILED": 7, "NEVER_REGENERATE_HELD_DUPLICATE": 1}


def test_decisions_by_buffer_state_and_recovered_files_are_skipped():
    res = rp.plan(M, report({"*": "FAILED", "002_government_contracts_for_beginners.mp4DAAS-BUSINESS": "SENT", "003_how_to_calculate_cap_rate.mp4MONEY-SYSTEMS": "SCHEDULED"}), {"004_how_to_register_on_sam_gov.mp4"}, REG, day="20261128", known_ids=set())
    d = by_file(res)
    assert d[("002_government_contracts_for_beginners.mp4", "DAAS-BUSINESS")]["decision"] == "ALREADY_PUBLISHED_NO_REGEN"
    assert d[("003_how_to_calculate_cap_rate.mp4", "MONEY-SYSTEMS")]["decision"] == "HOLD_BUFFER_STILL_HOLDS_MEDIA"
    assert d[("004_how_to_register_on_sam_gov.mp4", "DAAS-BUSINESS")]["decision"] == "RECOVERED_NO_REGEN_NEEDED"
    assert d[("001_llc_vs_s_corp.mp4", "MONEY-SYSTEMS")]["decision"] == "NEVER_REGENERATE_HELD_DUPLICATE"
    assert res["summary"]["REGENERATE"] == 4 and res["originals_touched"] is False


def test_new_content_ids_are_unique_prefixed_and_avoid_known_ids():
    res = rp.plan(M, report({"*": "FAILED"}), set(), REG, day="20261128", known_ids={"BIZ-20261128-001", "MON-20261128-002"})
    ids = [d["new_content_id"] for d in res["items"] if d["decision"] == "REGENERATE"]
    assert len(ids) == len(set(ids)) == 7 and "BIZ-20261128-001" not in ids and "MON-20261128-002" not in ids
    assert all(i.split("-")[0] in {"BIZ", "MON"} for i in ids)


def test_skeleton_preserves_original_reference_and_is_rejected_until_filled():
    res = rp.plan(M, report({"*": "FAILED"}), set(), REG, day="20261128", known_ids=set())
    sk = next(d for d in res["items"] if d["decision"] == "REGENERATE")["skeleton"]
    assert sk["regenerates"]["original_preserved"] is True and sk["script"] is None
    assert js.validate_job(sk, REG) != []


@pytest.mark.parametrize("state", ["LOOKUP_ERROR", "NOT_FOUND", "UNKNOWN_STATUS", "SENT_NO_LINK"])
def test_unreconciled_states_block(state):
    assert rp.plan(M, report({"*": state}), set(), REG, day="20261128", known_ids=set())["summary"]["BLOCKED_HISTORY_NOT_RECONCILED"] == 7


def test_cli_writes_skeletons_never_overwrites_and_leaves_inbox_untouched(tmp_path):
    inbox = tmp_path / "in"; inbox.mkdir(); (inbox / "001_llc_vs_s_corp.mp4").write_bytes(b"orig")
    rep = tmp_path / "r.json"; rep.write_text(json.dumps(report({"*": "FAILED"})))
    mp = "omega-one/recovery-2026-11-27/seven_assets_recovery_manifest.json"
    args = ["--manifest", mp, "--report", str(rep), "--inbox", str(inbox), "--out", str(tmp_path / "o"), "--date", "20261128"]
    assert rp.main(args) == 0
    assert (inbox / "001_llc_vs_s_corp.mp4").read_bytes() == b"orig" and [p.name for p in inbox.iterdir()] == ["001_llc_vs_s_corp.mp4"]
    assert len(list((tmp_path / "o").glob("*-20261128-*.json"))) == 6
    with pytest.raises(SystemExit):
        rp.main(args)
