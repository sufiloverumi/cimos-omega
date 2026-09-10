def test_repeated_visual_intents_fail_scene_variety():
    from cimos_control.quality_recovery import evaluate_scene_manifest

    result = evaluate_scene_manifest([
        {"visual_intent": "generic abstract background", "asset_id": "a1"},
        {"visual_intent": "generic abstract background", "asset_id": "a1"},
        {"visual_intent": "generic abstract background", "asset_id": "a1"},
    ])

    assert result["visual_relevance_status"] == "FAIL"
    assert result["scene_variety_status"] == "FAIL"


def test_specific_distinct_visual_intents_pass_scene_variety():
    from cimos_control.quality_recovery import evaluate_scene_manifest

    result = evaluate_scene_manifest([
        {"visual_intent": "close-up animated map showing the exact route", "asset_id": "map-1"},
        {"visual_intent": "kinetic text comparing the two verified figures", "asset_id": "chart-2"},
        {"visual_intent": "timeline animation revealing the final fact", "asset_id": "timeline-3"},
    ])

    assert result["visual_relevance_status"] == "PASS"
    assert result["scene_variety_status"] == "PASS"
