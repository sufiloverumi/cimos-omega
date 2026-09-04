from __future__ import annotations

from typing import Any, Mapping


class ComplianceEvidenceError(ValueError):
    pass


def _bool(data: Mapping[str, Any], key: str) -> bool:
    value=data.get(key)
    if not isinstance(value,bool):
        raise ComplianceEvidenceError(f"{key} must be boolean")
    return value


def _optional_bool(data: Mapping[str, Any], key: str, default: bool=False) -> bool:
    value=data.get(key, default)
    if not isinstance(value,bool):
        raise ComplianceEvidenceError(f"{key} must be boolean")
    return value


def validate_human_value_ip(data: Mapping[str, Any]) -> dict[str,str]:
    if not isinstance(data,Mapping):
        raise ComplianceEvidenceError("human/IP compliance evidence must be an object")

    original_script=_bool(data,"original_script")
    distinct_editorial_angle=_bool(data,"distinct_editorial_angle")
    template_only_editing=_bool(data,"template_only_editing")
    audio_layering=_bool(data,"audio_layering")
    human_review_recorded=_bool(data,"human_review_recorded")
    automated_producer=_optional_bool(data,"automated_producer",False)
    third_party_ip_present=_bool(data,"third_party_ip_present")
    recognizable_fictional_character_ip=_bool(data,"recognizable_fictional_character_ip")
    unlicensed_brand_asset=_bool(data,"unlicensed_brand_asset")
    real_person_likeness=_bool(data,"real_person_likeness")
    likeness_consent=_bool(data,"likeness_consent")
    paid_or_sponsored=_bool(data,"paid_or_sponsored")
    disclosure_visual=_bool(data,"commercial_disclosure_visual")
    disclosure_audio=_bool(data,"commercial_disclosure_audio")
    disclosure_early=_bool(data,"commercial_disclosure_early")
    disclosure_high_contrast=_optional_bool(data,"commercial_disclosure_high_contrast",False)

    score=data.get("editing_variation_score")
    if isinstance(score,bool) or not isinstance(score,(int,float)):
        raise ComplianceEvidenceError("editing_variation_score must be numeric")
    score=float(score)
    if not 0 <= score <= 1:
        raise ComplianceEvidenceError("editing_variation_score must be between 0 and 1")

    duration=data.get("commercial_disclosure_duration_seconds",0.0)
    if isinstance(duration,bool) or not isinstance(duration,(int,float)):
        raise ComplianceEvidenceError("commercial_disclosure_duration_seconds must be numeric")
    duration=float(duration)

    rights_basis=str(data.get("ip_rights_basis","")).strip().upper()
    allowed_rights={"OWNED","LICENSED","PUBLIC_DOMAIN","PERMISSION","GENERATED"}

    if not original_script:
        raise ComplianceEvidenceError("original script evidence is required")
    if not distinct_editorial_angle:
        raise ComplianceEvidenceError("distinct editorial angle is required")
    if template_only_editing:
        raise ComplianceEvidenceError("template-only editing is blocked")
    if score < 0.60:
        raise ComplianceEvidenceError("editing variation score is too low")
    if not audio_layering:
        raise ComplianceEvidenceError("custom audio layering is required")
    if not human_review_recorded and not automated_producer:
        raise ComplianceEvidenceError("human review must be recorded before release for nonautomated jobs")

    if unlicensed_brand_asset:
        raise ComplianceEvidenceError("unlicensed branded asset is blocked")
    if recognizable_fictional_character_ip:
        raise ComplianceEvidenceError("recognizable fictional character IP is blocked")
    if third_party_ip_present and rights_basis not in allowed_rights:
        raise ComplianceEvidenceError("third-party IP requires documented rights basis")
    if not third_party_ip_present and rights_basis not in allowed_rights:
        raise ComplianceEvidenceError("IP rights basis must still identify provenance")

    if real_person_likeness and not likeness_consent:
        raise ComplianceEvidenceError("likeness consent is required under strict CIMOS policy")

    if paid_or_sponsored and not (
        disclosure_visual and disclosure_audio and disclosure_early
        and disclosure_high_contrast and duration >= 3.0
    ):
        raise ComplianceEvidenceError(
            "commercial disclosure must be early, visual, audible, high-contrast, and at least 3 seconds"
        )

    return {
        "HUMAN_VALUE_QA":"PASS",
        "IP_QA":"PASS",
        "LIKENESS_QA":"PASS",
        "COMMERCIAL_DISCLOSURE_QA":"PASS",
    }
