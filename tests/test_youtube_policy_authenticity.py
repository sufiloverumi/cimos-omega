from __future__ import annotations

import pytest

from cimos_control.quality_contract import MANDATORY_GATES, PRE_RENDER_GATES, QualityCertification
from cimos_control.youtube_policy import PolicyAuthenticityError, validate_youtube_policy


def test_policy_gates_are_mandatory_and_pre_render():
    expected = {
        "YOUTUBE_AUTHENTICITY_QA",
        "REUSE_TRANSFORMATION_QA",
        "AI_DISCLOSURE_QA",
        "MISLEADING_CONTENT_QA",
        "MASS_PRODUCTION_QA",
    }
    assert expected <= set(MANDATORY_GATES)
    assert expected <= set(PRE_RENDER_GATES)


def test_quality_certification_fails_without_policy_gates():
    payload = {
        "quality_standard": "CIMOS-QUALITY-VNEXT-1.0",
        "gates": {gate: "PASS" for gate in MANDATORY_GATES if not gate.startswith("YOUTUBE_")},
    }
    cert = QualityCertification.from_dict(payload)
    assert not cert.is_certified


def test_original_ai_content_passes_when_disclosure_not_required():
    evidence = validate_youtube_policy(
        {
            "original_creation": True,
            "third_party_material": False,
            "substantive_transformation": True,
            "mass_produced_template": False,
            "recent_content_similarity": 0.31,
            "realistic_ai_or_alteration": False,
            "ai_disclosure_decision": "NOT_REQUIRED",
            "misleading_metadata": False,
            "fabricated_real_person_claim": False,
            "rights_cleared": True,
        }
    )
    assert evidence["YOUTUBE_AUTHENTICITY_QA"] == "PASS"
    assert evidence["AI_DISCLOSURE_QA"] == "PASS"


def test_realistic_ai_requires_disclosure_yes():
    with pytest.raises(PolicyAuthenticityError, match="AI disclosure"):
        validate_youtube_policy(
            {
                "original_creation": True,
                "third_party_material": False,
                "substantive_transformation": True,
                "mass_produced_template": False,
                "recent_content_similarity": 0.2,
                "realistic_ai_or_alteration": True,
                "ai_disclosure_decision": "NO",
                "misleading_metadata": False,
                "fabricated_real_person_claim": False,
                "rights_cleared": True,
            }
        )


def test_mass_produced_or_high_similarity_is_blocked():
    with pytest.raises(PolicyAuthenticityError, match="mass-produced"):
        validate_youtube_policy(
            {
                "original_creation": True,
                "third_party_material": False,
                "substantive_transformation": True,
                "mass_produced_template": True,
                "recent_content_similarity": 0.2,
                "realistic_ai_or_alteration": False,
                "ai_disclosure_decision": "NOT_REQUIRED",
                "misleading_metadata": False,
                "fabricated_real_person_claim": False,
                "rights_cleared": True,
            }
        )

    with pytest.raises(PolicyAuthenticityError, match="similarity"):
        validate_youtube_policy(
            {
                "original_creation": True,
                "third_party_material": False,
                "substantive_transformation": True,
                "mass_produced_template": False,
                "recent_content_similarity": 0.9,
                "realistic_ai_or_alteration": False,
                "ai_disclosure_decision": "NOT_REQUIRED",
                "misleading_metadata": False,
                "fabricated_real_person_claim": False,
                "rights_cleared": True,
            }
        )


def test_third_party_content_requires_transformation_and_rights():
    with pytest.raises(PolicyAuthenticityError, match="transformation"):
        validate_youtube_policy(
            {
                "original_creation": False,
                "third_party_material": True,
                "substantive_transformation": False,
                "mass_produced_template": False,
                "recent_content_similarity": 0.1,
                "realistic_ai_or_alteration": False,
                "ai_disclosure_decision": "NOT_REQUIRED",
                "misleading_metadata": False,
                "fabricated_real_person_claim": False,
                "rights_cleared": True,
            }
        )

    with pytest.raises(PolicyAuthenticityError, match="rights"):
        validate_youtube_policy(
            {
                "original_creation": False,
                "third_party_material": True,
                "substantive_transformation": True,
                "mass_produced_template": False,
                "recent_content_similarity": 0.1,
                "realistic_ai_or_alteration": False,
                "ai_disclosure_decision": "NOT_REQUIRED",
                "misleading_metadata": False,
                "fabricated_real_person_claim": False,
                "rights_cleared": False,
            }
        )


def test_misleading_or_fake_real_person_claim_is_blocked():
    with pytest.raises(PolicyAuthenticityError, match="misleading"):
        validate_youtube_policy(
            {
                "original_creation": True,
                "third_party_material": False,
                "substantive_transformation": True,
                "mass_produced_template": False,
                "recent_content_similarity": 0.1,
                "realistic_ai_or_alteration": False,
                "ai_disclosure_decision": "NOT_REQUIRED",
                "misleading_metadata": True,
                "fabricated_real_person_claim": False,
                "rights_cleared": True,
            }
        )
