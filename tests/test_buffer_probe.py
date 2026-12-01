import json
from pathlib import Path

import pytest
import yaml

from cimos_control import buffer_probe as pr
from cimos_control import buffer_publish as bp
from cimos_control import channel_registry as cr

REG = cr.load_registry(bp.REGISTRY)


def fake(schema_ok=True, broken_channel=None):
    names = {c["channel_key"]: (c.get("buffer_channel_id") or f"id-{c['channel_key']}") for c in REG["channels"]}
    chans = [{"id": names[c["channel_key"]], "name": c["channel_key"], "displayName": c["channel_key"], "service": "youtube",
              "isQueuePaused": False} for c in REG["channels"]]
    for c, reg in zip(chans, REG["channels"], strict=True):
        c["name"] = (reg.get("buffer_name_aliases") or [reg["channel_key"]])[0]
    sent = []

    def call(q):
        sent.append(q)
        if "query Schema" in q:
            return {"posts": {"inputFields": [{"name": "channelIds"}, {"name": "status"}] if schema_ok else [{"name": "x"}]},
                    "status": {"enumValues": [{"name": "scheduled"}, {"name": "sent"}]}, "limits": {"fields": []}}
        if "GetOrganizations" in q:
            return {"account": {"organizations": [{"id": "orgA", "name": "A"}, {"id": "orgB", "name": "B"}]}}
        if "GetChannels" in q:
            return {"channels": chans[:3] if "orgA" in q else chans[3:]}
        cid = next((v for v in names.values() if v in q), None)
        if broken_channel and cid == names[broken_channel]:
            raise TimeoutError
        if "query Queue" in q:
            return {"posts": {"edges": [], "pageInfo": {"hasNextPage": False, "endCursor": None}}}
        if "query Limits" in q:
            return {"dailyPostingLimits": [{"channelId": cid, "isAtLimit": False, "scheduled": 0}]}
        raise AssertionError(q)
    return call, sent


def test_probe_reads_both_organizations_and_all_six_channels_without_mutations():
    call, sent = fake()
    res = pr.probe(call, REG)
    assert res["ok"] and res["checks"]["organizations"] == ["orgA", "orgB"] and len(res["channels"]) == 6
    assert all(r["ok"] and r["scheduled_due_at"] == [] for r in res["channels"].values())
    assert not any(q.lstrip().lower().startswith("mutation") for q in sent)


def test_probe_fails_on_schema_mismatch_or_any_channel_error_and_isolates_it():
    assert pr.probe(fake(schema_ok=False)[0], REG)["ok"] is False
    res = pr.probe(fake(broken_channel="DAAS-TECH")[0], REG)
    assert res["ok"] is False and res["channels"]["DAAS-TECH"]["ok"] is False
    assert all(r["ok"] for k, r in res["channels"].items() if k != "DAAS-TECH")


def test_probe_can_never_send_a_mutation():
    with pytest.raises(RuntimeError, match="READ_ONLY"):
        pr.guarded(lambda q: {})("mutation CreatePost { createPost(input: {}) { id } }")


def test_probe_workflow_is_deliberate_branch_only_read_only_with_one_secret():
    w = yaml.safe_load(Path(".github/workflows/buffer-probe.yml").read_text())
    t = Path(".github/workflows/buffer-probe.yml").read_text()
    assert w[True] == {"push": {"branches": ["ci/buffer-probe/**"]}} and w["permissions"] == {"contents": "read"}
    assert t.count("secrets.") == 1 and "secrets.BUFFER_API_KEY" in t and "R2_" not in t
    assert "buffer_publish schedule" not in t and "--execute" not in t and json.dumps(w).count("cimos_control.buffer_probe") == 1
