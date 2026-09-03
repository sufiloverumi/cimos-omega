from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping

SYSTEM_FORCE_VERSION = "CIMOS-SYSTEM-FORCE-1.0"


class EvidenceState(str, Enum):
    PROVEN = "PROVEN"
    PENDING = "PENDING"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class EvidenceDecision:
    state: EvidenceState
    promotable: bool
    reason: str


def require_evidence(value: Any, *, claim: str) -> EvidenceDecision:
    """Fail closed: only explicit machine evidence can promote a claim."""
    if value is True:
        return EvidenceDecision(EvidenceState.PROVEN, True, f"{claim}: evidence present")
    if isinstance(value, str):
        normalized = value.strip().upper()
        if normalized in {"PASS", "SUCCESS", "SENT", "PUBLISHED", "VERIFIED", "COMPLETE", "COMPLETED"}:
            return EvidenceDecision(EvidenceState.PROVEN, True, f"{claim}: terminal evidence={normalized}")
        if normalized in {"QUEUED", "SCHEDULED", "SENDING", "PROCESSING", "PENDING", "RENDERING"}:
            return EvidenceDecision(EvidenceState.PENDING, False, f"{claim}: asynchronous state={normalized}")
        if normalized in {"FAIL", "FAILED", "ERROR", "REJECTED", "CANCELLED", "CANCELED"}:
            return EvidenceDecision(EvidenceState.FAILED, False, f"{claim}: failure evidence={normalized}")
    return EvidenceDecision(EvidenceState.UNKNOWN, False, f"{claim}: evidence absent or insufficient")


def evaluate_provider_record(row: Mapping[str, Any]) -> EvidenceDecision:
    provider_id = str(row.get("provider_post_id") or row.get("provider_id") or "").strip()
    if not provider_id:
        return EvidenceDecision(EvidenceState.UNKNOWN, False, "provider post/job ID missing")
    return require_evidence(row.get("provider_status") or row.get("status"), claim="provider status")


def assert_not_roleplay_evidence(row: Mapping[str, Any]) -> EvidenceDecision:
    source = str(row.get("evidence_source") or "").strip().lower()
    if source in {"llm", "assistant", "roleplay", "prompt", "narrative"}:
        return EvidenceDecision(EvidenceState.UNKNOWN, False, "LLM/roleplay narrative is not machine evidence")
    if not source:
        return EvidenceDecision(EvidenceState.UNKNOWN, False, "evidence_source missing")
    return EvidenceDecision(EvidenceState.PROVEN, True, f"machine evidence source={source}")
