from __future__ import annotations

from typing import Any, Mapping, Sequence


_APPROVED_NEURAL_ENGINES = {
    "kokoro",
    "chatterbox",
    "piper",
    "gemini-tts",
    "cloudflare-aura",
}

_DISALLOWED_PRODUCTION_ENGINES = {
    "espeak",
    "espeak-ng",
}

_GENERIC_VISUAL_TERMS = {
    "generic",
    "abstract background",
    "stock background",
    "looping background",
    "placeholder",
}


def _norm(value: Any) -> str:
    return str(value or "").strip().lower()


def _is_pass(value: Any) -> bool:
    return str(value or "").strip().upper() == "PASS"


def evaluate_scene_manifest(scene_manifest: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    intents = [_norm(scene.get("visual_intent")) for scene in scene_manifest]
    asset_ids = [_norm(scene.get("asset_id")) for scene in scene_manifest]

    has_enough_scenes = len(intents) >= 3
    has_missing_intent = any(not intent for intent in intents)
    has_generic_intent = any(
        any(term in intent for term in _GENERIC_VISUAL_TERMS)
        for intent in intents
    )

    distinct_intents = len(set(intents))
    distinct_assets = len({asset_id for asset_id in asset_ids if asset_id})
    enough_variety = (
        has_enough_scenes
        and distinct_intents >= max(3, len(intents) // 2)
        and distinct_assets >= 2
    )
    relevance_pass = has_enough_scenes and not has_missing_intent and not has_generic_intent

    return {
        "visual_relevance_status": "PASS" if relevance_pass else "FAIL",
        "scene_variety_status": "PASS" if relevance_pass and enough_variety else "FAIL",
    }


def evaluate_production_quality(package: Mapping[str, Any]) -> dict[str, Any]:
    """Return a deterministic, fail-closed publication decision."""

    hold_reasons: list[str] = []
    engine = _norm(package.get("tts_engine"))
    # Local deterministic synthesis is currently espeak-ng and is intentionally not publishable.
    # Do not infer production quality from pre-render claims; require measured completion evidence.

    if engine in _DISALLOWED_PRODUCTION_ENGINES or engine not in _APPROVED_NEURAL_ENGINES:
        hold_reasons.append("VOICE_ENGINE_NOT_PRODUCTION_APPROVED")

    scene_quality = evaluate_scene_manifest(package.get("scene_manifest") or [])
    derived = dict(package)
    for key, value in scene_quality.items():
        derived.setdefault(key, value)

    required_pass_fields = {
        "voice_naturalness_status": "VOICE_NATURALNESS_NOT_PASS",
        "visual_relevance_status": "VISUAL_RELEVANCE_NOT_PASS",
        "scene_variety_status": "SCENE_VARIETY_NOT_PASS",
        "caption_status": "CAPTION_NOT_PASS",
        "audio_mix_status": "AUDIO_MIX_NOT_PASS",
    }

    for field, reason in required_pass_fields.items():
        if not _is_pass(derived.get(field)):
            hold_reasons.append(reason)

    if str(package.get("final_av_qa_status") or "").strip().upper() != "FINAL_AV_QA_PASS":
        hold_reasons.append("FINAL_AV_QA_NOT_PASS")

    return {"publish_ready": not hold_reasons, "hold_reasons": hold_reasons}
