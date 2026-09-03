TRUSTED_SOURCE_KINDS = {"official", "government", "first_party", "public_api", "rss"}


def rank_candidates(candidates, used_topic_ids=None):
    used = set(used_topic_ids or set())
    eligible = []
    for candidate in candidates:
        if not candidate.get("topic_id") or candidate["topic_id"] in used:
            continue
        if not candidate.get("source_url"):
            continue
        if candidate.get("source_kind") not in TRUSTED_SOURCE_KINDS:
            continue
        try:
            freshness = float(candidate.get("freshness_hours"))
        except (TypeError, ValueError):
            continue
        item = dict(candidate)
        item["freshness_hours"] = freshness
        eligible.append(item)
    return sorted(eligible, key=lambda item: item["freshness_hours"])


def apply_optimization(source, directive):
    result = dict(source)
    if directive.get("state") != "PROVEN":
        return result

    action = directive.get("action")
    if action == "CHANGE_HOOK":
        result["hook_strategy"] = "pattern_interrupt"
    elif action == "CHANGE_CTA_OR_ANGLE":
        result["cta_strategy"] = "benefit_specific"
        result["angle_strategy"] = "contrarian_or_problem_first"
    elif action == "DIFFERENTIATED_FOLLOWUP":
        result["followup_strategy"] = "differentiated_followup"
    elif action == "ITERATE_VARIANT":
        result["variant_strategy"] = "controlled_variant"
    else:
        return result

    result["optimization_evidence"] = {
        "state": "PROVEN",
        "action": action,
        "source": "deterministic_metric_rule",
    }
    return result
