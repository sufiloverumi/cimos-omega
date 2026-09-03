from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .render_contract import ALLOWED_CHANNEL_KEYS


ALLOWED_AUDIENCE_TYPES = {"COMMUNITY_POST", "POLL", "QUIZ", "IMAGE_POST"}
AUDIENCE_STATUSES = (
    "DRAFT",
    "QA_PENDING",
    "APPROVED",
    "STUDIO_READY",
    "PUBLISHED",
    "MEASURED",
)
REQUIRED_STUDIO_QA = {
    "rights_qa": "PASS",
    "policy_qa": "PASS",
    "brand_qa": "PASS",
    "approval_status": "APPROVED",
}


class AudienceContentError(ValueError):
    pass


def _required_text(data: Mapping[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise AudienceContentError(f"{key} is required")
    return value.strip()


@dataclass(frozen=True)
class AudienceContentDraft:
    audience_content_id: str
    channel_key: str
    content_type: str
    body: str
    poll_options: tuple[str, ...]
    image_asset_ref: str | None
    cta: str | None
    source_refs: tuple[str, ...]


def parse_audience_content(data: Mapping[str, Any]) -> AudienceContentDraft:
    audience_content_id = _required_text(data, "audience_content_id")
    channel_key = _required_text(data, "channel_key")
    if channel_key not in ALLOWED_CHANNEL_KEYS:
        raise AudienceContentError("channel_key is not allowed")
    content_type = _required_text(data, "content_type").upper()
    if content_type not in ALLOWED_AUDIENCE_TYPES:
        raise AudienceContentError("content_type is not allowed")
    body = _required_text(data, "body")
    raw_refs = data.get("source_refs")
    if not isinstance(raw_refs, list) or not all(isinstance(ref, str) and ref.strip() for ref in raw_refs):
        raise AudienceContentError("source_refs must be a non-empty list of text")
    options = tuple(
        option.strip()
        for option in data.get("poll_options", [])
        if isinstance(option, str) and option.strip()
    )
    if content_type in {"POLL", "QUIZ"} and (len(options) < 2 or len(options) > 4 or len(set(options)) != len(options)):
        raise AudienceContentError("poll_options must contain two to four unique values")
    image_asset_ref = data.get("image_asset_ref")
    if image_asset_ref is not None and (not isinstance(image_asset_ref, str) or not image_asset_ref.strip()):
        raise AudienceContentError("image_asset_ref must be text")
    if content_type == "IMAGE_POST" and not image_asset_ref:
        raise AudienceContentError("image_asset_ref is required for IMAGE_POST")
    cta = data.get("cta")
    if cta is not None and (not isinstance(cta, str) or not cta.strip()):
        raise AudienceContentError("cta must be text")
    return AudienceContentDraft(
        audience_content_id=audience_content_id,
        channel_key=channel_key,
        content_type=content_type,
        body=body,
        poll_options=options,
        image_asset_ref=image_asset_ref.strip() if isinstance(image_asset_ref, str) else None,
        cta=cta.strip() if isinstance(cta, str) else None,
        source_refs=tuple(ref.strip() for ref in raw_refs),
    )


def advance_audience_status(current_status: str, qa: Mapping[str, Any]) -> str:
    """Advance a draft without ever publishing it automatically."""
    if current_status not in AUDIENCE_STATUSES:
        raise AudienceContentError("current_status is not allowed")
    if current_status in {"DRAFT", "QA_PENDING"}:
        return "QA_PENDING"
    if current_status == "APPROVED":
        for gate, expected in REQUIRED_STUDIO_QA.items():
            if qa.get(gate) != expected:
                raise AudienceContentError(f"{gate} must be {expected}")
        return "STUDIO_READY"
    if current_status == "STUDIO_READY":
        return "STUDIO_READY"
    return current_status
