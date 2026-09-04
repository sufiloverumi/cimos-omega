from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from .asset_provenance import AssetProvenance, AssetProvenanceError, validate_asset_provenance
from .producer_profiles import ProducerProfile


class StoryboardError(ValueError):
    pass


@dataclass(frozen=True)
class ScenePlan:
    start_seconds: float
    end_seconds: float
    caption: str
    visual_intent: str
    asset_type: str
    provenance: AssetProvenance
    motion_treatment: str
    sfx_cue: str
    visual_match_score: float


@dataclass(frozen=True)
class StoryboardPlan:
    channel_key: str
    scenes: tuple[ScenePlan, ...]
    scene_asset_coverage: float
    sfx_coverage: float


def build_storyboard(profile: ProducerProfile, raw_scenes: Iterable[dict[str, Any]]) -> StoryboardPlan:
    scenes=list(raw_scenes)
    if profile.channel_key == "DAAS-ANIMATIONS" and len(scenes) < 6:
        raise StoryboardError("DAAS-ANIMATIONS requires at least 6 story scenes")
    if not scenes:
        raise StoryboardError("storyboard requires scenes")

    built=[]
    previous_end=0.0
    sfx_count=0
    for index, raw in enumerate(scenes, start=1):
        try:
            start=float(raw.get("start_seconds")); end=float(raw.get("end_seconds"))
        except (TypeError, ValueError) as exc:
            raise StoryboardError(f"scene {index} timing is required") from exc
        if end <= start or start < 0:
            raise StoryboardError(f"scene {index} timing is invalid")
        if index > 1 and abs(start-previous_end) > 0.25:
            raise StoryboardError(f"scene {index} timeline must be contiguous")
        previous_end=end
        caption=str(raw.get("caption", "")).strip()
        if not caption:
            raise StoryboardError(f"scene {index} caption is required")
        if len(caption.split()) > 8:
            raise StoryboardError(f"scene {index} caption must be 8 words or fewer")
        visual_intent=str(raw.get("visual_intent", "")).strip()
        if not visual_intent:
            raise StoryboardError(f"scene {index} visual_intent is required")
        asset_type=str(raw.get("asset_type", "")).strip().lower()
        if asset_type == "text_card":
            raise StoryboardError("universal text-card fallback is prohibited")
        if asset_type not in {"video", "image", "graphic", "chart", "ui_capture"}:
            raise StoryboardError(f"scene {index} asset_type is not allowed")
        try:
            provenance=validate_asset_provenance(raw.get("asset", {}))
        except AssetProvenanceError as exc:
            raise StoryboardError(f"scene {index} provenance invalid: {exc}") from exc
        motion=str(raw.get("motion_treatment", "")).strip()
        if not motion:
            raise StoryboardError(f"scene {index} motion_treatment is required")
        score=raw.get("visual_match_score")
        if isinstance(score,bool) or not isinstance(score,(int,float)):
            raise StoryboardError(f"scene {index} visual match score is required")
        score=float(score)
        if not 0.0 <= score <= 1.0:
            raise StoryboardError(f"scene {index} visual match score must be between 0 and 1")
        if score < 0.75:
            raise StoryboardError(f"scene {index} visual match score is too low")
        sfx=str(raw.get("sfx_cue", "")).strip()
        if sfx:
            sfx_count += 1
        built.append(ScenePlan(start, end, caption, visual_intent, asset_type, provenance, motion, sfx, score))

    sfx_coverage=sfx_count/len(built)
    if profile.channel_key == "DAAS-ANIMATIONS" and sfx_coverage < 0.60:
        raise StoryboardError("DAAS-ANIMATIONS requires at least 60% SFX coverage")
    return StoryboardPlan(
        channel_key=profile.channel_key,
        scenes=tuple(built),
        scene_asset_coverage=1.0,
        sfx_coverage=round(sfx_coverage, 4),
    )
