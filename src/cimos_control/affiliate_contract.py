from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

AFFILIATE_MONETIZATION_TYPE = "AFFILIATE"
ELEVENLABS_PROVIDER = "ELEVENLABS"
ELEVENLABS_AFFILIATE_URL = "https://try.elevenlabs.io/3ma4dc5po9aq"
ELEVENLABS_DISCLOSURE = (
    "Affiliate disclosure: I may earn a commission if you sign up through this link, "
    "at no extra cost to you."
)


class AffiliateContractError(ValueError):
    pass


@dataclass(frozen=True)
class AffiliateCertification:
    monetization_type: str
    affiliate_provider: str
    affiliate_url: str
    cta_variant: str
    affiliate_disclosure: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "AffiliateCertification":
        if not isinstance(data, Mapping):
            raise AffiliateContractError("affiliate payload must be an object")

        monetization_type = str(data.get("monetization_type", "")).strip().upper()
        affiliate_provider = str(data.get("affiliate_provider", "")).strip().upper()
        affiliate_url = str(data.get("affiliate_url", "")).strip()
        cta_variant = str(data.get("cta_variant", "")).strip()
        affiliate_disclosure = str(data.get("affiliate_disclosure", "")).strip()

        if monetization_type != AFFILIATE_MONETIZATION_TYPE:
            raise AffiliateContractError("monetization_type must be AFFILIATE")
        if affiliate_provider != ELEVENLABS_PROVIDER:
            raise AffiliateContractError("affiliate_provider must be ELEVENLABS")
        if affiliate_url != ELEVENLABS_AFFILIATE_URL:
            raise AffiliateContractError("ElevenLabs affiliate_url does not match canonical destination")
        if not cta_variant:
            raise AffiliateContractError("cta_variant is required")
        if affiliate_disclosure != ELEVENLABS_DISCLOSURE:
            raise AffiliateContractError("affiliate disclosure does not match approved disclosure")

        return cls(
            monetization_type=monetization_type,
            affiliate_provider=affiliate_provider,
            affiliate_url=affiliate_url,
            cta_variant=cta_variant,
            affiliate_disclosure=affiliate_disclosure,
        )


def validate_affiliate_payload(data: Mapping[str, Any]) -> AffiliateCertification:
    return AffiliateCertification.from_dict(data)
