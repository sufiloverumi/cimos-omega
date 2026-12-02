"""Mandate section 6/7: content intelligence package and opportunity score.

The score is an internal prioritisation heuristic (uncalibrated prior), not a probability of virality.
Recalibrate WEIGHTS from real analytics once publications exist. Accuracy, rights and compliance gates are
separate and can never be overridden by a high score.
"""
from __future__ import annotations

WEIGHTS = {"audience_demand": 20, "hook_strength": 20, "retention_potential": 20, "originality": 15,
           "seo_discoverability": 10, "monetization_potential": 10, "production_efficiency": 5}
THRESHOLD = 85

# mandate section 6 item -> where it lives in a job spec
PACKAGE = {
    "content_id": "content_id", "channel_and_audience": "intelligence.audience", "opportunity_rationale": "intelligence.rationale",
    "sources": "sources", "script": "script", "hook": "intelligence.hook", "title": "title", "description": "description",
    "hashtags": "hashtags", "tags": "tags", "visual_instructions": "scenes", "narration_instructions": "intelligence.narration",
    "captions": "intelligence.captions", "cover_frame": "intelligence.cover_frame", "cta": "intelligence.cta",
    "retention_strategy": "intelligence.retention", "monetization_suitability": "intelligence.monetization",
    "rights_and_compliance": "intelligence.rights", "publishing_metadata": "seo", "performance_hypothesis": "intelligence.hypothesis",
}


def opportunity_score(factors: dict) -> float:
    if set(factors) != set(WEIGHTS) or any(not 0 <= v <= 100 for v in factors.values()):
        raise ValueError("FACTORS_MUST_COVER_ALL_WEIGHTS_0_TO_100")
    return round(sum(factors[k] * w for k, w in WEIGHTS.items()) / 100, 1)


def _get(job: dict, path: str):
    cur = job
    for part in path.split("."):
        cur = cur.get(part) if isinstance(cur, dict) else None
    return cur


def package_problems(job: dict) -> list[str]:
    p = [f"PACKAGE_MISSING_{k.upper()}" for k, path in PACKAGE.items() if not _get(job, path)]
    intel = job.get("intelligence") or {}
    try:
        s = opportunity_score(intel.get("factors", {}))
        if intel.get("opportunity_score") != s:
            p.append("OPPORTUNITY_SCORE_MISMATCH")
    except ValueError as e:
        p.append(str(e))
    if job.get("script") and intel.get("hook") and not job["script"].startswith(intel["hook"]):
        p.append("HOOK_NOT_SCRIPT_OPENING")
    return p
