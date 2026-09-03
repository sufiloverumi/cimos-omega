UNTRUSTED_SOURCES = {"llm", "assistant", "roleplay", "prompt", "narrative"}
REQUIRED = {"views", "avg_percentage_viewed", "likes", "comments", "shares"}


def classify_metrics(metrics):
    if not REQUIRED.issubset(metrics):
        return {"state": "UNKNOWN", "reason": "missing_required_metrics"}
    if metrics.get("evidence_source") in UNTRUSTED_SOURCES:
        return {"state": "UNKNOWN", "reason": "untrusted_evidence_source"}
    if metrics["views"] < 100:
        return {"state": "PENDING", "reason": "insufficient_sample"}
    return {"state": "PROVEN", "reason": "machine_metrics_sufficient"}


def optimization_directive(metrics):
    classification = classify_metrics(metrics)
    if classification["state"] != "PROVEN":
        return {**classification, "action": "NO_CHANGE", "promotable": False}

    retention = float(metrics["avg_percentage_viewed"])
    views = max(int(metrics["views"]), 1)
    engagement_rate = (
        int(metrics["likes"]) + int(metrics["comments"]) + int(metrics["shares"])
    ) / views

    if retention < 45.0:
        action = "CHANGE_HOOK"
    elif retention >= 70.0 and engagement_rate >= 0.05:
        action = "DIFFERENTIATED_FOLLOWUP"
    elif engagement_rate < 0.02:
        action = "CHANGE_CTA_OR_ANGLE"
    else:
        action = "ITERATE_VARIANT"

    return {
        "state": "PROVEN",
        "reason": "deterministic_metric_rule",
        "action": action,
        "promotable": True,
        "evidence": {
            "views": views,
            "avg_percentage_viewed": retention,
            "engagement_rate": round(engagement_rate, 6),
        },
    }
