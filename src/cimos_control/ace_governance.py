from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping


DEFAULT_CONTRACT_PATH = Path("config/ace-omega-cimos-governance-v1.json")


def load_governance_contract(path: str | Path = DEFAULT_CONTRACT_PATH) -> dict:
    with Path(path).open("r", encoding="utf-8") as handle:
        contract = json.load(handle)
    if contract.get("status") != "ACTIVE_GOVERNANCE_CONTRACT":
        raise ValueError("ACE governance contract is not active")
    return contract


def validate_manifest(
    manifest: Mapping[str, object], contract: Mapping[str, object]
) -> list[str]:
    errors: list[str] = []
    required = contract.get("execution_manifest_required", [])
    for field in required:
        if field not in manifest or manifest[field] is None:
            errors.append(f"missing required manifest field: {field}")

    state = str(manifest.get("STATE", ""))
    forbidden = set(contract.get("forbidden_terminal_states", []))
    if state in forbidden:
        errors.append(f"forbidden terminal state: {state}")

    terminal = set(contract.get("terminal_states", []))
    if state == "BLOCKED_ROOT_CAUSE_VERIFIED" and not str(
        manifest.get("EVIDENCE_REF", "")
    ).strip():
        errors.append("BLOCKED_ROOT_CAUSE_VERIFIED requires root-cause evidence")

    if state == "PUBLISHED_VERIFIED" and not str(
        manifest.get("PROVIDER_ID", "")
    ).strip():
        errors.append("PUBLISHED_VERIFIED requires provider ID")

    if state and state.endswith("_VERIFIED") and state not in terminal:
        errors.append(f"unrecognized verified terminal state: {state}")

    return errors


def can_mark_published_verified(
    manifest: Mapping[str, object],
    evidence_source: str,
    contract: Mapping[str, object],
) -> bool:
    if str(manifest.get("STATE", "")) != "PUBLISHED_VERIFIED":
        return False
    if validate_manifest(manifest, contract):
        return False
    if not str(manifest.get("PROVIDER_ID", "")).strip():
        return False

    precedence = contract.get("truth_substrate", {}).get("evidence_precedence", [])
    if not precedence or precedence[0] != "PROVIDER_API":
        return False
    return evidence_source == "PROVIDER_API"


def should_upload_new_provider_object(manifest: Mapping[str, object]) -> bool:
    """Return False when an existing provider object must be reconciled first."""
    return not bool(str(manifest.get("PROVIDER_ID", "")).strip())
