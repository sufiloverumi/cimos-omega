from __future__ import annotations

from typing import Any, Mapping


class PolicyAuthenticityError(ValueError):
    pass


def _bool(data: Mapping[str, Any], key: str) -> bool:
    value = data.get(key)
    if not isinstance(value, bool):
        raise PolicyAuthenticityError(f"{key} must be boolean")
    return value


def _similarity(data: Mapping[str, Any]) -> float:
    value = data.get("recent_content_similarity")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PolicyAuthenticityError("recent_content_similarity must be numeric")
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise PolicyAuthenticityError("recent_content_similarity must be between 0 and 1")
    return value


def validate_youtube_policy(data: Mapping[str, Any]) -> dict[str, str]:
    if not isinstance(data, Mapping):
        raise PolicyAuthenticityError("youtube policy evidence must be an object")

    original_creation = _bool(data, "original_creation")
    third_party_material = _bool(data, "third_party_material")
    substantive_transformation = _bool(data, "substantive_transformation")
    mass_produced_template = _bool(data, "mass_produced_template")
    realistic_ai_or_alteration = _bool(data, "realistic_ai_or_alteration")
    misleading_metadata = _bool(data, "misleading_metadata")
    fabricated_real_person_claim = _bool(data, "fabricated_real_person_claim")
    rights_cleared = _bool(data, "rights_cleared")
    similarity = _similarity(data)

    disclosure = str(data.get("ai_disclosure_decision", "")).strip().upper()
    if disclosure not in {"YES", "NO", "NOT_REQUIRED"}:
        raise PolicyAuthenticityError("AI disclosure decision must be YES, NO, or NOT_REQUIRED")

    if third_party_material and not substantive_transformation:
        raise PolicyAuthenticityError("third-party material requires substantive transformation")
    if third_party_material and not rights_cleared:
        raise PolicyAuthenticityError("third-party material rights must be cleared")
    if not original_creation and not third_party_material:
        raise PolicyAuthenticityError("content provenance is unclear")
    if mass_produced_template:
        raise PolicyAuthenticityError("mass-produced template content is blocked")
    if similarity >= 0.80:
        raise PolicyAuthenticityError("recent content similarity is too high")
    if realistic_ai_or_alteration and disclosure != "YES":
        raise PolicyAuthenticityError("AI disclosure must be YES for realistic generated or altered content")
    if not realistic_ai_or_alteration and disclosure == "YES":
        # Over-disclosure is not a policy violation; keep it allowed.
        pass
    if misleading_metadata:
        raise PolicyAuthenticityError("misleading title/thumbnail/metadata is blocked")
    if fabricated_real_person_claim:
        raise PolicyAuthenticityError("fabricated real-person claim is blocked")
    if not rights_cleared:
        raise PolicyAuthenticityError("rights evidence must be cleared")

    return {
        "YOUTUBE_AUTHENTICITY_QA": "PASS",
        "REUSE_TRANSFORMATION_QA": "PASS",
        "AI_DISCLOSURE_QA": "PASS",
        "MISLEADING_CONTENT_QA": "PASS",
        "MASS_PRODUCTION_QA": "PASS",
    }
