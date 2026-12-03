import json

import pytest

from cimos_control import editorial_policy as ep
from cimos_control import ops_request as op
from cimos_control import produce_one as po

V1, V2 = ep.POLICY_PATH, ep.POLICY_PATH.parent / "editorial_policy_v2.json"


def test_v1_file_and_token_are_unchanged_so_the_current_authorization_still_holds(monkeypatch):
    monkeypatch.delenv("AUTH", raising=False)
    monkeypatch.delenv("OMEGA_AUTO_EDITORIAL", raising=False)
    assert ep.policy_token() == "v1:eeb6d2e42fe4"            # the owner's current repository variable
    assert ep.load_policy()["version"] == "editorial-v1"


def test_the_owner_token_selects_the_policy_and_unknown_tokens_fail_closed(monkeypatch):
    t2 = ep._token_for(V2)
    assert t2.startswith("v2:") and t2 != ep._token_for(V1)
    monkeypatch.setenv("AUTH", t2)
    assert ep.policy_token() == t2 and ep.load_policy()["version"] == "editorial-v2"
    monkeypatch.setenv("AUTH", "v2:000000000000")             # forged/stale token: falls back to v1 -> workflow equality check fails
    assert ep.policy_token() == ep._token_for(V1) != "v2:000000000000"


def test_v2_changes_only_the_tier_c_sample_mode():
    a, b = json.loads(V1.read_text()), json.loads(V2.read_text())
    assert a["auto_pass_tiers"] == b["auto_pass_tiers"] and a["sample_one_in"] == b["sample_one_in"]
    assert a["sample_mode"]["C"] == "pre_release" and b["sample_mode"] == {k: "post_publication" for k in "ABC"}
    assert a["never_automated"] == b["never_automated"]


def _eval(monkeypatch, tmp_path, token):
    monkeypatch.setenv("AUTH", token)
    out = tmp_path / f"{token[:2]}.json"
    ep.main(["evaluate", "--out", str(out)])
    return json.loads(out.read_text())


def test_under_v2_no_tier_c_video_is_held_for_a_human_sample_but_escalations_are_identical(monkeypatch, tmp_path):
    r1, r2 = _eval(monkeypatch, tmp_path, ep._token_for(V1)), _eval(monkeypatch, tmp_path, ep._token_for(V2))
    assert r1["policy"] == "editorial-v1" and r2["policy"] == "editorial-v2"
    assert any(x["sample"] == "pre_release" for x in r1["results"])           # v1 holds some tier-C samples
    assert not any(x["sample"] == "pre_release" for x in r2["results"])       # v2 holds none
    d1 = {x["content_id"]: (x["decision"], x["blocking"]) for x in r1["results"]}
    d2 = {x["content_id"]: (x["decision"], x["blocking"]) for x in r2["results"]}
    assert d1 == d2                                                            # same pass/escalate verdict for every job


def test_policy_approval_label_follows_the_token(tmp_path):
    rec = {"status": "HOLD_EDITORIAL_REVIEW", "sha256": "a" * 64, "content_id": "FIN-1"}
    p = tmp_path / "record.json"
    p.write_text(json.dumps(rec))

    class D:
        now = staticmethod(lambda: "2026-12-03T00:00:00Z")
    import cimos_control.produce_one as m
    orig = m._check_unchanged
    m._check_unchanged = lambda *a, **k: None
    try:
        out = po.approve_policy(p, policy="editorial-v1", token="v2:0123456789ab", evaluation_sha256="e" * 64, deps=D)
    finally:
        m._check_unchanged = orig
    assert out["editorial"]["by"] == "policy:editorial-v2"
    with pytest.raises(ValueError):
        po.approve_policy(p, policy="editorial-v1", token="v2:short", evaluation_sha256="e" * 64, deps=D)


def test_release_recording_accepts_a_v2_approval_and_labels_it_v2():
    prod = {"produced": {}}
    d = {"status": "DELIVERED", "sha256": "m", "channel_key": "DAAS-FINANCE", "title": "t", "description": "d",
         "delivery": {"verified_sha256": "m", "media_url": "u"},
         "editorial": {"by": "policy:editorial-v2", "authorization": {"token": "v2:0123456789ab"}, "at": "x"}}
    op.record_release_policy(prod, "FIN-1", "m", d, "9", "now", policy="editorial-v1", token="v2:0123456789ab", evaluation_sha256="e" * 64)
    assert prod["released"]["FIN-1"]["approved_by"] == "policy:editorial-v2"
    assert prod["editorial"]["FIN-1"]["policy"] == "editorial-v2"


def test_v1_sample_holds_are_re_evaluated_under_v2_but_escalations_and_releases_never_are():
    prod = {"produced": {c: {"media_sha256": "m" + c, "run_id": "1"} for c in ("S", "E", "R", "S2")},
            "released": {"R": {}},
            "editorial": {"S": {"decision": "SAMPLE_PRE_RELEASE", "policy": "editorial-v1"},
                          "E": {"decision": "ESCALATE", "policy": "editorial-v1"},
                          "R": {"decision": "SAMPLE_PRE_RELEASE", "policy": "editorial-v1"},
                          "S2": {"decision": "SAMPLE_PRE_RELEASE", "policy": "editorial-v2"}}}
    assert [c["content_id"] for c in op.auto_candidates(prod, set(), active_policy="editorial-v2")] == ["S"]
    # symmetric on rollback: a hold made under v2 is re-checked if the owner switches back to v1; v1 holds stay held
    assert [c["content_id"] for c in op.auto_candidates(prod, set(), active_policy="editorial-v1")] == ["S2"]
