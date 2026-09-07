from pathlib import Path

import pytest

from cimos_control.ace_governance import (
    can_mark_published_verified,
    load_governance_contract,
    should_upload_new_provider_object,
    validate_manifest,
)

CONTRACT_PATH = Path("config/ace-omega-cimos-governance-v1.json")


def complete_manifest(**overrides):
    manifest = {
        "MISSION_ID": "MISSION-001",
        "JOB_ID": "JOB-001",
        "CONTENT_ID": "CONTENT-001",
        "AGENT_RUN_ID": "RUN-001",
        "ATTEMPT_ID": "ATTEMPT-001",
        "STATE": "QA_APPROVED",
        "NEXT_ACTION": "UPLOAD_PRIVATE",
        "PROVIDER_ID": "",
        "EVIDENCE_REF": "sheet:row:22",
        "LAST_VERIFIED_AT": "2026-09-06T19:00:00-07:00",
    }
    manifest.update(overrides)
    return manifest


def test_contract_loads_required_roles_and_rtc_truth_substrate():
    contract = load_governance_contract(CONTRACT_PATH)
    assert {"ACE", "OMEGA_PRIME", "CIMOS", "CRPRA", "SI"}.issubset(contract["roles"])
    assert contract["truth_substrate"]["name"] == "RTC_FACTS"
    assert contract["truth_substrate"]["evidence_precedence"][0] == "PROVIDER_API"


def test_complete_manifest_is_valid():
    contract = load_governance_contract(CONTRACT_PATH)
    assert validate_manifest(complete_manifest(), contract) == []


def test_missing_required_manifest_field_fails_closed():
    contract = load_governance_contract(CONTRACT_PATH)
    manifest = complete_manifest()
    manifest.pop("JOB_ID")
    errors = validate_manifest(manifest, contract)
    assert any("JOB_ID" in error for error in errors)


def test_fake_success_terminal_state_is_rejected():
    contract = load_governance_contract(CONTRACT_PATH)
    errors = validate_manifest(complete_manifest(STATE="FAKE_SUCCESS"), contract)
    assert any("forbidden" in error.lower() for error in errors)


def test_published_verified_requires_provider_api_evidence_and_provider_id():
    contract = load_governance_contract(CONTRACT_PATH)
    manifest = complete_manifest(STATE="PUBLISHED_VERIFIED", PROVIDER_ID="yt_123")
    assert can_mark_published_verified(manifest, "PROVIDER_API", contract) is True
    assert can_mark_published_verified(manifest, "SYSTEM_STATE", contract) is False
    assert can_mark_published_verified(
        complete_manifest(STATE="PUBLISHED_VERIFIED", PROVIDER_ID=""),
        "PROVIDER_API",
        contract,
    ) is False


def test_blocked_root_cause_verified_requires_evidence_ref():
    contract = load_governance_contract(CONTRACT_PATH)
    errors = validate_manifest(
        complete_manifest(STATE="BLOCKED_ROOT_CAUSE_VERIFIED", EVIDENCE_REF=""),
        contract,
    )
    assert any("root-cause evidence" in error.lower() for error in errors)


def test_existing_provider_id_blocks_blind_reupload():
    assert should_upload_new_provider_object(complete_manifest(PROVIDER_ID="yt_existing")) is False
    assert should_upload_new_provider_object(complete_manifest(PROVIDER_ID="")) is True
