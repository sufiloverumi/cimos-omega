import pytest

from cimos_control.quality_contract import (
    MANDATORY_GATES,
    QUALITY_STANDARD,
    QualityCertification,
    QualityContractError,
    validate_quality_payload,
)


def _passing_gates():
    return {gate: "PASS" for gate in MANDATORY_GATES}


def test_exact_quality_standard_and_mandatory_gates():
    assert QUALITY_STANDARD == "CIMOS-QUALITY-VNEXT-1.0"
    assert MANDATORY_GATES == (
        "INTENT_QA",
        "SCRIPT_QA",
        "VOICE_QA",
        "VISUAL_QA",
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
    )


def test_certification_requires_every_gate_to_pass():
    certification = QualityCertification.from_dict(
        {"quality_standard": QUALITY_STANDARD, "gates": _passing_gates()}
    )
    assert certification.is_certified is True

    bad = _passing_gates()
    bad["VOICE_QA"] = "FAIL"
    certification = QualityCertification.from_dict(
        {"quality_standard": QUALITY_STANDARD, "gates": bad}
    )
    assert certification.is_certified is False


def test_missing_gate_fails_closed():
    gates = _passing_gates()
    gates.pop("MASS_PRODUCTION_QA")
    certification = QualityCertification.from_dict(
        {"quality_standard": QUALITY_STANDARD, "gates": gates}
    )
    assert certification.is_certified is False


def test_unknown_gate_is_rejected():
    gates = _passing_gates()
    gates["UNLISTED_QA"] = "PASS"
    with pytest.raises(QualityContractError):
        QualityCertification.from_dict(
            {"quality_standard": QUALITY_STANDARD, "gates": gates}
        )


def test_wrong_quality_version_is_rejected():
    with pytest.raises(QualityContractError):
        validate_quality_payload(
            {"quality_standard": "CIMOS-QUALITY-VNEXT-0.9", "gates": _passing_gates()}
        )
