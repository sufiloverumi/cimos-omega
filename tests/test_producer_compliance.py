import pytest

from cimos_control.producer_compliance import ComplianceBuildError, build_compliance_evidence


def _base():
    return dict(
        original_creation=True, third_party_material=False, substantive_transformation=False,
        mass_produced_template=False, realistic_ai_or_alteration=False, misleading_metadata=False,
        fabricated_real_person_claim=False, rights_cleared=True, recent_content_similarity=0.22,
        ai_disclosure_decision="NOT_REQUIRED", original_script=True, distinct_editorial_angle=True,
        template_only_editing=False, editing_variation_score=0.82, audio_layering=True,
        human_review_recorded=False, third_party_ip_present=False, ip_rights_basis="OWNED",
        recognizable_fictional_character_ip=False, unlicensed_brand_asset=False,
        real_person_likeness=False, likeness_consent=False, paid_or_sponsored=False,
        commercial_disclosure_visual=False, commercial_disclosure_audio=False, commercial_disclosure_early=False,
    )


def test_automated_job_can_pass_human_value_without_fake_human_review():
    evidence=build_compliance_evidence(**_base())
    assert evidence["human_value_ip"]["human_review_recorded"] is False
    assert evidence["human_reviewed"] is False


def test_realistic_ai_requires_yes_disclosure():
    data=_base(); data.update(realistic_ai_or_alteration=True, ai_disclosure_decision="NO")
    with pytest.raises(ComplianceBuildError, match="AI disclosure"):
        build_compliance_evidence(**data)


def test_unknown_rights_or_likeness_without_consent_is_blocked():
    data=_base(); data.update(third_party_ip_present=True, ip_rights_basis="UNKNOWN")
    with pytest.raises(ComplianceBuildError, match="rights basis"):
        build_compliance_evidence(**data)
    data=_base(); data.update(real_person_likeness=True, likeness_consent=False)
    with pytest.raises(ComplianceBuildError, match="likeness consent"):
        build_compliance_evidence(**data)


def test_paid_content_requires_early_visual_and_audio_disclosure():
    data=_base(); data.update(paid_or_sponsored=True)
    with pytest.raises(ComplianceBuildError, match="commercial disclosure"):
        build_compliance_evidence(**data)
