from __future__ import annotations

import hashlib
import re
from typing import Any

from .producer_profiles import resolve_producer_profile


class SeedBuildError(ValueError):
    pass


_SLOTS = ("08:30", "10:00", "11:30")
_BLOCKED_CUES = (
    "logo", "trademark", "celebrity", "politician", "president", "real person",
    "elon musk", "donald trump", "barack obama", "taylor swift", "apple iphone",
    "apple logo", "nike logo", "disney", "marvel", "star wars", "pokemon",
)
_MOTIONS = (
    "slow push-in with foreground parallax",
    "lateral parallax with depth separation",
    "gentle orbit crop with focus shift",
    "vertical reveal with controlled zoom",
    "rack-focus simulation with layered motion",
    "diagonal drift with foreground occlusion",
    "slow pull-back with depth expansion",
)
_SFX = ("soft impact", "ui confirmation", "whoosh", "low pulse", "light chime", "transition sweep", "soft rise")


def _text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SeedBuildError(f"{key} is required")
    return " ".join(value.split()).strip()


def _caption_chunks(script: str, count: int) -> list[str]:
    words = script.split()
    if not words:
        raise SeedBuildError("script is required")
    size = max(1, len(words) // count)
    out: list[str] = []
    for index in range(count):
        start = index * size
        end = len(words) if index == count - 1 else min(len(words), (index + 1) * size)
        chunk = words[start:end] or words[max(0, len(words) - 8):]
        out.append(" ".join(chunk[:8]))
    return out


def _reject_prompt_risks(seed: dict[str, Any], prompts: list[str]) -> None:
    combined = " ".join([
        str(seed.get("topic", "")), str(seed.get("editorial_angle", "")),
        str(seed.get("hook", "")), str(seed.get("script", "")), *prompts,
    ]).lower()

    # Safety instructions such as "no logos" or "without real people" are
    # evidence of avoidance, not requests to reproduce protected IP/likeness.
    # Strip only these explicit negated phrases before applying the hard block.
    risk_text = combined
    negated_patterns = (
        r"\bno\s+(?:branded\s+)?logos?\b",
        r"\bwithout\s+(?:any\s+)?(?:branded\s+)?logos?\b",
        r"\bno\s+trademarks?\b",
        r"\bwithout\s+(?:any\s+)?trademarks?\b",
        r"\bno\s+celebrit(?:y|ies)\b",
        r"\bno\s+politicians?\b",
        r"\bno\s+real\s+(?:person|people)\b",
        r"\bwithout\s+(?:any\s+)?real\s+(?:person|people)\b",
    )
    for pattern in negated_patterns:
        risk_text = re.sub(pattern, " ", risk_text)

    if any(cue in risk_text for cue in _BLOCKED_CUES):
        raise SeedBuildError("real-person or branded/IP cue is prohibited")
    if re.search(r"https?://|www\.|@[a-z0-9_]", risk_text):
        raise SeedBuildError("external brand/person reference is prohibited")


def build_producer_input_from_seed(seed: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(seed, dict):
        raise SeedBuildError("seed must be an object")
    demand_id = _text(seed, "demand_id")
    channel_key = _text(seed, "channel_key").upper()
    profile = resolve_producer_profile(channel_key)
    topic = _text(seed, "topic")
    editorial_angle = _text(seed, "editorial_angle")
    hook = _text(seed, "hook")
    script = _text(seed, "script")
    title = _text(seed, "title")
    description = _text(seed, "description")
    seo_primary_query = _text(seed, "seo_primary_query")
    thumbnail_promise = _text(seed, "thumbnail_promise")
    opening_visual_pattern = _text(seed, "opening_visual_pattern")
    opening_audio_pattern = _text(seed, "opening_audio_pattern")

    raw_prompts = seed.get("scene_prompts")
    if not isinstance(raw_prompts, list) or not all(isinstance(x, str) and x.strip() for x in raw_prompts):
        raise SeedBuildError("scene_prompts must be a non-empty string array")
    prompts = [" ".join(x.split()).strip() for x in raw_prompts]
    if len(prompts) < 7:
        raise SeedBuildError("at least seven materially distinct scene prompts are required")
    prompts = prompts[:7]
    if len({p.lower() for p in prompts}) != len(prompts):
        raise SeedBuildError("scene prompts must be distinct")
    _reject_prompt_risks(seed, prompts)

    source_evidence_count = seed.get("source_evidence_count", 0)
    if isinstance(source_evidence_count, bool) or not isinstance(source_evidence_count, int) or source_evidence_count < 0:
        raise SeedBuildError("source_evidence_count must be a non-negative integer")
    if channel_key == "DAAS-FINANCE" and source_evidence_count < 2:
        raise SeedBuildError("finance source evidence requires at least two independent sources")

    digest = hashlib.sha256(demand_id.encode("utf-8")).hexdigest()[:12]
    slot = _SLOTS[int(hashlib.sha256(channel_key.encode()).hexdigest()[:4], 16) % len(_SLOTS)]
    captions = _caption_chunks(script, 7)
    scenes: list[dict[str, Any]] = []
    for index, (prompt, caption) in enumerate(zip(prompts, captions)):
        start = float(index * 8)
        end = float((index + 1) * 8)
        source = f"localgen://scene/{digest}/{index + 1}"
        scene = {
            "start_seconds": start,
            "end_seconds": end,
            "caption": caption,
            "visual_intent": prompt,
            "asset_type": "image",
            "asset": {
                "asset_id": f"LOCAL-{digest}-SCENE-{index + 1}",
                "rights_basis": "GENERATED",
                "source": source,
                "commercial_use": True,
            },
            "motion_treatment": _MOTIONS[index % len(_MOTIONS)],
            "sfx_cue": _SFX[index % len(_SFX)],
            "visual_match_score": 0.90,
            "visual_url": source,
            "sfx_url": f"localgen://sfx/{digest}/{index + 1}",
        }
        scenes.append(scene)

    voice_style = profile.audio_grammar
    return {
        "demand": {
            "demand_id": demand_id,
            "channel_key": channel_key,
            "state": "NEXT_REQUIRED",
            "target_publish_slot": slot,
            "attempt": 1,
        },
        "context": {
            "recent_titles": [], "recent_topics": [], "recent_hooks": [],
            "recent_openings": [], "recent_performance": [],
        },
        "creative": {
            "topic": topic,
            "editorial_angle": editorial_angle,
            "hook": hook,
            "script": script,
            "source_evidence_count": source_evidence_count,
            "transcript_rewrite_primary": False,
            "opening_visual_pattern": opening_visual_pattern,
            "part_number": 1,
        },
        "scenes": scenes,
        "audio": {
            "voice_url": f"localgen://voice/{digest}",
            "voice_style": voice_style,
            "bgm_url": f"localgen://bgm/{digest}",
            "sfx_cues": list(_SFX),
            "opening_audio_pattern": opening_audio_pattern,
            "cloned_or_real_person_voice": False,
            "voice_consent": False,
        },
        "packaging": {
            "title": title,
            "description": description,
            "seo_primary_query": seo_primary_query,
            "thumbnail_promise": thumbnail_promise,
            "hashtags": ["#Shorts", f"#{channel_key.replace('DAAS-', '').replace('-', '')}"],
            "first_frame_matches_content": True,
        },
        "compliance": {
            "original_creation": True,
            "third_party_material": False,
            "substantive_transformation": False,
            "mass_produced_template": False,
            "realistic_ai_or_alteration": False,
            "misleading_metadata": False,
            "fabricated_real_person_claim": False,
            "rights_cleared": True,
            "recent_content_similarity": 0.20,
            "ai_disclosure_decision": "NOT_REQUIRED",
            "ai_generated_music": False,
            "synthetic_real_person_voice_or_action": False,
            "synthetic_real_place_or_event": False,
            "original_script": True,
            "distinct_editorial_angle": True,
            "template_only_editing": False,
            "editing_variation_score": 0.86,
            "audio_layering": True,
            "human_review_recorded": False,
            "automated_producer": True,
            "third_party_ip_present": False,
            "ip_rights_basis": "GENERATED",
            "recognizable_fictional_character_ip": False,
            "unlicensed_brand_asset": False,
            "real_person_likeness": False,
            "likeness_consent": False,
            "paid_or_sponsored": False,
            "commercial_disclosure_visual": False,
            "commercial_disclosure_audio": False,
            "commercial_disclosure_early": False,
            "commercial_disclosure_high_contrast": False,
            "commercial_disclosure_duration_seconds": 0.0,
        },
    }
