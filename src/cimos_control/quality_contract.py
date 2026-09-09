from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

QUALITY_STANDARD = "CIMOS-QUALITY-VNEXT-1.0"
MANDATORY_GATES = (
    "INTENT_QA",
    "SCRIPT_QA",
    "VOICE_QA",
    "VISUAL_QA",
    "TEXT_SAFE_ZONE_QA",
    "FORMAT_QA",
    "CAPTION_QA",
    "AUDIO_QA",
    "SEO_QA",
    "METADATA_QA",
    "RIGHTS_QA",
    "POLICY_QA",
    "ORIGINALITY_QA",
    "CHANNEL_DNA_QA",
    "HOOK_DIVERSITY_QA",
    "YOUTUBE_AUTHENTICITY_QA",
    "REUSE_TRANSFORMATION_QA",
    "AI_DISCLOSURE_QA",
    "MISLEADING_CONTENT_QA",
    "MASS_PRODUCTION_QA",
    "HUMAN_VALUE_QA",
    "IP_QA",
    "LIKENESS_QA",
    "COMMERCIAL_DISCLOSURE_QA",
)
PRE_RENDER_GATES = (
    "INTENT_QA",
    "SCRIPT_QA",
    "VOICE_QA",
    "VISUAL_QA",
    "CHANNEL_DNA_QA",
    "HOOK_DIVERSITY_QA",
    "YOUTUBE_AUTHENTICITY_QA",
    "REUSE_TRANSFORMATION_QA",
    "AI_DISCLOSURE_QA",
    "MISLEADING_CONTENT_QA",
    "MASS_PRODUCTION_QA",
    "HUMAN_VALUE_QA",
    "IP_QA",
    "LIKENESS_QA",
    "COMMERCIAL_DISCLOSURE_QA",
)


class QualityContractError(ValueError):
    pass


def _normalize_gate(value: Any) -> str:
    if isinstance(value, str) and value.strip().upper() == "PASS":
        return "PASS"
    if isinstance(value, str) and value.strip():
        return value.strip().upper()
    return "UNKNOWN"


@dataclass(frozen=True)
class QualityCertification:
    quality_standard: str
    gates: dict[str, str]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "QualityCertification":
        if not isinstance(data, Mapping):
            raise QualityContractError("quality payload must be an object")
        standard = data.get("quality_standard")
        if standard != QUALITY_STANDARD:
            raise QualityContractError("quality_standard is not supported")
        raw_gates = data.get("gates")
        if not isinstance(raw_gates, Mapping):
            raise QualityContractError("gates must be an object")
        unknown = set(raw_gates) - set(MANDATORY_GATES)
        if unknown:
            raise QualityContractError(f"unknown quality gates: {sorted(unknown)}")
        gates = {gate: _normalize_gate(raw_gates.get(gate)) for gate in MANDATORY_GATES}
        return cls(quality_standard=standard, gates=gates)

    @property
    def is_certified(self) -> bool:
        return all(self.gates.get(gate) == "PASS" for gate in MANDATORY_GATES)

    def gate_passed(self, gate: str) -> bool:
        if gate not in MANDATORY_GATES:
            raise QualityContractError(f"unknown quality gate: {gate}")
        return self.gates.get(gate) == "PASS"


def validate_quality_payload(data: Mapping[str, Any]) -> QualityCertification:
    return QualityCertification.from_dict(data)
