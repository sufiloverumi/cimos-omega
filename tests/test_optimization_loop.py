from cimos_control.optimization import classify_metrics, optimization_directive


def test_insufficient_evidence_fails_closed():
    metrics = {"views": 12, "likes": 1}
    assert classify_metrics(metrics)["state"] == "UNKNOWN"
    assert optimization_directive(metrics)["promotable"] is False


def test_low_retention_changes_hook_not_topic():
    metrics = {
        "views": 1000,
        "avg_percentage_viewed": 31.0,
        "likes": 40,
        "comments": 8,
        "shares": 3,
    }
    d = optimization_directive(metrics)
    assert d["state"] == "PROVEN"
    assert d["action"] == "CHANGE_HOOK"
    assert d["promotable"] is True


def test_high_retention_and_engagement_requests_differentiated_followup():
    metrics = {
        "views": 1000,
        "avg_percentage_viewed": 78.0,
        "likes": 90,
        "comments": 15,
        "shares": 12,
    }
    d = optimization_directive(metrics)
    assert d["action"] == "DIFFERENTIATED_FOLLOWUP"
    assert d["promotable"] is True


def test_metrics_must_be_machine_sourced():
    metrics = {
        "views": 1000,
        "avg_percentage_viewed": 78.0,
        "likes": 90,
        "comments": 15,
        "shares": 12,
        "evidence_source": "assistant",
    }
    assert optimization_directive(metrics)["promotable"] is False
