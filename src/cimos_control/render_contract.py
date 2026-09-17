from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .affiliate_contract import AffiliateContractError, validate_affiliate_payload
from .channel_dna import (
    CHANNEL_DNA,
    HookDiversityError,
    classify_hook_family,
    validate_channel_dna,
    validate_hook_diversity,
    validate_opening_pattern_diversity,
)
from .producer_profiles import canonical_producer_channel
from .quality_contract import PRE_RENDER_GATES, QUALITY_STANDARD


ALLOWED_CHANNEL_KEYS = {
    "DAAS-CLIPS", "DAAS-BUSINESS", "DAAS-STORIES", "DAAS-LUXURY", "DAAS-VLOGS",
    "DAAS-TECH", "DAAS-ANIMATIONS", "DAAS-PODCAST", "DAAS-FINANCE", "DAAS-SIDEHUSTLES",
    "DAAS-REVIEWS", "DAAS-FACTS", "DAAS-LIVE", "DAAS-REACTS", "DAAS-LIVE-MEDIA-GROUP",
    "SIGNAL-FILES", "MONEY-SYSTEMS", "DAAS-SIDE-HUSTLES",
}
ALLOWED_PUBLISH_SLOTS = {"08:30", "10:00", "11:30"}


class RenderContractError(ValueError):
    pass


def _required_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RenderContractError(f"{key} is required")
    return value.strip()


def _required_pass(data: dict[str, Any], key: str) -> str:
    value = _required_text(data, key).upper()
    if value != "PASS":
        raise RenderContractError(f"{key} must be PASS")
    return value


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
    return {str(key): (value.strip().upper() if isinstance(value, str) else "UNKNOWN") for key, value in raw.items()}


def _validate_animation_scene_manifest(scene_manifest: list[dict[str, Any]]) -> None:
    if len(scene_manifest) < 6:
        raise RenderContractError("DAAS-ANIMATIONS requires at least 6 story scenes")
    previous_end = 0.0
    sfx_scenes = 0
    for index, scene in enumerate(scene_manifest, start=1):
        visual_url = scene.get("visual_url")
        if not isinstance(visual_url, str) or not visual_url.strip():
            raise RenderContractError(f"scene {index} visual_url is required")
        visual_type = str(scene.get("visual_type", "")).strip().lower()
        if visual_type not in {"video", "image"}:
            raise RenderContractError(f"scene {index} visual_type must be video or image")
        caption = scene.get("caption")
        if not isinstance(caption, str) or not caption.strip():
            raise RenderContractError(f"scene {index} caption is required")
        if len(caption.split()) > 8:
            raise RenderContractError(f"scene {index} caption must be 8 words or fewer")
        try:
            start = float(scene.get("start_seconds"))
            end = float(scene.get("end_seconds"))
        except (TypeError, ValueError) as exc:
            raise RenderContractError(f"scene {index} timing is required") from exc
        if start < 0 or end <= start:
            raise RenderContractError(f"scene {index} timing is invalid")
        if index > 1 and abs(start - previous_end) > 0.25:
            raise RenderContractError(f"scene {index} timing must be contiguous")
        duration = end - start
        if duration < 1.0 or duration > 8.0:
            raise RenderContractError(f"scene {index} duration must be 1-8 seconds")
        previous_end = end
        if str(scene.get("visual_match", "")).strip().upper() != "PASS":
            raise RenderContractError(f"scene {index} visual_match must be PASS")
        if str(scene.get("motion_status", "")).strip().upper() != "PASS":
            raise RenderContractError(f"scene {index} motion_status must be PASS")
        sfx_url = scene.get("sfx_url")
        if isinstance(sfx_url, str) and sfx_url.strip():
            sfx_scenes += 1
    if not 50.0 <= previous_end <= 60.0:
        raise RenderContractError("animation scene timeline must total 50-60 seconds")
    if sfx_scenes / len(scene_manifest) < 0.6:
        raise RenderContractError("at least 60% of animation scenes require matching sfx_url")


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
    bgm_url: str | None = None
    bgm_status: str | None = None
    sfx_status: str | None = None
    sync_status: str | None = None
    story_visual_status: str | None = None
    series_id: str | None = None
    part_number: int | None = None
    parts_total: int | None = None
    channel_genre: str | None = None
    hook: str | None = None
    hook_family: str | None = None
    hook_diversity_status: str | None = None
    hook_similarity_max: float | None = None
    recent_hook_lookback_count: int = 0
    opening_visual_pattern: str | None = None
    opening_audio_pattern: str | None = None
    opening_uniqueness_status: str | None = None

    @property
    def vnext_required(self) -> bool:
        return self.quality_standard == QUALITY_STANDARD

    @property
    def is_animation(self) -> bool:
        return self.channel_key == "DAAS-ANIMATIONS"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RenderJob":
        if not isinstance(data, dict):
            raise RenderContractError("render job must be an object")
        content_id = _required_text(data, "content_id")
        channel_key = _required_text(data, "channel_key")
        if channel_key not in ALLOWED_CHANNEL_KEYS:
            raise RenderContractError("channel_key is not allowed")
        creative_channel_key = canonical_producer_channel(channel_key)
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
        channel_genre: str | None = None
        hook: str | None = None
        hook_family: str | None = None
        hook_diversity_status: str | None = None
        hook_similarity_max: float | None = None
        recent_hook_lookback_count = 0
        opening_visual_pattern: str | None = None
        opening_audio_pattern: str | None = None
        opening_uniqueness_status: str | None = None
        if quality_standard is not None:
            if quality_standard != QUALITY_STANDARD:
                raise RenderContractError("quality_standard is not supported")
            quality_evidence = _normalize_quality_evidence(data)
            viewer_intent = _required_text(data, "viewer_intent")
            seo_primary_query = _required_text(data, "seo_primary_query")
            thumbnail_promise = _required_text(data, "thumbnail_promise")

            if creative_channel_key in CHANNEL_DNA:
                channel_genre = _required_text(data, "channel_genre")
                hook = _required_text(data, "hook")
                claimed_hook_family = _required_text(data, "hook_family")
                actual_hook_family = classify_hook_family(hook)
                if claimed_hook_family != actual_hook_family:
                    raise RenderContractError(
                        f"hook_family mismatch: claimed {claimed_hook_family}, computed {actual_hook_family}"
                    )
                recent_hooks = data.get("recent_hooks", [])
                if not isinstance(recent_hooks, list) or not all(isinstance(item, dict) for item in recent_hooks):
                    raise RenderContractError("recent_hooks must be a list of objects")
                opening_visual_pattern = _required_text(data, "opening_visual_pattern")
                opening_audio_pattern = _required_text(data, "opening_audio_pattern")
                recent_openings = data.get("recent_openings", recent_hooks)
                if not isinstance(recent_openings, list) or not all(isinstance(item, dict) for item in recent_openings):
                    raise RenderContractError("recent_openings must be a list of objects")
                try:
                    validate_channel_dna(creative_channel_key, genre=channel_genre, hook_family=actual_hook_family)
                    diversity = validate_hook_diversity(creative_channel_key, hook, recent_hooks)
                    opening = validate_opening_pattern_diversity(
                        creative_channel_key,
                        opening_visual_pattern=opening_visual_pattern,
                        opening_audio_pattern=opening_audio_pattern,
                        recent_openings=recent_openings,
                    )
                except HookDiversityError as exc:
                    raise RenderContractError(str(exc)) from exc
                hook_family = actual_hook_family
                hook_diversity_status = str(diversity["status"])
                hook_similarity_max = float(diversity["max_recent_similarity"])
                recent_hook_lookback_count = int(diversity["lookback_count"])
                opening_uniqueness_status = str(opening["status"])

        raw_monetization_type = data.get("monetization_type")
        monetization_type = str(raw_monetization_type).strip().upper() if raw_monetization_type is not None and str(raw_monetization_type).strip() else None
        affiliate_provider: str | None = None
        affiliate_url: str | None = None
        cta_variant: str | None = None
        affiliate_disclosure: str | None = None
        has_affiliate_fields = any(data.get(key) not in (None, "") for key in ("affiliate_provider", "affiliate_url", "cta_variant", "affiliate_disclosure"))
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

        bgm_url: str | None = None
        bgm_status: str | None = None
        sfx_status: str | None = None
        sync_status: str | None = None
        story_visual_status: str | None = None
        series_id: str | None = None
        part_number: int | None = None
        parts_total: int | None = None
        if channel_key == "DAAS-ANIMATIONS":
            if len(script.split()) > 150:
                raise RenderContractError("animation script is too large; split into multiple parts")
            _validate_animation_scene_manifest(scene_manifest)
            bgm_url = _required_text(data, "bgm_url")
            bgm_status = _required_pass(data, "bgm_status")
            sfx_status = _required_pass(data, "sfx_status")
            sync_status = _required_pass(data, "sync_status")
            story_visual_status = _required_pass(data, "story_visual_status")
            series_id = _required_text(data, "series_id")
            part_number = data.get("part_number")
            parts_total = data.get("parts_total")
            if not isinstance(part_number, int) or isinstance(part_number, bool) or part_number < 1:
                raise RenderContractError("part_number must be a positive integer")
            if not isinstance(parts_total, int) or isinstance(parts_total, bool) or parts_total < 1:
                raise RenderContractError("parts_total must be a positive integer")
            if part_number > parts_total:
                raise RenderContractError("part_number cannot exceed parts_total")

        return cls(
            content_id=content_id, channel_key=channel_key, voice_url=voice_url, script=script,
            scene_manifest=scene_manifest, visual_profile=visual_profile, title=title, description=description,
            publish_slot=publish_slot, attempt=attempt, claim_token=claim_token,
            quality_standard=quality_standard, quality_evidence=quality_evidence, viewer_intent=viewer_intent,
            seo_primary_query=seo_primary_query, thumbnail_promise=thumbnail_promise,
            monetization_type=monetization_type, affiliate_provider=affiliate_provider, affiliate_url=affiliate_url,
            cta_variant=cta_variant, affiliate_disclosure=affiliate_disclosure, bgm_url=bgm_url,
            bgm_status=bgm_status, sfx_status=sfx_status, sync_status=sync_status,
            story_visual_status=story_visual_status, series_id=series_id, part_number=part_number,
            parts_total=parts_total, channel_genre=channel_genre, hook=hook, hook_family=hook_family,
            hook_diversity_status=hook_diversity_status, hook_similarity_max=hook_similarity_max,
            recent_hook_lookback_count=recent_hook_lookback_count,
            opening_visual_pattern=opening_visual_pattern, opening_audio_pattern=opening_audio_pattern,
            opening_uniqueness_status=opening_uniqueness_status,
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
            self.width == 1080 and self.height == 1920
            and self.video_codec.lower() in {"h264", "avc1"}
            and self.has_audio and bool(self.audio_codec)
            and self.duration_seconds > 0 and self.file_size > 0
        )
