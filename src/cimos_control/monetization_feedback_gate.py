from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Iterable


@dataclass(frozen=True)
class FeedbackDecision:
    suppress: bool
    reason: str
    similarity: float = 0.0


def _tokens(text: object) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", str(text or "").lower()) if len(token) > 2}


def _jaccard(left: object, right: object) -> float:
    a = _tokens(left)
    b = _tokens(right)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def should_suppress_candidate(
    candidate_topic: str,
    candidate_angle: str,
    learning_records: Iterable[dict[str, Any]],
    *,
    threshold: float = 0.55,
) -> FeedbackDecision:
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be within (0, 1]")
    best = 0.0
    for record in learning_records:
        if not isinstance(record, dict):
            continue
        if record.get("classification") != "LOSER" or record.get("disposition") != "SUPPRESS_SIMILAR":
            continue
        topic_similarity = _jaccard(candidate_topic, record.get("topic", ""))
        angle_similarity = _jaccard(candidate_angle, record.get("editorial_angle", ""))
        similarity = max(topic_similarity, angle_similarity, (topic_similarity + angle_similarity) / 2)
        best = max(best, similarity)
        if similarity >= threshold:
            return FeedbackDecision(True, "MATURE_LOSER_SIMILARITY", similarity)
    return FeedbackDecision(False, "NO_MATURE_LOSER_MATCH", best)
