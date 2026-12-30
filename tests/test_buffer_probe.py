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
    assert t.count("secrets.") == 2 and "secrets.BUFFER_API_KEY }}" in t and "secrets.BUFFER_API_KEY_2" in t and "R2_" not in t
    assert "buffer_publish schedule" not in t and "--execute" not in t and json.dumps(w).count("cimos_control.buffer_probe") == 1


def test_multi_key_routes_each_query_to_the_account_that_owns_the_org_or_channel():
    log = []
    acct = {"kA": {"orgs": [{"id": "orgA", "name": "A"}], "chans": {"orgA": [{"id": "chA"}]}, "posts": {"pA": {"id": "pA"}}},
            "kB": {"orgs": [{"id": "orgB", "name": "B"}], "chans": {"orgB": [{"id": "chB"}]}, "posts": {"pB": {"id": "pB"}}}}

    def raw(q, k):
        log.append((k, q.split("{")[0].strip()))
        a = acct[k]
        if "GetOrganizations" in q:
            return {"account": {"organizations": a["orgs"]}}
        if "GetChannels" in q:
            org = q.split('organizationId: "')[1].split('"')[0]
            if org not in a["chans"]:
                raise RuntimeError("BUFFER_GRAPHQL_ERROR not authorized")
            return {"channels": a["chans"][org]}
        if "GetPost" in q:
            pid = q.split('id: "')[1].split('"')[0]
            if pid not in a["posts"]:
                raise RuntimeError("BUFFER_GRAPHQL_ERROR not found")
            return {"post": a["posts"][pid]}
        return {"ok": k}

    m = bp.MultiKeyBuffer(["kA", "kB", ""], raw)
    assert [o["id"] for o in m.call("query GetOrganizations { account { organizations { id name } } }")["account"]["organizations"]] == ["orgA", "orgB"]
    m.call('query GetChannels { channels(input: { organizationId: "orgB" }) { id } }')
    assert log[-1][0] == "kB"
    assert m.call('query Limits { dailyPostingLimits(input: { channelIds: ["chB"] }) { channelId } }') == {"ok": "kB"}
    assert m.get_post("pB") == {"id": "pB"} and m.get_post("nope") == {}
    with pytest.raises(RuntimeError, match="ROUTING_UNKNOWN"):
        m.call('query Limits { dailyPostingLimits(input: { channelIds: ["never-discovered"] }) { channelId } }')


def test_single_key_behaves_exactly_as_before():
    m = bp.MultiKeyBuffer(["only", ""], lambda q, k: {"k": k})
    assert m.call('query Anything { x(input: { channelIds: ["unseen"] }) { id } }') == {"k": "only"}


def test_discovery_survives_one_failing_key_and_reports_it_without_secrets():
    secret = "kB" + "x" * 40

    def raw(q, k):
        if k == secret:
            raise RuntimeError("BUFFER_GRAPHQL_ERROR [{'message': 'Account is not allowed to perform this action'}] " + secret)
        if "GetOrganizations" in q:
            return {"account": {"organizations": [{"id": "orgA", "name": "A"}]}}
        if "GetChannels" in q:
            return {"channels": [{"id": "chA", "name": "a", "service": "youtube"}]}
        return {}

    m = bp.MultiKeyBuffer(["kA", secret], raw)
    chans = bp.discover_channels_with_org(m.call)
    assert [c["id"] for c in chans] == ["chA"]
    assert len(m.key_errors) == 1 and m.key_errors[0]["key_slot"] == 2 and m.key_errors[0]["credential_suspect"] is True
    assert secret not in json.dumps(m.key_errors) and "not allowed" in m.key_errors[0]["error"]


def test_discovery_still_fails_closed_when_every_key_fails():
    def raw(q, k):
        raise RuntimeError("BUFFER_HTTP_ERROR status=403 retry_after=None body=no")

    m = bp.MultiKeyBuffer(["k1", "k2"], raw)
    with pytest.raises(RuntimeError, match="ALL_KEYS_FAILED"):
        bp.discover_channels_with_org(m.call)
