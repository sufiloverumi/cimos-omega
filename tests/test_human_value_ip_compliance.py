from __future__ import annotations

import pytest

from cimos_control.human_value_ip import ComplianceEvidenceError, validate_human_value_ip
from cimos_control.quality_contract import MANDATORY_GATES, PRE_RENDER_GATES


def base():
    return {
        "original_script": True,
        "distinct_editorial_angle": True,
        "template_only_editing": False,
        "editing_variation_score": 0.82,
        "audio_layering": True,
        "human_review_recorded": True,
        "automated_producer": False,
        "third_party_ip_present": False,
        "ip_rights_basis": "OWNED",
        "recognizable_fictional_character_ip": False,
        "unlicensed_brand_asset": False,
        "real_person_likeness": False,
        "likeness_consent": False,
        "paid_or_sponsored": False,
        "commercial_disclosure_visual": False,
        "commercial_disclosure_audio": False,
        "commercial_disclosure_early": False,
        "commercial_disclosure_high_contrast": False,
        "commercial_disclosure_duration_seconds": 0.0,
    }


def test_compliance_gates_are_mandatory_pre_render():
    expected={"HUMAN_VALUE_QA","IP_QA","LIKENESS_QA","COMMERCIAL_DISCLOSURE_QA"}
    assert expected <= set(MANDATORY_GATES)
    assert expected <= set(PRE_RENDER_GATES)


def test_original_high_value_ai_video_passes():
    result=validate_human_value_ip(base())
    assert all(value=="PASS" for value in result.values())


def test_template_only_or_low_variation_blocks():
    data=base(); data["template_only_editing"]=True
    with pytest.raises(ComplianceEvidenceError, match="template-only"):
        validate_human_value_ip(data)
    data=base(); data["editing_variation_score"]=0.2
    with pytest.raises(ComplianceEvidenceError, match="editing variation"):
        validate_human_value_ip(data)


def test_human_value_requires_review_for_nonautomated_jobs_and_original_script():
    data=base(); data["human_review_recorded"]=False
    with pytest.raises(ComplianceEvidenceError, match="human review"):
        validate_human_value_ip(data)
    data=base(); data["original_script"]=False
    with pytest.raises(ComplianceEvidenceError, match="original script"):
        validate_human_value_ip(data)


def test_automated_producer_can_pass_human_value_without_fake_review():
    data=base(); data.update({"human_review_recorded":False,"automated_producer":True})
    result=validate_human_value_ip(data)
    assert result["HUMAN_VALUE_QA"]=="PASS"


def test_unlicensed_ip_or_character_reference_blocks():
    data=base(); data["unlicensed_brand_asset"]=True
    with pytest.raises(ComplianceEvidenceError, match="unlicensed"):
        validate_human_value_ip(data)
    data=base(); data["recognizable_fictional_character_ip"]=True
    with pytest.raises(ComplianceEvidenceError, match="fictional character"):
        validate_human_value_ip(data)


def test_third_party_ip_requires_documented_rights_basis():
    data=base(); data.update({"third_party_ip_present":True,"ip_rights_basis":"UNKNOWN"})
    with pytest.raises(ComplianceEvidenceError, match="rights basis"):
        validate_human_value_ip(data)


def test_real_person_likeness_requires_consent_under_strict_cimos_rule():
    data=base(); data["real_person_likeness"]=True
    with pytest.raises(ComplianceEvidenceError, match="likeness consent"):
        validate_human_value_ip(data)
    data["likeness_consent"]=True
    assert validate_human_value_ip(data)["LIKENESS_QA"]=="PASS"


def test_paid_content_requires_strict_early_high_contrast_three_second_audio_visual_disclosure():
    data=base(); data["paid_or_sponsored"]=True
    with pytest.raises(ComplianceEvidenceError, match="commercial disclosure"):
        validate_human_value_ip(data)
    data.update({
        "commercial_disclosure_visual":True,
        "commercial_disclosure_audio":True,
        "commercial_disclosure_early":True,
        "commercial_disclosure_high_contrast":True,
        "commercial_disclosure_duration_seconds":3.0,
    })
    assert validate_human_value_ip(data)["COMMERCIAL_DISCLOSURE_QA"]=="PASS"
