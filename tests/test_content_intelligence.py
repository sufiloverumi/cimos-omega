from cimos_control.content_intelligence import rank_candidates, apply_optimization


def test_discovery_rejects_candidates_without_machine_source_url():
    candidates = [{"topic_id":"x","title":"X","source_url":"","source_kind":"official","freshness_hours":1}]
    assert rank_candidates(candidates) == []


def test_discovery_prefers_fresh_official_unused_candidate():
    candidates = [
        {"topic_id":"old","title":"Old","source_url":"https://example.gov/old","source_kind":"official","freshness_hours":100},
        {"topic_id":"fresh","title":"Fresh","source_url":"https://example.gov/fresh","source_kind":"official","freshness_hours":2},
    ]
    ranked = rank_candidates(candidates, used_topic_ids={"old"})
    assert ranked[0]["topic_id"] == "fresh"


def test_low_retention_directive_changes_hook_strategy():
    source = {"topic_id":"fresh","title":"Fresh","hook_strategy":"baseline"}
    result = apply_optimization(source, {"state":"PROVEN","action":"CHANGE_HOOK"})
    assert result["hook_strategy"] == "pattern_interrupt"
    assert result["optimization_evidence"]["action"] == "CHANGE_HOOK"


def test_unproven_metrics_cannot_change_production_strategy():
    source = {"topic_id":"fresh","title":"Fresh","hook_strategy":"baseline"}
    result = apply_optimization(source, {"state":"PENDING","action":"CHANGE_HOOK"})
    assert result["hook_strategy"] == "baseline"
    assert "optimization_evidence" not in result
