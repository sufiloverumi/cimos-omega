from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Iterable, Mapping


class HookDiversityError(ValueError):
    """Raised when creative identity or opening-diversity policy fails closed."""


HOOK_FAMILIES = (
    "question", "warning", "result_first", "contrarian", "list", "mystery",
    "visual_cold_open", "dialogue", "countdown", "before_after", "challenge",
    "demonstration", "emotional", "prediction", "direct_statement",
)


CHANNEL_DNA = {
    "DAAS-CLIPS": {"genre": "satisfying_visual_clips", "allowed_hook_families": ("visual_cold_open", "demonstration", "result_first", "challenge", "question", "direct_statement"), "visual_language": "immediate motion payoff, macro mechanisms, fast proof visuals, minimal exposition", "audio_language": "impact-forward SFX, rhythmic bed, concise narration only when necessary", "pace": "fast"},
    "DAAS-BUSINESS": {"genre": "small_business_systems", "allowed_hook_families": ("warning", "question", "result_first", "contrarian", "list", "demonstration", "direct_statement"), "visual_language": "dashboards, workflows, documents, business scenarios, proof-first overlays", "audio_language": "authoritative conversational voice, restrained modern bed, clean UI SFX", "pace": "medium_fast"},
    "DAAS-STORIES": {"genre": "narrative_storytelling", "allowed_hook_families": ("mystery", "dialogue", "emotional", "result_first", "question", "prediction", "visual_cold_open"), "visual_language": "character, setting, conflict, escalation, reveal, cinematic continuity", "audio_language": "cinematic BGM, environment beds, story-matched SFX, expressive narration", "pace": "dynamic"},
    "DAAS-LUXURY": {"genre": "premium_luxury_design", "allowed_hook_families": ("contrarian", "visual_cold_open", "question", "result_first", "before_after", "direct_statement"), "visual_language": "premium macro detail, materials, craftsmanship, restrained cinematic composition", "audio_language": "elegant sparse score, tactile detail SFX, calm confident narration", "pace": "measured"},
    "DAAS-VLOGS": {"genre": "first_person_vlog", "allowed_hook_families": ("visual_cold_open", "dialogue", "challenge", "result_first", "question", "before_after", "emotional"), "visual_language": "first-person progression, location changes, candid B-roll, event chronology", "audio_language": "natural voice, location ambience, light music, authentic transitions", "pace": "dynamic"},
    "DAAS-TECH": {"genre": "technology_explainer", "allowed_hook_families": ("question", "warning", "demonstration", "result_first", "contrarian", "prediction", "visual_cold_open"), "visual_language": "device/UI demonstration, mechanism close-ups, screen proof, before-after behavior", "audio_language": "crisp modern bed, interface SFX, precise conversational narration", "pace": "fast"},
    "DAAS-ANIMATIONS": {"genre": "cinematic_animation", "allowed_hook_families": ("mystery", "dialogue", "emotional", "result_first", "visual_cold_open", "question", "prediction"), "visual_language": "character-driven animated scenes, story continuity, action/reaction, cinematic payoff", "audio_language": "emotional score, environment bed, character/action SFX, expressive narration", "pace": "dynamic"},
    "DAAS-PODCAST": {"genre": "podcast_commentary", "allowed_hook_families": ("dialogue", "contrarian", "question", "direct_statement", "prediction", "warning", "result_first"), "visual_language": "speaker-led composition, contextual B-roll, quote emphasis, restrained motion graphics", "audio_language": "voice-first mix, subtle bed only when useful, conversational dynamics", "pace": "conversational"},
    "DAAS-FINANCE": {"genre": "finance_explainer", "allowed_hook_families": ("result_first", "question", "warning", "contrarian", "demonstration", "list", "prediction"), "visual_language": "numbers, charts, calculations, money flows, evidence and scenario comparisons", "audio_language": "clear authoritative narration, subtle financial/news bed, restrained data SFX", "pace": "medium_fast"},
    "DAAS-SIDEHUSTLES": {"genre": "side_hustle_education", "allowed_hook_families": ("result_first", "challenge", "question", "warning", "demonstration", "before_after", "list"), "visual_language": "result proof, step progression, tool/process demo, realistic effort/cost overlays", "audio_language": "energetic practical voice, light rhythmic bed, progress SFX", "pace": "fast"},
    "DAAS-REVIEWS": {"genre": "product_review", "allowed_hook_families": ("result_first", "question", "contrarian", "demonstration", "warning", "before_after", "direct_statement"), "visual_language": "product evidence, close-ups, test conditions, pros-cons, verdict framing", "audio_language": "neutral confident voice, product/test SFX, minimal supporting bed", "pace": "medium_fast"},
    "DAAS-FACTS": {"genre": "fact_explainer", "allowed_hook_families": ("question", "result_first", "contrarian", "mystery", "prediction", "visual_cold_open", "direct_statement"), "visual_language": "rapid evidence visuals, maps/data/source context, reveal-driven pacing", "audio_language": "punchy narration, light suspense/curiosity bed, evidence cue SFX", "pace": "fast"},
    "DAAS-LIVE": {"genre": "live_event_highlights", "allowed_hook_families": ("visual_cold_open", "result_first", "dialogue", "question", "challenge", "prediction", "direct_statement"), "visual_language": "event-first footage, real-time context, reaction moments, high-energy transitions", "audio_language": "live ambience preserved, energetic bed where appropriate, concise narration", "pace": "high_energy"},
    "DAAS-REACTS": {"genre": "reaction_commentary", "allowed_hook_families": ("visual_cold_open", "dialogue", "contrarian", "question", "result_first", "warning", "direct_statement"), "visual_language": "source/context first, immediate reaction, evidence inserts, commentary payoff", "audio_language": "reaction voice dominant, source audio controlled, minimal accent SFX", "pace": "fast"},
    "DAAS-LIVE-MEDIA-GROUP": {"genre": "media_business_authority", "allowed_hook_families": ("result_first", "contrarian", "question", "warning", "demonstration", "prediction", "direct_statement"), "visual_language": "creator-business systems, case studies, workflows, analytics, brand authority", "audio_language": "executive conversational voice, restrained branded bed, clean transition SFX", "pace": "medium_fast"},
}

_STOPWORDS = {"a", "an", "and", "are", "as", "at", "be", "before", "for", "from", "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "you", "your"}


def _normalized_words(text: str) -> list[str]:
    text = str(text).lower().replace("3", "three")
    words = re.findall(r"[a-z0-9]+", text)
    return [word for word in words if word not in _STOPWORDS]


def _similarity(a: str, b: str) -> float:
    aw = _normalized_words(a)
    bw = _normalized_words(b)
    if not aw or not bw:
        return 0.0
    aset, bset = set(aw), set(bw)
    jaccard = len(aset & bset) / max(1, len(aset | bset))
    seq = SequenceMatcher(None, " ".join(aw), " ".join(bw)).ratio()
    return max(jaccard, seq)


def classify_hook_family(hook: str) -> str:
    text = " ".join(str(hook).strip().split())
    lower = text.lower()
    if not text:
        raise HookDiversityError("hook is required")
    if text.endswith("?") or lower.startswith(("what if ", "why ", "how ", "did you ", "can you ", "would you ")):
        return "question"
    if lower.startswith(("stop ", "don't ", "do not ", "never ", "avoid ", "warning", "before you ")):
        return "warning"
    if lower.startswith(("most people ", "everyone thinks ", "you've been told ", "the truth is ")) or " it doesn't" in lower or " but actually" in lower:
        return "contrarian"
    if re.match(r"^(here are|these are|three |3 |five |5 |seven |7 )", lower):
        return "list"
    if lower.startswith(("imagine ", "picture this", "nobody knew", "no one knew", "every night", "at exactly", "the last ")):
        return "mystery"
    if lower.startswith(("watch ", "look at ", "see how ", "here's what happens", "here is what happens")):
        return "demonstration"
    if lower.startswith(("i said ", "she said ", "he said ", "they said ", "listen:")) or text.startswith(('"', "'")):
        return "dialogue"
    if lower.startswith(("in three", "in 3", "countdown", "number three", "number 3")):
        return "countdown"
    if lower.startswith(("before ", "after ")) or "before and after" in lower:
        return "before_after"
    if lower.startswith(("try this", "challenge:", "can you beat", "i tried")):
        return "challenge"
    if lower.startswith(("by tomorrow", "next year", "soon ", "this will", "in the future")):
        return "prediction"
    if any(token in lower for token in ("heart", "last chance", "couldn't move", "could not move", "cried", "saved his", "saved her")):
        return "emotional"
    if re.search(r"\b(\d+%|percent|million|billion|two percent|one percent)\b", lower) or lower.startswith(("this tiny ", "one leaked ", "one mistake ", "the result ")):
        return "result_first"
    return "direct_statement"


def validate_channel_dna(channel_key: str, *, genre: str, hook_family: str) -> dict[str, object]:
    dna = CHANNEL_DNA.get(str(channel_key).strip().upper())
    if dna is None:
        raise HookDiversityError(f"unknown channel DNA: {channel_key}")
    if str(genre).strip().lower() != str(dna["genre"]).lower():
        raise HookDiversityError(f"genre mismatch for {channel_key}: expected {dna['genre']}")
    if hook_family not in dna["allowed_hook_families"]:
        raise HookDiversityError(f"hook family {hook_family} is not allowed for {channel_key}")
    return {"status": "PASS", "channel_key": channel_key, "genre": genre, "hook_family": hook_family}


def validate_hook_diversity(channel_key: str, hook: str, recent_hooks: Iterable[Mapping[str, object]], *, similarity_threshold: float = 0.78, lookback: int = 10) -> dict[str, object]:
    channel_key = str(channel_key).strip().upper()
    if channel_key not in CHANNEL_DNA:
        raise HookDiversityError(f"unknown channel DNA: {channel_key}")
    family = classify_hook_family(hook)
    if family not in CHANNEL_DNA[channel_key]["allowed_hook_families"]:
        raise HookDiversityError(f"hook family {family} is not allowed for {channel_key}")

    recent = list(recent_hooks)[-max(1, int(lookback)):]
    maximum_similarity = 0.0
    for prior in recent:
        prior_hook = str(prior.get("hook", "")).strip()
        if not prior_hook:
            continue
        score = _similarity(hook, prior_hook)
        maximum_similarity = max(maximum_similarity, score)
        if score >= similarity_threshold:
            raise HookDiversityError(f"opening too similar to recent {channel_key} short: {score:.3f}")

    if recent:
        last_family = str(recent[-1].get("hook_family") or classify_hook_family(str(recent[-1].get("hook", "")))).strip()
        if last_family == family:
            raise HookDiversityError(f"hook family repeated back-to-back: {family}")

    return {"status": "PASS", "channel_key": channel_key, "hook_family": family, "max_recent_similarity": round(maximum_similarity, 4), "lookback_count": len(recent)}


def validate_opening_pattern_diversity(
    channel_key: str,
    *,
    opening_visual_pattern: str,
    opening_audio_pattern: str,
    recent_openings: Iterable[Mapping[str, object]],
    lookback: int = 5,
) -> dict[str, object]:
    channel_key = str(channel_key).strip().upper()
    if channel_key not in CHANNEL_DNA:
        raise HookDiversityError(f"unknown channel DNA: {channel_key}")
    visual = str(opening_visual_pattern).strip().lower()
    audio = str(opening_audio_pattern).strip().lower()
    if not visual:
        raise HookDiversityError("opening_visual_pattern is required")
    if not audio:
        raise HookDiversityError("opening_audio_pattern is required")

    recent = list(recent_openings)[-max(1, int(lookback)):]
    if recent:
        last_visual = str(recent[-1].get("opening_visual_pattern", "")).strip().lower()
        last_audio = str(recent[-1].get("opening_audio_pattern", "")).strip().lower()
        if last_visual and last_visual == visual:
            raise HookDiversityError(f"visual opening pattern repeated back-to-back: {visual}")
        if last_audio and last_audio == audio:
            raise HookDiversityError(f"audio opening pattern repeated back-to-back: {audio}")

    return {
        "status": "PASS",
        "channel_key": channel_key,
        "opening_visual_pattern": visual,
        "opening_audio_pattern": audio,
        "lookback_count": len(recent),
    }
