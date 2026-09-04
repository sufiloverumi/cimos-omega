from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Iterable

from .producer_profiles import ProducerProfile


class PackagingError(ValueError):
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
class PackagingPlan:
    channel_key: str
    title: str
    description: str
    seo_primary_query: str
    thumbnail_promise: str
    hashtags: tuple[str, ...]
    packaging_style: str


def build_packaging(
    *,
    profile: ProducerProfile,
    title: str,
    description: str,
    seo_primary_query: str,
    thumbnail_promise: str,
    hashtags: Iterable[str],
    recent_titles: Iterable[str],
    first_frame_matches_content: bool,
    similarity_threshold: float = 0.82,
) -> PackagingPlan:
    title = " ".join(str(title).split()).strip()
    description = " ".join(str(description).split()).strip()
    seo_primary_query = " ".join(str(seo_primary_query).split()).strip()
    thumbnail_promise = " ".join(str(thumbnail_promise).split()).strip()
    tags = tuple(str(tag).strip() for tag in hashtags if str(tag).strip())
    if not all((title, description, seo_primary_query, thumbnail_promise)):
        raise PackagingError("title, description, SEO query, and first-frame promise are required")
    if not first_frame_matches_content:
        raise PackagingError("first-frame promise must match the actual content")
    if len(tags) > 5:
        raise PackagingError("hashtags must be limited to five or fewer relevant tags")
    generic = {"#viral", "#fyp", "#trending"}
    if sum(1 for tag in tags if tag.lower() in generic) >= 2:
        raise PackagingError("hashtags contain generic stuffing")
    for prior in recent_titles:
        score = _similarity(title, str(prior))
        if score >= similarity_threshold:
            raise PackagingError(f"title too similar to recent packaging: {score:.3f}")
    return PackagingPlan(
        channel_key=profile.channel_key,
        title=title,
        description=description,
        seo_primary_query=seo_primary_query,
        thumbnail_promise=thumbnail_promise,
        hashtags=tags,
        packaging_style=profile.packaging_style,
    )
