from __future__ import annotations

from typing import Any

from .human_value_ip import ComplianceEvidenceError, validate_human_value_ip
from .youtube_policy import PolicyAuthenticityError, validate_youtube_policy


class ComplianceBuildError(ValueError):
    pass


def build_compliance_evidence(**data: Any) -> dict[str, Any]:
    youtube_policy = {
        key: data.get(key)
        for key in (
            "original_creation", "third_party_material", "substantive_transformation",
            "mass_produced_template", "realistic_ai_or_alteration", "misleading_metadata",
            "fabricated_real_person_claim", "rights_cleared", "recent_content_similarity",
            "ai_disclosure_decision", "ai_generated_music", "synthetic_real_person_voice_or_action",
            "synthetic_real_place_or_event",
        )
        if key in data
    }
    human_value_ip = {
        key: data.get(key)
        for key in (
            "original_script", "distinct_editorial_angle", "template_only_editing",
            "editing_variation_score", "audio_layering", "human_review_recorded",
            "third_party_ip_present", "ip_rights_basis", "recognizable_fictional_character_ip",
            "unlicensed_brand_asset", "real_person_likeness", "likeness_consent",
            "paid_or_sponsored", "commercial_disclosure_visual", "commercial_disclosure_audio",
            "commercial_disclosure_early", "commercial_disclosure_high_contrast",
            "commercial_disclosure_duration_seconds", "automated_producer",
        )
        if key in data
    }
    human_value_ip.setdefault("automated_producer", True)
    try:
        youtube_gates = validate_youtube_policy(youtube_policy)
        human_gates = validate_human_value_ip(human_value_ip)
    except (PolicyAuthenticityError, ComplianceEvidenceError) as exc:
        raise ComplianceBuildError(str(exc)) from exc
    return {
        "youtube_policy": youtube_policy,
        "human_value_ip": human_value_ip,
        "youtube_gates": youtube_gates,
        "human_value_gates": human_gates,
        "human_reviewed": bool(human_value_ip.get("human_review_recorded", False)),
    }
