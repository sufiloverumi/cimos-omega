from __future__ import annotations

from dataclasses import dataclass

from .channel_dna import CHANNEL_DNA


@dataclass(frozen=True)
class ProducerProfile:
    channel_key: str
    genre: str
    script_structure: str
    visual_grammar: str
    audio_grammar: str
    caption_style: str
    packaging_style: str
    allowed_hook_families: tuple[str, ...]
    max_shorts_per_day: int


_PROFILE_EXTRAS = {
    "DAAS-CLIPS": ("visual payoff -> mechanism -> satisfying result", "macro motion + proof cuts", "impact SFX + light rhythmic bed", "minimal kinetic captions", "result-first micro-title + visual promise", 3),
    "DAAS-BUSINESS": ("problem -> evidence -> system -> action", "dashboards + workflow proof", "authoritative voice + clean UI SFX", "clean keyword emphasis", "business pain + concrete outcome", 3),
    "DAAS-STORIES": ("cold open -> character -> conflict -> escalation -> payoff", "cinematic continuity + character action", "story score + environmental SFX", "story-beat captions", "mystery/emotion + payoff promise", 2),
    "DAAS-LUXURY": ("visual desire -> detail -> craftsmanship -> why it matters", "premium macro + elegant composition", "sparse score + tactile SFX", "restrained premium captions", "aspirational detail + curiosity", 2),
    "DAAS-VLOGS": ("moment -> context -> progression -> reflection", "first-person chronology + location B-roll", "natural voice + ambience", "casual location-aware captions", "experience-first title + moment promise", 1),
    "DAAS-TECH": ("problem -> demo -> mechanism -> result", "UI/device demo + screen proof", "crisp bed + interface SFX", "technical keyword highlights", "use-case + proof/result", 3),
    "DAAS-ANIMATIONS": ("cinematic hook -> character goal -> obstacle -> escalation -> emotional payoff", "character/action continuity + story scenes", "emotional score + action/environment SFX", "short cinematic captions", "story hook + character stakes", 2),
    "DAAS-PODCAST": ("provocation -> argument -> example -> takeaway", "speaker/context B-roll + quote emphasis", "voice-first mix + subtle bed", "quote-led captions", "opinion/insight + takeaway", 1),
    "DAAS-FINANCE": ("money hook -> numbers -> explanation -> scenario -> takeaway", "charts + calculations + money-flow visuals", "clear authority + restrained data SFX", "number-first captions", "specific financial question + educational payoff", 3),
    "DAAS-SIDEHUSTLES": ("result -> reality check -> steps -> proof -> CTA", "tool/process demo + effort/cost overlays", "energetic practical voice + progress SFX", "step/proof captions", "realistic result + method", 3),
    "DAAS-REVIEWS": ("verdict tease -> test -> pros/cons -> verdict", "product close-up + test evidence", "neutral confident voice + product SFX", "verdict/pro-con captions", "question/verdict + tested evidence", 2),
    "DAAS-FACTS": ("curiosity hook -> context -> evidence -> reveal", "rapid evidence + maps/data/source context", "punchy narration + curiosity cues", "fact/reveal captions", "curiosity gap + factual reveal", 3),
    "DAAS-LIVE": ("event moment -> context -> reaction -> takeaway", "event-first footage + real-time context", "preserved ambience + concise narration", "event timestamp/context captions", "moment-first + why it matters", 2),
    "DAAS-REACTS": ("source/context -> immediate reaction -> evidence -> commentary payoff", "context clip + reaction + evidence inserts", "reaction voice dominant + controlled source audio", "reaction/emphasis captions", "reaction position + context", 2),
    "DAAS-LIVE-MEDIA-GROUP": ("executive hook -> system/case -> evidence -> strategic takeaway", "creator-business systems + analytics + case studies", "executive conversational voice + branded restraint", "authority/key-metric captions", "creator-business insight + strategic payoff", 2),
}

ROUTE_PROFILE_BINDINGS = {
    "SIGNAL-FILES": "DAAS-STORIES",
    "MONEY-SYSTEMS": "DAAS-FINANCE",
    "DAAS-SIDE-HUSTLES": "DAAS-SIDEHUSTLES",
}

CANONICAL_PRODUCER_CHANNELS = tuple(CHANNEL_DNA.keys())


def canonical_producer_channel(channel_key: str) -> str:
    key = str(channel_key).strip().upper()
    return ROUTE_PROFILE_BINDINGS.get(key, key)


def _build_profile(channel_key: str) -> ProducerProfile:
    dna = CHANNEL_DNA[channel_key]
    script, visual, audio, captions, packaging, cadence = _PROFILE_EXTRAS[channel_key]
    return ProducerProfile(
        channel_key=channel_key,
        genre=str(dna["genre"]),
        script_structure=script,
        visual_grammar=visual,
        audio_grammar=audio,
        caption_style=captions,
        packaging_style=packaging,
        allowed_hook_families=tuple(dna["allowed_hook_families"]),
        max_shorts_per_day=cadence,
    )


PRODUCER_PROFILES = {key: _build_profile(key) for key in CANONICAL_PRODUCER_CHANNELS}


def resolve_producer_profile(channel_key: str) -> ProducerProfile:
    key = canonical_producer_channel(channel_key)
    try:
        return PRODUCER_PROFILES[key]
    except KeyError as exc:
        raise ValueError(f"unknown producer channel: {channel_key}") from exc
