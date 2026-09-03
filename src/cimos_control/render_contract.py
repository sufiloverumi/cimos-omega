from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Any, Mapping
from urllib.parse import urlsplit

from .affiliate_contract import AffiliateContractError, validate_affiliate_payload
from .quality_contract import MANDATORY_GATES, PRE_RENDER_GATES, QUALITY_STANDARD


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


def _required_text(data: Mapping[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RenderContractError(f"{key} is required")
    return value.strip()


def _is_canary(content_id: str) -> bool:
    return "CANARY" in content_id.upper()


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


def _required_passed_quality_gates(data: Mapping[str, Any]) -> dict[str, str]:
    raw = data.get("quality_gates")
    if not isinstance(raw, Mapping):
        raise RenderContractError("quality_gates must be an object")

    normalized: dict[str, str] = {}
    for gate in MANDATORY_GATES:
        value = raw.get(gate)
        normalized[gate] = value.strip().upper() if isinstance(value, str) else "UNKNOWN"
        if normalized[gate] != "PASS":
            raise RenderContractError(f"{gate} must be PASS before production render")
    return normalized


DEFAULT_PROJECT2_R2_PUBLIC_BASE = "https://assets.example.test"


def _allowed_r2_origin(allowed_r2_public_base: str | None) -> tuple[str, str]:
    raw_base = allowed_r2_public_base or os.getenv(
        "CIMOS_PROJECT2_R2_PUBLIC_BASE", DEFAULT_PROJECT2_R2_PUBLIC_BASE
    )
    if not isinstance(raw_base, str) or not raw_base.strip():
        raise RenderContractError("configured R2 public base is required")
    parsed = urlsplit(raw_base.strip())
    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or parsed.path not in ("", "/")
    ):
        raise RenderContractError("configured R2 public base must be an HTTPS origin")
    return parsed.scheme, parsed.netloc.lower()


def _require_allowed_r2_origin(r2_url: str, allowed_r2_public_base: str | None) -> None:
    parsed = urlsplit(r2_url)
    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise RenderContractError("r2_url must be a public HTTPS URL")
    if (parsed.scheme, parsed.netloc.lower()) != _allowed_r2_origin(allowed_r2_public_base):
        raise RenderContractError("r2_url origin is not the configured public R2 origin")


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


def _render_evidence_from_dict(data: Mapping[str, Any]) -> RenderEvidence:
    required_fields = (
        "width",
        "height",
        "video_codec",
        "audio_codec",
        "has_audio",
        "duration_seconds",
        "file_size",
        "output_path",
    )
    if not isinstance(data, Mapping):
        raise RenderContractError("evidence must be an object")
    missing = [field for field in required_fields if field not in data]
    if missing:
        raise RenderContractError(f"evidence is missing required fields: {', '.join(missing)}")

    width = data["width"]
    height = data["height"]
    file_size = data["file_size"]
    duration_seconds = data["duration_seconds"]
    has_audio = data["has_audio"]
    video_codec = data["video_codec"]
    audio_codec = data["audio_codec"]
    output_path = data["output_path"]

    if not isinstance(width, int) or isinstance(width, bool):
        raise RenderContractError("evidence.width must be an integer")
    if not isinstance(height, int) or isinstance(height, bool):
        raise RenderContractError("evidence.height must be an integer")
    if not isinstance(file_size, int) or isinstance(file_size, bool):
        raise RenderContractError("evidence.file_size must be an integer")
    if not isinstance(duration_seconds, (int, float)) or isinstance(duration_seconds, bool):
        raise RenderContractError("evidence.duration_seconds must be numeric")
    if not isinstance(has_audio, bool):
        raise RenderContractError("evidence.has_audio must be a boolean")
    if not isinstance(video_codec, str) or not video_codec.strip():
        raise RenderContractError("evidence.video_codec is required")
    if audio_codec is not None and (not isinstance(audio_codec, str) or not audio_codec.strip()):
        raise RenderContractError("evidence.audio_codec must be text or null")
    if not isinstance(output_path, str) or not output_path.strip():
        raise RenderContractError("evidence.output_path is required")

    return RenderEvidence(
        width=width,
        height=height,
        video_codec=video_codec.strip(),
        audio_codec=audio_codec.strip() if isinstance(audio_codec, str) else None,
        has_audio=has_audio,
        duration_seconds=float(duration_seconds),
        file_size=file_size,
        output_path=output_path.strip(),
    )


@dataclass(frozen=True)
class RenderClaimPayload:
    """Validated, QA-approved work claimed by the stateless production renderer."""

    content_id: str
    claim_token: str
    voice_url: str
    script: str
    title: str
    description: str
    quality_gates: dict[str, str]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "RenderClaimPayload":
        if not isinstance(data, Mapping):
            raise RenderContractError("render claim payload must be an object")
        content_id = _required_text(data, "content_id")
        if _is_canary(content_id):
            raise RenderContractError("canary content cannot be rendered for production")
        quality_gates = _required_passed_quality_gates(data)
        return cls(
            content_id=content_id,
            claim_token=_required_text(data, "claim_token"),
            voice_url=_required_text(data, "voice_url"),
            script=_required_text(data, "script"),
            title=_required_text(data, "title"),
            description=_required_text(data, "description"),
            quality_gates=quality_gates,
        )


@dataclass(frozen=True)
class PublicR2VerificationPayload:
    """Public HTTP evidence bound to one exact R2 object URL."""

    url: str
    status_code: int

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "PublicR2VerificationPayload":
        if not isinstance(data, Mapping):
            raise RenderContractError("public_r2_verification must be an object")
        url = _required_text(data, "url")
        if not url.startswith("https://"):
            raise RenderContractError("public R2 verification URL must use HTTPS")
        status_code = data.get("status_code")
        if not isinstance(status_code, int) or isinstance(status_code, bool):
            raise RenderContractError("public R2 verification status_code must be an integer")
        if status_code != 200:
            raise RenderContractError("public R2 verification must record HTTP 200")
        return cls(url=url, status_code=status_code)


@dataclass(frozen=True)
class RenderCompletionPayload:
    """Validated terminal render evidence eligible for the R2 completion callback.

    The completion echoes immutable source and QA metadata from the claimed job so
    the callback can be correlated without trusting a mutable external ledger row.
    """

    content_id: str
    claim_token: str
    voice_url: str
    script: str
    title: str
    description: str
    visual_profile: dict[str, Any]
    quality_gates: dict[str, str]
    evidence: RenderEvidence
    r2_url: str
    public_r2_verification: PublicR2VerificationPayload

    @classmethod
    def from_dict(
        cls,
        data: Mapping[str, Any],
        *,
        allowed_r2_public_base: str | None = None,
    ) -> "RenderCompletionPayload":
        if not isinstance(data, Mapping):
            raise RenderContractError("render completion payload must be an object")
        content_id = _required_text(data, "content_id")
        if _is_canary(content_id):
            raise RenderContractError("canary content cannot complete production render")
        quality_gates = _required_passed_quality_gates(data)
        visual_profile = data.get("visual_profile")
        if not isinstance(visual_profile, dict):
            raise RenderContractError("visual_profile must be an object")
        r2_url = _required_text(data, "r2_url")
        _require_allowed_r2_origin(r2_url, allowed_r2_public_base)
        evidence = _render_evidence_from_dict(data.get("evidence", {}))
        if not evidence.is_project2_master:
            raise RenderContractError("evidence does not satisfy the exact Project 2 master contract")
        public_r2_verification = PublicR2VerificationPayload.from_dict(
            data.get("public_r2_verification", {})
        )
        if public_r2_verification.url != r2_url:
            raise RenderContractError("public R2 verification URL must match r2_url")
        return cls(
            content_id=content_id,
            claim_token=_required_text(data, "claim_token"),
            voice_url=_required_text(data, "voice_url"),
            script=_required_text(data, "script"),
            title=_required_text(data, "title"),
            description=_required_text(data, "description"),
            visual_profile=dict(visual_profile),
            quality_gates=quality_gates,
            evidence=evidence,
            r2_url=r2_url,
            public_r2_verification=public_r2_verification,
        )
