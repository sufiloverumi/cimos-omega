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
        "d": {"channel_key": "DAAS-BUSINESS", "content_id": "001_llc.mp4", "media_sha256": "NAME:x", "state": "SUBMITTED"}}}
    s = os_.build([MAN], prod, pub, REG, NOW)
    by = {x["content_id"]: x for x in s["items"]}
    assert by["FAC-20261120-001"]["stage"] == "PUBLISHED" and by["FAC-20261120-001"]["youtube"].startswith("https://")
    assert by["FAC-20261120-002"]["stage"] == "SCHEDULED" and by["FAC-20261120-003"]["stage"] == "BLOCKED"
    assert by["TEC-20261120-001"]["stage"] == "PLANNED" and by["001_llc.mp4"]["stage"] == "BUFFER_DRAFT"
    assert all(x["next_action"] for x in s["items"]) and s["counts"]["PLANNED"] == 1
    assert s["unpublished_reserve_by_channel"] == {"DAAS-FACTS": 1}       # quarantined item is not yet published
    # Facts slots in the next 48 h: Dec 1 13:00 PT is past, 12-02 01:00 PT taken (b), so 12-02 13:00, 12-03 01:00 free
    assert s["free_slots_next_48h"]["DAAS-FACTS"] == ["2026-12-02T21:00:00Z", "2026-12-03T09:00:00Z"]
    assert s["free_slots_next_48h_by_channel"]["DAAS-TECH"] == 4


def test_released_items_count_as_not_scheduled_and_output_is_deterministic():
    pub = {"items": {"a": {"channel_key": "DAAS-TECH", "content_id": "TEC-20261120-001", "media_sha256": "x", "state": "RELEASED"}}}
    a = os_.build([MAN], {"produced": {}}, pub, REG, NOW)
    assert {x["content_id"]: x["stage"] for x in a["items"]}["TEC-20261120-001"] == "PLANNED"
    assert a == os_.build([MAN], {"produced": {}}, pub, REG, NOW)


def test_ledger_push_writes_state_only_when_a_ledger_changed(tmp_path):
    root = Path(__file__).resolve().parents[1]
    remote = tmp_path / "remote.git"; subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    work = tmp_path / "w"; work.mkdir()
    for rel in ("src", "omega-one"):
        (work / rel).symlink_to(root / rel)
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(tmp_path), "GH_TOKEN": "t", "GITHUB_REPOSITORY": "o/r",
           "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.file://{remote}.insteadOf",
           "GIT_CONFIG_VALUE_0": "https://x-access-token:t@github.com/o/r.git"}
    sh = "omega-one/recovery-2026-11-27/cloud/ledger_sync.sh"      # relative, exactly as the workflows call it
    run = lambda *a: subprocess.run(["bash", sh, *a], cwd=work, env=env, capture_output=True, text=True, check=False)
    assert run("checkout").returncode == 0
    led = work / "ledger" / "production_ledger.json"
    d = json.loads(led.read_text()); d["produced"]["FAC-20261120-001"] = {"channel_key": "DAAS-FACTS", "media_sha256": "m"}
    led.write_text(json.dumps(d))
    r = run("push"); assert r.returncode == 0, r.stderr
    show = lambda f: subprocess.run(["git", "--git-dir", str(remote), "show", f"omega-ledger:{f}"], capture_output=True, text=True, check=False)
    st = json.loads(show("state.json").stdout)
    assert {x["content_id"]: x["stage"] for x in st["items"]}["FAC-20261120-001"] == "PRODUCED"
    n = subprocess.run(["git", "--git-dir", str(remote), "rev-list", "--count", "omega-ledger"], capture_output=True, text=True, check=False).stdout
    assert run("push").returncode == 0                       # nothing changed: no new commit, state not rewritten
    assert subprocess.run(["git", "--git-dir", str(remote), "rev-list", "--count", "omega-ledger"], capture_output=True, text=True, check=False).stdout == n
