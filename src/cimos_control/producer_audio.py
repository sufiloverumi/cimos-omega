from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .producer_profiles import ProducerProfile


class AudioPlanError(ValueError):
    pass


@dataclass(frozen=True)
class AudioPlan:
    channel_key: str
    voice_style: str
    bgm_ref: str
    sfx_cues: tuple[str, ...]
    opening_audio_pattern: str
    audio_grammar: str


def build_audio_plan(
    *,
    profile: ProducerProfile,
    voice_style: str,
    bgm_ref: str,
    sfx_cues: Iterable[str],
    opening_audio_pattern: str,
    recent_audio_patterns: Iterable[str],
    cloned_or_real_person_voice: bool = False,
    voice_consent: bool = False,
) -> AudioPlan:
    voice_style=str(voice_style).strip()
    bgm_ref=str(bgm_ref).strip()
    opening=str(opening_audio_pattern).strip().lower()
    sfx=tuple(str(x).strip() for x in sfx_cues if str(x).strip())
    if not voice_style:
        raise AudioPlanError("expressive voice style is required")
    if not bgm_ref:
        raise AudioPlanError("BGM is required for Producer v1 Shorts")
    if not sfx:
        raise AudioPlanError("SFX layering is required for Producer v1 Shorts")
    if not opening:
        raise AudioPlanError("opening_audio_pattern is required")
    recent=[str(x).strip().lower() for x in recent_audio_patterns if str(x).strip()]
    if recent and recent[-1] == opening:
        raise AudioPlanError(f"opening audio pattern repeated: {opening}")
    if cloned_or_real_person_voice and not voice_consent:
        raise AudioPlanError("real/cloned voice requires consent")
    return AudioPlan(profile.channel_key, voice_style, bgm_ref, sfx, opening, profile.audio_grammar)
