import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from cimos_control import ops_state as os_

REG = {"timezone": "America/Los_Angeles", "channels": [
    {"channel_key": "DAAS-FACTS", "slots_local": ["01:00", "13:00"]}, {"channel_key": "DAAS-TECH", "slots_local": ["06:00", "18:00"]}]}
NOW = datetime(2026, 12, 1, 20, 0, tzinfo=UTC)          # 12:00 PT
MAN = {"items": [{"content_id": f"FAC-20261120-00{i}", "channel_key": "DAAS-FACTS"} for i in (1, 2, 3)]
       + [{"content_id": "TEC-20261120-001", "channel_key": "DAAS-TECH"}]}


def test_stage_is_the_furthest_durable_evidence_and_every_item_has_a_next_action():
    prod = {"produced": {"FAC-20261120-001": {"channel_key": "DAAS-FACTS", "media_sha256": "m1", "run_id": "9"},
                         "FAC-20261120-002": {"channel_key": "DAAS-FACTS", "media_sha256": "m2", "run_id": "9"},
                         "FAC-20261120-003": {"channel_key": "DAAS-FACTS", "media_sha256": "m3", "run_id": "9"}},
            "requests": {"R-20261130-001": {}}}
    pub = {"items": {
        "a": {"channel_key": "DAAS-FACTS", "content_id": "FAC-20261120-001", "media_sha256": "m1", "state": "CONFIRMED",
              "provider_post_id": "p1", "due_at": "2026-12-01T21:00:00Z", "external_link": "https://youtube.com/shorts/x"},
        "b": {"channel_key": "DAAS-FACTS", "content_id": "FAC-20261120-002", "media_sha256": "m2", "state": "SUBMITTED",
              "provider_post_id": "p2", "due_at": "2026-12-02T09:00:00Z"},
        "c": {"channel_key": "DAAS-FACTS", "content_id": "FAC-20261120-003", "media_sha256": "m3", "state": "QUARANTINED", "reason": "X"},
        "d": {"channel_key": "DAAS-BUSINESS", "content_id": "001_llc.mp4", "media_sha256": "NAME:x", "state": "SUBMITTED"},
        "e": {"channel_key": "MONEY-SYSTEMS", "content_id": "001_llc.mp4", "media_sha256": "NAME:x", "state": "QUARANTINED", "reason": "DUP"}}}
    s = os_.build([MAN], prod, pub, REG, NOW)
    by = {x["content_id"]: x for x in s["items"] if x["channel_key"] != "MONEY-SYSTEMS"}
    assert [x["stage"] for x in s["items"] if x["content_id"] == "001_llc.mp4"] == ["BUFFER_DRAFT", "BLOCKED"]   # same file, two channels
    assert by["FAC-20261120-001"]["stage"] == "PUBLISHED" and by["FAC-20261120-001"]["youtube"].startswith("https://")
    assert by["FAC-20261120-002"]["stage"] == "SCHEDULED" and by["FAC-20261120-003"]["stage"] == "BLOCKED"
    assert by["TEC-20261120-001"]["stage"] == "PLANNED" and by["001_llc.mp4"]["stage"] == "BUFFER_DRAFT"
    assert all(x["next_action"] for x in s["items"]) and s["counts"]["PLANNED"] == 1
    assert s["unpublished_reserve_by_channel"] == {"DAAS-FACTS": 1}       # quarantined item is not yet published
    assert s["available_reserve_by_channel"] == {}  # blocked is still recorded but cannot fill a slot
    # Facts slots in the next 48 h: Dec 1 13:00 PT is past, 12-02 01:00 PT taken (b), so 12-02 13:00, 12-03 01:00 free
    assert s["free_slots_next_48h"]["DAAS-FACTS"] == ["2026-12-02T21:00:00Z", "2026-12-03T09:00:00Z"]
    assert s["free_slots_next_48h_by_channel"]["DAAS-TECH"] == 4


def test_released_items_count_as_not_scheduled_and_output_is_deterministic():
    pub = {"items": {"a": {"channel_key": "DAAS-TECH", "content_id": "TEC-20261120-001", "media_sha256": "x", "state": "RELEASED_ABSENT"}}}
    a = os_.build([MAN], {"produced": {}}, pub, REG, NOW)
    assert {x["content_id"]: x["stage"] for x in a["items"]}["TEC-20261120-001"] == "PLANNED"
    assert a == os_.build([MAN], {"produced": {}}, pub, REG, NOW)


def test_released_videos_show_as_delivered_with_approval_and_r2_location():
    prod = {"produced": {"FAC-20261120-001": {"channel_key": "DAAS-FACTS", "media_sha256": "m1", "run_id": "9"}},
            "released": {"FAC-20261120-001": {"stage": "DELIVERED", "approved_by": "Pat Editor", "approved_at": "t", "media_url": "https://r2/x.mp4"}}}
    x = next(i for i in os_.build([MAN], prod, {"items": {}}, REG, NOW)["items"] if i["content_id"] == "FAC-20261120-001")
    assert x["stage"] == "DELIVERED" and x["approved_by"] == "Pat Editor" and x["r2_url"].startswith("https://") and x["next_action"].startswith("automatic")


def _ledger_env(tmp_path, src):
    root = Path(__file__).resolve().parents[1]
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    work = tmp_path / "w"; work.mkdir()
    (work / "omega-one").symlink_to(root / "omega-one")
    (work / "src").symlink_to(src or (root / "src"))
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(tmp_path), "GH_TOKEN": "t", "GITHUB_REPOSITORY": "o/r",
           "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.file://{remote}.insteadOf",
           "GIT_CONFIG_VALUE_0": "https://x-access-token:t@github.com/o/r.git"}
    sh = "omega-one/recovery-2026-11-27/cloud/ledger_sync.sh"      # relative, exactly as the workflows call it

    def run(*a):
        return subprocess.run(["bash", sh, *a], cwd=work, env=env, capture_output=True, text=True, check=False)

    def git(*a):
        return subprocess.run(["git", "--git-dir", str(remote), *a], capture_output=True, text=True, check=False).stdout
    return work, run, git


def _produce(work, cid):
    led = work / "ledger" / "production_ledger.json"
    d = json.loads(led.read_text()); d["produced"][cid] = {"channel_key": "DAAS-FACTS", "media_sha256": "m" + cid}
    led.write_text(json.dumps(d))


def test_ledger_push_writes_fresh_state_and_skips_when_nothing_changed(tmp_path):
    work, run, git = _ledger_env(tmp_path, None)
    assert run("checkout").returncode == 0
    _produce(work, "FAC-20261120-001")
    r = run("push"); assert r.returncode == 0, r.stderr
    st = json.loads(git("show", "omega-ledger:state.json"))
    assert {x["content_id"]: x["stage"] for x in st["items"]}["FAC-20261120-001"] == "PRODUCED"
    prod = json.loads(git("show", "omega-ledger:production_ledger.json")); pub = json.loads(git("show", "omega-ledger:publish_ledger.json"))
    assert os_.stale_reasons(st, prod, pub) == [] and st["source"]["ledger_parent_commit"]
    n = git("rev-list", "--count", "omega-ledger")
    assert run("checkout").returncode == 0 and run("push").returncode == 0      # nothing changed: no commit
    assert git("rev-list", "--count", "omega-ledger") == n


def test_stale_or_missing_state_is_repaired_on_the_next_push(tmp_path):
    work, run, git = _ledger_env(tmp_path, None)
    run("checkout"); _produce(work, "FAC-20261120-001"); run("push")
    # someone deletes state.json (or a previous state build failed): next push without ledger changes repairs it
    subprocess.run(["git", "-C", str(work / "ledger"), "rm", "-q", "state.json"], check=True)
    subprocess.run(["git", "-C", str(work / "ledger"), "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "drop"], check=True)
    subprocess.run(["git", "-C", str(work / "ledger"), "push", "-q", f"file://{tmp_path / 'remote.git'}", "HEAD:omega-ledger"], check=True)
    assert git("show", "omega-ledger:state.json") == ""
    run("checkout"); r = run("push"); assert r.returncode == 0 and "repairing" in r.stderr
    assert json.loads(git("show", "omega-ledger:state.json"))["schema"] == os_.SCHEMA


def test_state_generation_failure_never_blocks_the_ledger_push(tmp_path):
    broken = tmp_path / "broken_src" / "cimos_control"; broken.mkdir(parents=True)
    (broken / "__init__.py").write_text("")
    (broken / "ops_state.py").write_text("raise RuntimeError('boom')\n")
    work, run, git = _ledger_env(tmp_path, broken.parent)
    run("checkout"); _produce(work, "FAC-20261120-001")
    r = run("push"); assert r.returncode == 0, r.stderr
    assert "not refreshed" in r.stderr and "FAC-20261120-001" in git("show", "omega-ledger:production_ledger.json")
    assert git("show", "omega-ledger:state.json") == ""


def test_concurrent_writers_stale_one_is_rejected_then_retry_keeps_both_and_state_is_fresh(tmp_path):
    work, run, git = _ledger_env(tmp_path, None)
    run("checkout"); run("push")                                        # bootstrap branch
    run("checkout"); _produce(work, "TEC-20261120-001")                 # writer B reads, then A pushes first
    other = tmp_path / "a"
    subprocess.run(["git", "clone", "-q", "--branch", "omega-ledger", f"file://{tmp_path / 'remote.git'}", str(other)], check=True)
    d = json.loads((other / "production_ledger.json").read_text()) if (other / "production_ledger.json").exists() else {"produced": {}, "requests": {}, "schema": 1}
    d["produced"]["FAC-20261120-001"] = {"channel_key": "DAAS-FACTS", "media_sha256": "mA"}
    (other / "production_ledger.json").write_text(json.dumps(d))
    subprocess.run(["git", "-C", str(other), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(other), "-c", "user.name=a", "-c", "user.email=a@a", "commit", "-qm", "A"], check=True)
    subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "HEAD:omega-ledger"], check=True)
    assert run("push").returncode != 0                                 # compare-and-swap: B loses
    run("checkout"); _produce(work, "TEC-20261120-001"); assert run("push").returncode == 0   # B re-reads and retries
    prod = json.loads(git("show", "omega-ledger:production_ledger.json"))
    assert set(prod["produced"]) == {"FAC-20261120-001", "TEC-20261120-001"}
    st = json.loads(git("show", "omega-ledger:state.json"))
    assert os_.stale_reasons(st, prod, json.loads(git("show", "omega-ledger:publish_ledger.json"))) == []


def test_check_command_reports_stale_and_fresh(tmp_path):
    prod, pub = {"produced": {}}, {"items": {}}
    st = os_.build([MAN], prod, pub, REG, NOW)
    for name, obj in (("p.json", prod), ("u.json", pub), ("s.json", st)):
        (tmp_path / name).write_text(json.dumps(obj))
    args = ["check", "--production", str(tmp_path / "p.json"), "--publish", str(tmp_path / "u.json"), "--state", str(tmp_path / "s.json")]
    assert os_.main(args) == 0
    (tmp_path / "p.json").write_text(json.dumps({"produced": {"X": {}}}))
    assert os_.main(args) == 1
    (tmp_path / "s.json").write_text("{broken")
    assert os_.main(args) == 1


def test_free_slots_match_buffer_millisecond_timestamps():
    # Buffer/ledger store "2026-12-02T09:00:00.000Z"; the slot grid is "2026-12-02T09:00:00Z". They are the same instant.
    pub = {"items": {"b": {"channel_key": "DAAS-FACTS", "content_id": "FAC-1", "state": "SUBMITTED", "due_at": "2026-12-02T09:00:00.000Z"},
                     "r": {"channel_key": "DAAS-FACTS", "content_id": "FAC-2", "state": os_.pl.RELEASED, "due_at": "2026-12-02T21:00:00.000Z"},
                     "n": {"channel_key": "DAAS-TECH", "content_id": "TEC-1", "state": "SUBMITTED"}}}
    free = os_.free_slots(REG, pub, NOW)
    # 12-02T09:00Z is taken by "b" (millisecond format); RELEASED "r" does not occupy 12-02T21:00Z
    assert free["DAAS-FACTS"] == ["2026-12-01T21:00:00Z", "2026-12-02T21:00:00Z", "2026-12-03T09:00:00Z"]
    assert len(free["DAAS-TECH"]) == 4                                               # an item without due_at occupies nothing


def test_retired_items_have_a_next_action():
    """2026-12-03 regression: KeyError 'RETIRED' stopped state.json from refreshing in every ops cycle."""
    pub = {"items": {"r": {"channel_key": "DAAS-TECH", "content_id": "001_llc.mp4", "media_sha256": "NAME:x", "state": "RETIRED_LEGACY"},
                     "d": {"channel_key": "DAAS-FACTS", "content_id": "002_x.mp4", "media_sha256": "NAME:y", "state": "RETIRED_DUPLICATE"}}}
    s = os_.build([MAN], {"produced": {}}, pub, REG, NOW)
    assert {x["stage"] for x in s["items"] if x["content_id"].endswith(".mp4")} == {"RETIRED"} and all(x["next_action"] for x in s["items"])
