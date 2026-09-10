from __future__ import annotations

import hashlib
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


def _fingerprint(text: str) -> str:
    return hashlib.sha256(_norm(text).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ScriptPlan:
    channel_key: str
    genre: str
    topic: str
    editorial_angle: str
    hook: str
    hook_family: str
    script: str
    script_fingerprint: str
    max_recent_script_similarity: float
    max_recent_angle_similarity: float
    novelty_score: float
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
    recent_scripts: Iterable[str] = (),
    recent_editorial_angles: Iterable[str] = (),
    transcript_rewrite_primary: bool = False,
    topic_similarity_threshold: float = 0.78,
    script_similarity_threshold: float = 0.72,
    editorial_angle_similarity_threshold: float = 0.78,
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

    script_fingerprint = _fingerprint(script)
    max_script_similarity = 0.0
    for recent in recent_scripts:
        prior = str(recent).strip()
        if not prior:
            continue
        if _fingerprint(prior) == script_fingerprint:
            raise ScriptPlanError("script too similar to recent content: exact fingerprint match")
        score = _similarity(script, prior)
        max_script_similarity = max(max_script_similarity, score)
        if score >= script_similarity_threshold:
            raise ScriptPlanError(f"script too similar to recent content: {score:.3f}")

    max_angle_similarity = 0.0
    for recent in recent_editorial_angles:
        prior = str(recent).strip()
        if not prior:
            continue
        score = _similarity(editorial_angle, prior)
        max_angle_similarity = max(max_angle_similarity, score)
        if score >= editorial_angle_similarity_threshold:
            raise ScriptPlanError(f"editorial angle too similar to recent content: {score:.3f}")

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

    novelty_score = round(1.0 - max(max_script_similarity, max_angle_similarity), 4)
    viewer_intent = f"Understand {topic} through {profile.packaging_style}."
    return ScriptPlan(
        channel_key=profile.channel_key,
        genre=profile.genre,
        topic=topic,
        editorial_angle=editorial_angle,
        hook=hook,
        hook_family=str(diversity["hook_family"]),
        script=script,
        script_fingerprint=script_fingerprint,
        max_recent_script_similarity=round(max_script_similarity, 4),
        max_recent_angle_similarity=round(max_angle_similarity, 4),
        novelty_score=novelty_score,
        parts=parts,
        parts_total=len(parts),
        viewer_intent=viewer_intent,
        source_evidence_count=source_evidence_count,
    )
