from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .affiliate_contract import AffiliateContractError, validate_affiliate_payload
from .quality_contract import PRE_RENDER_GATES, QUALITY_STANDARD


ALLOWED_CHANNEL_KEYS = {
    "DAAS-BUSINESS",
    "DAAS-LIVE-MEDIA-GROUP",
    "DAAS-ANIMATIONS",
    "DAAS-LUXURY",
    "DAAS-CLIPS",
    "SIGNAL-FILES",
}
ALLOWED_PUBLISH_SLOTS = {"08:30", "10:00", "11:30"}


class RenderContractError(ValueError):
    pass


def _required_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RenderContractError(f"{key} is required")
    return value.strip()


def _normalize_quality_evidence(data: dict[str, Any]) -> dict[str, str]:
    raw = data.get("quality_evidence")
    if not isinstance(raw, dict):
        raise RenderContractError("quality_evidence must be an object for VNext jobs")
    normalized: dict[str, str] = {}
    for gate in PRE_RENDER_GATES:
        value = raw.get(gate)
        normalized[gate] = value.strip().upper() if isinstance(value, str) else "UNKNOWN"
        if normalized[gate] != "PASS":
            raise RenderContractError(f"{gate} must be PASS before render")
    return {
        str(key): (value.strip().upper() if isinstance(value, str) else "UNKNOWN")
        for key, value in raw.items()
    }


@dataclass(frozen=True)
class RenderJob:
    content_id: str
    channel_key: str
    voice_url: str
    script: str
    scene_manifest: list[dict[str, Any]]
    visual_profile: dict[str, Any]
    title: str
    description: str
    publish_slot: str
    attempt: int
    claim_token: str
    quality_standard: str | None = None
    quality_evidence: dict[str, str] | None = None
    viewer_intent: str | None = None
    seo_primary_query: str | None = None
    thumbnail_promise: str | None = None
    monetization_type: str | None = None
    affiliate_provider: str | None = None
    affiliate_url: str | None = None
    cta_variant: str | None = None
    affiliate_disclosure: str | None = None

    @property
    def vnext_required(self) -> bool:
        return self.quality_standard == QUALITY_STANDARD

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RenderJob":
        if not isinstance(data, dict):
            raise RenderContractError("render job must be an object")
        content_id = _required_text(data, "content_id")
        channel_key = _required_text(data, "channel_key")
        if channel_key not in ALLOWED_CHANNEL_KEYS:
            raise RenderContractError("channel_key is not allowed")
        voice_url = _required_text(data, "voice_url")
        script = _required_text(data, "script")
        title = _required_text(data, "title")
        description = _required_text(data, "description")
        claim_token = _required_text(data, "claim_token")
        publish_slot = _required_text(data, "publish_slot")
        if publish_slot not in ALLOWED_PUBLISH_SLOTS:
            raise RenderContractError("publish_slot is not allowed")
        scene_manifest = data.get("scene_manifest")
        if not isinstance(scene_manifest, list) or not all(isinstance(item, dict) for item in scene_manifest):
            raise RenderContractError("scene_manifest must be a list of objects")
        visual_profile = data.get("visual_profile")
        if not isinstance(visual_profile, dict):
            raise RenderContractError("visual_profile must be an object")
        attempt = data.get("attempt")
        if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
            raise RenderContractError("attempt must be a positive integer")

        quality_standard = data.get("quality_standard")
        quality_evidence: dict[str, str] | None = None
        viewer_intent: str | None = None
        seo_primary_query: str | None = None
        thumbnail_promise: str | None = None
        if quality_standard is not None:
            if quality_standard != QUALITY_STANDARD:
                raise RenderContractError("quality_standard is not supported")
            quality_evidence = _normalize_quality_evidence(data)
            viewer_intent = _required_text(data, "viewer_intent")
            seo_primary_query = _required_text(data, "seo_primary_query")
            thumbnail_promise = _required_text(data, "thumbnail_promise")

        raw_monetization_type = data.get("monetization_type")
        monetization_type = (
            str(raw_monetization_type).strip().upper()
            if raw_monetization_type is not None and str(raw_monetization_type).strip()
            else None
        )
        affiliate_provider: str | None = None
        affiliate_url: str | None = None
        cta_variant: str | None = None
        affiliate_disclosure: str | None = None
        has_affiliate_fields = any(
            data.get(key) not in (None, "")
            for key in ("affiliate_provider", "affiliate_url", "cta_variant", "affiliate_disclosure")
        )
        if monetization_type == "AFFILIATE" or has_affiliate_fields:
            try:
                affiliate = validate_affiliate_payload(data)
            except AffiliateContractError as exc:
                raise RenderContractError(f"affiliate contract invalid: {exc}") from exc
            monetization_type = affiliate.monetization_type
            affiliate_provider = affiliate.affiliate_provider
            affiliate_url = affiliate.affiliate_url
            cta_variant = affiliate.cta_variant
            affiliate_disclosure = affiliate.affiliate_disclosure

        return cls(
            content_id,
            channel_key,
            voice_url,
            script,
            scene_manifest,
            visual_profile,
            title,
            description,
            publish_slot,
            attempt,
            claim_token,
            quality_standard,
            quality_evidence,
            viewer_intent,
            seo_primary_query,
            thumbnail_promise,
            monetization_type,
            affiliate_provider,
            affiliate_url,
            cta_variant,
            affiliate_disclosure,
        )


@dataclass(frozen=True)
class RenderEvidence:
    width: int
    height: int
    video_codec: str
    audio_codec: str | None
    has_audio: bool
    duration_seconds: float
    file_size: int
    output_path: str

    @property
    def passed(self) -> bool:
        return (
            self.width == 1080
            and self.height == 1920
            and self.video_codec.lower() in {"h264", "avc1"}
            and self.has_audio
            and bool(self.audio_codec)
            and self.duration_seconds > 0
            and self.file_size > 0
        )

    @property
    def is_project2_master(self) -> bool:
        """True only for the exact Project 2 delivery format.

        The generic passed property remains compatible with legacy render checks.
        Production route fan-out uses this stricter gate.
        """
        return (
            self.passed
            and self.audio_codec is not None
            and self.audio_codec.lower() == "aac"
            and self.duration_seconds == 60.0
        )
