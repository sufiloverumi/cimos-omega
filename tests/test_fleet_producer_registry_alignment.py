import json
from pathlib import Path

import pytest

from cimos_control.producer_profiles import resolve_producer_profile
from cimos_control.render_contract import ALLOWED_CHANNEL_KEYS


EXPECTED_CREATIVE_PROFILES = {
    "SIGNAL-FILES": "DAAS-STORIES",
    "MONEY-SYSTEMS": "DAAS-FINANCE",
    "DAAS-SIDE-HUSTLES": "DAAS-SIDEHUSTLES",
}


def _registered_channel_keys():
    configs = sorted(Path("config/channels").glob("*.json"))
    assert configs, "expected registered channel configs"
    return [json.loads(path.read_text(encoding="utf-8"))["channel_key"] for path in configs]


def test_every_registered_youtube_fleet_channel_has_a_producer_profile():
    missing = []
    for channel_key in _registered_channel_keys():
        try:
            resolve_producer_profile(channel_key)
        except ValueError:
            missing.append(channel_key)
    assert missing == [], f"registered fleet channels missing producer profiles: {missing}"


def test_new_fleet_routes_inherit_explicit_creative_profiles_without_becoming_canonical_profiles():
    for route_key, creative_key in EXPECTED_CREATIVE_PROFILES.items():
        profile = resolve_producer_profile(route_key)
        assert profile.channel_key == creative_key


def test_every_registered_route_is_accepted_by_render_contract():
    missing = sorted(set(_registered_channel_keys()) - ALLOWED_CHANNEL_KEYS)
    assert missing == [], f"registered fleet routes missing from render contract: {missing}"


def test_unknown_producer_route_still_fails_closed():
    with pytest.raises(ValueError, match="unknown producer channel"):
        resolve_producer_profile("UNREGISTERED-CHANNEL")


def test_generator_seed_accepts_every_registered_route():
    from cimos_control.generator_router import build_deterministic_seed
    for channel_key in _registered_channel_keys():
        seed=build_deterministic_seed(channel_key,"ALIGNMENT-TEST")
        assert seed["channel_key"]

def test_workflow_does_not_hardcode_active_fleet_registry():
    workflow=Path(".github/workflows/hosted-producer-renderer-v1.yml").read_text(encoding="utf-8")
    assert "channels=['DAAS-FACTS'" not in workflow
    assert "config/channels" in workflow


def test_permanent_fleet_architecture_has_single_registry_and_full_chain_contracts():
    workflow=Path(".github/workflows/hosted-producer-renderer-v1.yml").read_text(encoding="utf-8")
    publisher=Path(".github/workflows/direct-youtube-publish.yml").read_text(encoding="utf-8")
    render=Path("src/cimos_control/render_cli.py").read_text(encoding="utf-8")
    assert "config/channels" in workflow
    assert "ensure_inventory" in workflow
    assert "vnext_certified" in render and '"READY"' in render and '"HOLD_QUALITY"' in render
    assert "Validate OAuth channel identity before upload" in publisher
    assert "Validate provider readback and reconciled ledger" in publisher
    assert "Replenish successor demand after provider verification" in publisher


def test_producer_dispatches_only_certified_ready_completion_to_publisher():
    workflow=Path(".github/workflows/hosted-producer-renderer-v1.yml").read_text(encoding="utf-8")
    publisher=Path(".github/workflows/direct-youtube-publish.yml").read_text(encoding="utf-8")
    assert "Require certified READY before ledger reconciliation" in workflow
    assert "final_av_qa_status" in workflow
    assert "FINAL_AV_QA_PASS" in workflow
    assert "vnext_certified" in workflow
    assert "workflow_run:" in publisher
    assert "Download certified renderer artifact" in publisher
    assert "render_publish_bridge" in publisher
    assert "github.event.workflow_run.head_branch == 'main'" in publisher
