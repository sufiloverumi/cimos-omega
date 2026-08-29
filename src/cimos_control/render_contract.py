from __future__ import annotations

from dataclasses import dataclass
from typing import Any


ALLOWED_CHANNEL_KEYS = {
    "DAAS-BUSINESS",
    "DAAS-LIVE-MEDIA-GROUP",
    "DAAS-ANIMATIONS",
    "DAAS-LUXURY",
}
ALLOWED_PUBLISH_SLOTS = {"09:15", "13:15", "18:15"}


class RenderContractError(ValueError):
    pass


def _required_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RenderContractError(f"{key} is required")
    return value.strip()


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

        return cls(
            content_id=content_id,
            channel_key=channel_key,
            voice_url=voice_url,
            script=script,
            scene_manifest=scene_manifest,
            visual_profile=visual_profile,
            title=title,
            description=description,
            publish_slot=publish_slot,
            attempt=attempt,
            claim_token=claim_token,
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
