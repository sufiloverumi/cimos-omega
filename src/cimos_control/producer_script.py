from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Iterable, Mapping

from .animation_story import split_story_into_parts
from .channel_dna import HookDiversityError, validate_channel_dna, validate_hook_diversity
from .producer_profiles import ProducerProfile


class ScriptPlanError(ValueError):
    pass


def _norm(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", str(text).lower()))


def _similarity(a: str, b: str) -> float:
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return 0.0
    sa, sb = set(na.split()), set(nb.split())
    jaccard = len(sa & sb) / max(1, len(sa | sb))
    return max(jaccard, SequenceMatcher(None, na, nb).ratio())


@dataclass(frozen=True)
class ScriptPlan:
    channel_key: str
    genre: str
    topic: str
    editorial_angle: str
    hook: str
    hook_family: str
    script: str
    parts: tuple[str, ...]
    parts_total: int
    viewer_intent: str
    source_evidence_count: int


def build_script_plan(
    *,
    profile: ProducerProfile,
    topic: str,
    editorial_angle: str,
    hook: str,
    script: str,
    recent_topics: Iterable[str],
    recent_hooks: Iterable[Mapping[str, object]],
    source_evidence_count: int,
    transcript_rewrite_primary: bool = False,
    topic_similarity_threshold: float = 0.78,
) -> ScriptPlan:
    topic = str(topic).strip()
    editorial_angle = str(editorial_angle).strip()
    hook = str(hook).strip()
    script = " ".join(str(script).split()).strip()
    if not all((topic, editorial_angle, hook, script)):
        raise ScriptPlanError("topic, editorial_angle, hook, and script are required")
    if transcript_rewrite_primary:
        raise ScriptPlanError("transcript rewrite cannot be the primary creative source")
    if isinstance(source_evidence_count, bool) or not isinstance(source_evidence_count, int) or source_evidence_count < 0:
        raise ScriptPlanError("source_evidence_count must be a non-negative integer")

    for recent in recent_topics:
        score = _similarity(topic, str(recent))
        if score >= topic_similarity_threshold:
            raise ScriptPlanError(f"topic too similar to recent content: {score:.3f}")

    try:
        diversity = validate_hook_diversity(profile.channel_key, hook, recent_hooks)
        validate_channel_dna(profile.channel_key, genre=profile.genre, hook_family=str(diversity["hook_family"]))
    except HookDiversityError as exc:
        raise ScriptPlanError(str(exc)) from exc

    sensitive = profile.channel_key in {"DAAS-FINANCE"}
    if sensitive and source_evidence_count < 2:
        raise ScriptPlanError("sensitive claim evidence requires at least two independent sources")

    if profile.channel_key == "DAAS-ANIMATIONS":
        story_parts = split_story_into_parts(script, max_words=145)
        parts = tuple(part.text for part in story_parts)
    else:
        parts = (script,)

    viewer_intent = f"Understand {topic} through {profile.packaging_style}."
    return ScriptPlan(
        channel_key=profile.channel_key,
        genre=profile.genre,
        topic=topic,
        editorial_angle=editorial_angle,
        hook=hook,
        hook_family=str(diversity["hook_family"]),
        script=script,
        parts=parts,
        parts_total=len(parts),
        viewer_intent=viewer_intent,
        source_evidence_count=source_evidence_count,
    )
