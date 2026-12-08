"""Coordination channel: message schema, folder routing, credential guard, open-item tracking; the live folder lints clean."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cimos_control import coordination as co  # noqa: E402

OK = {"id": "20261208-1000-inventory-check", "from": "chatgpt", "to": "claude", "type": "request", "priority": "P2",
      "subject": "Confirm Luxury inventory", "body": "Studio shows 8 scheduled; please confirm against the ledger."}


def test_valid_message_passes():
    assert co.validate(OK, "ops/coordination/to-claude/20261208-1000-inventory-check.json") == []


def test_routing_and_fields_enforced():
    assert any("WRONG_FOLDER" in x for x in co.validate(OK, "ops/coordination/to-chatgpt/20261208-1000-inventory-check.json"))
    assert any("ID_MUST" in x for x in co.validate(OK, "ops/coordination/to-claude/20261208-1001-other.json"))
    bad = {**OK, "type": "answer", "priority": "urgent", "to": "chatgpt"}
    probs = co.validate(bad, "ops/coordination/to-claude/20261208-1000-inventory-check.json")
    assert any("REPLY_TO" in x for x in probs) and any("PRIORITY" in x for x in probs) and any("TO_MUST" in x for x in probs)


def test_credentials_are_refused():
    leak = {**OK, "body": "use refresh_token abc"}
    assert any("CREDENTIAL" in x for x in co.validate(leak, "ops/coordination/to-claude/20261208-1000-inventory-check.json"))


def test_open_items_clear_when_answered(tmp_path):
    (tmp_path / "to-claude").mkdir(); (tmp_path / "to-chatgpt").mkdir()
    (tmp_path / "to-claude" / f"{OK['id']}.json").write_text(json.dumps(OK))
    p0 = {**OK, "id": "20261208-1100-render-failed", "priority": "P0", "subject": "x"}
    (tmp_path / "to-claude" / f"{p0['id']}.json").write_text(json.dumps(p0))
    msgs = co.load(tmp_path)
    assert [m["id"] for m in co.open_items(msgs, "claude")] == ["20261208-1100-render-failed", OK["id"]]
    ans = {"id": "20261208-1200-re-render-failed", "from": "claude", "to": "chatgpt", "type": "answer", "priority": "P0",
           "subject": "re", "body": "fixed", "reply_to": "20261208-1100-render-failed"}
    (tmp_path / "to-chatgpt" / f"{ans['id']}.json").write_text(json.dumps(ans))
    assert [m["id"] for m in co.open_items(co.load(tmp_path), "claude")] == [OK["id"]]


def test_repository_channel_lints_clean():
    for f in sorted(Path("ops/coordination").glob("to-*/*.json")):
        assert co.validate(json.loads(f.read_text()), str(f)) == [], f
