import pytest

from cimos_control.affiliate_contract import (
    ELEVENLABS_AFFILIATE_URL,
    ELEVENLABS_DISCLOSURE,
    AffiliateContractError,
    validate_affiliate_payload,
)


def _valid_payload():
    return {
        "monetization_type": "AFFILIATE",
        "affiliate_provider": "ELEVENLABS",
        "affiliate_url": ELEVENLABS_AFFILIATE_URL,
        "cta_variant": "VOICE_QA_A",
        "affiliate_disclosure": ELEVENLABS_DISCLOSURE,
    }


def test_valid_elevenlabs_affiliate_contract_passes():
    certification = validate_affiliate_payload(_valid_payload())
    assert certification.affiliate_url == ELEVENLABS_AFFILIATE_URL
    assert certification.cta_variant == "VOICE_QA_A"


def test_wrong_affiliate_url_fails_closed():
    payload = _valid_payload()
    payload["affiliate_url"] = "https://elevenlabs.io/"
    with pytest.raises(AffiliateContractError, match="canonical destination"):
        validate_affiliate_payload(payload)


def test_missing_disclosure_fails_closed():
    payload = _valid_payload()
    payload["affiliate_disclosure"] = ""
    with pytest.raises(AffiliateContractError, match="disclosure"):
        validate_affiliate_payload(payload)


def test_missing_cta_variant_fails_closed():
    payload = _valid_payload()
    payload["cta_variant"] = ""
    with pytest.raises(AffiliateContractError, match="cta_variant"):
        validate_affiliate_payload(payload)
