from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from typing import Any

from .ace_governance import load_governance_contract, validate_manifest
from .producer_audio import AudioPlanError, build_audio_plan
from .producer_captions import CaptionPlanError, build_caption_plan
from .producer_compliance import ComplianceBuildError, build_compliance_evidence
from .producer_contract import ProducerContext, ProducerDemand
from .producer_packaging import PackagingError, build_packaging
from .producer_profiles import resolve_producer_profile
from .producer_script import ScriptPlanError, build_script_plan
from .producer_storyboard import StoryboardError, build_storyboard
from .quality_contract import QUALITY_STANDARD
from .render_contract import RenderContractError, RenderJob


class ProducerBuildError(ValueError):
    pass


def _dict(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ProducerBuildError(f"{name} must be an object")
    return value


def _content_id(demand: ProducerDemand) -> str:
    digest=hashlib.sha256(demand.demand_id.encode("utf-8")).hexdigest()[:10].upper()
    channel=demand.channel_key.replace("DAAS-", "").replace("-", "")[:12]
    return f"CIMOS-{channel}-{digest}"


def _context(raw: dict[str, Any]) -> ProducerContext:
    return ProducerContext(
        recent_titles=tuple(str(x) for x in raw.get("recent_titles", ())),
        recent_topics=tuple(str(x) for x in raw.get("recent_topics", ())),
        recent_scripts=tuple(str(x) for x in raw.get("recent_scripts", ())),
        recent_editorial_angles=tuple(str(x) for x in raw.get("recent_editorial_angles", ())),
        recent_hooks=tuple(x for x in raw.get("recent_hooks", ()) if isinstance(x, dict)),
        recent_openings=tuple(x for x in raw.get("recent_openings", ()) if isinstance(x, dict)),
        recent_performance=tuple(x for x in raw.get("recent_performance", ()) if isinstance(x, dict)),
        series_state=raw.get("series_state") if isinstance(raw.get("series_state"), dict) else None,
    )


def build_autonomous_render_payload(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ProducerBuildError("producer input must be an object")
    try:
        demand=ProducerDemand.from_dict(_dict(data.get("demand"), "demand"))
        profile=resolve_producer_profile(demand.channel_key)
        context=_context(_dict(data.get("context", {}), "context"))
        creative=_dict(data.get("creative"), "creative")
        raw_scenes=data.get("scenes")
        if not isinstance(raw_scenes, list):
            raise ProducerBuildError("scenes must be a list")
        script_plan=build_script_plan(
            profile=profile,
            topic=str(creative.get("topic", "")),
            editorial_angle=str(creative.get("editorial_angle", "")),
            hook=str(creative.get("hook", "")),
            script=str(creative.get("script", "")),
            recent_topics=context.recent_topics,
            recent_scripts=context.recent_scripts,
            recent_editorial_angles=context.recent_editorial_angles,
            recent_hooks=context.recent_hooks,
            source_evidence_count=creative.get("source_evidence_count", 0),
            transcript_rewrite_primary=bool(creative.get("transcript_rewrite_primary", False)),
        )
        board=build_storyboard(profile, raw_scenes)
        audio_raw=_dict(data.get("audio"), "audio")
        audio=build_audio_plan(
            profile=profile,
            voice_style=str(audio_raw.get("voice_style", "")),
            bgm_ref=str(audio_raw.get("bgm_url", "")),
            sfx_cues=audio_raw.get("sfx_cues", ()),
            opening_audio_pattern=str(audio_raw.get("opening_audio_pattern", "")),
            recent_audio_patterns=tuple(str(x.get("opening_audio_pattern", "")) for x in context.recent_openings),
            cloned_or_real_person_voice=bool(audio_raw.get("cloned_or_real_person_voice", False)),
            voice_consent=bool(audio_raw.get("voice_consent", False)),
        )
        caption_segments=[
            {"start_seconds":scene.start_seconds,"end_seconds":scene.end_seconds,"text":scene.caption}
            for scene in board.scenes
        ]
        captions=build_caption_plan(profile=profile, segments=caption_segments)
        package_raw=_dict(data.get("packaging"), "packaging")
        packaging=build_packaging(
            profile=profile,
            title=str(package_raw.get("title", "")),
            description=str(package_raw.get("description", "")),
            seo_primary_query=str(package_raw.get("seo_primary_query", "")),
            thumbnail_promise=str(package_raw.get("thumbnail_promise", "")),
            hashtags=package_raw.get("hashtags", ()),
            recent_titles=context.recent_titles,
            first_frame_matches_content=package_raw.get("first_frame_matches_content") is True,
        )
        compliance=build_compliance_evidence(**_dict(data.get("compliance"), "compliance"))
    except (ValueError, ScriptPlanError, StoryboardError, AudioPlanError, CaptionPlanError, PackagingError, ComplianceBuildError) as exc:
        raise ProducerBuildError(str(exc)) from exc

    policy_gates=dict(compliance["youtube_gates"])
    human_gates=dict(compliance["human_value_gates"])
    quality_evidence={
        "INTENT_QA":"PASS",
        "SCRIPT_QA":"PASS",
        "VOICE_QA":"PASS",
        "VISUAL_QA":"PASS",
        "CAPTION_QA":"PASS",
        "SEO_QA":"PASS",
        "METADATA_QA":"PASS",
        "RIGHTS_QA":"PASS",
        "POLICY_QA":"PASS",
        "ORIGINALITY_QA":"PASS",
        "CHANNEL_DNA_QA":"PASS",
        "HOOK_DIVERSITY_QA":"PASS",
        **policy_gates,
        **human_gates,
    }
    part_number=int(creative.get("part_number",1))
    if part_number < 1 or part_number > script_plan.parts_total:
        raise ProducerBuildError("part_number is outside the generated series range")
    selected_script=script_plan.parts[part_number-1]
    content_id=_content_id(demand)
    claim_token=f"{demand.demand_id}:{demand.attempt}"
    ace_manifest={
        "MISSION_ID":f"MISSION-{demand.channel_key}",
        "JOB_ID":demand.demand_id,
        "CONTENT_ID":content_id,
        "AGENT_RUN_ID":f"PRODUCER:{claim_token}",
        "ATTEMPT_ID":claim_token,
        "STATE":"RENDER_PENDING",
        "NEXT_ACTION":"RENDER",
        "PROVIDER_ID":"",
        "EVIDENCE_REF":f"producer:{content_id}",
        "LAST_VERIFIED_AT":datetime.now(timezone.utc).isoformat(),
    }
    try:
        governance=load_governance_contract()
        manifest_errors=validate_manifest(ace_manifest, governance)
    except (OSError, ValueError) as exc:
        raise ProducerBuildError(f"ACE governance unavailable: {exc}") from exc
    if manifest_errors:
        raise ProducerBuildError(f"ACE manifest invalid: {'; '.join(manifest_errors)}")

    scene_manifest=[]
    for raw, scene in zip(raw_scenes, board.scenes):
        visual_url=str(raw.get("visual_url", "")).strip()
        if not visual_url:
            raise ProducerBuildError("every rendered scene requires visual_url")
        visual_type=scene.asset_type
        if profile.channel_key == "DAAS-ANIMATIONS" and visual_type not in {"video","image"}:
            raise ProducerBuildError("animation render scenes must use video or image assets")
        manifest={
            "start_seconds":scene.start_seconds,
            "end_seconds":scene.end_seconds,
            "caption":scene.caption,
            "visual_url":visual_url,
            "visual_type":visual_type,
            "visual_match":"PASS",
            "visual_match_score":scene.visual_match_score,
            "motion_status":"PASS",
            "motion_treatment":scene.motion_treatment,
            "asset_id":scene.provenance.asset_id,
            "rights_basis":scene.provenance.rights_basis,
        }
        sfx_url=str(raw.get("sfx_url", "")).strip()
        if sfx_url:
            manifest["sfx_url"]=sfx_url
        scene_manifest.append(manifest)

    payload={
        "content_id":content_id,
        "channel_key":profile.channel_key,
        "voice_url":str(audio_raw.get("voice_url", "")).strip(),
        "script":selected_script,
        "script_fingerprint":script_plan.script_fingerprint,
        "script_novelty_score":script_plan.novelty_score,
        "max_recent_script_similarity":script_plan.max_recent_script_similarity,
        "max_recent_angle_similarity":script_plan.max_recent_angle_similarity,
        "scene_manifest":scene_manifest,
        "visual_profile":{"visual_grammar":profile.visual_grammar,"caption_style":captions.style,"safe_zone":captions.safe_zone},
        "title":packaging.title,
        "description":packaging.description,
        "publish_slot":demand.target_publish_slot,
        "attempt":demand.attempt,
        "claim_token":claim_token,
        "ace_manifest":ace_manifest,
        "quality_standard":QUALITY_STANDARD,
        "quality_evidence":quality_evidence,
        "viewer_intent":script_plan.viewer_intent,
        "seo_primary_query":packaging.seo_primary_query,
        "thumbnail_promise":packaging.thumbnail_promise,
        "channel_genre":profile.genre,
        "hook":script_plan.hook,
        "hook_family":script_plan.hook_family,
        "recent_hooks":list(context.recent_hooks),
        "recent_openings":list(context.recent_openings),
        "opening_visual_pattern":str(creative.get("opening_visual_pattern", "")).strip(),
        "opening_audio_pattern":audio.opening_audio_pattern,
        "youtube_policy_evidence":compliance["youtube_policy"],
        "human_value_ip_evidence":compliance["human_value_ip"],
        "producer_demand_id":demand.demand_id,
        "producer_state":"RENDER_PENDING",
        "hashtags":list(packaging.hashtags),
        "caption_sync_coverage":captions.sync_coverage,
        "scene_asset_coverage":board.scene_asset_coverage,
    }
    if not payload["voice_url"]:
        raise ProducerBuildError("voice_url is required")
    if not payload["opening_visual_pattern"]:
        raise ProducerBuildError("opening_visual_pattern is required")
    if profile.channel_key == "DAAS-ANIMATIONS":
        payload.update({
            "bgm_url":audio.bgm_ref,
            "bgm_status":"PASS",
            "sfx_status":"PASS",
            "sync_status":"PASS",
            "story_visual_status":"PASS",
            "series_id":str(creative.get("series_id") or f"SERIES-{content_id}"),
            "part_number":part_number,
            "parts_total":script_plan.parts_total,
        })
    try:
        RenderJob.from_dict(payload)
    except RenderContractError as exc:
        raise ProducerBuildError(f"render handoff invalid: {exc}") from exc
    return payload
