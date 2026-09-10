from __future__ import annotations

from typing import Any, Mapping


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


def _norm(value: Any) -> str:
    return str(value or "").strip().lower()


def _is_pass(value: Any) -> bool:
    return str(value or "").strip().upper() == "PASS"


def evaluate_production_quality(package: Mapping[str, Any]) -> dict[str, Any]:
    """Return a deterministic, fail-closed publication decision.

    A technically valid render is not sufficient for production. Voice engine,
    voice naturalness, visual relevance/variety, captions, audio mix and final
    AV evidence all have to pass before a package can enter the YouTube upload
    path.
    """

    hold_reasons: list[str] = []
    engine = _norm(package.get("tts_engine"))

    if engine in _DISALLOWED_PRODUCTION_ENGINES or engine not in _APPROVED_NEURAL_ENGINES:
        hold_reasons.append("VOICE_ENGINE_NOT_PRODUCTION_APPROVED")

    required_pass_fields = {
        "voice_naturalness_status": "VOICE_NATURALNESS_NOT_PASS",
        "visual_relevance_status": "VISUAL_RELEVANCE_NOT_PASS",
        "scene_variety_status": "SCENE_VARIETY_NOT_PASS",
        "caption_status": "CAPTION_NOT_PASS",
        "audio_mix_status": "AUDIO_MIX_NOT_PASS",
    }

    for field, reason in required_pass_fields.items():
        if not _is_pass(package.get(field)):
            hold_reasons.append(reason)

    if str(package.get("final_av_qa_status") or "").strip().upper() != "FINAL_AV_QA_PASS":
        hold_reasons.append("FINAL_AV_QA_NOT_PASS")

    return {
        "publish_ready": not hold_reasons,
        "hold_reasons": hold_reasons,
    }
